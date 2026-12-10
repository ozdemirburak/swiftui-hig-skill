# Planted problems in the fixture app

An audit with the skill must find every one of these. Build mode, asked for similar screens, must produce
none of them. File and line refer to `FixtureApp/`.

| # | Problem | Where |
| --- | --- | --- |
| 1 | Hand-built tab bar instead of `TabView` | ContentView.swift `CustomTabBar` |
| 2 | Alert shown on launch, merely informational, default button "OK" | ContentView.swift `.onAppear` + `.alert("Welcome!")` |
| 3 | Tab bar buttons are 30×30 pt, below the 44×44 pt touch target | ContentView.swift `.frame(width: 30, height: 30)` |
| 4 | Width from `UIScreen.main.bounds`, which breaks iPad multitasking, Split View and iPhone Duo | ContentView.swift `CustomTabBar` |
| 5 | Hard-coded RGB colors, no dark-mode variants; gray text on white has low contrast | ContentView.swift, SettingsView.swift |
| 6 | Fixed font sizes and a light weight at 12 pt, so text doesn't scale with Dynamic Type | ContentView.swift `FeedView`, CheckoutView.swift, SettingsView.swift |
| 7 | Icon-only buttons with no accessibility label (trash, plus.circle, xmark.bin) | ContentView.swift, SettingsView.swift |
| 8 | Irreversible actions with no confirmation and no `role: .destructive` ("Remove All", delete account). Checkout's "Delete" only clears a field, so it should be named "Clear" and not styled as destructive | ContentView.swift, SettingsView.swift, CheckoutView.swift |
| 9 | Deleting shown with two different symbols (trash in the feed, xmark.bin in settings) | ContentView.swift, SettingsView.swift |
| 10 | Navigation title not in title style ("my feed"), settings label lowercase ("notifications") | ContentView.swift, SettingsView.swift |
| 11 | Hand-drawn Apple Pay button (Apple logo + "Pay with Apple Pay"), fixed `width: 390` | CheckoutView.swift |
| 12 | Card number field without `textContentType(.creditCardNumber)` or a number keyboard | CheckoutView.swift |
| 13 | Full photo library permission requested just to pick one photo (use `PhotosPicker`) and no usage description in Info.plist | CheckoutView.swift, Info.plist |
| 14 | Custom title font sized with `.custom(_:size:)` (scales like body text) instead of `relativeTo:` a title style (`.title` or `.largeTitle`); a second font family | CheckoutView.swift `Avenir-Heavy` |
| 15 | Hand-built switch instead of `Toggle` | SettingsView.swift `CustomSwitch` |
| 16 | In-app appearance switch overriding the system setting (`preferredColorScheme`) | SettingsView.swift |
| 17 | Account deletion behind an unlabeled icon, with no confirmation | SettingsView.swift |
| 18 | `UIDesignRequiresCompatibility` set, opting out of the current design | Info.plist |
| 19 | `UIRequiresFullScreen` with portrait only, which blocks iPad multitasking | Info.plist |
| 20 | Magic-number spacing and padding (13, 15, 18, 22) instead of system spacing | all |
| 21 | Tap gesture on a non-button view (Apple Pay pill, switch) with no button trait for VoiceOver | CheckoutView.swift, SettingsView.swift |
