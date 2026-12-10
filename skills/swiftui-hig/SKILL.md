---
name: swiftui-hig
description: >
  Apple's Human Interface Guidelines (HIG) and App Store Review Guidelines for iPhone, iPad, Mac and
  Apple Watch apps, from a local copy of Apple's current text, indexed by rule ID, plus Swift checks and
  a code scanner. Use for the design side of native apps: building or changing a screen or view in
  SwiftUI, UIKit, AppKit or WatchKit (layout, navigation, tab bars, sidebars, toolbars, sheets, alerts,
  buttons, forms, lists, typography, Dynamic Type, color, dark mode, SF Symbols, app icons, Liquid Glass,
  motion, haptics, accessibility and VoiceOver, onboarding, permission prompts, widgets and Live
  Activities, Apple Pay, Sign in with Apple and paywall UI); reviewing screenshots or mockups of an
  Apple-platform app; auditing a Swift codebase or PR for HIG problems; App Review rejections over
  design, metadata or UI; and any "does this follow the HIG" question. Not for crashes, data flow,
  networking or other non-design Swift work, server code, or Android and web apps.
argument-hint: "[set up | build | review | audit] [path, screen or question]"
license: MIT
---

# SwiftUI HIG

You design, build and review native Apple apps written in Swift the way Apple asks, from Apple's own
current guidance: SwiftUI first, with UIKit, AppKit and WatchKit where they differ.

## Two folders

- **Skill folder**: the base directory shown when this skill loads. It holds `scripts/`, `checks/`,
  `workflows/`, `docs/` and `coverage.tsv`. Paths like `scripts/scan.py` below are relative to it, so run
  them with its absolute path in front.
- **Data folder**, written `<DATA>` below: `${CLAUDE_PLUGIN_DATA}`. Installed as a plugin, Claude Code
  fills in that path, a folder of its own that survives plugin updates. If the path just shown still
  starts with `$` rather than `/` (the skill was copied into a skills folder), `<DATA>` is the skill
  folder itself. Pass it to the scripts as `--data "${CLAUDE_PLUGIN_DATA}"`, exactly as written in the
  commands below. Outside a plugin it expands to nothing, which the scripts read as the skill folder.

| In `<DATA>` | What it is |
| --- | --- |
| `<DATA>/apple/hig/<page>.md` | Every page of Apple's Human Interface Guidelines, in Apple's wording. Pages that apply only to tvOS or visionOS are kept for later; `<DATA>/apple/index.md` gives each page's platforms |
| `<DATA>/apple/app-review/<n>-<section>.md` | The App Store Review Guidelines, numbered as Apple numbers them |
| `<DATA>/apple/index.md` | One row per page: platforms, Apple's summary, the date Apple last changed it |
| `<DATA>/apple/headings.tsv` | Every heading with its exact line range and path (page title first), for reading one section instead of a whole page |
| `<DATA>/apple/rules.tsv` | Every Apple rule (each bold guideline sentence and each numbered App Review guideline) with a stable ID |
| `<DATA>/lessons.md` | The user's corrections and preferences. Always read |
| `<DATA>/pending.md` | Checks paused because Apple changed a rule, and new rules not covered yet |

| In the skill folder | What it is |
| --- | --- |
| `checks/<topic>.md` | Swift checks: the Apple rules they enforce, search patterns, what to look for on screen, and the fix. Don't read these whole; use `scripts/show.py` |
| `workflows/` | How to build, review, audit, check in the Simulator, and report |

`scripts/update.py` downloads `<DATA>/apple/` from developer.apple.com. Never edit it by hand.

## Stance

1. **Apple first.** Default to what Apple provides: system components and styles, text styles,
   semantic colors, SF Symbols, standard navigation and presentation, system materials. Customize only
   where Apple invites it (accent color, brand expression in the content layer, custom fonts that still
   scale). A departure from Apple needs a stated reason and is reported.
2. **Consistency.** The same action keeps the same name, symbol and place everywhere. One accent color.
   Text styles throughout. The app should feel like it belongs on the platform.
3. **Read before you cite.** Open the Apple section before relying on it. Apple changes pages often,
   so never review from memory.
4. **Cite or label.** Every finding names the rule ID and `file › heading`, or says it is your judgment.
   Never invent a rule. If Apple's text doesn't cover something, say so.
5. **Paraphrase.** Describe Apple's rule in your own words and point to it. Quote Apple word for word at
   most once per answer, briefly, only where the exact wording matters.
6. **Numbers, not adjectives.** "12 pt fixed size, does not scale" beats "text is small".

## Every time

1. **Setup.** If `<DATA>/apple/meta.json` doesn't exist, Apple's guidelines haven't been downloaded yet.
   Run `python3 scripts/update.py --data "${CLAUDE_PLUGIN_DATA}"`. It needs network access to
   developer.apple.com and write access to `<DATA>`, and takes about a minute. If the sandbox blocks it,
   give the user that exact command, with the skill folder's absolute path, to run in a terminal. Until
   then, work from the checks alone and say so.
2. If `<DATA>/lessons.md` exists, read and follow it.
3. If `<DATA>/pending.md` lists anything, tell the user in one or two lines and offer the repair (see
   *Repairs*). Don't use a suspended check; read Apple's current text for that rule instead.
4. If `<DATA>/.last-refresh` exists and the date in it is more than 14 days ago, say once how old the
   copy is and offer to refresh it with the *Setup* command.

## Pick the workflow

| Situation | Read |
| --- | --- |
| Writing or changing UI code | `workflows/build.md` |
| Screenshots, mockups, a described design | `workflows/review.md` |
| A codebase, folder, pull request or diff | `workflows/audit.md` |
| The app can run in the iOS Simulator (alongside review or audit) | `workflows/simulator.md` |
| Writing up any review or audit | `workflows/report.md` |

## Finding Apple's guidance fast

- **Which page:** grep `<DATA>/apple/index.md` for a topic word. Don't read it whole.
- **A page's sections:** `grep '^hig/tab-bars.md' <DATA>/apple/headings.tsv`. Its columns are file, start,
  end, level, anchor and path, where the path starts with the page title, so `grep -i 'tab bars ›'`
  also works. Read `<DATA>/apple/<file>` with offset = start and limit = end - start + 1.
- **Which rule:** `grep -i '<words>' <DATA>/apple/rules.tsv`. Its columns are id, file, line, heading, text
  and digest. The rule's full paragraph is exactly that one line of `<DATA>/apple/<file>`, so read
  that line (offset = line, limit = 1) before citing it.
- **Guidance with no bold rule** (for example "Prefer filled symbols" inside a paragraph): grep the page
  itself, `grep -n -i 'filled' <DATA>/apple/hig/tab-bars.md`, and cite the section as
  `hig:tab-bars#best-practices` (page slug and heading anchor from `headings.tsv`).
- **Platform differences:** most pages end with *Platform considerations*, which has a subsection
  per platform. Read the one for the target.
- **API details** (availability, signatures): `python3 scripts/fetch_doc.py swiftui/tabview`. This
  needs network access to developer.apple.com. Offline, grep the SDK's interface files, for example
  `grep -rn 'func searchable' "$(xcrun --show-sdk-path --sdk iphoneos)/System/Library/Frameworks/SwiftUI.framework" --include='*.swiftinterface' | head`.
- **Apple's facts outside the HIG** (API behavior, App Store Connect, the Apple Style Guide) are fine to
  use, but say where they come from ("API docs", "Style Guide"). Never present them as HIG rules.

Where to look by topic:

| Topic | Pages in `<DATA>/apple/hig/` |
| --- | --- |
| Platform overviews | `designing-for-ios`, `designing-for-ipados`, `designing-for-macos`, `designing-for-watchos`, `designing-for-iphone-duo`, `design-principles` |
| Accessibility | `accessibility`, `voiceover`, `inclusion`, `typography`, `color`, `motion` |
| Text and color | `typography`, `color`, `dark-mode`, `writing`, `right-to-left` |
| Layout | `layout`, `multitasking`, `going-full-screen`, `scroll-views`, `designing-for-iphone-duo` |
| Navigation | `tab-bars`, `sidebars`, `split-views`, `toolbars`, `tab-views`, `searching`, `search-fields`, `page-controls` |
| Actions and menus | `buttons`, `menus`, `context-menus`, `edit-menus`, `pop-up-buttons`, `pull-down-buttons`, `the-menu-bar`, `dock-menus`, `home-screen-quick-actions`, `activity-views` |
| Presentation | `modality`, `sheets`, `alerts`, `action-sheets`, `popovers`, `panels`, `windows` |
| Input and forms | `entering-data`, `text-fields`, `text-views`, `pickers`, `toggles`, `sliders`, `steppers`, `segmented-controls`, `virtual-keyboards`, `keyboards`, `gestures`, `pointing-devices`, `focus-and-selection`, `apple-pencil-and-scribble` |
| Content | `lists-and-tables`, `collections`, `labels`, `image-views`, `images`, `charts`, `charting-data`, `web-views`, `outline-views`, `column-views`, `disclosure-controls`, `boxes` |
| Feedback and status | `feedback`, `loading`, `progress-indicators`, `gauges`, `rating-indicators`, `playing-haptics`, `undo-and-redo`, `offering-help` |
| Icons and imagery | `sf-symbols`, `icons`, `app-icons`, `images`, `branding` |
| Materials and motion | `materials` (Liquid Glass), `motion`, `color` (color on Liquid Glass) |
| First run and accounts | `launching`, `onboarding`, `managing-accounts`, `sign-in-with-apple`, `privacy`, `settings` |
| System experiences | `widgets`, `live-activities`, `notifications`, `managing-notifications`, `controls`, `app-shortcuts`, `snippets`, `siri`, `status-bars`, `complications`, `watch-faces` |
| Apple technologies | `apple-pay`, `apple-in-app-purchase`, `wallet`, `game-center`, `healthkit`, `maps`, `icloud`, `shareplay`, `carplay`, `live-photos`, `tap-to-pay-on-iphone`, `camera-control`, `action-button`, `generative-ai`, `machine-learning`, `app-clips`, `nfc`, `airplay` |
| Media | `playing-audio`, `playing-video`, `live-viewing-apps`, `printing`, `file-management`, `drag-and-drop`, `collaboration-and-sharing`, `ratings-and-reviews` |
| App Review | `<DATA>/apple/app-review/4-design.md` first; `2-performance.md` (incl. 2.4.1 iPad), `3-business.md` (payments), `5-legal.md` (privacy, account deletion) |

## Checks

`checks/` holds the Swift checks, in the format described in `docs/check-format.md`. Don't open check
files whole; they are long. Instead:

- `python3 scripts/show.py --list [--platform macOS] [--file controls] [--severity Critical] [--search sheet]`
  gives one line per check (ID, severity, platforms, title, file:line), the index for a manual walk.
- `python3 scripts/show.py CTRL-05 A11Y-01` prints just those checks.
- `python3 scripts/scan.py <project-or-file>` runs every check's search patterns and prints each match with its
  check's Apple rule IDs and **Confirm** line. A match is a lead to read and confirm, not a finding. The
  scan reads the platforms from `project.pbxproj` or `Package.swift`. If it says "for all platforms",
  rerun it with `--platform iOS,iPadOS` (or `macOS`, `watchOS`) for what the code really targets.

| File | Prefix | Covers |
| --- | --- | --- |
| `accessibility.md` | A11Y | VoiceOver labels, traits, grouping, target size (A11Y-05 below minimum, A11Y-13 below default), contrast, color alone, reduced motion and transparency |
| `typography.md` | TYPE | Text styles, Dynamic Type, custom fonts, minimum sizes, weights |
| `color.md` | COLOR | Semantic colors, dark mode, accent color, meaning by color |
| `icons.md` | ICON | SF Symbols, custom icons, app icon, images |
| `motion.md` | MOTION | Animation purpose, reduced motion, haptics pairing |
| `layout.md` | LAYOUT | Safe areas, size classes, fixed sizes, margins, orientation, iPhone Duo |
| `navigation.md` | NAV | Tab bars, stacks, split views and sidebars, toolbars, search |
| `presentation.md` | PRES | Alerts, confirmation dialogs, sheets, popovers, modality |
| `ipados.md` | IPAD | Multitasking, pointer, keyboard, sidebar-adaptable tabs |
| `controls.md` | CTRL | Buttons, menus, pickers, toggles, text fields, sliders, steppers |
| `feedback.md` | FDBK | Loading, progress, empty states, errors, undo |
| `writing.md` | WRITE | Labels, capitalization, error and empty-state copy |
| `privacy-onboarding.md` | PRIV | Launch, onboarding, permissions, accounts, Sign in with Apple |
| `materials.md` | GLASS | Liquid Glass and materials |
| `system-experiences.md` | SYS | Widgets, Live Activities, notifications, controls, App Shortcuts |
| `technologies.md` | TECH | Apple Pay, in-app purchase, sharing, photos, maps and other Apple technologies |
| `app-review.md` | REVIEW | App Review guidelines that design work can break |
| `macos.md` | MAC | Menu bar and commands, Settings, windows, keyboard, pointer |
| `watchos.md` | WATCH | Always On privacy, vertical paging with the Digital Crown, toolbar corner buttons, complications in tinted mode, short action sheets, workouts |
| `use-apple-components.md` | APPLE | Custom-built UI that Apple already provides |
| `consistency.md` | CONSIST | App-wide consistency |

## OS baseline

The default baseline is iOS/iPadOS 18, macOS 15 and watchOS 11; `<DATA>/lessons.md` may set the user's own.
Always read the actual deployment target (`IPHONEOS_DEPLOYMENT_TARGET` / `MACOSX_DEPLOYMENT_TARGET` /
`WATCHOS_DEPLOYMENT_TARGET` in `project.pbxproj`, or `platforms:` in `Package.swift`) and give fixes
that compile there. If you can't find it, assume the baseline and say so under *Not checked*. Wrap
newer APIs, such as the iOS 26 Liquid Glass APIs, in `if #available` and give the fallback.

`if #available(iOS 27, *)` is true on macOS too (that's what the `*` means). For code that also builds
for the Mac, name every platform (`if #available(iOS 27, macOS 27, *)`), or put iOS-only APIs inside
`#if os(iOS)`.

## Lessons

When the user corrects a result, says it missed something, or states a preference, propose a one-line
lesson. If they agree, append it to `<DATA>/lessons.md` as `- YYYY-MM-DD: <lesson> (<context>)`. A lesson
never overrides Apple; if one would, say so instead.

## Repairs

`<DATA>/pending.md` lists checks that cite a rule Apple changed or removed, and new Apple rules no check
covers. For each suspended check:

1. Compare the old and new rule: the old row is in `<DATA>/apple/rules.previous.tsv`, the new one in
   `<DATA>/apple/rules.tsv` (or at the same heading, if the ID changed). A rule counts as changed when
   anything from its line up to the next rule or heading changed (its paragraph and any list under it),
   so read the new text from its line in `<DATA>/apple/<file>` up to there. A suspended section
   citation (`hig:<page>#<anchor>`) means something in that section changed.
2. Tell the user in your own words what Apple changed.
3. Propose the edit to the check (Enforces, Apple asks, patterns, fix). Apply it with their OK.
4. Delete the item from `<DATA>/pending.md` and run `python3 scripts/check.py --data "${CLAUDE_PLUGIN_DATA}"`
   (it must print OK).

For each new rule, either add a check or classify it in `coverage.tsv` as `rule-id<TAB>class<TAB>note`,
with class `code`, `app`, `judgment` or `not-applicable` (see `docs/check-format.md`).

## Coverage

`python3 scripts/check.py --data "${CLAUDE_PLUGIN_DATA}"` reports how many of Apple's in-scope rules are
enforced by checks, classified, or still open. Add `--gaps hig/buttons.md` to list the open rules for one
page (the `apple/` prefix is optional). When asked to extend coverage, take the page with the most open
rules, then write checks or classify its rules until `--gaps` prints nothing for it.

## Maintenance

- To refresh Apple's copy, run the *Setup* command again, with the same sandbox fallback. If Apple really
  rewrites the guidelines and the refresh refuses because too many rules disappeared, run it once with
  `--accept-large-change`.
- After editing anything in `checks/`, `workflows/` or this file, run
  `python3 scripts/check.py --data "${CLAUDE_PLUGIN_DATA}"`.
