<p align="center">
  <img src="docs/logo.png" alt="" width="112" height="112">
</p>

<h1 align="center">SwiftUI HIG Skill</h1>

<p align="center">
  <strong>Apple's Human Interface Guidelines and App Store Review Guidelines, built into your AI coding agent.</strong><br>
  Build, review and audit native iPhone, iPad, Mac and Apple Watch apps the way Apple asks.
</p>

<p align="center">
  <a href="https://github.com/ozdemirburak/swiftui-hig-skill/actions/workflows/tests.yml"><img src="https://github.com/ozdemirburak/swiftui-hig-skill/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT license"></a>
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#use">Use</a> ·
  <a href="#keep-it-current">Keep it current</a> ·
  <a href="#scripts">Scripts</a> ·
  <a href="#how-it-stays-correct">How it stays correct</a> ·
  <a href="#contributing">Contributing</a>
</p>

---

An Agent Skill for Claude Code and any other Agent Skills client (Cursor, Codex and more). It covers
SwiftUI first, with UIKit, AppKit and WatchKit where they differ.

- **Apple's current text, on your machine.** Every HIG page and the App Store Review Guidelines are
  downloaded from developer.apple.com and indexed by rule, with stable IDs and exact line ranges.
- **200+ Swift and plist checks, each tied to Apple rules.** Every check has search patterns, what to
  look for on screen, and a fix that compiles on iOS 18, macOS 15 and watchOS 11 (newer APIs behind
  `if #available`).
- **A fast code scanner for your machine and CI.** It scans a project or a single file in seconds. It
  reads targets from `project.pbxproj`, scans `Info.plist` and `PrivacyInfo.xcprivacy`, skips comments,
  `#Preview` blocks and test targets, and writes text, JSON or SARIF with `--fail-on` severity gates.
- **Cites, doesn't guess.** Every finding names the Apple rule (`hig:tab-bars#best-practices/…`) or says
  it is the agent's judgment.
- **Notices when Apple changes a rule.** A refresh pauses any check whose rule changed, and your agent
  proposes a repair the next time you use it.

The skill stays on design, HIG and App Review. It leaves crashes, networking, data flow and non-Apple
frameworks alone, so it works next to your other Swift coding skills.

## Install

**Requirements:** Python 3.9 or later, with no third-party packages (the Python that comes with Xcode is
enough). Simulator and `xcodebuild` checks need macOS with Xcode.

### Claude Code plugin

```text
/plugin install swiftui-hig --marketplace ozdemirburak/swiftui-hig-skill
```

This adds the marketplace and installs the plugin in one step. On Claude Code older than v2.1.275, run
the two steps yourself:

```text
/plugin marketplace add ozdemirburak/swiftui-hig-skill
/plugin install swiftui-hig@swiftui-hig-skill
```

Start a new session and run `/swiftui-hig set up`. Claude downloads Apple's guidelines once, which
takes about a minute. If its sandbox blocks the download, it gives you the command to run in a
terminal. Apple's copy and your lessons live in the plugin's data folder (`~/.claude/plugins/data/`), so
plugin updates keep them.

### skills CLI (Claude Code, Cursor, Codex and other clients)

```bash
npx skills add ozdemirburak/swiftui-hig-skill -g
```

Start a new session and run `/swiftui-hig set up`, or ask your agent to set up `swiftui-hig`.

### Manual install

<details>
<summary><strong>Install script</strong>: copies the skill to <code>~/.claude/skills/swiftui-hig</code></summary>

```bash
git clone https://github.com/ozdemirburak/swiftui-hig-skill.git
bash swiftui-hig-skill/skills/swiftui-hig/scripts/install.sh
```

The script copies the skill and downloads Apple's guidelines into it. If the skill is already installed
there, the script stops. Add `--replace` to back up the existing copy to `~/.claude/skill-backups/` and
replace it.

</details>

<details>
<summary><strong>Clone and link</strong>: update with <code>git pull</code></summary>

```bash
git clone https://github.com/ozdemirburak/swiftui-hig-skill.git ~/swiftui-hig-skill
mkdir -p ~/.claude/skills
ln -s ~/swiftui-hig-skill/skills/swiftui-hig ~/.claude/skills/swiftui-hig
```

Then run `/swiftui-hig set up` in a new session. Apple's copy and your lessons stay inside the clone, and
git ignores them, so pulls stay clean.

Don't clone the whole repository into `~/.claude/skills/`. Claude Code looks for
`~/.claude/skills/<name>/SKILL.md`, and in this repository the skill is one folder deeper, in
`skills/swiftui-hig/`.

</details>

## Use

The skill loads by itself for design, UI and App Review work. To call it directly, type `/swiftui-hig`.
In the Claude Code plugin, the full name `/swiftui-hig:swiftui-hig` also works, and you need it only if
another skill or command already uses the name `swiftui-hig`.

| Ask | What the skill does |
| --- | --- |
| *"Build a settings screen for my iOS 18 app."* | Uses Apple's components, text styles and semantic colors from the first draft, then scans what it wrote. |
| *"Audit this project for HIG problems."* | Runs the scanner, confirms each lead, walks the main screens, and reports findings with rule IDs, `path:line` and Swift fixes. |
| *"Does this screenshot follow the HIG?"* | Reviews layout, hierarchy, contrast and copy, and lists what a screenshot can't show. |
| *"Why was my app rejected under 4.8?"* | Maps the App Review guideline to your code. |

## Keep it current

### Refresh Apple's guidelines

Apple changes its guidelines often. When your copy is more than 14 days old, the skill tells you once
and offers to refresh it. To refresh at any time, ask your agent to update Apple's guidelines, or run
`update.py` yourself:

| Install | Command |
| --- | --- |
| Claude Code plugin | Your agent runs `python3 scripts/update.py --data "${CLAUDE_PLUGIN_DATA}"`. If its sandbox blocks the download, it gives you the command with full paths. |
| skills CLI, install script, clone | `python3 <skill folder>/scripts/update.py`, for example `python3 ~/.claude/skills/swiftui-hig/scripts/update.py` |

`python3 scripts/check.py` shows the date of the last download.

### Update or uninstall the skill

| Install | Update | Uninstall |
| --- | --- | --- |
| Claude Code plugin | `/plugin update swiftui-hig@swiftui-hig-skill`, or turn on auto-update for the marketplace. Apple's copy and `lessons.md` are kept. | `/plugin uninstall swiftui-hig@swiftui-hig-skill`. This also deletes the data folder, with Apple's copy and your lessons. |
| skills CLI | `npx skills update` | Delete the skill folder. Apple's copy and your lessons are inside it. |
| Install script | `git -C swiftui-hig-skill pull`, then `bash swiftui-hig-skill/skills/swiftui-hig/scripts/install.sh --replace`. The old copy goes to `~/.claude/skill-backups/`, so you can carry over `lessons.md`. | Delete `~/.claude/skills/swiftui-hig`. Apple's copy and your lessons are inside it. |
| Clone and link | `git -C ~/swiftui-hig-skill pull` | Delete the link `~/.claude/skills/swiftui-hig` and the clone `~/swiftui-hig-skill`. |

## Scripts

Run these from the skill folder (`skills/swiftui-hig` in this repository). `update.py`, `check.py` and
`verify_mirror.py` take `--data DIR` for the data folder. Without it, they use the skill folder.

| Task | Command |
| --- | --- |
| Download or refresh Apple's guidelines | `python3 scripts/update.py` |
| Refresh after a real Apple rewrite that the safety gates refused | `python3 scripts/update.py --accept-large-change` |
| Scan a project or a single file | `python3 scripts/scan.py /path/to/App [--platform iOS,iPadOS]` |
| Scan in CI, with SARIF output and a severity gate | `python3 scripts/scan.py /path/to/App --format sarif --fail-on Critical` |
| List, search or print checks | `python3 scripts/show.py --list [--search sheet] [--severity Critical]` · `python3 scripts/show.py A11Y-01` |
| Integrity and coverage report | `python3 scripts/check.py` |
| Apple rules on one page with no check yet | `python3 scripts/check.py --gaps hig/buttons.md` |
| Compare the local copy with Apple's site | `python3 scripts/verify_mirror.py [--only tab-bars,buttons]` |
| One Apple API doc page as Markdown | `python3 scripts/fetch_doc.py swiftui/tabview` |

`update.py` also takes `--concurrency N` (parallel downloads) and, for development, `--cache DIR` (reuse
raw downloads from that folder).

### Use the scanner in CI

`scan.py` needs no packages, so it runs in GitHub Actions, Xcode Cloud or any other CI. Use
`--format sarif` (SARIF 2.1.0, for GitHub code scanning) or `--format json`, and `--fail-on` with
`Critical`, `High`, `Medium` or `Low`:

```bash
python3 skills/swiftui-hig/scripts/scan.py . --platform iOS,iPadOS --format sarif --fail-on Critical > hig.sarif
```

## How it stays correct

- **Safe refreshes.** A refresh is built in a staging folder and must pass safety gates before it
  replaces the current copy. The gates catch format changes, empty or truncated pages, and mass rule
  disappearance. If a gate fails, the current copy stays complete and the failure goes to the data
  folder's `CHANGELOG.md`.
- **Resumable downloads.** A dropped connection costs one rerun, not the whole download: pages already
  fetched are kept for a day.
- **Change detection.** Every rule carries a digest of its whole text (its paragraph and anything under
  it up to the next rule or heading), so a change anywhere in a rule is noticed. Moved links don't count
  as changes. Affected checks are listed in the data folder's `pending.md`.
- **Weekly citation check.** A scheduled CI run downloads Apple's guidelines and checks that every rule a
  check cites still exists.

[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) describes the design.

## Contributing

Checks live in `skills/swiftui-hig/checks/*.md` in a strict format, described in
[check-format.md](skills/swiftui-hig/docs/check-format.md). A good check cites the Apple rule that
actually says it, paraphrases Apple instead of quoting, has search patterns that stay quiet on correct
code, and gives a fix that passes the skill's own checks.

`check.py` shows how many of Apple's rules the checks enforce and which pages have the most open rules.
`check.py --gaps hig/<page>.md` lists the open rules on one page.

Before you open a pull request, run these from the repository root:

```bash
python3 skills/swiftui-hig/scripts/update.py
python3 skills/swiftui-hig/scripts/check.py
python3 -m unittest discover -s tests
```

### Evals

`evals/` has test cases for the skill: requests where it should help, and requests where it should
stay out. `evals/run.py` sends each case to the Claude API with and without the skill, and graders score
the answers. Every run is a paid API call. From the repository root:

```bash
python3 -m venv .venv && .venv/bin/pip install anthropic   # once; Python 3.10 or later
python3 skills/swiftui-hig/scripts/update.py --data evals/.data
export ANTHROPIC_API_KEY=your-key
.venv/bin/python evals/run.py --help
```

The same case files also work with `claude plugin eval` in Claude Code.

## Apple's content and trademarks

This repository contains no Apple text. `scripts/update.py` downloads Apple's guidelines from
developer.apple.com to your own machine for your local reference; they stay © Apple Inc. The checks
paraphrase Apple's rules in original wording and point to them by ID.

Apple, iPhone, iPad, Mac, Apple Watch, Swift, SwiftUI, iOS, iPadOS, macOS, watchOS, Xcode, SF Symbols,
Apple Pay and App Store are trademarks of Apple Inc. Claude and Claude Code are trademarks of Anthropic,
PBC. This project is not affiliated with or endorsed by Apple or Anthropic.

## License

MIT. See [LICENSE](LICENSE).
