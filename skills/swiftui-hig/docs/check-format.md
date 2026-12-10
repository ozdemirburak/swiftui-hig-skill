# How a check is written

Checks live in `checks/<topic>.md`. `scripts/check.py` validates them and `scripts/scan.py` runs their
search patterns, so the format is strict.

```text
# <Topic name>

One or two sentences on what this file covers and which Apple pages it draws on.

### TYPE-01 · Text uses Dynamic Type text styles

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:typography#...` · `hig:accessibility#...`
- **Apple asks:** One or two sentences in your own words. Never copy Apple's sentence.
- **Find in code:** `\.font\(\.system\(size:` · `UIFont\.systemFont\(ofSize:`
- **Find in plist:** `<key>UIDesignRequiresCompatibility</key>`
- **Confirm:** What to verify when reading a match, so false positives are dropped.
- **Find in app:** What to look for on screen or in a screenshot.
- **Fix (SwiftUI):** `.font(.body)`; for custom fonts `.font(.custom("Name", size: 17, relativeTo: .body))`
- **Fix (UIKit):** `UIFont.preferredFont(forTextStyle: .body)` with `adjustsFontForContentSizeCategory = true`
- **Fix (AppKit):** ...
- **Since:** iOS 26 · macOS 26   (only when the fix needs a newer OS than the baseline)
```

Rules:

- **ID**: the file's prefix plus a two-digit number (`TYPE-01`), then ` · ` (space, middle dot, space) and a short title.
- **Required**: Severity, Platforms, Enforces, Apple asks; at least one of Find in code / Find in plist / Find in app; at least one `Fix (...)`.
- **Severity**: Critical, High, Medium or Low (see `workflows/report.md`).
- **Enforces**: real IDs from `<DATA>/apple/rules.tsv` in backticks. Find them with `grep -i '<words>' <DATA>/apple/rules.tsv`.
  Cite the rule that actually says what the check enforces. When Apple's guidance has no bold rule
  sentence (for example the button roles section), cite the whole section as `hig:<page>#<anchor>` with
  the anchor from `<DATA>/apple/headings.tsv`; it is validated and tracked for changes too.
- **Sources outside the HIG**: facts from API documentation, App Store Connect or the Apple Style Guide may
  appear in Apple asks or Confirm, labeled "(API docs)", "(Style Guide)". Thresholds the skill chose
  itself are labeled "(judgment)".
- **Find in code**: Python regular expressions, one per backtick span, matched against single lines of `.swift`
  files. Keep them specific enough that most matches are real. No backticks inside a pattern.
  A pattern that starts with `(?s)` is multi-line: it is matched against a window of 12 lines starting at
  each line (`.` then also matches newlines), and reported at the line where the match starts. Use it for
  SwiftUI that spans lines, e.g. `(?s)Button\s*\{[^}]*\}\s*label:\s*\{\s*Image\(systemName:[^)]*\)\s*\}(?!.{0,80}accessibilityLabel)`.
- **Find in plist**: the same, for `.plist` files and for `INFOPLIST_KEY_*` build settings in
  `project.pbxproj`, which the scanner shows as `<key>Name</key> value`.
- **Fixes** target the baseline (iOS/iPadOS 18, macOS 15, watchOS 11). Newer APIs go behind `if #available`
  with the fallback, and the check gets a **Since** line.
- Each field is one line. Longer fixes may follow as an indented code block under the field.
- Paraphrase Apple. The exact wording is one `grep` away in `<DATA>/apple/`.
- Fixes must pass the skill's own checks (an icon-only button in a fix still needs a title).
- One owner per pattern: if another check already matches the same code, don't repeat its pattern;
  refer to that check in Confirm instead.

An Apple rule that no check enforces can be classified in `coverage.tsv` instead, one tab-separated row
per rule: the rule ID, a class and a short note. The class is `code` or `app` for a rule that could be
checked in code or in the running app but has no check yet, and `judgment` or `not-applicable` for the
rest.

After any change, run `python3 scripts/check.py` (with `--data DIR` if Apple's copy lives elsewhere). It
must print OK.
