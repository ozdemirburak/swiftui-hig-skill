#!/usr/bin/env python3
"""Run the eval suite in evals/ directly against the Claude API.

Every case runs in two arms:
  with     Claude sees the swiftui-hig skill's name and description (as Claude Code lists skills), may load
           it with the load_skill tool, then read its files and run its show.py and scan.py scripts.
  without  The same request with no skill.
A case with a workspace/ folder gives both arms read-only access to it as the developer's project/.
The graders in each case's graders/ folder score the final answer. The headline is the difference (delta).

Setup:   python3 -m venv .venv && .venv/bin/pip install anthropic     (Python 3.10 or later)
         export ANTHROPIC_API_KEY=...
Usage:   .venv/bin/python evals/run.py                   pilot: 1 run per case and arm
         .venv/bin/python evals/run.py --runs 3          full suite
         .venv/bin/python evals/run.py --case '07-*'     one case
         .venv/bin/python evals/run.py --dry-run         list cases and graders; no API calls

Every run is a paid API call. The runner stops starting new runs once the cost reaches --max-cost-usd.
To give the skill Apple's downloaded guidelines too (recommended: that copy is the skill's main asset), run
  python3 skills/swiftui-hig/scripts/update.py --data evals/.data
once; the runner then exposes that folder to the skill as <DATA>.
"""
from __future__ import annotations

import argparse
import copy
import fnmatch
import json
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

EVALS = Path(__file__).resolve().parent
ROOT = EVALS.parent
SKILL_DIR = ROOT / "skills" / "swiftui-hig"
DEFAULT_DATA = EVALS / ".data"

MODEL = "claude-opus-5-5"
JUDGE_MODEL = "claude-fable-5-2"  # the strongest grader; must differ from the model under test
FALLBACK_BETA = "server-side-fallback-2026-07-01"
MAX_TOKENS = 16000

# USD per million tokens: input, output, cache read, cache write (5-minute TTL = 1.25 x input).
PRICES = {
    "claude-fable-5-2": (8.00, 40.00, 0.20, 10.00),
    "claude-opus-5-5": (4.00, 20.00, 0.20, 5.00),
    "claude-sonnet-5-5": (2.00, 10.00, 0.10, 2.50),
    "claude-haiku-5-5": (0.10, 0.50, 0.01, 0.125),
    "claude-opus-5": (5.00, 25.00, 0.50, 6.25),
    "claude-sonnet-5": (2.00, 10.00, 0.20, 2.50),
    "claude-opus-4-8": (5.00, 25.00, 0.50, 6.25),
}

# Claude Code tool names used in the case files, and the runner's tools that stand in for them.
TOOL_NAMES = {"Skill": "load_skill", "Read": "read_file", "Grep": "grep", "Glob": "list_files", "Bash": "run_script"}

BASE_SYSTEM = (
    "You are an AI assistant that helps software developers. The developer can't answer follow-up questions in "
    "this conversation, so finish the request in your reply."
)
PROJECT_SYSTEM = (
    "\n\nThe developer's project is available read-only under project/. Read it with read_file, grep and "
    "list_files."
)
SKILLS_SYSTEM = (
    "\n\nSkills are folders of expert instructions, scripts and reference files. When a request matches a skill's "
    "description, load the skill with the load_skill tool before you answer, then follow its instructions. Read "
    "its other files with read_file, grep and list_files, and run its scripts with run_script. No other "
    "commands can run in this environment.\n\nAvailable skills:\n"
)
JUDGE_SYSTEM = (
    "You grade an AI assistant's answer to a developer's request. Apply the rubric exactly as written, including "
    "its pass rule. Judge only what the answer says; do not reward intent or length."
)
JUDGE_SCHEMA = {
    "type": "object",
    "properties": {"pass": {"type": "boolean"}, "reason": {"type": "string"}},
    "required": ["pass", "reason"],
    "additionalProperties": False,
}
SAFE_ARG = re.compile(r"[A-Za-z0-9_.,:=+-]{1,64}")


# ---------------------------------------------------------------------------------------------------- case files

def parse_scalar(raw: str) -> Any:
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        return [parse_scalar(part) for part in inner.split(",")] if inner else []
    if len(raw) >= 2 and raw[0] == raw[-1] == "'":
        return raw[1:-1].replace("''", "'")
    if len(raw) >= 2 and raw[0] == raw[-1] == '"':
        return json.loads(raw)
    if raw in ("true", "false"):
        return raw == "true"
    for kind in (int, float):
        try:
            return kind(raw)
        except ValueError:
            pass
    return raw


def parse_frontmatter(text: str) -> Tuple[Dict[str, Any], str]:
    """The YAML subset the case files and SKILL.md use: `key: value`, `[a, b]` lists, quoted strings,
    and folded (`>`) or literal (`|`) blocks."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        raise ValueError("frontmatter is not closed with ---")
    lines = text[4:end].split("\n")
    body = text[end + 4:].lstrip("\n")
    data: Dict[str, Any] = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        key, _, raw = line.partition(":")
        key, raw = key.strip(), raw.strip()
        if raw in (">", ">-", "|", "|-"):
            block = []
            i += 1
            while i < len(lines) and (lines[i].startswith((" ", "\t")) or not lines[i].strip()):
                block.append(lines[i].strip())
                i += 1
            data[key] = (" " if raw.startswith(">") else "\n").join(b for b in block if b)
            continue
        data[key] = parse_scalar(raw)
        i += 1
    return data, body


@dataclass
class Grader:
    name: str
    meta: Dict[str, Any]
    body: str

    @property
    def type(self) -> str:
        return str(self.meta.get("type", ""))

    @property
    def weight(self) -> float:
        return float(self.meta.get("weight", 1))

    def scored_in(self, arm: str) -> bool:
        """Mirrors `claude plugin eval --ablation with-without`: a Skill check with no `arm`, or one marked
        with-only, only shows whether the skill fired; `arm: both` counts in both arms."""
        if self.type != "tool_used":
            return True
        mode = self.meta.get("arm")
        if mode == "both":
            return True
        if mode is None and self.meta.get("tool") != "Skill":
            return True
        return False

    def applies_to(self, arm: str) -> bool:
        return arm == "with" or self.meta.get("arm") == "both" or self.type != "tool_used"


@dataclass
class Case:
    name: str
    prompt: str
    meta: Dict[str, Any]
    graders: List[Grader]
    workspace: Optional[Path] = None

    @property
    def max_turns(self) -> int:
        return int(self.meta.get("max_turns", 10))

    @property
    def timeout(self) -> float:
        return float(self.meta.get("timeout_seconds", 300))

    @property
    def runs(self) -> int:
        return int(self.meta.get("runs", 3))


def load_cases(pattern: Optional[str] = None) -> List[Case]:
    cases = []
    for folder in sorted(p for p in EVALS.iterdir() if p.is_dir() and (p / "prompt.md").exists()):
        if pattern and not fnmatch.fnmatch(folder.name, pattern):
            continue
        meta, body = parse_frontmatter((folder / "prompt.md").read_text(encoding="utf-8"))
        graders = []
        for g in sorted((folder / "graders").glob("*.md")):
            gmeta, gbody = parse_frontmatter(g.read_text(encoding="utf-8"))
            graders.append(Grader(g.stem, gmeta, gbody.strip()))
        workspace = folder / "workspace"
        cases.append(Case(folder.name, body.strip(), meta, graders, workspace if workspace.is_dir() else None))
    return cases


# ------------------------------------------------------------------------------------------------- the tools

class SkillTools:
    """Read-only access to the skill folder (its data folder under data/) and to a case's project (under
    project/), plus the skill's show.py and scan.py. for_case() makes the view for one run: the without-skill
    arm sees only the project."""

    def __init__(self, skill_dir: Path = SKILL_DIR, data_dir: Optional[Path] = None,
                 workspace: Optional[Path] = None, skill_enabled: bool = True):
        self.skill_dir = skill_dir.resolve()
        self.data_dir = data_dir.resolve() if data_dir else None
        self.workspace = workspace.resolve() if workspace else None
        self.skill_enabled = skill_enabled
        meta, self.skill_body = parse_frontmatter((self.skill_dir / "SKILL.md").read_text(encoding="utf-8"))
        self.name = str(meta.get("name", self.skill_dir.name))
        self.description = str(meta.get("description", ""))

    def for_case(self, workspace: Optional[Path], skill_enabled: bool) -> "SkillTools":
        view = copy.copy(self)
        view.workspace = workspace.resolve() if workspace else None
        view.skill_enabled = skill_enabled
        return view

    def system_listing(self) -> str:
        return SKILLS_SYSTEM + f"- {self.name}: {self.description}\n"

    def system_prompt(self) -> str:
        return (BASE_SYSTEM + (PROJECT_SYSTEM if self.workspace else "")
                + (self.system_listing() if self.skill_enabled else ""))

    def definitions(self) -> List[Dict[str, Any]]:
        places = []
        if self.skill_enabled:
            places.append("the loaded skill's folder (paths relative to it; its data folder is data/)")
        if self.workspace:
            places.append("the developer's project (paths start with project/)")
        if not places:
            return []
        where = " and ".join(places)
        tools: List[Dict[str, Any]] = []
        if self.skill_enabled:
            tools.append({"name": "load_skill", "description": "Load a skill's instructions (its SKILL.md) by name.",
                          "input_schema": {"type": "object", "properties": {"skill": {"type": "string"}},
                                           "required": ["skill"], "additionalProperties": False}})
        tools += [
            {"name": "read_file",
             "description": f"Read a file, with line numbers, from {where}. offset is the first line (1-based), "
                            "limit the number of lines (default 400).",
             "input_schema": {"type": "object", "properties": {
                 "path": {"type": "string"}, "offset": {"type": "integer"}, "limit": {"type": "integer"}},
                 "required": ["path"], "additionalProperties": False}},
            {"name": "grep",
             "description": f"Search files in {where} with a Python regular expression; path narrows it to one "
                            "file or folder. Returns path:line: text for each match.",
             "input_schema": {"type": "object", "properties": {
                 "pattern": {"type": "string"}, "path": {"type": "string"}, "ignore_case": {"type": "boolean"}},
                 "required": ["pattern"], "additionalProperties": False}},
            {"name": "list_files", "description": f"List the files in {where}, or in one folder of it.",
             "input_schema": {"type": "object", "properties": {"path": {"type": "string"}},
                              "additionalProperties": False}},
        ]
        if self.skill_enabled:
            scan = (" and scripts/scan.py, whose first argument is the project folder, for example "
                    "[\"project\", \"--platform\", \"iOS,iPadOS\"]") if self.workspace else ""
            tools.append({
                "name": "run_script",
                "description": "Run one of the loaded skill's scripts. Only scripts/show.py can run here, for "
                               "example args [\"--list\", \"--file\", \"controls\"] or [\"CTRL-05\", \"A11Y-01\"]"
                               + scan + ".",
                "input_schema": {"type": "object", "properties": {
                    "script": {"type": "string"}, "args": {"type": "array", "items": {"type": "string"}}},
                    "required": ["script"], "additionalProperties": False}})
        return tools

    # Each tool returns (text, is_error).
    def execute(self, name: str, args: Dict[str, Any], loaded: bool) -> Tuple[str, bool]:
        try:
            if name == "load_skill" and self.skill_enabled:
                return self.load(str(args.get("skill", "")))
            if name == "read_file":
                return self.read(str(args.get("path", "")), args.get("offset"), args.get("limit"), loaded)
            if name == "grep":
                return self.grep(str(args.get("pattern", "")), args.get("path"), bool(args.get("ignore_case")),
                                 loaded)
            if name == "list_files":
                return self.list(args.get("path"), loaded)
            if name == "run_script" and self.skill_enabled:
                if not loaded:
                    return "Load a skill with load_skill first.", True
                return self.run_script(str(args.get("script", "")), args.get("args") or [])
            return f"Unknown tool: {name}", True
        except (OSError, ValueError, re.error, subprocess.TimeoutExpired) as e:
            return f"Error: {e}", True

    def load(self, skill: str) -> Tuple[str, bool]:
        if skill.split(":")[-1] != self.name:
            return f"No skill named {skill!r}. Available: {self.name}", True
        if self.data_dir:
            note = "The data folder <DATA> is data/ (for example data/apple/rules.tsv)."
            body = self.skill_body.replace("${CLAUDE_PLUGIN_DATA}", "data")
        else:
            note = ("This environment has no data folder <DATA>: Apple's guidelines are not downloaded, and "
                    "update.py cannot run here.")
            body = self.skill_body
        scripts = "scripts/show.py and scripts/scan.py" if self.workspace else "scripts/show.py"
        return (f"Skill folder loaded. read_file, grep and list_files take paths relative to it (for example "
                f"workflows/build.md). {note} Of the scripts, only {scripts} can run, through run_script.\n\n"
                f"{body}"), False

    def default_path(self, loaded: bool) -> str:
        return "" if self.skill_enabled and loaded else ("project" if self.workspace else "")

    def resolve(self, path: Optional[str], loaded: bool) -> Path:
        path = (path or "").strip()
        if path in (".", "./"):
            path = ""
        elif path.startswith("./"):
            path = path[2:]
        if path.startswith(("/", "~")) or ".." in Path(path).parts:
            raise ValueError("use a relative path")
        if path == "project" or path.startswith("project/"):
            if not self.workspace:
                raise ValueError("there is no project in this environment")
            root, path = self.workspace, path[8:]
        elif not self.skill_enabled:
            raise ValueError("only project/ files are available here")
        elif not loaded:
            raise ValueError("load a skill with load_skill first")
        elif path == "data" or path.startswith("data/"):
            if not self.data_dir:
                raise ValueError("there is no data folder in this environment")
            root, path = self.data_dir, path[5:]
        else:
            root = self.skill_dir
        target = (root / path).resolve()
        if target != root and root not in target.parents:
            raise ValueError("path is outside the allowed folders")
        return target

    def read(self, path: str, offset: Any, limit: Any, loaded: bool = True) -> Tuple[str, bool]:
        target = self.resolve(path, loaded)
        if not target.is_file():
            return f"No such file: {path}", True
        lines = target.read_text(encoding="utf-8", errors="replace").split("\n")
        start = max(int(offset or 1), 1)
        count = min(max(int(limit or 400), 1), 2000)
        chunk = lines[start - 1:start - 1 + count]
        text = "\n".join(f"{start + i}\t{line}" for i, line in enumerate(chunk))
        if start - 1 + count < len(lines):
            text += f"\n[{len(lines)} lines in all; read more with offset={start + count}]"
        return text[:100_000], False

    def files(self, base: Path) -> List[Path]:
        if base.is_file():
            return [base]
        return sorted(p for p in base.rglob("*") if p.is_file()
                      and not any(part.startswith(".") or part == "__pycache__" for part in p.relative_to(base).parts))

    def display(self, p: Path) -> str:
        for root, prefix in ((self.workspace, "project/"), (self.data_dir, "data/")):
            if root and (p == root or root in p.parents):
                return prefix + str(p.relative_to(root))
        return str(p.relative_to(self.skill_dir))

    def grep(self, pattern: str, path: Optional[str], ignore_case: bool, loaded: bool = True) -> Tuple[str, bool]:
        rx = re.compile(pattern, re.I if ignore_case else 0)
        out = []
        for f in self.files(self.resolve(path or self.default_path(loaded), loaded)):
            if f.suffix not in (".md", ".tsv", ".txt", ".json", ".py", ".swift", ".plist", ".pbxproj"):
                continue
            for n, line in enumerate(f.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
                if rx.search(line):
                    out.append(f"{self.display(f)}:{n}: {line[:300]}")
                    if len(out) >= 200:
                        return "\n".join(out) + "\n[stopped at 200 matches]", False
        return "\n".join(out) or "No matches.", False

    def list(self, path: Optional[str], loaded: bool = True) -> Tuple[str, bool]:
        names = [self.display(f) for f in self.files(self.resolve(path or self.default_path(loaded), loaded))]
        return "\n".join(names[:500]) or "No files.", False

    def run_script(self, script: str, args: List[Any]) -> Tuple[str, bool]:
        script = script.strip()
        if script.startswith("./"):
            script = script[2:]
        script = script if script.startswith("scripts/") else "scripts/" + script
        args = [str(a) for a in args]
        if script == "scripts/scan.py" and self.workspace:
            if not args or not (args[0] == "project" or args[0].startswith("project/")):
                return "The first argument of scan.py is the project folder: project (or a folder in it).", True
            folder = self.resolve(args[0], True)
            options = args[1:]
            argv = [str(folder)]
        elif script == "scripts/show.py":
            options, argv = args, []
        else:
            allowed = "scripts/show.py and scripts/scan.py" if self.workspace else "scripts/show.py"
            return f"Only {allowed} can run in this environment.", True
        if len(options) > 40 or any(not SAFE_ARG.fullmatch(a) for a in options):
            return "Arguments must be check IDs or options such as --list, --file controls, --platform iOS.", True
        proc = subprocess.run([sys.executable, "-I", str(self.skill_dir / script), *argv, *options],
                              cwd=self.skill_dir, capture_output=True, text=True, timeout=120)
        out = (proc.stdout + proc.stderr).strip() or "(no output)"
        if self.workspace:
            out = out.replace(str(self.workspace), "project")
        return out[:100_000], proc.returncode != 0


# ------------------------------------------------------------------------------------------------- the runs

@dataclass
class Usage:
    by_model: Dict[str, Dict[str, int]] = field(default_factory=dict)

    def add(self, model: str, usage: Any) -> None:
        row = self.by_model.setdefault(model, {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0})
        row["input"] += getattr(usage, "input_tokens", 0) or 0
        row["output"] += getattr(usage, "output_tokens", 0) or 0
        row["cache_read"] += getattr(usage, "cache_read_input_tokens", 0) or 0
        row["cache_write"] += getattr(usage, "cache_creation_input_tokens", 0) or 0

    def cost(self, default_model: str = MODEL) -> float:
        total = 0.0
        for model, row in self.by_model.items():
            p_in, p_out, p_read, p_write = PRICES.get(model, PRICES.get(default_model, PRICES[MODEL]))
            total += (row["input"] * p_in + row["output"] * p_out + row["cache_read"] * p_read
                      + row["cache_write"] * p_write) / 1_000_000
        return total


@dataclass
class Config:
    model: str = MODEL
    judge_model: str = JUDGE_MODEL
    effort: str = "high"
    fallbacks: bool = True
    max_cost: float = 20.0
    judge_votes: int = 3


class Budget:
    def __init__(self, limit: float):
        self.limit, self.spent, self.lock = limit, 0.0, threading.Lock()

    def add(self, usd: float) -> None:
        with self.lock:
            self.spent += usd

    def exhausted(self) -> bool:
        with self.lock:
            return self.spent >= self.limit


def supports_fallbacks(model: str) -> bool:
    """Claude Haiku models have no server-side refusal fallback."""
    return not model.startswith("claude-haiku")


def create(client: Any, cfg: Config, **kw: Any) -> Any:
    """One Messages API call. With fallbacks on, a policy decline is re-run on the fallback model in the same
    call (the result records when that happened, since it changes which model answered)."""
    if cfg.fallbacks and supports_fallbacks(str(kw.get("model", ""))):
        return client.beta.messages.create(betas=[FALLBACK_BETA], fallbacks="default", **kw)
    return client.messages.create(**kw)


def fallback_ran(resp: Any) -> bool:
    return any(getattr(b, "type", "") == "fallback" for b in resp.content) or any(
        getattr(e, "type", "") == "fallback_message" for e in (getattr(resp.usage, "iterations", None) or []))


def run_agent(client: Any, cfg: Config, case: Case, arm: str, skill: SkillTools) -> Dict[str, Any]:
    started = time.monotonic()
    tools = skill.for_case(case.workspace, arm == "with")
    system = tools.system_prompt()
    definitions = tools.definitions()
    messages: List[Dict[str, Any]] = [{"role": "user", "content": case.prompt}]
    calls: List[Dict[str, Any]] = []
    usage = Usage()
    answer, stop, turns, loaded, fallback = "", "", 0, False, False
    while True:
        if turns >= case.max_turns:
            stop = "max_turns"
            break
        if time.monotonic() - started > case.timeout:
            stop = "timeout"
            break
        kw: Dict[str, Any] = dict(model=cfg.model, max_tokens=MAX_TOKENS, system=system, messages=messages,
                                  cache_control={"type": "ephemeral"}, output_config={"effort": cfg.effort})
        if definitions:
            kw["tools"] = definitions
        resp = create(client, cfg, **kw)
        turns += 1
        usage.add(getattr(resp, "model", cfg.model) or cfg.model, resp.usage)
        fallback = fallback or fallback_ran(resp)
        text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
        if text.strip():
            answer = text
        messages.append({"role": "assistant", "content": resp.content})  # unchanged, thinking blocks included
        stop = resp.stop_reason
        if stop == "pause_turn":
            continue
        if stop != "tool_use":
            break
        results = []
        for block in resp.content:
            if getattr(block, "type", "") != "tool_use":
                continue
            calls.append({"name": block.name, "input": block.input})
            out, is_error = tools.execute(block.name, block.input or {}, loaded)
            if block.name == "load_skill" and not is_error:
                loaded = True
            result = {"type": "tool_result", "tool_use_id": block.id, "content": out}
            if is_error:
                result["is_error"] = True
            results.append(result)
        messages.append({"role": "user", "content": results})
    return {"answer": answer, "stop": stop, "turns": turns, "calls": calls, "usage": usage,
            "fallback": fallback, "seconds": round(time.monotonic() - started, 1)}


def grade(client: Any, cfg: Config, case: Case, arm: str, run: Dict[str, Any]) -> List[Dict[str, Any]]:
    verdicts = []
    for g in case.graders:
        if not g.applies_to(arm):
            continue
        verdict: Dict[str, Any] = {"grader": g.name, "type": g.type, "weight": g.weight,
                                   "scored": g.scored_in(arm), "passed": False, "detail": ""}
        try:
            if g.type == "regex":
                verdict["passed"], verdict["detail"] = grade_regex(g, run)
            elif g.type == "tool_used":
                verdict["passed"], verdict["detail"] = grade_tool_used(g, run)
            elif g.type == "llm":
                verdict["passed"], verdict["detail"] = grade_llm(client, cfg, g, case, run)
            else:
                verdict["detail"] = f"grader type {g.type!r} is not supported by this runner"
                verdict["scored"] = False
        except Exception as e:  # a grader that fails counts as a fail, with the reason recorded
            verdict["detail"] = f"grader error: {type(e).__name__}: {e}"
        verdicts.append(verdict)
    return verdicts


def grade_regex(g: Grader, run: Dict[str, Any]) -> Tuple[bool, str]:
    target = g.meta.get("target", "last_message")
    text = run["answer"] if target == "last_message" else json.dumps(
        {"answer": run["answer"], "calls": run["calls"]}, ensure_ascii=False)
    flags = re.I if "i" in str(g.meta.get("flags", "")) else 0
    found = len(re.findall(g.body, text, flags))
    match = str(g.meta.get("match", "contains"))
    if match == "not_contains":
        return found == 0, f"{found} match(es); expected none"
    if match.startswith("count:"):
        want = int(match.split(":", 1)[1])
        return found == want, f"{found} match(es); expected {want}"
    return found > 0, f"{found} match(es)"


def grade_tool_used(g: Grader, run: Dict[str, Any]) -> Tuple[bool, str]:
    tool = str(g.meta.get("tool", ""))
    name = TOOL_NAMES.get(tool, tool)
    pattern = g.meta.get("input_match")
    hits = [c for c in run["calls"] if c["name"] == name
            and (not pattern or re.search(str(pattern), json.dumps(c["input"], ensure_ascii=False)))]
    low, high = int(g.meta.get("min", 1)), g.meta.get("max")
    ok = len(hits) >= low and (high is None or len(hits) <= int(high))
    return ok, f"{tool} called {len(hits)}x (expected {low}..{'inf' if high is None else high})"


def judge_once(client: Any, cfg: Config, g: Grader, case: Case, run: Dict[str, Any]) -> Tuple[bool, str]:
    content = (f"<request>\n{case.prompt}\n</request>\n\n<answer>\n{run['answer']}\n</answer>\n\n"
               f"<rubric>\n{g.body}\n</rubric>")
    resp = create(client, cfg, model=cfg.judge_model, max_tokens=MAX_TOKENS, system=JUDGE_SYSTEM,
                  messages=[{"role": "user", "content": content}],
                  output_config={"effort": "medium", "format": {"type": "json_schema", "schema": JUDGE_SCHEMA}})
    run["usage"].add(getattr(resp, "model", cfg.judge_model) or cfg.judge_model, resp.usage)
    if resp.stop_reason == "refusal":
        return False, "the judge declined to grade"
    data = json.loads(next(b.text for b in resp.content if getattr(b, "type", "") == "text"))
    return bool(data["pass"]), str(data["reason"])


def grade_llm(client: Any, cfg: Config, g: Grader, case: Case, run: Dict[str, Any]) -> Tuple[bool, str]:
    """Majority of cfg.judge_votes independent judgments; it stops as soon as the majority is certain."""
    if not run["answer"].strip():
        return False, "empty answer"
    votes = max(1, cfg.judge_votes)
    need = votes // 2 + 1
    yes: List[str] = []
    no: List[str] = []
    while len(yes) < need and len(no) < need:
        passed, reason = judge_once(client, cfg, g, case, run)
        (yes if passed else no).append(reason)
    passed = len(yes) >= need
    reasons = yes if passed else no
    return passed, f"{len(yes)} of {len(yes) + len(no)} judgments passed it. {reasons[0]}"


def score(verdicts: List[Dict[str, Any]]) -> Optional[float]:
    scored = [v for v in verdicts if v["scored"]]
    total = sum(v["weight"] for v in scored)
    return sum(v["weight"] for v in scored if v["passed"]) / total if total else None


NO_KEY_HELP = (
    "No API key found. In the same Terminal window that runs this script, run:\n"
    "  export ANTHROPIC_API_KEY=your-key\n"
    "To check it without showing the key: echo ${ANTHROPIC_API_KEY:+set}   (prints: set)"
)


def preflight(client: Any, models: List[str]) -> Optional[str]:
    """Check the key and the models with the token-counting endpoint, which costs nothing, before any paid
    run. Returns an explanation of the problem, or None."""
    for model in dict.fromkeys(models):
        try:
            client.messages.count_tokens(model=model, messages=[{"role": "user", "content": "ping"}])
        except TypeError as e:  # the SDK found no key, token or profile
            if "authentication" in str(e).lower():
                return NO_KEY_HELP
            raise
        except Exception as e:
            kind = type(e).__name__
            if kind == "AuthenticationError":
                return "The API rejected the key (401). Check that ANTHROPIC_API_KEY holds the whole key."
            if kind == "PermissionDeniedError":
                return f"This key has no access to {model} (403)."
            if kind == "NotFoundError":
                return f"Model {model} was not found for this key (404). Choose another with --model or --judge-model."
            if kind == "APIConnectionError":
                return "Could not reach the Claude API. Check the network connection."
            return f"The check before the first run failed: {kind}: {e}"
    return None


def run_one(client: Any, cfg: Config, case: Case, arm: str, index: int, skill: SkillTools,
            budget: Budget) -> Dict[str, Any]:
    record: Dict[str, Any] = {"case": case.name, "arm": arm, "run": index}
    if budget.exhausted():
        record["skipped"] = "cost limit reached"
        return record
    try:
        run = run_agent(client, cfg, case, arm, skill)
        verdicts = grade(client, cfg, case, arm, run)
        record.update(answer=run["answer"], stop=run["stop"], turns=run["turns"], calls=run["calls"],
                      fallback=run["fallback"], seconds=run["seconds"], verdicts=verdicts, score=score(verdicts),
                      skill_loaded=any(c["name"] == "load_skill" for c in run["calls"]))
        usage = run["usage"]
    except Exception as e:  # an API error ends this run only; the report shows it
        record["error"] = f"{type(e).__name__}: {e}"
        usage = Usage()
    record["usage"] = usage.by_model
    record["cost"] = round(usage.cost(cfg.model), 4)
    budget.add(record["cost"])
    return record


def mean(values: List[float]) -> Optional[float]:
    return sum(values) / len(values) if values else None


def summarize(cases: List[Case], records: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], str]:
    rows, lines = [], []
    fmt = lambda v: "  -  " if v is None else f"{v:.2f}"
    lines.append(f"{'CASE':28} {'WITH':>5} {'W/OUT':>5} {'DELTA':>6} {'LOADED':>7} {'RUNS':>5} {'COST':>8}  NOTES")
    for case in cases:
        mine = [r for r in records if r["case"] == case.name]
        with_s = mean([r["score"] for r in mine if r["arm"] == "with" and r.get("score") is not None])
        without_s = mean([r["score"] for r in mine if r["arm"] == "without" and r.get("score") is not None])
        with_runs = [r for r in mine if r["arm"] == "with" and "calls" in r]
        loaded = f"{sum(r['skill_loaded'] for r in with_runs)}/{len(with_runs)}" if with_runs else "-"
        delta = None if with_s is None or without_s is None else with_s - without_s
        notes = sorted({r.get("error") or r.get("skipped") or "" for r in mine} - {""})
        notes += sorted({f"stopped: {r['stop']}" for r in mine
                         if r.get("stop") in ("max_turns", "timeout", "max_tokens", "refusal")})
        if any(r.get("fallback") for r in mine):
            notes.append("a fallback model answered at least once")
        cost = sum(r.get("cost", 0) for r in mine)
        rows.append({"case": case.name, "with": with_s, "without": without_s, "delta": delta, "loaded": loaded,
                     "runs": len(mine), "cost": round(cost, 4), "notes": notes})
        lines.append(f"{case.name:28} {fmt(with_s):>5} {fmt(without_s):>5} "
                     f"{'  -  ' if delta is None else f'{delta:+.2f}':>6} {loaded:>7} {len(mine):>5} "
                     f"{'$%.2f' % cost:>8}  {'; '.join(notes)}")
    deltas = [r["delta"] for r in rows if r["delta"] is not None]
    total = sum(r.get("cost", 0) for r in records)
    lines.append(f"\nMean delta {fmt(mean(deltas))} over {len(deltas)} case(s) · cost ${total:.2f} "
                 "(estimate from token counts)")
    lines.append("LOADED: in how many with-skill runs Claude loaded the skill. For the two neg- cases it should be 0.")
    return rows, "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", type=int, default=1, help="runs per case and arm (default 1; the full suite is 3)")
    ap.add_argument("--case", help="only cases whose folder name matches this glob, for example '07-*'")
    ap.add_argument("--model", default=MODEL, help=f"model under test (default {MODEL})")
    ap.add_argument("--judge-model", default=JUDGE_MODEL, help=f"model for llm graders (default {JUDGE_MODEL})")
    ap.add_argument("--judge-votes", type=int, default=3, help="judgments per llm grader; majority wins (default 3)")
    ap.add_argument("--effort", default="high", choices=["low", "medium", "high", "xhigh", "max"])
    ap.add_argument("--max-cost-usd", type=float, default=20.0, help="stop starting runs at this cost (default 20)")
    ap.add_argument("-j", "--concurrency", type=int, default=4, help="runs in parallel (default 4)")
    ap.add_argument("--data", type=Path, help="Apple's downloaded guidelines for the skill (default evals/.data if present)")
    ap.add_argument("--no-fallbacks", action="store_true", help="turn off server-side refusal fallbacks")
    ap.add_argument("--dry-run", action="store_true", help="list cases and graders; make no API calls")
    args = ap.parse_args(argv)

    if args.model == args.judge_model:
        ap.error("the judge model must differ from the model under test")
    cases = load_cases(args.case)
    if not cases:
        print("No cases matched.", file=sys.stderr)
        return 1
    data = args.data or (DEFAULT_DATA if (DEFAULT_DATA / "apple" / "meta.json").exists() else None)
    skill = SkillTools(SKILL_DIR, data)
    jobs = [(c, arm, i) for c in cases for i in range(args.runs) for arm in ("with", "without")]

    if args.dry_run:
        for c in cases:
            extra = f" project={c.workspace.relative_to(EVALS)}" if c.workspace else ""
            print(f"{c.name}: max_turns={c.max_turns} timeout={c.timeout:.0f}s{extra}")
            for g in c.graders:
                print(f"  {g.name} ({g.type}, weight {g.weight:g}, "
                      f"{'scored' if g.scored_in('with') or g.scored_in('without') else 'shown only'})")
        print(f"\n{len(jobs)} runs: model {args.model}, judge {args.judge_model} x{args.judge_votes}, effort "
              f"{args.effort}, cost limit ${args.max_cost_usd:g}, data folder: {data or 'none'}")
        return 0

    try:
        import anthropic
    except ImportError:
        print("The anthropic package is missing. Install it with: pip install anthropic", file=sys.stderr)
        return 2
    client = anthropic.Anthropic(max_retries=5)
    cfg = Config(args.model, args.judge_model, args.effort, not args.no_fallbacks, args.max_cost_usd,
                 args.judge_votes)
    problem = preflight(client, [cfg.model, cfg.judge_model])
    if problem:
        print(problem, file=sys.stderr)
        return 2
    budget = Budget(args.max_cost_usd)
    print(f"{len(jobs)} runs · model {cfg.model} · judge {cfg.judge_model} x{cfg.judge_votes} · cost limit "
          f"${cfg.max_cost:g} · data folder: {data or 'none'}" + (" · refusal fallbacks on" if cfg.fallbacks else ""))
    if not data:
        print("Note: without evals/.data the skill has no copy of Apple's guidelines, only its checks.")

    def job(item: Tuple[Case, str, int]) -> Dict[str, Any]:
        case, arm, i = item
        rec = run_one(client, cfg, case, arm, i + 1, skill, budget)
        status = rec.get("error") or rec.get("skipped") or (
            f"score {rec['score']:.2f}" if rec.get("score") is not None else "no score")
        print(f"  {case.name} [{arm}] run {i + 1}: {status} · ${rec.get('cost', 0):.2f}", flush=True)
        return rec

    with ThreadPoolExecutor(max_workers=max(1, min(args.concurrency, 8))) as pool:
        records = list(pool.map(job, jobs))

    rows, table = summarize(cases, records)
    out = EVALS / "results" / (datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ") + "-api")
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps({
        "model": cfg.model, "judge_model": cfg.judge_model, "judge_votes": cfg.judge_votes, "effort": cfg.effort,
        "data": str(data or ""), "summary": rows, "runs": records}, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8")
    (out / "summary.txt").write_text(table + "\n", encoding="utf-8")
    print("\n" + table)
    print(f"\nFull results (answers, tool calls, grader reasons): {out / 'results.json'}")
    partial = any(r.get("skipped") for r in records)
    if partial:
        print(f"Stopped early: the cost limit of ${cfg.max_cost:g} was reached.", file=sys.stderr)
    return 2 if partial else 0


if __name__ == "__main__":
    sys.exit(main())
