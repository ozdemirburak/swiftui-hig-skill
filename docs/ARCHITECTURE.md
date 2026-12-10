# Architecture

## Goals

1. **Complete and current.** Every HIG page for iOS, iPadOS, macOS and watchOS plus the App Store Review
   Guidelines, in Apple's wording, refreshed with one command.
2. **Apple first.** The default answer is the component, API, style or pattern Apple provides; any
   departure is stated and reported.
3. **Consistency.** The same action keeps the same name, symbol and placement; one accent color; text
   styles throughout.
4. **Swift-native.** For native apps written in Swift: SwiftUI first, with UIKit, AppKit and WatchKit where
   they differ. Every rule that can be checked in code has a pattern.
5. **Built for how Claude works.** Load only the lines a task needs, search code instead of guessing, check
   the running app, cite sources.
6. **Every claim cited** to an Apple rule, or labeled as judgment.

Non-goals: Flutter, React Native, Electron and the web; tvOS and visionOS checks (their pages are mirrored
but not loaded by default); producing mockups.

## Layout

```text
.claude-plugin/         plugin.json and marketplace.json: /plugin marketplace add + /plugin install
.github/workflows/      CI: the tests, and a scheduled run that checks every citation against Apple's text
skills/swiftui-hig/     the skill itself (what gets installed)
  SKILL.md                router: when to use, stance, workflows, how to find things
  workflows/              build · review · audit · simulator · report
  checks/<topic>.md       Swift checks, one file per topic
  docs/check-format.md    how a check is written
  coverage.tsv            classification of Apple rules no check enforces
  scripts/                update · check · scan · show · verify_mirror · fetch_doc · install.sh
  scripts/higkit/         the library behind them (standard library only, Python 3.9+)
evals/                  eval cases (prompt + graders) and run.py, which runs them with and without the skill
                        on the Claude API
tests/                  unit and integration tests, plus a test app with planted mistakes
docs/                   this file
```

The **data folder** holds everything the skill writes, so updates to the skill never touch it:

```text
apple/                  downloaded from developer.apple.com, never part of this repository
  hig/<slug>.md           one file per HIG page
  app-review/*.md         the App Store Review Guidelines, one file per section
  index.md                one row per page: platforms, Apple's summary, last change
  headings.tsv            every heading with its line range and path
  rules.tsv               every rule with a stable ID and a digest of its whole text
  rules.previous.tsv      the rules before Apple's last change, for repairs
  meta.json               page, rule and heading counts, checked by the gates
lessons.md              the user's corrections and preferences, read on every use
pending.md              checks paused because Apple changed a rule; new rules not covered yet
CHANGELOG.md            what each refresh changed, or why it failed
.last-refresh           time of the last successful refresh; the skill warns when it is over 14 days old
.cache/download/        pages fetched by a refresh that didn't finish, kept for a day so a rerun resumes
```

As a plugin, the data folder is `${CLAUDE_PLUGIN_DATA}` (Claude Code's per-plugin folder under
`~/.claude/plugins/data/`, kept across updates); SKILL.md passes it to the scripts with `--data`. For a
copied install it is the skill folder itself. Without `--data`, the scripts also honor `$SWIFTUI_HIG_DATA`.

## Rule IDs

- HIG: `hig:<page>#<heading-anchor>/<first-six-words-of-the-rule>`, for example
  `hig:tab-bars#best-practices/use-a-tab-bar-to-support`. A repeated heading uses its full path as the
  anchor, so IDs don't shift when Apple adds a section.
- A whole section, for guidance without a bold rule sentence: `hig:<page>#<anchor>`.
- App Review: `asrg:<number>`, for example `asrg:4.2.1`.

## The refresh (`scripts/update.py`)

It runs when the user asks: on first setup, and again whenever they want a newer copy. The skill reminds
them once the copy is more than 14 days old.

1. Only `https://developer.apple.com` is contacted. Redirects elsewhere are refused, downloads are
   gzip-compressed and retried with backoff (every other retry uncompressed, since some Apple CDN edges
   drop gzip bodies), and up to two pages may return 404 before the refresh counts as failed. Pages
   already downloaded are kept for a day, so a rerun after a dropped connection picks up where it
   stopped. A lock file stops two refreshes from running at once.
2. Everything is built in `.staging/`: Markdown pages, index, headings, the rule catalog and `meta.json`.
3. **Gates** compare the result with the current copy: page, rule, heading and App Review counts may not
   drop by more than 10%, at most 5% of rule IDs (or 25, if that is more) may disappear, every page must
   have content, and every rule must sit at its line. A failure keeps the current copy and is recorded in
   `CHANGELOG.md`. `--accept-large-change` lets a genuine Apple rewrite through.
4. The change record (changed pages, rules, suspended checks) is computed *before* the swap, so nothing
   is lost if a later step fails.
5. **Swap**: the contents of `apple/` are replaced entry by entry. An interrupted swap is recovered on
   the next run.
6. `pending.md` lists checks citing changed or removed rules, and new rules not covered yet (IDs only,
   capped). `rules.previous.tsv` keeps the old wording for repairs, and `.last-refresh` records the time.

## The scanner (`scripts/scan.py`)

- Runs each check's **Find in code** patterns on `.swift` files and **Find in plist** patterns on `.plist`
  files, `PrivacyInfo.xcprivacy` manifests, and `INFOPLIST_KEY_*` build settings in `project.pbxproj`.
- Patterns starting with `(?s)` match across a 12-line window, for SwiftUI modifier chains.
- Comments, `#Preview` blocks, `PreviewProvider` types and test targets are masked or skipped.
- Checks are filtered by the platforms found in `project.pbxproj` or `Package.swift`.
- A line matched by several checks is labeled, so it becomes one finding, not three.
- Supports `--format text|json|sarif` (SARIF 2.1.0 for GitHub Code Scanning) and `--fail-on <severity>` for CI gates.

## The integrity check (`scripts/check.py`)

- Runs the gates on the current copy and validates the format of every check.
- Every rule ID in a check's **Enforces** line, and every one cited in SKILL.md, the workflows,
  `lessons.md` and `coverage.tsv`, must exist in `rules.tsv` (or, for a section citation, in
  `headings.tsv`), and every `hig/…` or `app-review/…` file named in SKILL.md, the workflows and
  `lessons.md` must exist.
- Reports coverage: how many in-scope rules are enforced by checks, classified in `coverage.tsv`, or
  still open. `--gaps FILE` lists the open rules on one page.
