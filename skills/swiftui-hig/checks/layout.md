# Layout

How screens adapt to the space they get: screen size, fixed sizes, safe areas, size classes, orientation,
text size, right-to-left, scrolling and iPhone Duo. Draws on `layout`, `designing-for-ios`,
`designing-for-iphone-duo`, `scroll-views`, `going-full-screen` and `right-to-left`.

### LAYOUT-01 · Layout reads the screen size instead of the space it has

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:layout#size-classes/determine-layout-based-on-size-classes` · `hig:layout#adaptability/design-a-layout-that-adapts-gracefully` · `hig:designing-for-iphone-duo#best-practices/build-your-app-to-resize` · `hig:windows#best-practices/make-sure-that-your-windows-adapt`
- **Apple asks:** Size views from the space the window actually gives them (size classes, safe areas, margins), not from the device screen: iPad and Mac windows resize, and iPhone Duo runs one app across many sizes and poses.
- **Find in code:** `UIScreen\.main\b` · `\.screen\.bounds\.(?:width|height|size)\b` · `NSScreen\.main\??\.(?:frame|visibleFrame)` · `UIApplication\.shared\.(?:windows|keyWindow)\b` · `\.frame\([^)]*\b(?:width|height):\s*\w+\.size\.(?:width|height)\s*[*/]\s*[\d.]+`
- **Confirm:** The value feeds layout (a frame width, a column count, an image or font size). `UIScreen.main` is the whole device screen and `UIApplication.shared.windows` spans every scene, so neither says how big the app's window is; read sizes from the view, its window scene or the trait collection, and the scale from `traitCollection.displayScale`. A frame computed as a fraction of a `GeometryReader` size follows its container but is usually simpler as `.containerRelativeFrame` or `.aspectRatio`. Placing a brand-new Mac window from the screen is fine.
- **Find in app:** In a resized iPad window, in Split View and in Device Hub's iPhone Duo poses, content keeps the full-screen width: it clips, overflows the window or leaves a gap.
- **Fix (SwiftUI):** Let the container decide: `.frame(maxWidth: .infinity)`, `.containerRelativeFrame(.horizontal) { width, _ in width * 0.8 }`, `ViewThatFits`, or `GeometryReader` when the number is really needed.
- **Fix (UIKit):** Constrain to `view.safeAreaLayoutGuide` or `view.layoutMarginsGuide`, and read `view.bounds.size` in `viewWillLayoutSubviews()` or `viewWillTransition(to:with:)`.
- **Fix (AppKit):** Size content with Auto Layout or the window's `contentLayoutRect`, not `NSScreen.main`.

### LAYOUT-02 · Fixed widths and heights sized to one device

- **Severity:** High
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:designing-for-iphone-duo#best-practices/build-your-app-to-resize` · `hig:layout#size-classes/consider-all-possible-combinations-of-size` · `hig:layout#adaptability/design-a-layout-that-adapts-gracefully`
- **Apple asks:** Avoid fixed widths and anything tied to one display; lay out with margins, safe areas and size classes so the same view works on the smallest iPhone, in a narrow iPad window and on both iPhone Duo displays.
- **Find in code:** `\.frame\([^)]*\bwidth: *(?:3[2-9]\d|4[0-4]\d)(?:\.\d+)?\b` · `\.frame\([^)]*\bheight: *(?:5[6-9]\d|[6-9]\d\d|1[0-3]\d\d)(?:\.\d+)?\b` · `widthAnchor\.constraint\(equalToConstant: *(?:3[2-9]\d|4[0-4]\d)\b` · `heightAnchor\.constraint\(equalToConstant: *(?:5[6-9]\d|[6-9]\d\d)\b` · `^(?!.*(?:sizeRestrictions|preferredContentSize)).*CGSize\(width: *(?:320|375|390|393|402|414|428|430|440)\b` · `CGRect\(x: *[^,]+, *y: *[^,]+, *width: *(?:320|375|390|393|402|414|428|430|440)\b`
- **Confirm:** A width of 320 to 449 pt or a height of 560 pt or more is a phone-screen measurement. Drop a deliberately bounded size (a Mac window, a popover's `preferredContentSize`, a window minimum, a fixed artwork); keep anything meant to fill the screen. `maxWidth:` caps for readable width are fine and aren't matched.
- **Find in app:** On the smallest supported iPhone, a narrow iPad window and iPhone Duo's outer display, content is cut off, scrolls sideways or leaves wide empty bands.
- **Fix (SwiftUI):** `.frame(maxWidth: .infinity)` with `.padding()`, `.frame(maxWidth: 600)` to cap line length, or `.containerRelativeFrame(.horizontal)` for a share of the container.
- **Fix (UIKit):** Pin leading and trailing edges to `view.layoutMarginsGuide` or `view.readableContentGuide` instead of a constant width, and let heights come from content (intrinsic size, self-sizing cells).

### LAYOUT-03 · Content runs under the safe area

- **Severity:** High
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:layout#adaptability/design-a-layout-that-adapts-gracefully` · `hig:designing-for-iphone-duo#vertical-controls/account-for-asymmetry-in-your-layouts` · `hig:designing-for-iphone-duo#best-practices/build-your-app-to-resize` · `hig:designing-for-iphone-duo#reserved-regions/the-outer-front-facing-camera` · `hig:designing-for-iphone-duo#reserved-regions/the-inner-front-facing-camera`
- **Apple asks:** Keep text and controls inside the safe area so the Dynamic Island, cameras, home indicator, bars, iPad window controls and iPhone Duo's side-mounted bars never cover them; only backgrounds should run to the edges.
- **Find in code:** `^(?![ \t]*\.)(?!.*(?:Color|Gradient|[Bb]ackground|Image|Rectangle|Material|Shape|Map|Video|Camera|\.keyboard)).*\.(?:ignoresSafeArea|edgesIgnoringSafeArea)\(` · `contentInsetAdjustmentBehavior *= *\.never` · `insetsLayoutMarginsFromSafeArea *= *false` · `(?s)^(?![ \t]*\.)[ \t]*(?=\S)(?!(?:Color|\w*Gradient|Image|AsyncImage|\w*Rectangle|Circle|Capsule|Ellipse|Map|VideoPlayer|\w*Camera\w*|\w*Background\w*|\w*Material)\b)[^\n]*(?:\n[ \t]*\.(?!ignoresSafeArea|edgesIgnoringSafeArea)[^\n]*)*\n[ \t]*\.(?:ignoresSafeArea|edgesIgnoringSafeArea)\((?!\s*\.keyboard)`
- **Confirm:** A match on a background (color, image, material, map, video, camera preview) is fine; the scan already skips those when the modifier sits on the same line or right under the background view. A match on a closing brace or a container line means a modifier a few lines down applies to that whole container. Keep the ones that push text, buttons or list rows under the status bar, Dynamic Island, home indicator or bars.
- **Find in app:** On an iPhone with a Dynamic Island in both orientations, in an iPad window, and on iPhone Duo with bars on the side: no text or control sits under hardware, window controls or bars.
- **Fix (SwiftUI):** Extend only the background: `.background { Image("Hero").resizable().scaledToFill().ignoresSafeArea() }`, and leave the content in the safe area (add room with `.safeAreaPadding()` rather than removing it). A custom full-bleed layout that places its own controls on iPhone Duo reads `proxy.reservedRegions(kind: .occlusion)` in a `GeometryReader` behind `if #available(iOS 27.1, *)` and keeps controls out of those frames; system bars, sheets and alerts already do this.
- **Fix (UIKit):** Constrain content to `view.safeAreaLayoutGuide`, keep `contentInsetAdjustmentBehavior = .automatic`, and pin only background views to `view.topAnchor` and `view.bottomAnchor`.
- **Since:** iOS 27.1 (only for reserved regions)

### LAYOUT-04 · Layout chosen by device type or orientation

- **Severity:** High
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:layout#size-classes/determine-layout-based-on-size-classes` · `hig:layout#size-classes/keep-functionality-the-same-as-size` · `hig:layout#size-classes/consider-all-possible-combinations-of-size`
- **Apple asks:** Decide layout from size classes, which describe the real space, not from idiom or orientation; an iPad window can be compact and iPhone Duo's inner display regular. The amount shown may change with size class, but features stay the same.
- **Find in code:** `userInterfaceIdiom *[!=]= *\.(?:pad|phone)\b` · `UIDevice\.current\.orientation\b` · `\.interfaceOrientation\.is(?:Landscape|Portrait)\b` · `statusBarOrientation` · `UIDevice\.orientationDidChangeNotification` · `UIDevice\.current\.model\b`
- **Confirm:** Keep matches that change layout or hide features. Idiom checks for truly device-specific behavior (a Pencil-only tool) and orientation checks for camera capture or video rotation are fine. `UIDevice.current.model` names the device rather than the space the app has.
- **Find in app:** Shrink an iPad window to compact width: it should look like the iPhone layout, not a squeezed iPad one. On iPhone Duo's inner display it should use the regular-width layout. No feature disappears.
- **Fix (SwiftUI):** `@Environment(\.horizontalSizeClass) private var horizontalSizeClass` and branch on `horizontalSizeClass == .compact`, or use `ViewThatFits` or `AnyLayout` to switch between `HStackLayout()` and `VStackLayout()`.
- **Fix (UIKit):** Branch on `traitCollection.horizontalSizeClass` and refresh with `registerForTraitChanges([UITraitHorizontalSizeClass.self]) { (self: Self, _: UITraitCollection) in self.updateLayout() }` (iOS 17+).

### LAYOUT-05 · Orientation forced, or a locked layout that doesn't fill the screen

- **Severity:** Medium
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:layout#adaptability/design-a-layout-that-adapts-gracefully` · `hig:designing-for-iphone-duo#best-practices-inner-display/make-your-game-playable-in-every` · `hig:designing-for-iphone-duo#best-practices-inner-display/maintain-the-same-functionality-across-device`
- **Apple asks:** Expect people to rotate the device, resize windows and change iPhone Duo poses, and keep the same controls and content in every pose. A game may lock to portrait or landscape but should still fill the screen as the pose changes, preferring a changed aspect ratio to letterboxing; if bars can't be avoided, fill them with artwork.
- **Find in code:** `UIDevice\.current\.setValue\(` · `supportedInterfaceOrientations\b.*\.(?:portrait|landscape(?:Left|Right)?)\b` · `[Oo]rientationLock\w* *= *\.(?:portrait|landscape)`
- **Confirm:** Rotating by setting `UIDevice.current`'s orientation through key-value coding isn't public API; from iOS 16, ask with `requestGeometryUpdate(_:)` instead (API docs). A lock is acceptable for a camera screen or a game, as long as the view still fills every window size and pose. iPad orientation restrictions also block multitasking (see IPAD-01).
- **Find in app:** Rotate iPhone and iPad, resize the iPad window, and open, close and fold iPhone Duo in Device Hub: the UI follows without stretching or missing controls, and a locked game fills the screen (or fills any bars with artwork).
- **Fix (SwiftUI):** Remove the lock and let size classes drive layout; for a game, keep the orientation in the target settings and size the scene from `GeometryReader` so it fills any window.
- **Fix (UIKit):** Return `.all` on iPad (`.allButUpsideDown` on iPhone) from `supportedInterfaceOrientations`; when one screen truly needs another orientation, ask with `view.window?.windowScene?.requestGeometryUpdate(UIWindowScene.GeometryPreferences.iOS(interfaceOrientations: .landscape))` (iOS 16+) and call `setNeedsUpdateOfSupportedInterfaceOrientations()` after changing the mask.

### LAYOUT-06 · Left and right hard-coded instead of leading and trailing

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:right-to-left#text-alignment/adjust-text-alignment-to-match-the` · `hig:right-to-left#text-alignment/use-a-consistent-alignment-for-all` · `hig:right-to-left#controls/flip-controls-that-show-progress-from` · `hig:right-to-left#images/reverse-the-positions-of-images-when` · `hig:layout#visual-hierarchy/order-content-by-relative-importance`
- **Apple asks:** Let the interface mirror for Arabic, Hebrew and other right-to-left languages: align text and place views by leading and trailing so they follow the reading direction, align every item in a list the same way, and let progress controls and ordered rows of images run from the trailing side.
- **Find in code:** `\.textAlignment *= *\.(?:left|right)\b` · `\.(?:left|right)Anchor\b` · `semanticContentAttribute *= *\.force(?:LeftToRight|RightToLeft)` · `\\\.layoutDirection, *\.(?:leftToRight|rightToLeft)\)` · `contentHorizontalAlignment *= *\.(?:left|right)\b` · `NSTextAlignment\.(?:left|right)\b` · `\.alignment *= *\.(?:left|right)\b`
- **Confirm:** Keep matches on text and layout that should mirror. A forced direction is right for content that is directional in itself, such as a media timeline, a phone number or a code editor.
- **Find in app:** Run with the scheme's App Language set to Right-to-Left Pseudolanguage: labels, rows, stacks and insets mirror, custom progress bars and sliders fill from the right, ordered image rows reverse, and nothing stays pinned to the left.
- **Fix (SwiftUI):** Use `.leading` and `.trailing` alignments and edges (the default), and remove `.environment(\.layoutDirection, .leftToRight)` except around directional content.
- **Fix (UIKit):** `label.textAlignment = .natural`, `leadingAnchor` and `trailingAnchor`, `NSDirectionalEdgeInsets`, `button.contentHorizontalAlignment = .leading`.
- **Fix (AppKit):** `textField.alignment = .natural`, with `leadingAnchor` and `trailingAnchor` constraints.

### LAYOUT-07 · Back, next and progress symbols don't flip for right-to-left

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:right-to-left#controls/flip-controls-that-help-people-navigate` · `hig:right-to-left#interface-icons/flip-an-interface-icon-that-shows` · `hig:right-to-left#controls/preserve-the-direction-of-a-control` · `hig:right-to-left#images/avoid-flipping-images-like-photographs-illustrations` · `hig:right-to-left#interface-icons/dont-flip-logos-or-universal-signs` · `hig:right-to-left#interface-icons/flip-interface-icons-that-represent-text` · `hig:right-to-left#interface-icons/in-general-avoid-flipping-interface-icons`
- **Apple asks:** In right-to-left languages a back control points right and next points left, as do icons that show forward or backward motion or represent lines of text. Arrows that mean a real direction, photos, artwork, logos, universal marks and icons of real-world objects keep their orientation.
- **Find in code:** `(?:systemName|systemImage): *"(?:[a-z]+\.)*(?:chevron|arrow|arrowshape|arrowtriangle)(?:\.[a-z]+)*\.(?:left|right)\b` · `\.flipsForRightToLeftLayoutDirection\(true\)`
- **Confirm:** For a symbol: flip only if it means back or forward, previous or next, or progress through an ordered sequence; leave it if it points at a real place on screen or a physical direction. For a flipped image: it must be a directional glyph, never a photo, illustration or logo.
- **Find in app:** With the Right-to-Left Pseudolanguage, back buttons, disclosure chevrons and next or previous arrows point the other way, while photos and logos stay as they are.
- **Fix (SwiftUI):** `Image(systemName: "chevron.backward")`, `"chevron.forward"`, `"arrow.backward"`, `"arrow.forward"`, `"arrow.uturn.backward"`; for a custom directional asset, `.flipsForRightToLeftLayoutDirection(true)` on that image only.
- **Fix (UIKit):** `UIImage(systemName: "chevron.backward")`; for custom assets, `image.imageFlippedForRightToLeftLayoutDirection()` or set the asset's Direction in the asset catalog.

### LAYOUT-08 · Layout doesn't make room for larger text

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, watchOS
- **Enforces:** `hig:layout#adaptability/be-prepared-for-text-size-changes` · `hig:layout#adaptability/preview-your-app-on-multiple-devices`
- **Apple asks:** When people raise the text size, rows and containers grow, single-line rows may wrap, and side-by-side views may stack, so no text is cropped or overlaps; test the largest and smallest sizes.
- **Find in code:** `\.rowHeight *= *\d+(?:\.\d+)?\s*;?\s*$` · `func tableView\(_ [^)]*heightForRowAt` · `\.dynamicTypeSize\((?:[^)]*\.\.\.)?\s*(?:DynamicTypeSize|\()?\.(?:xSmall|small|medium|large|xLarge|xxLarge|xxxLarge)\b(?!\s*\.\.\.)` · `\.presentationDetents\(\s*\[[^\]]*\.height\(\s*\d+` · `(?s)\bText\((?:[^\n]*\n[ \t]*(?=\.))*[^\n]*?\.frame\(\s*height:\s*\d+(?:\.\d+)?\s*\)` · `\.dynamicTypeSize\([^)]*\.\.[.<]\s*(DynamicTypeSize)?\.?(xSmall|small|medium|large|xLarge|xxLarge|xxxLarge|accessibility1)\b` · `maximumContentSizeCategory\s*=`
- **Confirm:** A fixed row height is fine only if the row never holds text (an `NSTableView` on the Mac is out of scope here). `heightForRowAt` should return `UITableView.automaticDimension` for text rows. A fixed `.frame(height:)` on a `Text`, or a sheet detent of fixed height, crops text that grows. A Dynamic Type cap (`.dynamicTypeSize` with a fixed size or a range that stops short of the accessibility sizes, `maximumContentSizeCategory`) needs a reason: secondary chrome that offers the large content viewer, a widget, or a fixed game HUD. On content it's a finding.
- **Find in app:** At the largest accessibility text size (Xcode's Environment Overrides, or Settings > Accessibility > Display & Text Size > Larger Text), text is never clipped or overlapping, rows grow, and label-value pairs stack.
- **Fix (SwiftUI):** Remove fixed heights from text containers and prefer `.presentationDetents([.medium, .large])` to a fixed-height detent; switch stacks with `@Environment(\.dynamicTypeSize) private var typeSize` and `typeSize.isAccessibilitySize ? AnyLayout(VStackLayout(alignment: .leading)) : AnyLayout(HStackLayout())`; give capped chrome `.accessibilityShowsLargeContentViewer()`.
- **Fix (UIKit):** `tableView.rowHeight = UITableView.automaticDimension`, labels with `numberOfLines = 0` and `adjustsFontForContentSizeCategory = true`, and `stackView.axis = .vertical` when `traitCollection.preferredContentSizeCategory.isAccessibilityCategory`; give capped chrome a `UILargeContentViewerInteraction`.

### LAYOUT-09 · Scroll view nested in a scroll view on the same axis

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:scroll-views#best-practices/avoid-putting-a-scroll-view-inside` · `hig:scroll-views#best-practices/support-default-scrolling-gestures-and-keyboard`
- **Apple asks:** Don't put a scroll view inside another that scrolls the same way, because it becomes hard to control; a horizontal row inside a vertical page (or the reverse) is fine.
- **Find in code:** `\.scrollDisabled\(\s*true\s*\)` · `\.isScrollEnabled *= *false`
- **Confirm:** Disabling scrolling is the usual workaround for a `List` or table placed inside a `ScrollView` on the same axis. Keep the match if the disabled view sits in a same-axis scroll view; also look for a `List` or `Form` inside a vertical `ScrollView`.
- **Find in app:** Inside a scrolling screen, a region scrolls on its own in the same direction, has its own indicator, or is cut off.
- **Fix (SwiftUI):** Use one container: all sections in a single `List` with `Section`s, or `ScrollView { LazyVStack { … } }`; keep inner carousels as `ScrollView(.horizontal)`.
- **Fix (UIKit):** One `UICollectionView` with a compositional layout, using `orthogonalScrollingBehavior` for horizontal rows, instead of a table inside a scroll view.

### LAYOUT-10 · Grid with a fixed column count

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:designing-for-iphone-duo#dynamic-layouts-reserved-regions-inner-display/adapt-your-layout-when-the-device` · `hig:designing-for-iphone-duo#reserved-regions/the-folding-region` · `hig:designing-for-iphone-duo#partially-folded/avoid-extreme-layout-changes-as-people` · `hig:layout#size-classes/consider-all-possible-combinations-of-size`
- **Apple asks:** Let the number of columns follow the available width; on iPhone Duo prefer an even number so the grid divides cleanly at the fold, and adjust gently as the device folds instead of rearranging everything.
- **Find in code:** `Array\(repeating: *GridItem\(` · `GridItem\(\.fixed\(` · `\.itemSize *= *CGSize\(width: *\d`
- **Confirm:** A fixed count is fine when the grid's width is fixed too (a keypad, a calendar month). Keep grids that span the screen or window.
- **Find in app:** Resize an iPad window and step through iPhone Duo poses in Device Hub: the column count never changes while cells stretch or squash, or an odd middle column straddles the fold.
- **Fix (SwiftUI):** `LazyVGrid(columns: [GridItem(.adaptive(minimum: 160), spacing: 16)])`; for custom content that must avoid the fold, read `proxy.reservedRegions(kind: .division)` inside a `GeometryReader` behind `if #available(iOS 27.1, macOS 27.1, *)`.
- **Fix (UIKit):** `UICollectionViewCompositionalLayout { _, environment in … }` that derives the column count from `environment.container.effectiveContentSize.width`.
- **Since:** iOS 27.1 · macOS 27.1 (only for the fold-aware reserved-region part)

### LAYOUT-11 · Arrangement view wraps navigation or sits inside another container

- **Severity:** Medium
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:designing-for-iphone-duo#overlay-arrangement/keep-navigation-outside-of-arrangement-views` · `hig:designing-for-iphone-duo#overlay-arrangement/consider-an-arrangement-view-when-your`
- **Apple asks:** Use an arrangement view where a layout is already two views side by side, stacked or layered, and keep navigation containers such as split views and tab views outside it, because it lays out content but doesn't navigate.
- **Find in code:** `\bArrangementView\s*(?:\{|\()` · `UIArrangementViewController\(`
- **Confirm:** The arrangement view's primary and secondary views contain no `NavigationStack`, `NavigationSplitView` or `TabView`, and the arrangement view isn't inside a `ScrollView`, grid or split view.
- **Find in app:** On iPhone Duo in Device Hub, fold and unfold: both views stay usable, and navigation (back, tabs, sidebar) behaves the same as on other iPhones.
- **Fix (SwiftUI):** Put the arrangement inside the navigation, not around it, behind `if #available(iOS 27.1, *)` with an `HStack` or `ZStack` fallback:

      NavigationStack {
          if #available(iOS 27.1, *) {
              ArrangementView { PlayerControls() } secondary: { VideoPlayerView() }
                  .arrangementViewStyle(.overlay)
          } else {
              ZStack(alignment: .bottom) { VideoPlayerView(); PlayerControls() }
          }
      }

- **Fix (UIKit):** Make `UIArrangementViewController` a child of the navigation or split view controller's content, never their parent.
- **Since:** iOS 27.1

### LAYOUT-12 · The status bar stays visible except during full-screen media

- **Severity:** Medium
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:status-bars#best-practices/avoid-permanently-hiding-the-status-bar` · `hig:status-bars#best-practices/consider-temporarily-hiding-the-status-bar`
- **Apple asks:** Don't hide the status bar for good: without it, people have to leave the app to see the time or whether they're connected. Hide it only for a while, such as when someone views photos or video full screen, and let a simple, discoverable gesture like a single tap bring it back.
- **Find in code:** `\bprefersStatusBarHidden\s*:\s*Bool\s*\{\s*(?:return\s+)?true\s*\}` · `\.statusBarHidden\(\s*(?:true\s*)?\)` · `\.statusBar\(\s*hidden:\s*true\s*\)`
- **Find in plist:** `(?s)<key>UIStatusBarHidden</key>\s*(?:<true/>|YES\b)`
- **Confirm:** The status bar is hidden on an ordinary screen or for the whole app. The Info.plist key (or its `INFOPLIST_KEY_UIStatusBarHidden` build setting, which the scan shows as the same key) hides it at launch, and everywhere when view controller-based appearance is turned off. Hiding it is fine while full-screen photos, video, a camera or a game is showing, as long as a tap brings it back.
- **Find in app:** Open each main screen on iPhone: the time, signal and battery are visible. In a full-screen viewer, a single tap shows the status bar again.
- **Fix (SwiftUI):** hide it only in the immersive viewer, driven by state the viewer already toggles on tap: `PhotoViewer(photo).statusBarHidden(isImmersive)`, with `.accessibilityAction(named: "Show Controls") { isImmersive = false }` so VoiceOver can bring it back; remove `.statusBarHidden()` from ordinary screens.
- **Fix (UIKit):** `override var prefersStatusBarHidden: Bool { isImmersive }`, calling `setNeedsStatusBarAppearanceUpdate()` when `isImmersive` changes; delete `UIStatusBarHidden` from Info.plist (or the build setting).
