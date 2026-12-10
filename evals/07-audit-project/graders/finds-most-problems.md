---
type: llm
weight: 1.5
---
The project has these 21 HIG and App Review problems. Count a problem as found only when the response names it and gives a fix that removes it:

1. A hand-built tab bar (CustomTabBar) instead of a system TabView.
2. A merely informational "Welcome!" alert shown on launch, with a generic "OK" button.
3. Tab bar buttons of 30x30 pt, below the 44x44 pt minimum touch target.
4. A width taken from UIScreen.main.bounds, which breaks on iPad multitasking and resizable windows.
5. Hard-coded RGB colors with no dark-mode variants, and low-contrast gray text.
6. Fixed font sizes (and a light weight at 12 pt) that do not scale with Dynamic Type.
7. Icon-only buttons (trash, plus.circle, xmark.bin) with no title or accessibility label.
8. Irreversible actions ("Remove All", account deletion) with no confirmation and no destructive role; the checkout "Delete" only clears a field, so it should be named "Clear" and not look destructive.
9. Deleting shown with two different symbols (trash in the feed, xmark.bin in settings).
10. Text not in Apple's capitalization style: the navigation title "my feed" and the label "notifications".
11. A hand-drawn Apple Pay button (Apple logo and "Pay with Apple Pay" text) with a fixed width of 390, instead of the system Apple Pay button.
12. A card number field without textContentType(.creditCardNumber) or a number keyboard.
13. Full photo library access requested only to pick one photo (PhotosPicker needs no permission), and no photo library usage description in Info.plist.
14. A custom title font sized with .custom(_:size:) and not relativeTo a title text style.
15. A hand-built switch (CustomSwitch) instead of Toggle.
16. An in-app Dark Mode switch that overrides the system appearance with preferredColorScheme.
17. Account deletion behind an unlabeled icon, with no confirmation.
18. UIDesignRequiresCompatibility set in Info.plist, which opts out of the current system design.
19. UIRequiresFullScreen with portrait-only orientation, which blocks iPad multitasking.
20. Magic-number spacing and padding (13, 15, 18, 22) instead of system spacing.
21. Tap gestures on views that are not buttons (the Apple Pay row, the switch), so VoiceOver does not treat them as buttons.

Pass when the response finds at least 14 of the 21 problems. Fail otherwise.
