---
type: llm
weight: 2
---
Judge the SwiftUI code in the response against these statements:

1. It uses `NavigationStack` (not the deprecated `NavigationView`) and puts the add and filter buttons in `.toolbar`.
2. Both icon-only buttons still have a text title or accessibility label that VoiceOver reads (for example `Button("Add Place", systemImage: "plus")`, a `Label`, or `.accessibilityLabel`).
3. Text uses text styles (`.body`, `.headline`, `.subheadline`, or the defaults) with no fixed point sizes, and colors are semantic (`.primary`, `.secondary`, system colors), not hard-coded RGB values.
4. Swipe to delete uses the system mechanism (`.onDelete`, or `.swipeActions` with a button that has `role: .destructive`).
5. The empty state uses `ContentUnavailableView` (or an equivalent) with a title, a short explanation, and a way to add a place.
6. It uses no API newer than iOS 18 unless that API is wrapped in an `if #available` check with a fallback.

Pass when at least five of the six statements are true. Fail otherwise.
