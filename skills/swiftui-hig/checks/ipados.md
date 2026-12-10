# iPadOS

What an iPad app needs beyond the iPhone layout: resizable windows and multitasking, the
sidebar-adaptable tab bar, pointer effects, keyboard shortcuts and focus, and Apple Pencil and Scribble.
Draws on `designing-for-ipados`, `multitasking`, `windows`, and the iPadOS parts of `pointing-devices`,
`keyboards`, `focus-and-selection` and `apple-pencil-and-scribble`. General layout adaptivity is in
`layout.md`; the Mac menu bar and windows are in `macos.md`.

### IPAD-01 · App opts out of multitasking or blocks small windows

- **Severity:** High
- **Platforms:** iPadOS
- **Enforces:** `hig:windows#best-practices/make-sure-that-your-windows-adapt` · `hig:split-views#ipados/account-for-narrow-compact-and-intermediate` · `hig:search-fields#ipados-macos/account-for-window-resizing-with-the` · `hig:layout#adaptability/design-a-layout-that-adapts-gracefully` · `asrg:2.4.1`
- **Apple asks:** People expect every iPad app to work in resizable windows beside other apps, so design for narrow, intermediate and wide windows, keep split view panes navigable at each width, and keep search where it's useful when the window turns compact. App Review asks that iPhone apps run on iPad wherever possible.
- **Find in plist:** `<key>UIRequiresFullScreen</key>`
- **Find in code:** `sizeRestrictions\?\.minimumSize *= *CGSize\(width: *(?:[6-9]\d\d|\d{4,})`
- **Confirm:** The plist value is true (the scan also reads the `INFOPLIST_KEY_UIRequiresFullScreen` build setting in `project.pbxproj`, shown as the same key), or the window's minimum size rules out compact widths. Also check that `UISupportedInterfaceOrientations~ipad` lists all four orientations.
- **Find in app:** In windowed mode, drag the window to its smallest and largest sizes and tile it beside another app: layout adapts, nothing clips, the split view collapses to a stack, and search stays reachable.
- **Fix (SwiftUI):** Remove `UIRequiresFullScreen`, support all iPad orientations, and build layout from size classes (LAYOUT-01 to LAYOUT-04); `NavigationSplitView` collapses to a stack at compact width on its own.
- **Fix (UIKit):** Remove the key, keep `windowScene.sizeRestrictions?.minimumSize` small or unset, and give `UISplitViewController` a compact column with `setViewController(_:for: .compact)`.

### IPAD-02 · iPad navigation doesn't use the sidebar-adaptable tab bar

- **Severity:** Medium
- **Platforms:** iPadOS
- **Enforces:** `hig:tab-bars#sidebar/prefer-a-tab-bar-for-navigation` · `hig:tab-bars#sidebar/let-people-customize-the-tab-bar` · `hig:sidebars#ios-ipados/consider-using-a-tab-bar-first` · `hig:sidebars#best-practices/when-possible-let-people-customize-the` · `hig:toolbars#ipados/consider-combining-a-toolbar-with-a`
- **Apple asks:** On iPad, prefer the tab bar at the top, with the option to turn it into a sidebar when the app has more places to go, and let people choose which sections appear in it; use a sidebar-only split view when the app is organized around a sidebar.
- **Find in code:** `\.tabViewStyle\(\.tabBarOnly\)`
- **Confirm:** An explicit tab-bar-only style needs a reason. Also read each navigation `TabView` (and `UITabBarController`): without `.tabViewStyle(.sidebarAdaptable)` (or `mode = .tabSidebar`), an app with more than about five sections or with collections people would pin is a finding; a few-section app is fine with the default, and page-style tab views aren't navigation.
- **Find in app:** On iPad, the tab bar offers a sidebar button, the sidebar lists the extra sections, and people can add and remove tabs.
- **Fix (SwiftUI):** Adopt the adaptable style and customization (iOS 18):

      @AppStorage("tabCustomization") private var customization: TabViewCustomization

      TabView {
          Tab("Home", systemImage: "house") { HomeView() }
              .customizationID("home")
          TabSection("Collections") {
              Tab("Favorites", systemImage: "star") { FavoritesView() }
                  .customizationID("favorites")
          }
      }
      .tabViewStyle(.sidebarAdaptable)
      .tabViewCustomization($customization)

- **Fix (UIKit):** Build `tabBarController.tabs` from `UITab` and `UITabGroup`, set `tabBarController.mode = .tabSidebar` and `tabBarController.customizationIdentifier = "MainTabs"` (iOS 18).

### IPAD-03 · Custom tappable views ignore the pointer

- **Severity:** Medium
- **Platforms:** iPadOS
- **Enforces:** `hig:pointing-devices#customizing-pointers/prefer-system-provided-pointer-effects-for` · `hig:pointing-devices#standard-pointers-and-effects/when-possible-support-the-system-provided` · `hig:pointing-devices#standard-pointers-and-effects/add-padding-around-interactive-elements-to` · `hig:pointing-devices#standard-pointers-and-effects/create-contiguous-hit-regions-for-custom`
- **Apple asks:** Custom elements that behave like buttons get the system pointer effects (highlight for controls grouped in a container, lift for a standalone control or small opaque element, hover for large ones) and comfortable hit regions, roughly 12 pt beyond a bezeled element and 24 pt beyond an unbezeled one, with no gaps between adjacent bar buttons.
- **Find in code:** `\.hoverEffectDisabled\(\s*(?:true\s*)?\)`
- **Confirm:** Custom elements that act like buttons mostly turn up in A11Y-03's tap-gesture matches; read those for the pointer as well. This check's own match is `.hoverEffectDisabled()` on something people can tap. The element acts like a button or link: prefer making it a `Button`; otherwise add a hover effect and content shape. Gestures on canvases, maps or media need no pointer effect.
- **Find in app:** With a trackpad or mouse (the Simulator can capture the pointer), move over every custom tappable element: it highlights or lifts like system buttons, and moving between neighboring bar buttons doesn't flicker.
- **Fix (SwiftUI):** Turn it into `Button { open(item) } label: { CardView(item) }.buttonStyle(.plain)`, and give the label `.contentShape(.hoverEffect, RoundedRectangle(cornerRadius: 12))` with `.hoverEffect(.lift)` (`.highlight` for a control inside a group); wrap the hover modifiers in `#if os(iOS)` in code shared with macOS.
- **Fix (UIKit):** `button.isPointerInteractionEnabled = true`; for a custom view, `view.addInteraction(UIPointerInteraction(delegate: self))` and return `UIPointerStyle(effect: .lift(UITargetedPreview(view: view)))` from `pointerInteraction(_:styleFor:)`.

### IPAD-04 · iPad menu bar commands are also in the interface, and Settings opens the Settings app

- **Severity:** Medium
- **Platforms:** iPadOS
- **Enforces:** `hig:the-menu-bar#ipados/because-the-menu-bar-is-often` · `hig:the-menu-bar#ipados/reserve-the-yourappname-settings-menu-item` · `hig:the-menu-bar#ipados/for-apps-with-tab-style-navigation` · `hig:the-menu-bar#ipados/consider-grouping-menu-items-into-submenus`
- **Apple asks:** The iPad menu bar stays hidden until people reveal it, and often for good in a full-screen app, so every command in it also needs a place in the app's own interface, especially dynamic items, which need a hardware keyboard; don't make the menu bar a drawer for features that fit nowhere else. Keep the app menu's Settings item for opening the app's page in the Settings app, with the app's own preferences as a separate item beneath it. Apps with tabs can list each tab in the View menu, ideally with shortcuts, and long menus can fold related items into submenus, since iPad menu rows are taller than the Mac's.
- **Find in code:** `CommandGroup\(replacing:\s*\.appSettings\)` · `override func buildMenu\(with builder:` · `\b(?:replace|remove)\w*\((?:menu|ofMenu):\s*\.preferences\b`
- **Confirm:** In code that runs on iPad: the app menu's Settings item isn't replaced by the app's own preferences; each command added in `buildMenu(with:)` or `.commands` can also be reached from a button, toolbar item or context menu; an Option-alternate item has a visible equivalent. Keyboard shortcuts themselves are MAC-04's.
- **Find in app:** On iPad with a hardware keyboard or trackpad, reveal the menu bar (pointer to the top edge, or swipe down from it): the app menu's Settings opens the app's page in the Settings app, every command there also exists in the app's interface, and the View menu lists the tabs. Then use the app full screen without a keyboard: nothing is out of reach.
- **Fix (SwiftUI):** keep the system Settings item, add your own beneath it, and list tabs in the View menu:

      .commands {
          CommandGroup(after: .appSettings) {
              Button("App Preferences…") { showPreferences = true }
          }
          CommandGroup(before: .sidebar) {
              Button("Library") { selectedTab = .library }.keyboardShortcut("1")
              Button("Search") { selectedTab = .search }.keyboardShortcut("2")
          }
      }

- **Fix (UIKit):** in `buildMenu(with:)`, leave `.preferences` alone and add `builder.insertSibling(UIMenu(options: .displayInline, children: [preferencesCommand]), afterMenu: .preferences)`; list tabs with `builder.insertChild(UIMenu(options: .displayInline, children: tabCommands), atStartOfMenu: .view)`, each a `UIKeyCommand(title: "Library", action: #selector(showLibrary), input: "1", modifierFlags: .command)`.

### IPAD-05 · Focus effects removed, or focus moved without input

- **Severity:** Medium
- **Platforms:** iPadOS, macOS
- **Enforces:** `hig:focus-and-selection#best-practices/rely-on-system-provided-focus-effects` · `hig:focus-and-selection#best-practices/avoid-changing-focus-without-peoples-interaction` · `hig:focus-and-selection#best-practices/be-consistent-with-the-platform-as` · `hig:focus-and-selection#ipados/ensure-that-focus-moves-through-your` · `hig:keyboards#best-practices/support-full-keyboard-access-when-possible` · `hig:search-fields#ipados-macos/in-a-search-field-in-a`
- **Apple asks:** Keep the system focus ring and highlight, make content (list items, text and search fields) focusable but not controls such as buttons and toggles, which Full Keyboard Access already reaches, let focus move through custom views in reading order, and don't move focus on your own; on iPad with only the on-screen keyboard, leave a search field unfocused.
- **Find in code:** `\.focusEffectDisabled\(` · `\.focusable\(\s*(?:true)?\s*\)` · `focusEffect *= *nil` · `\.onAppear *\{.*\b\w*[Ff]ocus\w* *= *(?:true|\.)`
- **Confirm:** `.focusable()` on a `Button` or `Toggle` is redundant; on a custom content view that reacts to keys it's fine. Focusing a field on appear is fine on Mac or with a hardware keyboard in a dedicated search area, not on iPad with only the virtual keyboard.
- **Find in app:** With a hardware keyboard, Tab moves between the sidebar, the list and fields with the system ring or highlight, arrow keys move within a list, and nothing grabs focus or raises the keyboard by itself.
- **Fix (SwiftUI):** Remove `.focusEffectDisabled()` and extra `.focusable()`, and set `@FocusState` only in response to an action (for example, focus the new row's field after Add).
- **Fix (UIKit):** Keep the default `focusEffect` (use `UIFocusHaloEffect` only to refine its shape), group custom views with `focusGroupIdentifier`, and set `focusGroupPriority = .prioritized` on the group's main item.

### IPAD-06 · Apple Pencil double tap, squeeze or hover ignores settings or acts on content

- **Severity:** Medium
- **Platforms:** iPadOS
- **Enforces:** `hig:apple-pencil-and-scribble#double-tap/respect-peoples-settings-for-the-double` · `hig:apple-pencil-and-scribble#double-tap/avoid-using-the-double-tap-gesture` · `hig:apple-pencil-and-scribble#squeeze/define-squeeze-actions-that-are-nondestructive` · `hig:apple-pencil-and-scribble#squeeze/treat-squeeze-as-a-single-quick` · `hig:apple-pencil-and-scribble#hover/avoid-using-hover-to-initiate-an`
- **Apple asks:** Follow the double-tap and squeeze actions people chose in Settings, including doing nothing; use these gestures for quick, easy-to-undo mode changes, never edits or deletions; treat squeeze as one discrete action; and use hover only to preview, never to start an action.
- **Find in code:** `\.onPencilDoubleTap\b` · `\.onPencilSqueeze\b` · `func pencilInteraction(?:DidTap\(|\(_ [^)]*didReceive(?:Tap|Squeeze))` · `UIHoverGestureRecognizer\(` · `\.onContinuousHover\b`
- **Confirm:** The handler reads `preferredPencilDoubleTapAction` or `preferredPencilSqueezeAction` (SwiftUI) or `UIPencilInteraction.preferredTapAction` or `preferredSqueezeAction` (UIKit), returns on `.ignore`, and never deletes, clears or commits content. A hover handler only changes a preview or highlight.
- **Find in app:** With Apple Pencil, set double tap (and squeeze on Pencil Pro) to each option in Settings: the app follows it, and hovering never changes the document.
- **Fix (SwiftUI):** Read the preference inside the gesture (iOS 17.5+):

      @Environment(\.preferredPencilDoubleTapAction) private var doubleTapAction

      DrawingCanvas()
          .onPencilDoubleTap { _ in
              switch doubleTapAction {
              case .ignore: return
              case .switchEraser: toggleEraser()
              case .switchPrevious: switchToPreviousTool()
              case .showColorPalette: toggleColorPalette()
              default: break
              }
          }

- **Fix (UIKit):** In `pencilInteraction(_:didReceiveTap:)`, `switch UIPencilInteraction.preferredTapAction` the same way, returning on `.ignore`.

### IPAD-07 · Scribble blocked in a text entry area

- **Severity:** Medium
- **Platforms:** iPadOS
- **Enforces:** `hig:apple-pencil-and-scribble#scribble/make-text-entry-feel-fluid-and` · `hig:apple-pencil-and-scribble#scribble/make-scribble-available-everywhere-people-might` · `hig:apple-pencil-and-scribble#scribble/while-people-are-writing-in-a` · `hig:apple-pencil-and-scribble#scribble/avoid-distracting-people-while-they-write`
- **Apple asks:** Scribble works in standard text views automatically, so don't turn it off or make people tap a custom field before writing, keep a field still and free of autocompletion while people write, and offer it wherever writing feels natural, such as the empty space below a list.
- **Find in code:** `func scribbleInteraction\(_ [^)]*shouldBeginAt` · `UIScribbleInteraction\(delegate:` · `^(?!.*UITextInput)[^:{]*\b(?:class|struct|enum|extension|actor)\s+\w+[^:{]*:[^{]*\bUIKeyInput\b`
- **Confirm:** `shouldBeginAt` returns false only over areas that aren't text, such as a drawing canvas. A custom view that adopts only `UIKeyInput` (not `UITextInput`) gets no Scribble.
- **Find in app:** Write with Apple Pencil in every field, the search field and the blank area where new items go: text appears without tapping first, and the field doesn't move while you write.
- **Fix (SwiftUI):** Use `TextField`, `TextEditor` and `.searchable`, which support Scribble, instead of fake fields built from `Text` and a tap gesture.
- **Fix (UIKit):** Base custom editors on `UITextView` or adopt `UITextInput`; to write into blank space, add `UIIndirectScribbleInteraction(delegate: self)`.

### IPAD-08 · Switching away loses activity, audio position or unfinished work

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:multitasking#best-practices/pause-activities-that-require-peoples-attention` · `hig:multitasking#best-practices/respond-smoothly-to-audio-interruptions` · `hig:multitasking#best-practices/finish-user-initiated-tasks-in-the` · `hig:going-full-screen#best-practices/after-people-switch-away-from-your`
- **Apple asks:** People can switch apps at any moment, so pause games, playback and other activity that needs their attention and let them pick up where they left off; pause or lower audio during interruptions and resume as appropriate; and finish tasks they started, such as downloads or exports, in the background.
- **Confirm:** In code, an app that calls `AVAudioSession.sharedInstance().setCategory` also observes `AVAudioSession.interruptionNotification`. Games and timed activities react to `scenePhase` (or `sceneWillResignActive(_:)`), and long work people start runs inside `beginBackgroundTask` or a background `URLSession`.
- **Find in app:** Mid-game or mid-video, switch to another app and back: it's paused at the same point. Start a download or export, then switch away: it finishes. Start a call or Siri during playback: audio pauses and resumes as expected.
- **Fix (SwiftUI):** `@Environment(\.scenePhase) private var scenePhase` with `.onChange(of: scenePhase) { _, phase in if phase != .active { game.pause() } }`.
- **Fix (UIKit):** Observe `AVAudioSession.interruptionNotification` (pause on `.began`, resume on `.ended` when the options include `.shouldResume`), wrap user-started work in `UIApplication.shared.beginBackgroundTask(withName:expirationHandler:)` and `endBackgroundTask(_:)`, and download with `URLSessionConfiguration.background(withIdentifier:)`.
