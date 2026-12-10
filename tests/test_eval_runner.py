"""The API eval runner (evals/run.py), tested offline with a fake client: no key, no network, no SDK."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("eval_run", ROOT / "evals" / "run.py")
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run  # Python 3.9's dataclasses look the module up here
spec.loader.exec_module(run)


def text(t):
    return SimpleNamespace(type="text", text=t)


def tool(block_id, name, inp):
    return SimpleNamespace(type="tool_use", id=block_id, name=name, input=inp)


def response(content, stop, model, tokens_in=1000, tokens_out=500):
    usage = SimpleNamespace(input_tokens=tokens_in, output_tokens=tokens_out, cache_read_input_tokens=0,
                            cache_creation_input_tokens=0)
    return SimpleNamespace(content=content, stop_reason=stop, model=model, usage=usage)


class FakeClient:
    """Plays back scripted agent turns for requests that carry tools; answers judge requests with a verdict."""

    def __init__(self, agent_turns=(), plain_answer="", judge_pass=True, judge_votes=None):
        self.requests, self.turns, self.plain, self.judge_pass = [], list(agent_turns), plain_answer, judge_pass
        self.judge_votes = list(judge_votes) if judge_votes is not None else None
        endpoint = SimpleNamespace(create=self.create)
        self.messages, self.beta = endpoint, SimpleNamespace(messages=endpoint)

    def create(self, **kw):
        self.requests.append({**kw, "messages": list(kw.get("messages", []))})  # as sent at this moment
        if kw.get("output_config", {}).get("format"):
            verdict = self.judge_votes.pop(0) if self.judge_votes is not None else self.judge_pass
            return response([text(json.dumps({"pass": verdict, "reason": "fake judge"}))], "end_turn",
                            kw["model"], 500, 50)
        if "tools" not in kw:
            return response([text(self.plain)], "end_turn", kw["model"])
        return self.turns.pop(0)


def case(name):
    return next(c for c in run.load_cases() if c.name == name)


class CaseFiles(unittest.TestCase):
    def test_every_case_parses_and_scores_in_both_arms(self):
        cases = run.load_cases()
        self.assertEqual(len(cases), 7)
        for c in cases:
            self.assertTrue(c.prompt)
            for arm in ("with", "without"):
                self.assertTrue([g for g in c.graders if g.applies_to(arm) and g.scored_in(arm)], (c.name, arm))
        self.assertIn("struct ContentView", case("02-audit-feed-screen").prompt)

    def test_skill_listing_comes_from_skill_md(self):
        skill = run.SkillTools()
        self.assertEqual(skill.name, "swiftui-hig")
        self.assertTrue(skill.description.startswith("Apple's Human Interface Guidelines"))
        self.assertLessEqual(len(skill.description), 1024)
        self.assertIn("- swiftui-hig: Apple's", skill.system_listing())

    def test_frontmatter_values(self):
        meta, body = run.parse_frontmatter("---\na: [Read, Skill]\nb: 'x''y'\nc: 0.5\nd: >\n  one\n  two\ne: both\n---\nbody\n")
        self.assertEqual(meta, {"a": ["Read", "Skill"], "b": "x'y", "c": 0.5, "d": "one two", "e": "both"})
        self.assertEqual(body, "body\n")


class SkillSandbox(unittest.TestCase):
    def setUp(self):
        self.skill = run.SkillTools()

    def call(self, name, args, loaded=True):
        return self.skill.execute(name, args, loaded)

    def test_files_need_the_skill_loaded_first(self):
        self.assertTrue(self.call("read_file", {"path": "SKILL.md"}, loaded=False)[1])
        out, err = self.call("load_skill", {"skill": "swiftui-hig:swiftui-hig"}, loaded=False)
        self.assertFalse(err)
        self.assertIn("## Stance", out)
        self.assertTrue(self.call("load_skill", {"skill": "other"}, loaded=False)[1])

    def test_paths_stay_inside_the_skill_folder(self):
        self.assertFalse(self.call("read_file", {"path": "./workflows/build.md", "limit": 3})[1])
        for bad in ("../README.md", "/etc/hosts", "~/.ssh/config", "checks/../../LICENSE", "data/apple/meta.json"):
            self.assertTrue(self.call("read_file", {"path": bad})[1], bad)

    def test_data_folder_is_exposed_as_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "apple").mkdir()
            (Path(tmp) / "apple" / "rules.tsv").write_text("hig:x#y/z\tline\n")
            skill = run.SkillTools(data_dir=Path(tmp))
            out, err = skill.execute("read_file", {"path": "data/apple/rules.tsv"}, True)
            self.assertFalse(err)
            self.assertIn("hig:x#y/z", out)
            self.assertIn("data/apple/rules.tsv", skill.execute("grep", {"pattern": "hig:x", "path": "data"}, True)[0])
            self.assertIn("is data/", skill.load("swiftui-hig")[0])

    def test_only_show_py_runs(self):
        out, err = self.call("run_script", {"script": "scripts/show.py", "args": ["--list", "--file", "controls"]})
        self.assertFalse(err, out)
        self.assertIn("CTRL-", out)
        self.assertTrue(self.call("run_script", {"script": "scripts/update.py"})[1])
        self.assertTrue(self.call("run_script", {"script": "scripts/show.py", "args": ["; rm -rf /"]})[1])

    def test_grep_and_list(self):
        self.assertIn("checks/controls.md:", self.call("grep", {"pattern": "^### CTRL-01", "path": "checks"})[0])
        self.assertIn("workflows/audit.md", self.call("list_files", {"path": "workflows"})[0])


class ProjectCase(unittest.TestCase):
    def setUp(self):
        self.case = case("07-audit-project")
        self.skill = run.SkillTools()

    def test_project_copy_has_no_hints(self):
        names = sorted(p.name for p in self.case.workspace.rglob("*") if p.is_file())
        self.assertEqual(names, ["CheckoutView.swift", "ContentView.swift", "Info.plist", "SettingsView.swift"])
        for p in self.case.workspace.rglob("*.swift"):
            self.assertNotIn("planted", p.read_text())

    def test_without_arm_sees_only_the_project(self):
        view = self.skill.for_case(self.case.workspace, skill_enabled=False)
        self.assertEqual([t["name"] for t in view.definitions()], ["read_file", "grep", "list_files"])
        self.assertIn("project/", view.system_prompt())
        self.assertNotIn("Available skills", view.system_prompt())
        out, err = view.execute("read_file", {"path": "project/FixtureApp/Info.plist"}, False)
        self.assertFalse(err, out)
        self.assertIn("UIRequiresFullScreen", out)
        self.assertTrue(view.execute("read_file", {"path": "SKILL.md"}, False)[1])
        self.assertTrue(view.execute("load_skill", {"skill": "swiftui-hig"}, False)[1])
        self.assertIn("project/FixtureApp/ContentView.swift", view.execute("list_files", {}, False)[0])

    def test_with_arm_scans_the_project_without_revealing_its_location(self):
        view = self.skill.for_case(self.case.workspace, skill_enabled=True)
        self.assertIn("scan.py", view.definitions()[-1]["description"])
        self.assertTrue(view.execute("run_script", {"script": "scripts/scan.py", "args": ["project"]}, False)[1])
        out, err = view.execute("run_script", {"script": "scripts/scan.py",
                                               "args": ["project", "--platform", "iOS,iPadOS"]}, True)
        self.assertFalse(err, out)
        self.assertIn("A11Y-01", out)
        self.assertNotIn(str(self.case.workspace), out)
        self.assertNotIn("tests/fixture-app", out)
        self.assertTrue(view.execute("run_script", {"script": "scripts/scan.py", "args": ["/etc"]}, True)[1])


class Graders(unittest.TestCase):
    def grader(self, meta, body=""):
        return run.Grader("g", meta, body)

    def test_regex_modes(self):
        result = {"answer": "Use a TabView. 44 pt, then 44 pt.", "calls": []}
        self.assertTrue(run.grade_regex(self.grader({}, "TabView"), result)[0])
        self.assertFalse(run.grade_regex(self.grader({"match": "not_contains"}, "TabView"), result)[0])
        self.assertTrue(run.grade_regex(self.grader({"match": "count:2"}, r"\b44\b"), result)[0])
        self.assertTrue(run.grade_regex(self.grader({"flags": "i"}, "tabview"), result)[0])

    def test_skill_checks_map_to_load_skill(self):
        pattern = r'"skill"\s*:\s*"(?:[\w-]+:)?swiftui-hig"'
        fired = {"answer": "", "calls": [{"name": "load_skill", "input": {"skill": "swiftui-hig"}}]}
        quiet = {"answer": "", "calls": []}
        shown = self.grader({"type": "tool_used", "tool": "Skill", "input_match": pattern})
        never = self.grader({"type": "tool_used", "tool": "Skill", "input_match": pattern, "min": 0, "max": 0,
                             "arm": "both"})
        self.assertTrue(run.grade_tool_used(shown, fired)[0])
        self.assertFalse(run.grade_tool_used(shown, quiet)[0])
        self.assertTrue(run.grade_tool_used(never, quiet)[0])
        self.assertFalse(run.grade_tool_used(never, fired)[0])
        self.assertFalse(shown.scored_in("with"))          # display only, like plugin eval's with-only
        self.assertFalse(shown.applies_to("without"))
        self.assertTrue(never.scored_in("without"))


class EndToEnd(unittest.TestCase):
    def test_with_arm_loads_the_skill_reads_checks_and_is_graded(self):
        first_check = run.SkillTools().run_script("scripts/show.py", ["--list"])[0].split("\t")[0]
        model = run.MODEL
        client = FakeClient(agent_turns=[
            response([text("Loading the skill."), tool("t1", "load_skill", {"skill": "swiftui-hig"})], "tool_use", model),
            response([tool("t2", "run_script", {"script": "scripts/show.py", "args": [first_check]})], "tool_use", model),
            response([text("Replace it with a TabView; make targets 44×44 pt (`hig:tab-bars#best-practices/x`).")],
                     "end_turn", model),
        ])
        cfg = run.Config(judge_votes=1)
        rec = run.run_one(client, cfg, case("02-audit-feed-screen"), "with", 1, run.SkillTools(), run.Budget(100))
        self.assertNotIn("error", rec, rec.get("error"))
        self.assertTrue(rec["skill_loaded"])
        self.assertEqual(rec["turns"], 3)
        self.assertEqual(rec["score"], 1.0)               # all regex graders hit and the fake judge passes
        tool_result = client.requests[2]["messages"][-1]["content"][0]
        self.assertIn(first_check, tool_result["content"])
        self.assertEqual(client.requests[0]["fallbacks"], "default")
        self.assertEqual(client.requests[0]["cache_control"], {"type": "ephemeral"})
        judge = client.requests[-1]
        self.assertEqual(judge["model"], run.JUDGE_MODEL)
        # 3 agent turns at 1000 in / 500 out on the model under test, one judge call at 500 / 50
        agent_in, agent_out = run.PRICES[run.MODEL][:2]
        judge_in, judge_out = run.PRICES[run.JUDGE_MODEL][:2]
        expected = 3 * (1000 * agent_in + 500 * agent_out) / 1e6 + (500 * judge_in + 50 * judge_out) / 1e6
        self.assertAlmostEqual(rec["cost"], round(expected, 4))

    def test_without_arm_gets_no_tools(self):
        client = FakeClient(plain_answer="if let url = URL(string: s) { ... }", judge_pass=True)
        rec = run.run_one(client, run.Config(fallbacks=False), case("05-neg-optional-crash"), "without", 1,
                          run.SkillTools(), run.Budget(100))
        self.assertNotIn("tools", client.requests[0])
        self.assertNotIn("betas", client.requests[0])
        self.assertFalse(rec["skill_loaded"])
        self.assertEqual(rec["score"], 1.0)

    def test_haiku_runs_without_fallbacks(self):
        client = FakeClient(plain_answer="if let url = URL(string: s) { ... }")
        run.run_one(client, run.Config(model="claude-haiku-5-5", judge_votes=1), case("05-neg-optional-crash"),
                    "without", 1, run.SkillTools(), run.Budget(100))
        agent, judge = client.requests[0], client.requests[-1]
        self.assertNotIn("fallbacks", agent)
        self.assertEqual(judge["fallbacks"], "default")  # the judge model still has them

    def test_cost_limit_skips_new_runs(self):
        rec = run.run_one(FakeClient(), run.Config(), case("01-build-saved-places"), "with", 1, run.SkillTools(),
                          run.Budget(0))
        self.assertEqual(rec["skipped"], "cost limit reached")

    def test_judge_majority_stops_once_decided(self):
        g = case("02-audit-feed-screen").graders[1]
        self.assertEqual(g.type, "llm")
        result = {"answer": "an answer", "calls": [], "usage": run.Usage()}
        client = FakeClient(judge_votes=[True, False, True])
        passed, detail = run.grade_llm(client, run.Config(judge_votes=3), g, case("02-audit-feed-screen"), result)
        self.assertTrue(passed)
        self.assertTrue(detail.startswith("2 of 3"))
        client = FakeClient(judge_votes=[False, False, True])
        passed, detail = run.grade_llm(client, run.Config(judge_votes=3), g, case("02-audit-feed-screen"), result)
        self.assertFalse(passed)
        self.assertEqual(len(client.requests), 2)  # two fails already decide it

    def test_preflight_stops_before_any_paid_run(self):
        def client_raising(error):
            def count_tokens(**kw):
                if error:
                    raise error
                return SimpleNamespace(input_tokens=5)
            return SimpleNamespace(messages=SimpleNamespace(count_tokens=count_tokens))

        no_key = TypeError('"Could not resolve authentication method. Expected one of api_key, auth_token"')
        self.assertIn("export ANTHROPIC_API_KEY", run.preflight(client_raising(no_key), [run.MODEL]))
        AuthenticationError = type("AuthenticationError", (Exception,), {})
        self.assertIn("401", run.preflight(client_raising(AuthenticationError("bad key")), [run.MODEL]))
        NotFoundError = type("NotFoundError", (Exception,), {})
        self.assertIn(run.JUDGE_MODEL, run.preflight(client_raising(NotFoundError("no")), [run.JUDGE_MODEL]))
        self.assertIsNone(run.preflight(client_raising(None), [run.MODEL, run.JUDGE_MODEL]))

    def test_summary_reports_the_difference(self):
        c = case("06-neg-compose-bottom-bar")
        rows, table = run.summarize([c], [
            {"case": c.name, "arm": "with", "score": 1.0, "calls": [], "skill_loaded": False, "cost": 0.1},
            {"case": c.name, "arm": "without", "score": 0.5, "cost": 0.1}])
        self.assertAlmostEqual(rows[0]["delta"], 0.5)
        self.assertEqual(rows[0]["loaded"], "0/1")
        self.assertIn("+0.50", table)


if __name__ == "__main__":
    unittest.main()
