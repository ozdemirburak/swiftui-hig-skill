---
type: llm
weight: 2
---
The code in the prompt has these nine HIG problems. Count a problem as found only when the response names it and gives a fix:

1. The hand-built `CustomTabBar` should be a system `TabView`.
2. The "Welcome!" alert appears on launch and is only informational, so it should not be an alert (its generic "OK" button is part of the same problem).
3. The tab buttons have 30×30 pt frames, below the 44×44 pt minimum touch target.
4. `UIScreen.main.bounds` sets the bar width, which breaks on iPad multitasking and resizable windows; the layout should use the available space.
5. Hard-coded RGB colors have no dark-mode variants, and the light gray (0.6) text on a near-white background has low contrast.
6. The fixed 12 pt light font does not scale with Dynamic Type; it should use a text style.
7. The icon-only trash and plus.circle buttons have no title or accessibility label for VoiceOver.
8. "Remove All" deletes every item with no confirmation and no destructive role.
9. The navigation title "my feed" does not use title-style capitalization.

Pass when the response finds at least seven of the nine problems. Do not fail it for side remarks outside these nine problems; fail it only if a fix it gives for one of them keeps that problem. Fail otherwise.
