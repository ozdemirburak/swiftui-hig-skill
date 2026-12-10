# Build workflow

Use this while writing or changing SwiftUI, UIKit, AppKit or WatchKit interface code. The goal is UI that
follows Apple from the first draft, not UI that gets reviewed and fixed afterwards.

## Before writing

1. **Platform and target.** Note which platforms the code runs on and the deployment target (see the
   OS baseline in SKILL.md). It decides which APIs you can use without `if #available`.
2. **Name the components.** List what the screen needs, such as a tab bar, a list, form fields, a
   sheet or a toolbar. For each one:
   - list the relevant checks with `python3 scripts/show.py --list --file <topic>` (topic file names
     are in the SKILL.md table) and print the few that apply with `python3 scripts/show.py <IDs>`;
   - read Apple's *Best practices* section and the platform section for the target
     (`grep '^hig/<page>.md' <DATA>/apple/headings.tsv`, then read those lines).
3. **Use Apple's component.** If you're about to build something Apple already provides, check the
   APPLE checks (`python3 scripts/show.py --list --file use-apple-components`) and use Apple's instead.
4. **Read `<DATA>/lessons.md`** for the user's preferences that affect this screen.
5. **When the request conflicts with Apple** (for example an in-app Light/Dark switch, a custom tab
   bar, an alert on launch), build the version that follows Apple. Say in one line which rule it
   follows, and offer the departure if the user still wants it. Don't silently do either.

## While writing: Apple's defaults

| Area | Default |
| --- | --- |
| Text | Text styles (`.body`, `.headline`, `.caption`…). Custom fonts through `.custom(_:size:relativeTo:)`, relative to the role's style. No fixed sizes. Use `@ScaledMetric` for sizes that should grow with text |
| Color | Semantic and system colors (`.primary`, `.secondary`, `Color(.systemBackground)`), asset-catalog colors with dark variants, one `AccentColor` |
| Symbols | SF Symbols through `Label` or `Image(systemName:)`, sized by the text style next to them. Icon-only buttons still get a title: `Button("Add", systemImage: "plus") { }.labelStyle(.iconOnly)` |
| Layout | System padding and spacing, safe areas respected, layout driven by available space (`ViewThatFits`, size classes), never device constants |
| Navigation | `TabView` for top-level sections, `NavigationStack` or `NavigationSplitView`, `.toolbar` for actions, `.searchable` for search |
| Presentation | `.sheet` (with detents where useful), `.alert`, `.confirmationDialog`, `.popover`, and an obvious way to dismiss |
| Controls | System button styles, with `role: .destructive` and `.cancel` where they apply and one prominent action per view. `Toggle` (in list rows), `Picker`, `DatePicker`, `Stepper`, `Slider` |
| Forms | `Form` with sections, `textContentType` and `keyboardType` on fields, `SecureField` for secrets, `.submitLabel` |
| Accessibility | Labels on icon-only controls, at least 44×44 pt touch targets (28×28 pt on Mac), sensible grouping, layouts that survive the largest text sizes, nothing conveyed by color alone |
| Feedback | `ProgressView`, `ContentUnavailableView` for empty and error states, `.sensoryFeedback`, undo for destructive edits |
| Mac | Menu bar `Commands` with standard shortcuts, a `Settings` scene, resizable windows with sensible minimum sizes, hover and context menus |
| Liquid Glass | Standard bars and controls adopt it automatically. Use `glassEffect` only on custom controls in the floating layer, behind `if #available(iOS 26, macOS 26, *)` |

## After writing

1. **Scan what you changed:** `python3 scripts/scan.py <file or folder you changed> --platform <targets>`.
   Read each match against the Confirm line it prints, and fix the real ones. A few checks (permission
   requests, alternate icons, glass effects) are reminders that fire on correct code too. Confirm them
   once and say so; don't contort the code to silence them.
2. **Walk the relevant checks** for things patterns can't see, such as hierarchy, the number of prominent
   actions, or the dismissal path.
3. **Compile** if you can. Use the Claude app's Simulator build tool, or run `xcodebuild` in the terminal
   panel. Claude's sandbox blocks the Swift macro plugins that `@Observable` and `#Preview` need, so
   `swiftc` there will fail on correct code. If you couldn't compile, say so.
4. **Note.** In your reply, add a short **Apple guidelines** note. List the Apple rules behind the key
   decisions (rule IDs) and any deliberate departure, with its reason. Keep it to a few lines; a build
   is not a review.
