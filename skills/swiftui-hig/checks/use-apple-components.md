# Use Apple's components

Hand-built UI that Apple already provides. Apple's components bring Dynamic Type, VoiceOver, dark mode,
Liquid Glass, iPad and Mac adaptation, and future system changes for free; a copy has to rebuild all of
that and still drifts from the platform. Draws on branding, tab-bars, apple-pay, sign-in-with-apple,
activity-views, color-wells, edit-menus, playing-video, apple-in-app-purchase, buttons, toggles,
segmented-controls, page-controls, search-fields, alerts, progress-indicators and pickers.

Search patterns here look for custom view types named after a system component. Confirm each match is
really a re-implementation (a view that draws and manages its own selection or state), not a thin
wrapper that styles Apple's component.

### APPLE-01 · Top-level navigation uses TabView, not a hand-built bar

- **Severity:** High
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:tab-bars#best-practices/use-a-tab-bar-to-support` · `hig:branding#best-practices/express-your-brand-with-familiar-components` · `hig:branding#best-practices/help-people-feel-comfortable-by-using`
- **Apple asks:** Move between an app's top-level sections with the system tab bar, and express brand through familiar components rather than replacing them.
- **Find in code:** `struct \w*(?:TabBar|BottomBar|BottomNav)\w*\s*:\s*View` · `\.overlay\(alignment:\s*\.bottom\).*[Tt]ab`
- **Confirm:** The view draws its own row of tab buttons at the bottom and switches content with its own selection state.
- **Find in app:** A bottom bar that doesn't move to the top on iPad, doesn't become a sidebar, and doesn't pick up the system material or the iPhone Duo side placement.
- **Fix (SwiftUI):** `TabView { Tab("Home", systemImage: "house") { HomeView() } ... }`, with `.tabViewStyle(.sidebarAdaptable)` for iPad and Mac. Brand color goes in `.tint` and the content, not the bar.
- **Fix (UIKit):** `UITabBarController` with `UITab` items (iOS 18), and `mode = .tabSidebar` on iPad.

### APPLE-02 · Apple Pay uses Apple's button, never a drawn one

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:apple-pay#using-apple-pay-buttons/always-use-the-apple-provided-api` · `hig:apple-pay#offering-apple-pay/if-you-use-a-custom-button` · `asrg:4.9`
- **Apple asks:** Show Apple Pay buttons only through Apple's API. A custom button that starts payment must not show the Apple Pay name or mark. App Review rejects apps that break the Apple Pay branding rules.
- **Find in code:** `Text\("(Buy with |Pay with |Check out with )?Apple Pay"\)` · `Image\("[^"]*[Aa]pple[_-]?[Pp]ay[^"]*"\)` · `\\u\{F8FF\}` · `systemName:\s*"apple\.logo"`
- **Confirm:** The match renders a button or mark for Apple Pay (not body copy that merely mentions Apple Pay).
- **Find in app:** A black pill with the Apple logo and "Pay" that isn't the system button. Check its font, corners and press state against the real one.
- **Fix (SwiftUI):** `PayWithApplePayButton(.buy, request: request) { result in ... }` with `.payWithApplePayButtonStyle(.automatic)`; size it with `.frame(height: 50)`.
- **Fix (UIKit):** `PKPaymentButton(paymentButtonType: .buy, paymentButtonStyle: .automatic)`; change only `cornerRadius` and size.

### APPLE-03 · Sign in with Apple uses the system button (or follows Apple's rules for a custom one)

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:sign-in-with-apple#button-size-and-corner-radius/maintain-the-minimum-button-size-and` · `hig:sign-in-with-apple#custom-buttons-with-a-logo-and-text/prefer-the-system-font-for-the` · `hig:sign-in-with-apple#custom-buttons-with-a-logo-and-text/in-general-preserve-the-capitalization-style`
- **Apple asks:** Keep the minimum size and margins. A custom button must use Apple's logo artwork, the system font, one of the three standard titles in their original capitalization, and an aligned logo and title.
- **Find in code:** `Text\("(Sign in|Sign up|Continue) with Apple"\)` · `Image\("[^"]*apple[_-]?(logo|signin|sign[_-]in)[^"]*"\)`
- **Confirm:** The button is drawn by hand instead of with `SignInWithAppleButton` or `ASAuthorizationAppleIDButton`.
- **Find in app:** A Sign in with Apple button whose logo, font or proportions differ from the system button, or that is smaller than the other sign-in buttons.
- **Fix (SwiftUI):** `SignInWithAppleButton(.signIn) { $0.requestedScopes = [.fullName, .email] } onCompletion: { ... }` with `.signInWithAppleButtonStyle(colorScheme == .dark ? .white : .black)` and `.frame(height: 50)`.
- **Fix (UIKit):** `ASAuthorizationAppleIDButton(authorizationButtonType: .signIn, authorizationButtonStyle: .black)`.

### APPLE-04 · Sharing uses the system share sheet

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:activity-views#best-practices/use-the-share-button-to-display` · `hig:activity-views#best-practices/avoid-creating-duplicate-versions-of-common`
- **Apple asks:** Open the system share sheet from the Share button, and don't rebuild actions the share sheet already offers (copy, print, AirDrop, Messages and so on).
- **Find in code:** `struct \w*Share(Sheet|Menu|Options|Picker)\w*\s*:\s*View` · `Button\("(Copy Link|Send via Messages|Share via \w+)"`
- **Confirm:** A custom list of share destinations or duplicated system actions, rather than `ShareLink` or the activity view.
- **Find in app:** A home-made "Share to…" panel, or a share button whose icon isn't `square.and.arrow.up`.
- **Fix (SwiftUI):** `ShareLink(item: url, preview: SharePreview(title, image: image))`.
- **Fix (UIKit):** `UIActivityViewController(activityItems: [url], applicationActivities: nil)`, shown as a popover from the button on iPad.

### APPLE-05 · Colors are picked with the system color picker

- **Severity:** Low
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:color-wells#best-practices/consider-the-system-provided-color-picker` · `hig:color#best-practices/if-your-app-lets-people-choose`
- **Apple asks:** When the app lets people choose colors, prefer the system color picker: it feels familiar and lets people reuse the colors they saved in other apps.
- **Find in code:** `struct \w*Colou?r(Picker|Selector|Palette|Wheel)\w*\s*:\s*View`
- **Confirm:** The view lets people choose arbitrary colors; a small fixed set of app themes is fine as a custom control.
- **Find in app:** A custom swatch grid or wheel for free color choice.
- **Fix (SwiftUI):** `ColorPicker("Color", selection: $color, supportsOpacity: false)`.
- **Fix (UIKit):** `UIColorWell` or `UIColorPickerViewController`. **Fix (AppKit):** `NSColorWell`.

### APPLE-06 · Text editing uses the system edit menu

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:edit-menus#best-practices/prefer-the-system-provided-edit-menu` · `hig:edit-menus#best-practices/list-custom-commands-near-relevant-system`
- **Apple asks:** Use the system edit menu, and place custom commands next to the related system ones instead of building a separate menu.
- **Find in code:** `UIMenuController` · `struct \w*(Copy|Paste|Edit)Menu\w*\s*:\s*View`
- **Confirm:** A custom copy/paste popup or the deprecated menu controller.
- **Find in app:** Long-pressing text shows a custom bubble instead of the system menu.
- **Fix (UIKit):** `UIEditMenuInteraction`, with extra actions added in `editMenu(for:suggestedActions:)` next to the system ones.
- **Fix (SwiftUI):** standard `TextField` and `TextEditor` provide it. Add commands with `.contextMenu` on the content.

### APPLE-07 · Video plays in the system player

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:playing-video#best-practices/use-the-system-video-player-to`
- **Apple asks:** Use the system video player so playback, controls, Picture in Picture and AirPlay work the way people expect.
- **Find in code:** `AVPlayerLayer\(` · `struct \w*(Video|Player)Controls\w*\s*:\s*View`
- **Confirm:** Custom transport controls over a raw player layer for ordinary playback. A background or decorative loop without controls is fine.
- **Find in app:** Play/pause/scrubber controls that differ from the system ones, or no Picture in Picture or AirPlay.
- **Fix (SwiftUI):** `VideoPlayer(player: player)`. **Fix (UIKit):** `AVPlayerViewController`. **Fix (AppKit):** `AVPlayerView`.

### APPLE-08 · Subscriptions are managed in the system sheet

- **Severity:** Medium
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:apple-in-app-purchase#helping-people-manage-their-subscriptions/consider-using-the-system-provided-subscription`
- **Apple asks:** Let people manage or cancel subscriptions in the system subscription-management interface.
- **Find in code:** `apps\.apple\.com/account/subscriptions` · `itms-apps://apps\.apple\.com/account/subscriptions`
- **Confirm:** The app sends people out to a URL or a web page instead of presenting the system sheet. On macOS 15 there is no system sheet, so a link to the App Store subscriptions page is correct there; ignore matches in macOS-only code.
- **Find in app:** "Manage subscription" leaves the app.
- **Fix (SwiftUI):** `.manageSubscriptionsSheet(isPresented: $showManage)`.
- **Fix (UIKit):** `try await AppStore.showManageSubscriptions(in: windowScene)`.

### APPLE-09 · Help on the Mac uses the system Help button

- **Severity:** Low
- **Platforms:** macOS
- **Enforces:** `hig:buttons#help-buttons/use-the-system-provided-help-button`
- **Apple asks:** Open help documentation from the system-provided Help button.
- **Find in code:** `Image\(systemName:\s*"questionmark\.circle(\.fill)?"\)`
- **Confirm:** A hand-made round help button in a macOS view, dialog or settings pane.
- **Find in app:** A help button that doesn't look like the standard round one.
- **Fix (SwiftUI):** `HelpLink { openHelp() }` or `HelpLink(destination: url)`.
- **Fix (AppKit):** `NSButton` with `bezelStyle = .helpButton`.

### APPLE-10 · On/off settings use Toggle

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:toggles#best-practices/use-a-toggle-to-help-people` · `hig:toggles#best-practices/make-sure-the-visual-differences-in` · `hig:toggles#ios-ipados/use-the-switch-toggle-style-only`
- **Apple asks:** Choose between two opposing states with a toggle whose states are visibly different. On iPhone and iPad, the switch style belongs in list rows; elsewhere, use a button that behaves like a toggle.
- **Find in code:** `struct \w*(Switch|Toggle|Checkbox)\w*\s*:\s*View`
- **Confirm:** The view draws its own on/off control and manages its own state.
- **Find in app:** An on/off control that VoiceOver doesn't read as a switch, or a switch floating outside a list.
- **Fix (SwiftUI):** `Toggle("Notifications", isOn: $on)` in a `Form` or `List`; outside lists, `Toggle(isOn: $on) { Label("Bold", systemImage: "bold") }.toggleStyle(.button)`.

### APPLE-11 · Closely related choices use a segmented Picker

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:segmented-controls#best-practices/use-a-segmented-control-to-provide` · `hig:segmented-controls#best-practices/limit-the-number-of-segments-in` · `hig:segmented-controls#content/prefer-using-either-text-or-images`
- **Apple asks:** Use a segmented control for a few closely related choices, keep the number of segments small, and use either text or images in it, not both.
- **Find in code:** `struct \w*Segment(ed)?(Control|Picker|Bar)\w*\s*:\s*View` · `\.(?:background|foregroundColor|foregroundStyle|fill)\(\s*(?:self\.)?\w*(?:[Ss]elect\w*|[Ff]ilter\w*|[Ss]egment\w*|[Mm]ode)\s*==\s*[\w.]+\s*\?`
- **Confirm:** A custom row of mutually exclusive buttons acting as one control, often found by colors that switch on a selection or filter value. A hand-built tab bar found this way is APPLE-01's.
- **Find in app:** A segment row that doesn't match the system look, or one with too many segments to read.
- **Fix (SwiftUI):** `Picker("Range", selection: $range) { ForEach(Range.allCases) { Text($0.title).tag($0) } }.pickerStyle(.segmented)`.
- **Fix (UIKit):** `UISegmentedControl`.

### APPLE-12 · Paging dots use the system page control

- **Severity:** Low
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:page-controls#best-practices/use-page-controls-to-represent-movement` · `hig:page-controls#best-practices/center-a-page-control-at-the` · `hig:page-controls#customizing-indicators/avoid-using-more-than-two-different`
- **Apple asks:** Use a page control for movement through an ordered set of pages, centered at the bottom, with no more than two kinds of indicator images.
- **Find in code:** `struct \w*Page(Indicator|Control|Dots)\w*\s*:\s*View` · `ForEach\(0\s*\.\.<\s*\w*[Pp]ages?\w*.*Circle\(\)`
- **Confirm:** Hand-drawn dots for a paged view.
- **Find in app:** Dots that don't support tapping or scrubbing, or aren't read by VoiceOver as a page indicator.
- **Fix (SwiftUI):** `TabView(selection: $page) { ... }.tabViewStyle(.page(indexDisplayMode: .always))`.
- **Fix (UIKit):** `UIPageControl`.

### APPLE-13 · Search uses the system search field

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:search-fields#best-practices/use-placeholder-text-to-help-people` · `hig:search-fields#best-practices/if-possible-start-search-immediately-when` · `hig:search-fields#scope-bars-and-tokens/use-a-scope-bar-to-filter`
- **Apple asks:** Use the system search field with placeholder text that says what can be searched. Search as people type, and filter categories with a scope bar.
- **Find in code:** `struct \w*Search(Bar|Field|Box)\w*\s*:\s*View` · `TextField\("Search`
- **Confirm:** A `TextField` styled as a search bar instead of `.searchable`.
- **Find in app:** A search field that doesn't sit where the platform puts it, and has no Cancel, scope bar or suggestions.
- **Fix (SwiftUI):** `.searchable(text: $query, prompt: "Recipes, ingredients")`, with `.searchScopes($scope) { ... }` and `.searchSuggestions { ... }` as needed.
- **Fix (UIKit):** `navigationItem.searchController = UISearchController(searchResultsController: nil)`.

### APPLE-14 · Alerts and confirmations use the system alert and dialog

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:alerts#best-practices/use-alerts-sparingly` · `hig:alerts#content/write-a-title-that-clearly-and` · `hig:branding#best-practices/help-people-feel-comfortable-by-using`
- **Apple asks:** Keep alerts rare, give them a clear title, and use the standard patterns people already understand.
- **Find in code:** `struct \w*(Alert|Dialog|Popup|PopUp|Modal)(View|Card|Box)?\s*:\s*View`
- **Confirm:** A custom overlay that asks a question or demands acknowledgment. A custom in-content banner or toast for non-blocking feedback is a different thing; see FDBK.
- **Find in app:** A dimmed overlay with a card and buttons that ignores Dynamic Type, VoiceOver focus or the Escape key.
- **Fix (SwiftUI):** `.alert("Delete Draft?", isPresented: $ask) { Button("Delete", role: .destructive) { ... }; Button("Cancel", role: .cancel) { } } message: { Text("This can't be undone.") }`, or `.confirmationDialog` for choices tied to an action.

### APPLE-15 · Busy states use ProgressView

- **Severity:** Low
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:progress-indicators#best-practices/when-possible-use-a-determinate-progress` · `hig:progress-indicators#best-practices/keep-progress-indicators-moving-so-people`
- **Apple asks:** Prefer determinate progress when the duration is known, and keep indicators moving so people can see work continuing.
- **Find in code:** `struct \w*(Spinner|Loader|LoadingIndicator|ActivityIndicator)\w*\s*:\s*View` · `rotationEffect\(.*(?:isAnimating|\?\s*360\b)`
- **Confirm:** A hand-animated spinner or bar.
- **Find in app:** A spinner that stops when Reduce Motion is on, or that isn't announced by VoiceOver.
- **Fix (SwiftUI):** `ProgressView()` or `ProgressView(value: done, total: total) { Text("Downloading") }`.
- **Fix (UIKit):** `UIActivityIndicatorView(style: .medium)` / `UIProgressView`.

### APPLE-16 · Dates and times use DatePicker

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:pickers#best-practices/avoid-switching-views-to-show-a` · `hig:pickers#wheels/use-a-compact-date-picker-when` · `hig:pickers#macos/choose-a-date-picker-style-that`
- **Apple asks:** Show pickers in place rather than switching views, use the compact style when space is tight, and on the Mac choose the date picker style that suits the task.
- **Find in code:** `struct \w*(Date|Time|Calendar)(Picker|Selector|Chooser)\w*\s*:\s*View`
- **Confirm:** A custom calendar or wheel for ordinary date entry.
- **Find in app:** A custom calendar that ignores the user's calendar system, first weekday or locale.
- **Fix (SwiftUI):** `DatePicker("Due", selection: $date, displayedComponents: [.date])`, with `.datePickerStyle(.compact)` (or `.graphical` when the calendar is the content).
