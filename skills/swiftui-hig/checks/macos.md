# macOS

What makes a Mac app feel at home: commands in the menu bar with standard shortcuts, a Settings window,
resizable system windows, toolbars, pointer and touch behavior, full screen, menu bar extras and panels.
Draws on designing-for-macos, the-menu-bar, settings, windows, toolbars, sidebars, keyboards,
pointing-devices, going-full-screen, dock-menus and panels. Fixes target SwiftUI on macOS 15, with
AppKit where SwiftUI has no equivalent.

Several patterns (bordered symbols, key handlers, bottom insets) also appear in iOS code. In a
multiplatform project, confirm the match is compiled for macOS before reporting it here.

### MAC-01 · Settings live in a Settings scene, opened from the app menu with Command-Comma

- **Severity:** High
- **Platforms:** macOS
- **Enforces:** `hig:settings#macos/include-a-settings-item-in-the` · `hig:settings#best-practices/make-settings-available-in-ways-people` · `hig:settings#macos/dim-a-settings-windows-minimize-and` · `hig:settings#macos/in-your-settings-window-use-a` · `hig:settings#macos/update-the-windows-title-to-reflect` · `hig:settings#macos/restore-the-most-recently-viewed-pane` · `asrg:2.5.1` · `asrg:2.5`
- **Apple asks:** Put Settings in the app menu (document-level options go in the File menu) and open it with Command-Comma, not from a toolbar button. The settings window dims its minimize and zoom buttons, has a fixed toolbar that always marks the current pane, titles itself after the visible pane (or App Name Settings for a single pane), and reopens on the pane used last.
- **Find in code:** `(?:Window|WindowGroup)\(\s*"(?:Settings|Preferences)"` · `"Preferences(?:…|\.\.\.)?"` · `Selector\(\("show(?:Preferences|Settings)Window:"\)\)`
- **Confirm:** The app builds its own settings window, labels it Preferences (the Mac has said Settings since macOS 13), or opens it through an undocumented selector (not a public API, and it stopped working in macOS 14) instead of the `Settings` scene, `SettingsLink` or `openSettings`. A gear button in the main window toolbar that opens settings is the same problem.
- **Find in app:** App menu › Settings… exists and Command-Comma opens it; the window's minimize and zoom buttons are dimmed; the title changes with the pane; closing on Accounts and reopening shows Accounts.
- **Fix (SwiftUI):** A `Settings` scene with tabbed panes and a remembered selection.

  ```swift
  enum SettingsPane: String { case general, accounts }

  struct SettingsView: View {
      @AppStorage("settingsPane") private var pane = SettingsPane.general
      var body: some View {
          TabView(selection: $pane) {
              Tab("General", systemImage: "gearshape", value: .general) { GeneralSettings() }
              Tab("Accounts", systemImage: "person.crop.circle", value: .accounts) { AccountSettings() }
          }
          .scenePadding()
          .frame(width: 480)
      }
  }

  // In the App body, next to WindowGroup
  Settings { SettingsView() }

  // Opening it from content, when really needed
  SettingsLink { Label("Settings…", systemImage: "gearshape") }
  ```

### MAC-02 · Every command is in the menu bar, including toolbar, context menu, Dock menu and key-handler actions

- **Severity:** High
- **Platforms:** macOS
- **Enforces:** `hig:toolbars#macos/make-every-toolbar-item-available-as` · `hig:the-menu-bar#app-specific-menus/provide-app-specific-menus-for-custom` · `hig:the-menu-bar#app-specific-menus/as-much-as-possible-reflect-your` · `hig:dock-menus#best-practices/make-custom-dock-menu-items-available` · `hig:the-menu-bar#menu-bar-extras/consider-exposing-app-specific-functionality-in` · `hig:the-menu-bar#menu-bar-extras/avoid-relying-on-the-presence-of` · `hig:the-menu-bar#dynamic-menu-items/avoid-making-a-dynamic-menu-item` · `hig:the-menu-bar#dynamic-menu-items/require-only-a-single-modifier-key` · `hig:the-menu-bar#dynamic-menu-items/use-dynamic-menu-items-primarily-in`
- **Apple asks:** People look in the menu bar to learn what an app can do, so list every command there, even if it's also in a toolbar (which people can hide or customize), a context menu, the Dock menu or a menu bar extra. Menu bar commands get keyboard shortcuts and work with Full Keyboard Access. Order app menus to mirror the app's hierarchy. An Option-key alternate item is a shortcut to something people can also do another way, revealed by a single modifier and used mainly in menu bar menus.
- **Find in code:** `NSEvent\.addLocalMonitorForEvents\(matching:\s*\[?\s*\.keyDown` · `\.onKeyPress\(` · `func applicationDockMenu\(` · `override func keyDown\(with` · `\.isAlternate\s*=\s*true`
- **Confirm:** A key handler that triggers a command (not text entry, game input or arrow navigation in a custom view) belongs in a `CommandMenu` or `CommandGroup` item with `.keyboardShortcut`, so people can discover it. Each Dock menu item and toolbar item has a menu bar counterpart. An alternate item uses one modifier and its action is reachable without it.
- **Find in app:** For every toolbar button and context menu item, find the same command in a menu bar menu, with its shortcut shown.
- **Fix (SwiftUI):** Commands that act on the focused window's selection.

  ```swift
  extension FocusedValues { @Entry var selectedNote: Note? }

  struct NoteCommands: Commands {
      @FocusedValue(\.selectedNote) private var note
      var body: some Commands {
          CommandMenu("Note") {
              Button("Pin Note") { note?.togglePin() }
                  .keyboardShortcut("l", modifiers: [.command, .shift])
                  .disabled(note == nil)
          }
      }
  }
  // WindowGroup { ContentView() }.commands { NoteCommands() }
  // In ContentView: .focusedSceneValue(\.selectedNote, selectedNote)
  ```

### MAC-03 · Standard menus stay in place, items are disabled rather than hidden, and show/hide items track state

- **Severity:** High
- **Platforms:** macOS
- **Enforces:** `hig:the-menu-bar#best-practices/support-the-default-system-defined-menus` · `hig:the-menu-bar#best-practices/always-show-the-same-set-of` · `hig:the-menu-bar#view-menu/ensure-that-each-show-hide-item` · `hig:the-menu-bar#view-menu/provide-a-view-menu-even-if` · `hig:the-menu-bar#window-menu/provide-a-window-menu-even-if` · `hig:the-menu-bar#best-practices/prefer-short-one-word-menu-titles` · `hig:the-menu-bar#app-menu/display-the-about-menu-item-first`
- **Apple asks:** Keep the system menus and their order (app menu, File, Edit, Format, View, your menus, Window, Help). Keep the same items in a menu at all times and disable the ones that don't apply. Provide View and Window menus even in a single-window app, with show/hide titles that say what will happen (Show Sidebar when it's hidden). Prefer one-word menu titles, in title case if longer. About comes first in the app menu, alone in its group.
- **Find in code:** `CommandGroup\(replacing:\s*\.(?!newItem\b|saveItem\b|importExport\b|printItem\b|appSettings\b)\w+\)\s*\{\s*\}` · `\.commandsRemoved\(\)` · `"(?:Toggle|Show/Hide) (?:Sidebar|Toolbar|Inspector|Tab Bar)"` · `CommandMenu\(\s*"[^"]*\s[^"]*"\)` · `CommandGroup\(before:\s*\.appInfo\)`
- **Confirm:** An emptied group strips items people rely on (Undo, Copy and Paste, Minimize and Zoom, the window list, Hide, Help); removing New, Save or Print is fine in an app without documents. `.commandsRemoved()` belongs on secondary utility windows, not the main one. Items inside `.commands` wrapped in `if` should use `.disabled(...)` instead. A multi-word menu title is a candidate for one word. Nothing is inserted before About.
- **Find in app:** Open each menu with and without a selection: the set of items doesn't change, only their enabled state. View shows Show Sidebar or Hide Sidebar as appropriate; Window has Minimize and Zoom.
- **Fix (SwiftUI):** Add Apple's command sets rather than writing your own.

  ```swift
  WindowGroup { ContentView() }
      .commands {
          SidebarCommands()        // View › Show/Hide Sidebar, kept in sync
          ToolbarCommands()        // View › Show/Hide Toolbar, Customize Toolbar…
          InspectorCommands()      // View › Show/Hide Inspector
          TextEditingCommands()
          CommandGroup(after: .pasteboard) {
              Button("Duplicate") { duplicate() }.keyboardShortcut("d").disabled(note == nil)  // @FocusedValue, as in MAC-02
          }
      }
  ```

### MAC-04 · Standard keyboard shortcuts keep their meaning, and custom ones lead with Command

- **Severity:** High
- **Platforms:** macOS, iPadOS
- **Enforces:** `hig:keyboards#standard-keyboard-shortcuts/in-general-dont-repurpose-standard-keyboard` · `hig:keyboards#best-practices/respect-standard-keyboard-shortcuts` · `hig:the-menu-bar#best-practices/support-the-keyboard-shortcuts-defined-for` · `hig:keyboards#custom-keyboard-shortcuts/use-modifier-keys-in-ways-that` · `hig:keyboards#custom-keyboard-shortcuts/avoid-creating-a-new-shortcut-by` · `hig:keyboards#custom-keyboard-shortcuts/define-custom-keyboard-shortcuts-for-only`
- **Apple asks:** People expect Command-C, V, X, Z, A, Q, H, M, W, Comma and the other standard shortcuts to do the same thing in every app, so don't reassign them, and don't build an unrelated command by adding a modifier to a standard one (Shift-Command-Z is Redo). Give custom shortcuts only to frequent app-specific commands, with Command as the main modifier, Shift as a secondary one, Option sparingly and Control avoided.
- **Find in code:** `\.keyboardShortcut\("[acvxzqhmw,]"(?:\s*,\s*modifiers:\s*\[?\s*\.command\s*\]?)?\s*\)` · `\.keyboardShortcut\((?![^)]*\.command)[^)]*modifiers:[^)]*\.control\b` · `keyEquivalentModifierMask\s*=\s*\[?\s*\.control\s*\]?\s*$` · `UIKeyCommand\((?![^)]*\.command)[^)]*modifierFlags:[^)]*\.control\b`
- **Confirm:** A Command-letter shortcut from the standard set is attached to the standard action (Copy for C, Close for W). SwiftUI already provides most of these through the standard command groups, so redeclaring one usually means it now does something else. Control without Command clashes with system features; a `UIKeyCommand` built that way (iPad, Mac Catalyst) is the same problem.
- **Find in app:** Press Command-C, V, Z, W, Q, H, M and Comma in each window and check each does the standard thing; on iPad with a hardware keyboard, hold Command and read the shortcut list. Look through the menus for shortcuts that use Control.
- **Fix (SwiftUI):** Use an unclaimed Command shortcut for app commands, for example `.keyboardShortcut("k", modifiers: [.command, .shift])`, and let `TextEditingCommands()` and the default groups own the standard ones. Leave shortcut localization to the system.
- **Fix (UIKit):** return `UIKeyCommand(title: "New Folder", action: #selector(newFolder), input: "n", modifierFlags: [.command, .shift])` from `keyCommands`, or add it to the File menu in `buildMenu(with:)`.
- **Fix (AppKit):** Set `keyEquivalent` with `keyEquivalentModifierMask = [.command]` (adding `.shift` or `.option` as needed); keep the standard items in their standard menus.

### MAC-05 · Windows resize freely, with a sensible minimum and default size

- **Severity:** High
- **Platforms:** macOS
- **Enforces:** `hig:windows#best-practices/make-sure-that-your-windows-adapt` · `hig:sidebars#macos/consider-automatically-hiding-and-revealing-a` · `hig:going-full-screen#best-practices/support-full-screen-mode-when-it`
- **Apple asks:** Windows adapt fluidly to any size people choose, for multitasking and multiple windows. A sidebar can collapse on its own when the window gets narrow. Support full screen where it helps.
- **Find in code:** `(?s)\b(?:WindowGroup|Window)\b(?:(?!\bSettings\b|\bMenuBarExtra\b|\bWindowGroup\b|\bWindow\().){0,800}?\.windowResizability\(\.contentSize\)` · `styleMask:\s*\[(?![^\]]*\.(?:resizable|utilityWindow|hudWindow))[^\]]*\.titled[^\]]*\]` · `styleMask\.remove\(\.resizable\)` · `(?s)\bWindowGroup\b[^{\n]*\{(?:(?!\bWindowGroup\b|\bWindow\(|\bSettings\b).){0,400}?\.frame\(\s*width:\s*\d{3,4}(?:\.\d+)?\s*,\s*height:\s*\d{3,4}(?:\.\d+)?\s*\)`
- **Confirm:** The scan skips `.contentSize` on the Settings scene and on menu bar extras. On a main `WindowGroup` or `Window`, `.contentSize` resizability or a fixed `.frame(width:height:)` on the content locks the window's size; that suits small utility windows, not the main window. An AppKit window without `.resizable` can't be resized.
- **Find in app:** Drag each main window's edges from very small to the full screen: content reflows, a minimum size stops it before controls overlap, and the sidebar collapses rather than squeezing content.
- **Fix (SwiftUI):** Give the content a minimum and the scene a default.

  ```swift
  WindowGroup {
      ContentView()
          .frame(minWidth: 720, minHeight: 480)
  }
  .defaultSize(width: 1100, height: 720)
  .windowResizability(.contentMinSize)
  ```
- **Fix (AppKit):** Include `.resizable` and `.miniaturizable` in the style mask and set `window.contentMinSize = NSSize(width: 720, height: 480)`.

### MAC-06 · Windows keep the system frame and controls

- **Severity:** High
- **Platforms:** macOS
- **Enforces:** `hig:windows#best-practices/avoid-creating-custom-window-ui` · `hig:windows#macos-window-states/make-sure-custom-windows-use-the`
- **Apple asks:** Don't build custom window frames or controls or imitate the system's; a near miss makes the app feel broken. Custom windows still need the system appearance for key, main and inactive states.
- **Find in code:** `standardWindowButton\(\.\w+\)\??\.isHidden\s*=\s*true` · `titlebarAppearsTransparent\s*=\s*true` · `\.windowStyle\(\.hiddenTitleBar\)` · `styleMask\s*(?:=|:)\s*\[?\s*\.borderless`
- **Confirm:** Hidden or transparent title bars still show the close, minimize and zoom buttons in the standard place, and the window dims when inactive. A borderless window is limited to overlays and splash-free utilities, not document or main windows. Window titles are NAV-06's.
- **Find in app:** Click another app: the window's traffic lights turn gray and its chrome looks inactive.
- **Fix (SwiftUI):** Keep the standard style and style the content instead: `.navigationTitle(document.title)`, `.toolbar { ... }`, and for edge-to-edge content `.toolbarBackgroundVisibility(.hidden, for: .windowToolbar)` (macOS 15) rather than hiding the title bar and drawing your own buttons.

### MAC-07 · Window actions live in the toolbar with borderless symbols, never only in a bottom bar

- **Severity:** Medium
- **Platforms:** macOS
- **Enforces:** `hig:toolbars#actions/prefer-system-provided-symbols-without-borders` · `hig:toolbars#actions/make-sure-the-meaning-of-each` · `hig:toolbars#compact/in-ipados-and-macos-apps-consider` · `hig:windows#macos-window-states/avoid-putting-critical-information-or-actions` · `hig:sidebars#macos/avoid-putting-critical-information-or-actions` · `hig:toolbars#best-practices/choose-items-deliberately-to-avoid-overcrowding` · `hig:layout#macos/avoid-placing-controls-or-critical-information`
- **Apple asks:** Put the main window commands in the toolbar as plain system symbols (the toolbar supplies the container and hover states, so circled symbols aren't needed), make each item's meaning obvious, and let people customize the toolbar in apps used for long sessions. Avoid critical information or actions at the bottom of a window or sidebar, which people often push off screen.
- **Find in code:** `systemImage:\s*"(?:plus|minus|xmark|trash|gear|gearshape|arrow\.clockwise|info|ellipsis|square\.and\.arrow\.up)\.circle(?:\.fill)?"` · `Image\(systemName:\s*"(?:plus|minus|xmark|trash|gear|gearshape|arrow\.clockwise|info|ellipsis)\.circle(?:\.fill)?"\)` · `\.safeAreaInset\(edge:\s*\.bottom`
- **Confirm:** The circled symbol is in a toolbar item. The bottom inset holds only small status (item counts, sync state), while commands sit in the toolbar or menus. A row of buttons at the top of the content area is a toolbar in disguise.
- **Find in app:** Toolbar items are plain symbols with help tags on hover; Control-click the toolbar offers Customize Toolbar where the app has many commands; nothing essential sits at the window's bottom edge.
- **Fix (SwiftUI):** A customizable toolbar with plain symbols and help tags.

  ```swift
  .toolbar(id: "main") {
      ToolbarItem(id: "new", placement: .primaryAction) {
          Button("New Note", systemImage: "square.and.pencil") { newNote() }
              .help("New Note")
      }
      ToolbarItem(id: "share") {
          ShareLink(item: note.url)
      }
  }
  ```

### MAC-08 · Hover-only controls also work by right-click and touch, and the pointer uses system styles

- **Severity:** Medium
- **Platforms:** macOS
- **Enforces:** `hig:pointing-devices#touch-support-for-hidden-controls/make-essential-hidden-controls-available-in` · `hig:pointing-devices#touch-support-for-hidden-controls/reveal-a-hidden-control-when-someone` · `hig:pointing-devices#touch-support-for-hidden-controls/decide-which-hidden-controls-need-touch` · `hig:pointing-devices#best-practices/let-people-use-the-pointer-to` · `hig:pointing-devices#best-practices/provide-a-consistent-experience-in-your`
- **Apple asks:** Controls that appear only under the pointer need another route: put the essential ones in a context menu, and on a Mac with a touch display reveal them when people tap their area (keeping the selection), hiding them again afterwards. Let the pointer reveal controls that fade out. Input should behave the same whether people use a pointer, keyboard or touch.
- **Find in code:** `\.onHover\s*\{` · `NSCursor\.\w+\.(?:push|set)\(\)` · `addCursorRect\(`
- **Confirm:** Buttons shown only while `isHovering` is true are also in the row's `.contextMenu`, and a tap reveals them. Custom cursors use a standard shape for a standard meaning (pointing hand for links, I-beam for text, resize arrows for dividers).
- **Find in app:** Control-click a row whose buttons appear on hover: the same actions are in the menu. Hover over icon-only buttons: each shows a help tag.
- **Fix (SwiftUI):** Pair hover with a context menu and use pointer styles.

  ```swift
  Row(item)
      .onHover { isHovering = $0 }
      .overlay(alignment: .trailing) { if isHovering { RowActions(item) } }
      .contextMenu { RowActionsMenu(item) }

  Link("Release notes", destination: url).pointerStyle(.link)    // macOS 15
  Button("Pin", systemImage: "pin") { pin() }.help("Pin")
  ```

### MAC-09 · Full screen uses the system mode, entered and left only when people choose

- **Severity:** Medium
- **Platforms:** macOS
- **Enforces:** `hig:going-full-screen#macos/use-the-system-provided-full-screen` · `hig:going-full-screen#macos/always-let-people-choose-when-to` · `hig:going-full-screen#best-practices/if-necessary-adjust-your-layout-in` · `hig:going-full-screen#best-practices/except-in-games-let-people-reveal` · `hig:going-full-screen#best-practices/let-people-choose-when-to-exit` · `hig:going-full-screen#best-practices/prioritize-content-by-temporarily-hiding-toolbars`
- **Apple asks:** Use the system full-screen mode (which handles the camera housing), entered from the green button, View › Enter Full Screen or Control-Command-F, never automatically and never through a custom menu of window modes. Don't resize the window yourself to fill the screen; adjust the layout instead. Outside games, keep the Dock reachable, and don't leave full screen on your own. Toolbars may hide while content is the focus, as long as they come back on hover.
- **Find in code:** `setFrame\(\s*[\w.?!]*[Ss]creen[\w.?!]*?\.(?:frame|visibleFrame)\b` · `toggleFullScreen\(` · `presentationOptions\s*=.*\.(?:hideDock|hideMenuBar|disableProcessSwitching)` · `collectionBehavior.*\.fullScreenNone`
- **Confirm:** `toggleFullScreen` runs only from a person's action, not on launch or when a video ends. A window sized to the screen's frame imitates full screen. Hiding the Dock is for games only. A main window marked `.fullScreenNone` gives up full screen without a reason.
- **Find in app:** Launch the app: it opens windowed. Enter full screen with the green button: content adapts, the Dock appears at the bottom edge, and nothing exits full screen by itself.
- **Fix (SwiftUI):** Let `WindowGroup` provide full screen, adapt the layout, and hide the toolbar only on demand: `.windowToolbarFullScreenVisibility(.onHover)` (macOS 15).
- **Fix (AppKit):** Keep `.fullScreenPrimary` in `collectionBehavior`; call `window.toggleFullScreen(nil)` only from a menu or button action.

### MAC-10 · A menu bar extra uses a symbol, opens a menu, and appears only if people turn it on

- **Severity:** Medium
- **Platforms:** macOS
- **Enforces:** `hig:the-menu-bar#menu-bar-extras/display-a-menu-not-a-popover` · `hig:the-menu-bar#menu-bar-extras/let-people-not-your-app-decide` · `hig:the-menu-bar#menu-bar-extras/consider-using-a-symbol-to-represent`
- **Apple asks:** Represent the extra with a template symbol or icon that adapts to light and dark menu bars, show a menu when it's clicked unless the feature is too complex for one, and let people decide whether it appears, usually with a setting (offered during setup if you like).
- **Find in code:** `\.menuBarExtraStyle\(\.window\)` · `MenuBarExtra\((?!.*isInserted:)` · `NSStatusBar\.system\.statusItem\(`
- **Confirm:** A window-style extra holds something a menu can't (a mini player, a search field with results). `isInserted:` is bound to a setting the person controls. An AppKit status item uses a template image and a menu.
- **Find in app:** Fresh install: no menu bar icon until you enable it in Settings (or setup). Click it: a menu opens. Switch to a dark menu bar: the icon adapts.
- **Fix (SwiftUI):** Bind insertion to a setting and use the menu style.

  ```swift
  @AppStorage("showMenuBarExtra") private var showMenuBarExtra = false

  MenuBarExtra("Timers", systemImage: "timer", isInserted: $showMenuBarExtra) {
      TimerMenu()
  }
  .menuBarExtraStyle(.menu)

  // In SettingsView
  Toggle("Show in Menu Bar", isOn: $showMenuBarExtra)
  ```

### MAC-11 · Inspectors and panels follow panel behavior

- **Severity:** Low
- **Platforms:** macOS
- **Enforces:** `hig:panels#best-practices/consider-using-a-panel-to-present` · `hig:panels#best-practices/in-general-avoid-making-a-panels` · `hig:panels#best-practices/show-and-hide-panels-appropriately` · `hig:panels#best-practices/avoid-including-panels-in-the-window` · `hig:panels#best-practices/write-a-brief-title-that-describes` · `hig:panels#hud-style-panels/prefer-standard-panels` · `hig:panels#best-practices/refer-to-panels-by-title-in` · `hig:the-menu-bar#window-menu/consider-including-menu-items-for-showing`
- **Apple asks:** Present an inspector, which follows the current selection, in a panel or a split view pane. Panels have a short noun title (Inspector), usually no minimize button, hide when the app is inactive and return when it's active, and stay out of the Window menu's window list, though Show and Hide items for them can go in that menu. Menus name a panel by its title (Show Inspector, not Show Inspector Panel). Use the dark HUD style only in media apps or where a standard panel would hide essential content.
- **Find in code:** `NSPanel\(` · `\.hudWindow` · `"(?:Show|Hide) [^"]*\b[Pp]anel"`
- **Confirm:** The panel's style mask has no `.miniaturizable`, `hidesOnDeactivate` stays true, `isExcludedFromWindowsMenu` is true, the title is a noun, and a HUD appears only over media. An inspector for the selection in one window is usually better as a SwiftUI inspector pane.
- **Find in app:** Switch to another app: the panel hides; switch back: it returns. The Window menu lists only document windows.
- **Fix (SwiftUI):** `.inspector(isPresented: $showInspector) { InspectorView(selection: selection) }` with `.commands { InspectorCommands() }` (macOS 14).
- **Fix (AppKit):** `let panel = NSPanel(contentRect: rect, styleMask: [.titled, .closable, .utilityWindow], backing: .buffered, defer: true)`, then `panel.title = "Inspector"`, `panel.hidesOnDeactivate = true` and `panel.isExcludedFromWindowsMenu = true`.
