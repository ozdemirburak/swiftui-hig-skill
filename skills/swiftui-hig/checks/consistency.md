# Consistency

App-wide checks. Most of these work by taking an inventory: the search patterns list every place a
choice is made (tints, symbols, fonts, haptics, context menus) so you can compare them side by side.
A single match is rarely a finding. Look for the same thing being done two different ways.

### CONSIST-01 · One accent color, used sparingly

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:branding#best-practices/apply-your-apps-accent-color-judiciously`
- **Apple asks:** Use the app's accent color with restraint, mainly for interactive elements and status, rather than painting it everywhere.
- **Find in code:** `\.(tint|accentColor)\(` · `\.foregroundStyle\(Color\(red:` · `\.foregroundColor\(Color\(red:`
- **Confirm:** Collect every tint and accent value. More than one brand accent, or the accent used for decoration as well as for interactive elements, is a finding.
- **Find in app:** Several different colors marking buttons and links, or the accent color on large non-interactive areas.
- **Fix (SwiftUI):** define `AccentColor` in the asset catalog (with dark variant) and drop per-view `.tint` overrides. Use `.tint` only where a control genuinely needs a different meaning (e.g. `.red` for destructive).

### CONSIST-02 · Common actions keep the same symbol and name everywhere

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:menus#icons/represent-common-actions-consistently` · `hig:buttons#content/try-to-associate-familiar-actions-with` · `hig:icons#best-practices/maintain-visual-consistency-across-all-interface`
- **Apple asks:** Show common actions with the same familiar icons throughout, and keep every interface icon in one visual style.
- **Find in code:** `systemName:\s*"(trash|xmark\.bin|minus\.circle|delete\.left)[^"]*"` · `systemName:\s*"(square\.and\.arrow\.up|arrowshape\.turn\.up\.right|paperplane)[^"]*"` · `systemName:\s*"(plus|plus\.circle|plus\.square)[^"]*"` · `systemName:\s*"(pencil|square\.and\.pencil|highlighter)[^"]*"`
- **Confirm:** Group the matches by action: delete, share, add, edit. A finding is the same action using different symbols, or different names ("Remove" vs "Delete") in different places.
- **Find in app:** Delete as a trash can in one list and a minus in another, or "Share" here and "Send" there for the same thing.
- **Fix (SwiftUI):** keep one `Label("Delete", systemImage: "trash")` in a shared helper or extension and use it everywhere.

### CONSIST-03 · Capitalization and terms follow one style

- **Severity:** Low
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:writing#best-practices/adopt-capitalization-rules-that-align-with` · `hig:writing#best-practices/give-clear-guidance-and-use-consistent` · `hig:menus#labels/to-be-consistent-with-platform-experiences`
- **Apple asks:** Pick capitalization rules and apply them everywhere. Use the same words throughout multi-step flows, and use title-style capitalization in menus as the platform does.
- **Find in code:** `Button\("[a-z]` · `\.navigationTitle\("[a-z]` · `Label\("[a-z]` · `\.setTitle\(\s*"[a-z]`
- **Confirm:** Button, title and menu labels mixing title case and sentence case, or one thing called by different names.
- **Find in app:** "Save Changes" next to "Discard changes", or "Workspace" in one screen and "Project" in another.
- **Fix:** title-style for buttons, menu items and titles (Apple's convention), and one glossary of nouns for the app.

### CONSIST-04 · Typography stays within one type system

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:typography#conveying-hierarchy/minimize-the-number-of-typefaces-you` · `hig:typography#supporting-dynamic-type/maintain-a-consistent-information-hierarchy-regardless` · `hig:branding#best-practices/help-people-feel-comfortable-by-using`
- **Apple asks:** Use as few typefaces as you can, even in a heavily branded interface: many typefaces blur the information hierarchy, hurt readability and make the app look inconsistent. Keep the hierarchy the same at every text size, and use standard patterns the same way throughout.
- **Find in code:** `Font\.custom\(|\.custom\("` · `UIFont\(name:`
- **Confirm:** List the font families and sizes in use. More than two families (judgment: Apple asks for as few as possible but names no number), or the same role (titles, body) styled differently on different screens, is a finding.
- **Find in app:** Section titles in different sizes or weights from screen to screen.
- **Fix (SwiftUI):** a small set of text styles (`.largeTitle`, `.headline`, `.body`, `.caption`), or one brand font through `.custom(_:size:relativeTo:)` defined once in an extension.

### CONSIST-05 · Haptics mean the same thing everywhere

- **Severity:** Low
- **Platforms:** iOS, iPadOS, watchOS
- **Enforces:** `hig:playing-haptics#best-practices/use-haptics-consistently-throughout-your-app`
- **Apple asks:** Use haptics consistently so each pattern always means the same kind of event.
- **Find in code:** `UI(Impact|Notification|Selection)FeedbackGenerator`
- **Confirm:** Add MOTION-03's matches (`.sensoryFeedback`, `impactOccurred`, `notificationOccurred`, `selectionChanged` and the rest) to this inventory. A finding is the same kind of event (success, error, selection) triggering different feedback in different places, or some places having none.
- **Find in app:** Saving buzzes on one screen and is silent on another.
- **Fix (SwiftUI):** `.sensoryFeedback(.success, trigger: saved)` and `.sensoryFeedback(.error, trigger: failed)`, applied the same way wherever that event occurs.

### CONSIST-06 · Context menus are offered consistently

- **Severity:** Low
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:context-menus#best-practices/support-context-menus-consistently-throughout-your`
- **Apple asks:** If items of a kind have context menus in one place, they should have them everywhere that kind appears.
- **Find in code:** `\.contextMenu\b` · `UIContextMenuInteraction`
- **Confirm:** The same model object (a note, a photo, a contact) shows a context menu in one list but not in another, or with different actions.
- **Find in app:** Long-press or right-click works on items in one view and does nothing in another.
- **Fix (SwiftUI):** one `@ViewBuilder func itemMenu(_ item: Item) -> some View` reused with `.contextMenu { itemMenu(item) }` everywhere the item appears.

### CONSIST-07 · Progress appears in a consistent place

- **Severity:** Low
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:progress-indicators#best-practices/display-a-progress-indicator-in-a`
- **Apple asks:** Show progress indicators in the same place so people know where to look.
- **Find in app:** Loading shows as a centered spinner on one screen, in the toolbar on another, and as an overlay on a third.
- **Fix (SwiftUI):** one loading presentation per context, for example `.overlay { if isLoading { ProgressView() } }` on content areas, or a toolbar `ProgressView` for background work.

### CONSIST-08 · Spacing and alignment come from the system

- **Severity:** Low
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:layout#visual-hierarchy/align-elements-to-make-them-easier` · `hig:layout#visual-hierarchy/group-related-items-to-clearly-express` · `hig:layout#adaptability/design-a-layout-that-adapts-gracefully`
- **Apple asks:** Align elements so they're easy to scan, and indent to show hierarchy: people read aligned items as related and indented ones as belonging to the item above. Group related items with space, containers or separators so related information reads as a unit, and keep layouts adapting consistently.
- **Find in code:** `\.padding\(\s*(?:[35679]|[1-9][13579]|[2468][26]|[13579][048])(?:\.\d+)?(?!\d)\s*\)` · `\.padding\(\.\w+,\s*(?:[35679]|[1-9][13579]|[2468][26]|[13579][048])(?:\.\d+)?(?!\d)\s*\)` · `spacing:\s*(?:[35679]|[1-9][13579]|[2468][26]|[13579][048])(?:\.\d+)?(?!\d)`
- **Confirm:** The patterns list only spacing and padding values off a 4-pt grid (3, 5, 6, 7, 9, 10, 11, 13, 14, 15 and so on), a scale the skill chose (judgment); Apple publishes no spacing scale. A finding is many different numbers for the same kind of gap (10, 14, 15 and 18 for card padding) instead of system defaults or a small named scale, or spacing that doesn't show which items belong together.
- **Find in app:** Edges and gaps that differ slightly from screen to screen, labels and rows that don't line up, or related controls spaced as far apart as unrelated ones.
- **Fix (SwiftUI):** default `.padding()` and stack spacing, `.scenePadding()`, `.contentMargins`, or a short enum of spacing constants (for example 4, 8, 12, 16, 24) used everywhere.
