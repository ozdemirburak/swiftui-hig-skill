# Navigation

How Apple's navigation components are used: tab bars, navigation and toolbars, back and close buttons,
titles, sidebars and split views, search, and page controls. Draws on `tab-bars`, `sidebars`,
`split-views`, `toolbars`, `tab-views`, `searching`, `search-fields`, `page-controls` and the vertical
controls section of `designing-for-iphone-duo`. Hand-built replacements for these components are in
`use-apple-components.md`.

### NAV-01 · A tab that performs an action

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:tab-bars#best-practices/use-a-tab-bar-to-support` · `hig:toolbars#actions/provide-actions-that-support-the-main`
- **Apple asks:** Tabs move between sections of the app; a command such as compose, add or scan belongs in a toolbar or in the content, not in a tab that opens a sheet or runs code.
- **Find in code:** `(?:\bTab\(|\.tabItem\b).*(?:systemImage|systemName): *"(?:plus|square\.and\.pencil|camera|qrcode\.viewfinder|doc\.viewfinder)\b` · `UITabBarItem\(title:[^)]*systemName: *"(?:plus|square\.and\.pencil)\b` · `func tabBarController\(_ [^)]*shouldSelect` · `\.onChange\(of: *\w*[Tt]ab\w*\b`
- **Confirm:** Selecting the tab must show a section people stay in. If it presents a sheet, resets the selection, opens the camera or runs a command, it's an action.
- **Find in app:** Tap every tab: each shows a lasting section; none opens a modal, a menu or the camera.
- **Fix (SwiftUI):** Move the command to the toolbar, `ToolbarItem(placement: .primaryAction) { Button("New Post", systemImage: "square.and.pencil") { isComposing = true } }`, and present it with `.sheet(isPresented: $isComposing)`.
- **Fix (UIKit):** `navigationItem.rightBarButtonItem = UIBarButtonItem(systemItem: .compose, primaryAction: UIAction { [weak self] _ in self?.compose() })`.

### NAV-02 · Too many tabs, or tabs that spill into More

- **Severity:** High
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:tab-bars#best-practices/use-the-appropriate-number-of-tabs` · `hig:tab-bars#best-practices/avoid-overflow-tabs` · `hig:tab-bars#sidebar/let-people-customize-the-tab-bar`
- **Apple asks:** Keep the tab bar to the sections people use most, since fewer tabs are easier to use and tabs hidden behind a More tab are hard to find; with customizable tabs, start with five or fewer, and give a complex app a sidebar instead.
- **Find in code:** `\.moreNavigationController\b` · `\bcustomizableViewControllers\b`
- **Confirm:** Count the tabs in the `TabView` or `viewControllers` array: with six or more, UIKit shows the first four plus a More tab (API docs).
- **Find in app:** On the smallest iPhone in portrait, the tab bar shows five or fewer items and no More tab.
- **Fix (SwiftUI):** Keep three to five `Tab`s; move the rest into a `TabSection` with `.tabViewStyle(.sidebarAdaptable)` (iOS 18) so iPad shows them in the sidebar, mark extras `.defaultVisibility(.hidden, for: .tabBar)`, or fold them into an existing section.
- **Fix (UIKit):** Trim `viewControllers` to five or fewer; on iOS 18 group extras in a `UITabGroup` with `tabBarController.mode = .tabSidebar`.

### NAV-03 · Tab bar hidden, or tabs disabled or removed

- **Severity:** High
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:tab-bars#best-practices/make-sure-the-tab-bar-is` · `hig:tab-bars#best-practices/dont-disable-or-hide-tab-bar`
- **Apple asks:** Keep the tab bar visible as people move around inside sections (a modal may cover it), and keep every tab present and enabled; when a section has nothing to show, explain why inside it.
- **Find in code:** `\.toolbar\(\.hidden, *for: *\.tabBar\)` · `\.toolbarVisibility\(\.hidden, *for: *\.tabBar\)` · `hidesBottomBarWhenPushed *= *true` · `tabBar\.isHidden *= *true` · `setTabBarHidden\(true` · `tabBarItem\.isEnabled *= *false` · `\.items\?\[[^\]]+\]\.isEnabled *= *false`
- **Confirm:** Hiding is fine for a temporary full-screen experience people leave with a familiar gesture, such as a photo or video viewer. Disabling or removing a tab because people aren't signed in or have no data is not.
- **Find in app:** Navigate deep into each tab: the tab bar stays. Sign out and empty the data: every tab is still there and its screen explains what's missing.
- **Fix (SwiftUI):** Remove the hiding modifier; for an empty section show `ContentUnavailableView("No Orders Yet", systemImage: "bag", description: Text("Orders you place appear here."))` inside the tab.
- **Fix (UIKit):** Leave `hidesBottomBarWhenPushed` false and `tabBarItem.isEnabled` true; in the section's view controller, `var empty = UIContentUnavailableConfiguration.empty(); empty.text = "No Orders Yet"; contentUnavailableConfiguration = empty` (iOS 17+).

### NAV-04 · Tabs without labels or SF Symbols

- **Severity:** High
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:tab-bars#best-practices/include-tab-labels-to-help-with` · `hig:tab-bars#best-practices/consider-using-sf-symbols-to-provide` · `hig:tab-bars#best-practices/use-a-badge-to-indicate-that`
- **Apple asks:** Give every tab a short label, a single word where possible, and an SF Symbol (filled variants fit the platform) so it adapts between compact and regular bars; keep badges for information that needs attention.
- **Find in code:** `\.tabItem *\{ *Image\([^)]*\) *\}` · `UITabBarItem\(title: *(?:nil|"")` · `\bTab\(\s*""` · `UITabBarItem\(title:[^)]*image: *UIImage\(named:`
- **Confirm:** An image-only tab needs a label. A custom image should become an SF Symbol or a custom symbol unless the tab shows real content (an avatar).
- **Find in app:** Every tab shows an icon and a label, labels aren't truncated in compact width, and badges appear only for something people need to act on.
- **Fix (SwiftUI):** `Tab("Library", systemImage: "books.vertical.fill") { LibraryView() }` (iOS 18), or `.tabItem { Label("Library", systemImage: "books.vertical.fill") }`.
- **Fix (UIKit):** `UITabBarItem(title: "Library", image: UIImage(systemName: "books.vertical"), selectedImage: UIImage(systemName: "books.vertical.fill"))`.

### NAV-05 · Custom Back or Close buttons replace the system ones

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:toolbars#navigation/use-the-standard-back-and-close` · `hig:right-to-left#controls/flip-controls-that-help-people-navigate`
- **Apple asks:** Use the system Back and Close buttons with their standard symbols instead of buttons that say Back or Close; a custom version must look and behave exactly like the system one and be used the same way throughout the app.
- **Find in code:** `\.navigationBarBackButtonHidden\((?:\s*true\s*)?\)` · `hidesBackButton *= *true` · `setHidesBackButton\(true` · `Button\(\s*"(?:Back|Close)"\s*(?:\)|,\s*action:)` · `UIBarButtonItem\(title: *"(?:Back|Close)"` · `Text\(\s*"(?:Back|Close)"\s*\)` · `interactivePopGestureRecognizer\??\.isEnabled\s*=\s*false`
- **Confirm:** Hiding the system back button also removes the edge-swipe back gesture and the long-press history menu; keep it only for a screen that genuinely can't go back, and give that screen another clear exit. Turning off `interactivePopGestureRecognizer` removes the back swipe the same way.
- **Find in app:** Push a screen: the back button is the system chevron, swiping from the leading edge goes back, and in right-to-left it points right. Sheets close with the system Close (X) or Cancel, not a text button that says Close.
- **Fix (SwiftUI):** Delete the custom back button and `.navigationBarBackButtonHidden`; in a sheet use `ToolbarItem(placement: .cancellationAction)` holding `Button(role: .close) { dismiss() }` on iOS 26 or later and `Button("Close", systemImage: "xmark") { dismiss() }` before that:

      ToolbarItem(placement: .cancellationAction) {
          if #available(iOS 26, macOS 26, watchOS 26, *) {
              Button(role: .close) { dismiss() }
          } else {
              Button("Close", systemImage: "xmark") { dismiss() }
          }
      }

- **Fix (UIKit):** Keep the system back button (shorten it with `navigationItem.backButtonDisplayMode = .minimal` on the previous screen), and close sheets with `UIBarButtonItem(systemItem: .close, primaryAction: UIAction { [weak self] _ in self?.dismiss(animated: true) })`.
- **Since:** iOS 26 · macOS 26 · watchOS 26 (only for `Button(role: .close)`)

### NAV-06 · Titles that are long, missing or the app's name

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:toolbars#titles/write-a-concise-title` · `hig:toolbars#titles/provide-a-useful-title-for-each` · `hig:toolbars#titles/dont-title-windows-with-your-app` · `hig:toolbars#ios/use-a-large-title-to-help`
- **Apple asks:** Title each screen or window with a word or short phrase, under about 15 characters, that tells people where they are; never use the app's name. On iPhone, a large title that shrinks as people scroll helps them stay oriented.
- **Find in code:** `\.navigationTitle\(\s*"(?![^"]*\\\()[^"]{15,}"` · `navigationItem\.title *= *"(?![^"]*\\\()[^"]{15,}"` · `\.navigationTitle\(\s*Bundle\.main` · `prefersLargeTitles *= *false`
- **Confirm:** Count characters in the base language and check long translations too; the scan flags titles of 15 characters or more and skips ones built by interpolation. Compare short titles with the app's display name; a title equal to it is a finding.
- **Find in app:** Every screen and window has a title naming its content, none is the app's name or truncated, and the root screen of each tab starts with a large title on iPhone.
- **Fix (SwiftUI):** `.navigationTitle("Orders")`, leaving `.navigationBarTitleDisplayMode(.automatic)` so the root screen gets a large title on iPhone; on Mac the title names the window.
- **Fix (UIKit):** `title = "Orders"`, `navigationController?.navigationBar.prefersLargeTitles = true`, and `navigationItem.largeTitleDisplayMode = .always` on root screens.

### NAV-07 · Bar items stay monochrome, and the scroll edge effect separates bars from content

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:toolbars#compact/avoid-applying-a-similar-color-to` · `hig:tab-bars#best-practices/avoid-applying-a-similar-color-to` · `hig:scroll-views#scroll-edge-effects/only-use-a-scroll-edge-effect` · `hig:scroll-views#scroll-edge-effects/apply-one-scroll-edge-effect-per`
- **Apple asks:** Over colorful content, keep the labels and symbols of toolbar, navigation bar and tab bar items in their default monochrome, or use an accent that clearly differs from the content, rather than tinting every item. Let the system's scroll edge effect separate bars from content instead of stripping the bar's background and shadow by hand, and use it only behind floating bars, once per view (one per pane in a split view, at matching heights).
- **Find in code:** `setBackgroundImage\(\s*UIImage\(\)` · `\.shadowImage\s*=\s*UIImage\(\)` · `UINavigationBar\.appearance\(\)\.(?:tintColor|titleTextAttributes|largeTitleTextAttributes)\s*=` · `\.scrollEdgeEffectStyle\(`
- **Confirm:** An app-wide tint or title color on every bar item that matches the content; a transparent-bar hack (an empty background or shadow image) that removes the separation the scroll edge effect gives; a `scrollEdgeEffectStyle` on a view with no floating bar, or more than one in a view. A single accent color set once is fine. Painted bar backgrounds (`toolbarBackground`, opaque appearances, `barTintColor`, `isTranslucent`) are GLASS-04's.
- **Find in app:** On iOS 26, tab and toolbar labels share the content's color and are hard to read, or content scrolls under a bar with no separation. A scroll edge effect appears only under floating bars, once per view, at the same height in each split view pane.
- **Fix (SwiftUI):** set one accent color in the asset catalog instead of per-bar colors, and keep the automatic scroll edge effect; use `.scrollEdgeEffectStyle(.hard, for: .top)` only for a dense top toolbar, inside `if #available(iOS 26, macOS 26, *)`.
- **Fix (UIKit):** remove `setBackgroundImage(UIImage(), for: .default)`, `shadowImage = UIImage()` and the `tintColor` and title attributes set on `UINavigationBar.appearance()`; set `window.tintColor` once.
- **Since:** iOS 26 · macOS 26 (only for `scrollEdgeEffectStyle`)

### NAV-08 · Toolbar items without titles, or a hand-made overflow menu

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:designing-for-iphone-duo#vertical-controls/provide-both-a-title-and-a` · `hig:designing-for-iphone-duo#tab-bar-compressed/use-the-system-overflow-menu` · `hig:designing-for-iphone-duo#vertical-controls/prioritize-frequently-used-toolbar-items-to` · `hig:toolbars#best-practices/add-a-more-menu-to-contain` · `hig:toolbars#ios/prioritize-only-the-most-important-items` · `hig:toolbars#best-practices/choose-items-deliberately-to-avoid-overcrowding`
- **Apple asks:** Give every symbol toolbar item a title as well, because the system shows titles when items move into overflow; keep extra actions in one More menu, and from iOS 27 put them in the system overflow menu and rank items by visibility priority rather than building your own. The ellipsis symbol is for overflow only.
- **Find in code:** `UIBarButtonItem\(customView:` · `Menu\b.*(?:systemImage|systemName): *"ellipsis` · `Image\(systemName: *"ellipsis(?:\.circle)?(?:\.fill)?"\)`
- **Confirm:** A `UIBarButtonItem(image:)` (A11Y-01 matches it) needs a `title` set too, because an accessibility label alone doesn't show in overflow. An ellipsis menu should be the single More menu at the trailing edge; any other menu needs its own symbol.
- **Find in app:** Narrow an iPad window, or check iPhone Duo's outer display in Device Hub: items that overflow appear with readable titles, frequent actions stay visible longest, and only one ellipsis menu exists.
- **Fix (SwiftUI):** Use title-plus-symbol items such as `Button("Share", systemImage: "square.and.arrow.up") { share() }`. On iOS and iPadOS 27 and later, use the system overflow and priorities, with one More menu as the fallback; the Mac has no overflow menu type and gets priorities in macOS 26.1, so it keeps the More menu:

      .toolbar {
          #if os(iOS)
          if #available(iOS 27, *) {
              ToolbarItem { Button("Compose", systemImage: "square.and.pencil") { compose() } }
                  .visibilityPriority(.high)
              ToolbarOverflowMenu {
                  Button("Archive", systemImage: "archivebox") { archive() }
              }
          } else {
              ToolbarItem { Button("Compose", systemImage: "square.and.pencil") { compose() } }
              ToolbarItem {
                  Menu("More", systemImage: "ellipsis.circle") {
                      Button("Archive", systemImage: "archivebox") { archive() }
                  }
              }
          }
          #else
          if #available(macOS 26.1, *) {
              ToolbarItem { Button("Compose", systemImage: "square.and.pencil") { compose() } }
                  .visibilityPriority(.high)
          } else {
              ToolbarItem { Button("Compose", systemImage: "square.and.pencil") { compose() } }
          }
          ToolbarItem {
              Menu("More", systemImage: "ellipsis") {
                  Button("Archive", systemImage: "archivebox") { archive() }
              }
          }
          #endif
      }

- **Fix (UIKit):** `UIBarButtonItem(primaryAction: UIAction(title: "Share", image: UIImage(systemName: "square.and.arrow.up")) { [weak self] _ in self?.share() })`, and put extra actions in `navigationItem.additionalOverflowItems = UIDeferredMenuElement.uncached { completion in completion(moreActions) }` (iOS 16+).
- **Since:** iOS 27 (only for `ToolbarOverflowMenu` and `visibilityPriority`) · macOS 26.1 (only for `visibilityPriority`)

### NAV-09 · Search tab without the search role

- **Severity:** Medium
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:searching#best-practices/if-search-is-important-give-it` · `hig:search-fields#search-as-a-tab/choose-the-standard-tab-style-to` · `hig:search-fields#search-as-a-tab/choose-the-button-appearance-to-help` · `hig:search-fields#ipados-macos/include-search-as-an-item-in` · `hig:search-fields#search-in-a-toolbar/place-search-at-the-bottom-if` · `hig:search-fields#ipados-macos/put-a-search-field-at-the` · `hig:search-fields#search-as-an-inline-field/when-at-the-top-position-an`
- **Apple asks:** When search matters, give it a primary place: a dedicated search tab at the trailing end of the tab bar, a field in the toolbar (at the bottom on iPhone when there's room, trailing on iPad and Mac), or an inline field just above the list it filters.
- **Find in code:** `^(?!.*\brole:).*\bTab\(.*"magnifyingglass"` · `\.tabItem\b.*"magnifyingglass"` · `UITab\(title: *"Search"`
- **Confirm:** A search tab built as an ordinary tab doesn't get the system placement at the trailing end or the search-field behavior.
- **Find in app:** The search tab sits at the trailing end of the tab bar (set apart on iOS 26), and opening it puts a search field in reach. Without a search tab, important search lives in the toolbar: at the bottom on iPhone when there's room, at the trailing end on iPad and Mac. An inline search field sits directly above the list it filters and stays pinned to the top toolbar while scrolling.
- **Fix (SwiftUI):** `Tab(value: AppTab.search, role: .search) { NavigationStack { SearchView().searchable(text: $query, prompt: "Recipes, Ingredients") } }` (iOS 18).
- **Fix (UIKit):** Make the last tab `UISearchTab { _ in UINavigationController(rootViewController: SearchViewController()) }` (iOS 18).

### NAV-10 · Search field with a generic prompt or results only on submit

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:search-fields#best-practices/use-placeholder-text-to-help-people` · `hig:searching#best-practices/clearly-display-the-current-scope-of` · `hig:search-fields#best-practices/if-possible-start-search-immediately-when` · `hig:search-fields#best-practices/consider-showing-suggested-search-terms` · `hig:searching#best-practices/provide-suggestions-to-make-searching-easier` · `hig:searching#best-practices/take-privacy-into-consideration-before-displaying` · `hig:search-fields#scope-bars-and-tokens/default-to-a-broader-scope-and`
- **Apple asks:** Use the placeholder to say what is being searched (and in which scope), refine results while people type when possible, and offer recent or suggested searches so they type less; let people clear any search history you show, and start scope bars at the broadest scope.
- **Find in code:** `\.searchable\(text: *\$[\w.]+\s*\)` · `\.onSubmit\(of: *\.search\)` · `func searchBarSearchButtonClicked\(` · `searchBar\.placeholder *= *"Search"\s*$`
- **Confirm:** The default prompt is acceptable when the title already makes the scope clear. Searching only on submit is acceptable for an expensive server query, but then show suggestions while people type.
- **Find in app:** The empty field says what it searches, results update with each keystroke, and recent searches or suggestions appear before typing. Recent searches have a Clear control, and a scope bar starts on the broadest scope.
- **Fix (SwiftUI):** `.searchable(text: $query, prompt: "Search Recipes")`, filter in a computed property, and add `.searchSuggestions { ForEach(recentSearches, id: \.self) { Text($0).searchCompletion($0) } }`; with `.searchScopes($scope) { … }` (iOS 16.4) start `scope` at the broadest value, such as `.all`.
- **Fix (UIKit):** `searchController.searchBar.placeholder = "Search Recipes"` and `searchController.searchResultsUpdater = self`, filtering in `updateSearchResults(for:)`.

### NAV-11 · Sidebar hidden by default, impossible to hide, too deep, or losing its selection

- **Severity:** Medium
- **Platforms:** iPadOS, macOS
- **Enforces:** `hig:sidebars#best-practices/consider-letting-people-hide-the-sidebar` · `hig:split-views#best-practices/to-support-navigation-persistently-highlight-the` · `hig:sidebars#ios-ipados/if-necessary-apply-the-correct-appearance` · `hig:sidebars#best-practices/consider-using-familiar-symbols-to-represent` · `hig:sidebars#best-practices/in-general-show-no-more-than` · `hig:sidebars#best-practices/make-sure-any-sidebar-icon-colors`
- **Apple asks:** Show the sidebar at first so people discover it, let them hide and show it with the gestures and controls they know, and keep the current selection highlighted in each column that leads to the detail; use familiar SF Symbols for rows, tinted with the accent color unless a fixed color carries meaning, and show at most two levels of hierarchy, adding a content column for deeper data.
- **Find in code:** `NavigationSplitViewVisibility\.detailOnly` · `[:=] *\.detailOnly\b` · `\.toolbar\(removing: *\.sidebarToggle\)` · `preferredDisplayMode *= *\.secondaryOnly` · `presentsWithGesture *= *false` · `\.navigationViewStyle\(\s*(?:\.stack|StackNavigationViewStyle\(\))\s*\)`
- **Confirm:** Starting with the sidebar hidden is reasonable for an editor that opens straight into a document, as long as the toggle and edge swipe still bring it back. `.navigationViewStyle(.stack)` forces a stack on iPad, so the sidebar never appears; `NavigationSplitView` replaces it.
- **Find in app:** Launch on iPad in landscape and on Mac: the sidebar shows, the toggle and edge swipe hide and show it, and the chosen row stays highlighted after selection. Sidebar rows use SF Symbols that follow the accent color (on Mac, the system accent people choose), and nesting stops at two levels.
- **Fix (SwiftUI):** `@State private var columnVisibility = NavigationSplitViewVisibility.automatic`, with `List(selection: $selection) { … }.listStyle(.sidebar)` and `NavigationLink(value:)` rows.
- **Fix (UIKit):** `splitViewController.preferredDisplayMode = .automatic`; build the sidebar with `UICollectionLayoutListConfiguration(appearance: .sidebar)` and keep `clearsSelectionOnViewWillAppear = false`.

### NAV-12 · Page control recolored or overloaded

- **Severity:** Low
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:page-controls#customizing-indicators/avoid-coloring-indicator-images` · `hig:page-controls#customizing-indicators/avoid-using-more-than-two-different` · `hig:page-controls#customizing-indicators/customize-the-default-indicator-image-only` · `hig:page-controls#customizing-indicators/make-sure-custom-indicator-images-are` · `hig:page-controls#ios-ipados/avoid-supporting-the-scrubber-when-you` · `hig:page-controls#ios-ipados/avoid-animating-page-transitions-during-scrubbing` · `hig:scroll-views#ios-ipados/consider-showing-a-page-control-when`
- **Apple asks:** Let the system color the dots, use at most two indicator images (for example, one special page), customize the image only when it adds meaning, keep the always-on background for a page control that is the main navigation, don't allow scrubbing with the minimal background, animate page changes only for taps (not while scrubbing), and hide the scroll indicator on the paging axis.
- **Find in code:** `\b(?:currentPageIndicatorTintColor|pageIndicatorTintColor) *=` · `setIndicatorImage\(` · `preferredIndicatorImage *=` · `\.indexViewStyle\(\.page\(backgroundDisplayMode: *\.always\)\)` · `backgroundStyle *= *\.minimal\b`
- **Confirm:** Custom indicator images should be simple SF Symbols and no more than two kinds. An always-visible background is right only when the page control is the screen's primary navigation. With `.minimal`, `allowsContinuousInteraction` should be false. In the value-changed handler, animate the scroll only when `pageControl.interactionState` is `.discrete`.
- **Find in app:** The dots keep system colors in light and dark mode, show no more than about ten pages, and no scroll indicator duplicates them.
- **Fix (SwiftUI):** `TabView { … }.tabViewStyle(.page)` with `.indexViewStyle(.page(backgroundDisplayMode: .interactive))`, and remove `UIPageControl.appearance()` color overrides.
- **Fix (UIKit):** Drop the tint overrides, set `pageControl.backgroundStyle = .automatic`, and `scrollView.showsHorizontalScrollIndicator = false` for the paging scroll view.

### NAV-13 · System navigation bar hidden and replaced by a custom header

- **Severity:** High
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:designing-for-iphone-duo#best-practices-inner-display/follow-the-systems-vertical-layout-for` · `hig:designing-for-iphone-duo#vertical-controls/in-general-dont-override-the-default` · `hig:designing-for-iphone-duo#vertical-controls/keep-controls-consistent-across-device-poses` · `hig:designing-for-iphone-duo#vertical-controls/follow-the-standard-placement-order-for` · `hig:toolbars#compact/prefer-using-standard-components-in-a` · `hig:toolbars#compact/consider-temporarily-hiding-toolbars-for-a`
- **Apple asks:** Keep the system toolbar and navigation controls so the system can place them, including on the side of iPhone Duo with Back or Close first and the prominent action next, in the same relative spots in every pose. Hide bars only temporarily for distraction-free content, with a familiar way to bring them back.
- **Find in code:** `\.toolbar\(\.hidden(?:, *for: *\.navigationBar)?\)` · `\.toolbarVisibility\(\.hidden(?:, *for: *\.navigationBar)?\)` · `\.navigationBarHidden\(\s*true\s*\)` · `setNavigationBarHidden\(\s*true` · `isNavigationBarHidden *= *true` · `struct \w*(?:NavBar|NavigationBar|TopBar|AppBar|HeaderBar)\w*\s*:\s*View`
- **Confirm:** It's a finding when a custom view (an `HStack` with a back chevron, a title and buttons) takes the bar's place; a view type named like a bar (`TopBar`, `NavBar`, `HeaderBar`) is often that view. Hiding is fine while viewing a photo, video or document full screen if a tap or swipe restores the bars, and on screens with no navigation such as a camera or a game.
- **Find in app:** On iPhone Duo in Device Hub, the screen's back button, title and actions move to the side like Apple's apps; elsewhere, the header matches system bars in Liquid Glass and the back swipe works.
- **Fix (SwiftUI):** Remove the custom header and the hiding modifier, and use `.navigationTitle("Trip")` with `.toolbar { ToolbarItem(placement: .primaryAction) { Button("Share", systemImage: "square.and.arrow.up") { share() } } }`; for immersive viewing, `.toolbarVisibility(isImmersive ? .hidden : .automatic, for: .navigationBar)` (iOS 18) toggled by a tap.
- **Fix (UIKit):** Keep the `UINavigationController` bar, put actions in `navigationItem.rightBarButtonItems` or `toolbarItems`, and for immersive viewing set `navigationController?.hidesBarsOnTap = true`.

### NAV-14 · Mac split view panes with no size limits or no way back after hiding

- **Severity:** Medium
- **Platforms:** macOS
- **Enforces:** `hig:split-views#multiple/set-reasonable-defaults-for-minimum-and` · `hig:split-views#multiple/consider-letting-people-hide-a-pane` · `hig:split-views#multiple/provide-multiple-ways-to-reveal-hidden` · `hig:split-views#multiple/prefer-the-thin-divider-style`
- **Apple asks:** Give resizable panes minimum and maximum sizes that keep the divider visible, let people hide panes they don't always need, offer more than one way to bring a hidden pane back (a toolbar button and a menu command with a keyboard shortcut), and use the thin divider unless strong lines on both sides call for a thicker one.
- **Find in code:** `dividerStyle *= *\.(?:thick|paneSplitter)\b` · `\.navigationSplitViewColumnWidth\(\s*\d+(?:\.\d+)?\s*\)` · `\b[HV]SplitView\s*\{` · `canCollapse *= *false`
- **Confirm:** A single fixed column width blocks resizing; children of `HSplitView` and `VSplitView` need `.frame(minWidth:idealWidth:maxWidth:)` or the height equivalents. A main content pane that can't collapse is fine.
- **Find in app:** Drag each divider to both extremes: panes stop at a usable size and the divider stays visible. Hide the sidebar or inspector, then restore it from the toolbar, from the View menu, and with its shortcut.
- **Fix (SwiftUI):** `.navigationSplitViewColumnWidth(min: 180, ideal: 220, max: 320)` on the sidebar, `.commands { SidebarCommands(); InspectorCommands() }` for the View menu items and shortcuts, and `.inspector(isPresented: $showsInspector) { InspectorView() }` with a toolbar toggle (macOS 14+).
- **Fix (AppKit):** `splitView.dividerStyle = .thin`; `NSSplitViewItem(sidebarWithViewController:)` with `minimumThickness`, `maximumThickness` and `canCollapse = true`; add the `.toggleSidebar` toolbar item and View > Show Sidebar (`toggleSidebar(_:)`).
