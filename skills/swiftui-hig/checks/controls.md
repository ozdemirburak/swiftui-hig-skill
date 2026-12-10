# Controls

How system controls are chosen, styled and configured: button styles and roles, destructive actions,
text input (keyboards, content types, secure fields, numbers), toggles, context menus, swipe actions,
sliders, steppers, segmented controls, list accessories and labels. Draws on buttons, menus,
context-menus, toggles, text-fields, entering-data, virtual-keyboards, sliders, steppers,
segmented-controls, lists-and-tables, labels and gestures. Replacing a hand-built control with Apple's
is in `use-apple-components.md`; label wording and capitalization are in `writing.md`.

### CTRL-01 · One or two prominent buttons per view

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:buttons#style/in-general-use-a-button-that` · `hig:buttons#style/use-style-not-size-to-visually` · `hig:toolbars#actions/use-the-prominent-style-for-key`
- **Apple asks:** Reserve the prominent, accent-filled style for the action people are most likely to take, and keep it to one or two buttons in a view. To favor one option in a set, give it a stronger style while keeping the buttons the same size. In a toolbar, only one key action such as Done gets the prominent style, on the trailing side.
- **Find in code:** `\.buttonStyle\(\.(?:borderedProminent|glassProminent)\)` · `UIButton\.Configuration\.(?:filled|prominentGlass)\(\)` · `configuration\s*=\s*\.(?:filled|prominentGlass)\(\)`
- **Confirm:** Count prominent buttons per screen, remembering that a style applied to a container makes every button inside it prominent. A finding is three or more in one view, two prominent buttons offered as alternatives, or a pair of choices told apart by `.controlSize` instead of style.
- **Find in app:** A screen with several accent-filled buttons competing, or two choices where the preferred one is simply bigger.
- **Fix (SwiftUI):** prominent on the primary only, the same size for the whole set:

      HStack {
          Button("Save for Later") { saveForLater() }
              .buttonStyle(.bordered)
          Button("Add to Cart") { addToCart() }
              .buttonStyle(.borderedProminent)
      }
      .controlSize(.large)

- **Fix (UIKit):** `UIButton(configuration: .filled())` for the one primary action, `.gray()` or `.plain()` for the others.
- **Fix (AppKit):** one default push button (`keyEquivalent = "\r"`, drawn in the accent color); the rest are regular push buttons.

### CTRL-02 · Destructive actions carry the destructive role

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:context-menus#best-practices/in-ios-ipados-and-visionos-warn` · `hig:pull-down-buttons#best-practices/let-people-know-when-a-pull` · `hig:alerts#buttons/use-the-destructive-style-to-identify` · `hig:buttons#role`
- **Apple asks:** Give buttons and menu items that destroy data the destructive role so the system shows them in red and treats them with care, and put destructive items at the end of a context menu. In an alert, the destructive style marks a destructive action people didn't set out to take; when the alert confirms a destructive action they chose themselves, such as Empty Trash, the confirming button keeps the default style so Return confirms it.
- **Find in code:** `Button\(\s*(?:String\(localized:\s*)?"(?:Delete|Remove|Erase|Discard|Clear All|Reset All)\b[^"]*"\)?(?![^{]*role:)(?!\s*,\s*$)` · `(?s)\bButton\s*\{[^{}]*\}\s*label:\s*\{\s*(?:Label|Text)\(\s*(?:String\(localized:\s*)?"(?:Delete|Remove|Erase|Discard)\b` · `UIAction\(\s*title:\s*(?:NSLocalizedString\(\s*)?"(?:Delete|Remove|Erase|Discard)\b(?!.*\.destructive)` · `UIContextualAction\(\s*style:\s*\.normal,\s*title:\s*(?:NSLocalizedString\(\s*)?"(?:Delete|Remove|Erase)` · `(?s)\bButton\s*\(\s*action:\s*(?:\{[^{}\n]*\}|[\w.]+)\s*\)\s*\{\s*(?:Label|Text)\(\s*(?:String\(localized:\s*)?"(?:Delete|Remove|Erase|Discard)\b`
- **Confirm:** The action deletes or discards something people can't simply get back. A Remove that only takes an item out of a filter, a selection or a playlist view doesn't need the role. In a context menu, the destructive item also sits last, after a divider. Exception (`hig:alerts#buttons/use-the-destructive-style-to-identify`): in an alert that confirms the destructive action the person just chose, such as Empty Trash after choosing Empty Trash, the confirming button stays in the default style; action sheets and confirmation dialogs still mark destructive choices (PRES-04).
- **Find in app:** Delete in a menu, swipe action or confirmation dialog shown in the normal tint; a destructive item at the top of a context menu.
- **Fix (SwiftUI):** `Button("Delete", systemImage: "trash", role: .destructive) { delete(item) }`. The same role works in `.contextMenu`, `.swipeActions`, `Menu` and `.confirmationDialog`; drop a hand-set `.tint(.red)`.
- **Fix (UIKit):** `UIAction(title: "Delete", image: UIImage(systemName: "trash"), attributes: .destructive) { _ in delete() }`, `UIContextualAction(style: .destructive, title: "Delete") { ... }`; in an alert, `UIAlertAction(title: "Delete", style: .destructive)` when the person didn't ask to delete, and `style: .default` (set as `alert.preferredAction`) when the alert confirms the deletion they chose.
- **Fix (AppKit):** set `hasDestructiveAction = true` on the alert or dialog button that deletes.

### CTRL-03 · The primary role goes to the safe, likely choice, never to a destructive one

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:buttons#role/assign-the-primary-role-to-the` · `hig:buttons#role/dont-assign-the-primary-role-to`
- **Apple asks:** Give the primary (default) role to the button people choose most, so Return confirms it and a sheet, editor or alert can close with Return. Never give that role to a destructive button, even when it's the likely choice, because people press a prominent default without reading it.
- **Find in code:** `preferredAction\s*=\s*\w*(?:[Dd]elete|[Rr]emove|[Ee]rase|[Dd]iscard|[Dd]estroy)\w*` · `(?s)\brole:\s*\.destructive\b[^()\n]*\)\s*(?:\{[^{}]*\}\s*)?(?:label:\s*\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}\s*)?(?:\.\w+(?:\([^()\n]*(?:\([^()\n]*\)[^()\n]*)*\))?\s*)*?\.(?:keyboardShortcut\(\s*\.defaultAction\s*\)|buttonStyle\(\s*\.(?:borderedProminent|glassProminent)\s*\))` · `"(?:Delete|Remove|Erase|Discard)[^"]*".*\.keyboardShortcut\(\.defaultAction\)` · `\b\w*(?:[Dd]elete|[Rr]emove|[Ee]rase|[Dd]iscard)\w*\.keyEquivalent\s*=\s*"\\r"` · `placement:\s*\.(?:navigationBarTrailing|topBarTrailing)\s*\)\s*\{\s*Button\(\s*"(?:Done|Save|Add|Create|Send|Post)"`
- **Confirm:** For destructive matches, the destructive button is the default or the filled one. Exception: an alert that confirms a destructive action the person chose themselves, such as Empty Trash, may make that button the default so Return confirms it (`hig:alerts#buttons/use-the-destructive-style-to-identify`); report a destructive default only where the person didn't ask for the deletion. For the placement match, the button confirms a sheet or editor and so belongs in `.confirmationAction`, which gives it the default role and the system's confirm styling.
- **Find in app:** Pressing Return in a sheet or alert deletes something; the destructive button is the filled one; with a hardware keyboard, Return does nothing in a sheet whose Done or Save button is the obvious next step.
- **Fix (SwiftUI):** semantic placements in sheets and editors, and the default shortcut on the safe button:

      .toolbar {
          ToolbarItem(placement: .cancellationAction) {
              Button("Cancel", role: .cancel) { dismiss() }
          }
          ToolbarItem(placement: .confirmationAction) {
              Button("Save") { save() }
          }
      }

  A confirmation for a destructive action uses `.confirmationDialog` with `Button("Delete", role: .destructive)` and no default shortcut on it.
- **Fix (UIKit):** `alert.preferredAction = keepAction` (never the destructive action); `UIBarButtonItem(systemItem: .done, primaryAction: UIAction { _ in save() })` on the trailing side.
- **Fix (AppKit):** `saveButton.keyEquivalent = "\r"` on the safe button; the deleting button gets `hasDestructiveAction = true` and no Return equivalent.

### CTRL-04 · Custom button styles show a pressed state

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:buttons#best-practices/always-include-a-press-state-for`
- **Apple asks:** Any custom-looking button needs a visible pressed state; without one, people can't tell whether their tap or click registered.
- **Find in code:** `:\s*(?:Primitive)?ButtonStyle\s*\{`
- **Confirm:** A `ButtonStyle` whose `makeBody` never reads `configuration.isPressed`, or a `PrimitiveButtonStyle` that adds no feedback of its own. A view that acts as a button through a tap gesture has no press state either; A11Y-03 matches those, so report them there.
- **Find in app:** Press and hold a custom button: nothing changes until the action fires.
- **Fix (SwiftUI):** read `isPressed`, and use `Button` instead of a tap gesture:

      struct PillButtonStyle: ButtonStyle {
          func makeBody(configuration: Configuration) -> some View {
              configuration.label
                  .padding(.horizontal, 16)
                  .padding(.vertical, 8)
                  .background(.tint, in: Capsule())
                  .foregroundStyle(.white)
                  .opacity(configuration.isPressed ? 0.6 : 1)
          }
      }

- **Fix (UIKit):** use `UIButton.Configuration`, which highlights on press; for custom drawing set `button.configurationUpdateHandler = { $0.alpha = $0.isHighlighted ? 0.6 : 1 }`.

### CTRL-05 · Text fields declare their keyboard and content type

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:virtual-keyboards#best-practices/choose-a-keyboard-that-matches-the` · `hig:text-fields#best-practices/in-ios-ipados-tvos-and-visionos` · `hig:entering-data#best-practices/get-information-from-the-system-whenever`
- **Apple asks:** Show the keyboard that suits the content (email, URL, numbers, phone) and tell the system what the field holds, so it can offer the matching keyboard, AutoFill and better corrections. watchOS has no keyboard types, but the content type still drives suggestions.
- **Find in code:** `(?s)(?:TextField|SecureField)\(\s*(?:String\(localized:\s*)?"[^"\n]*(?i:e-?mail|phone|mobile|url|website|web address|zip|postal|postcode|user ?name|one-time|verification code|amount|price|quantity|card(?: ?number)?|credit|expir\w*|iban)(?!(?:[^\n]*\n[ \t]*(?=\.))*[^\n]*\.(?:keyboardType|textContentType)\()` · `(?s)\b(\w+)\.placeholder\s*=\s*(?:NSLocalizedString\(\s*)?"[^"\n]*(?i:e-?mail|phone|website|zip|postal|amount|price|user ?name|code)(?!.{0,600}?\b\1\.(?:keyboardType|textContentType)\s*=)`
- **Confirm:** The field lacks `.keyboardType` (iOS, iPadOS) or `.textContentType`, or an email or user-name field still autocapitalizes and autocorrects. The scan already skips a SwiftUI field whose modifier lines set either type, and a UIKit field whose `keyboardType` or `textContentType` is set in the following lines.
- **Find in app:** An email field with no @ key, a code field that doesn't offer the code from Messages, a user name that starts with a capital letter, a price field showing the full keyboard.
- **Fix (SwiftUI):** pair the two modifiers; keyboard modifiers exist only on iOS and iPadOS:

      TextField("Email", text: $email)
          .textContentType(.emailAddress)
          #if os(iOS)
          .keyboardType(.emailAddress)
          .textInputAutocapitalization(.never)
          #endif
          .autocorrectionDisabled()

  Other pairs: `.numberPad` + `.oneTimeCode`, `.URL` + `.URL`, `.phonePad` + `.telephoneNumber`, `.decimalPad` for amounts, `.username` for user names. On macOS, `.textContentType(.username)`, `.password` and `.emailAddress` drive AutoFill.
- **Fix (UIKit):** `field.keyboardType = .emailAddress`, `field.textContentType = .emailAddress`, `field.autocapitalizationType = .none`, `field.autocorrectionType = .no`.

### CTRL-06 · Passwords use secure fields and are never prefilled

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:text-fields#best-practices/use-secure-text-fields-to-hide` · `hig:entering-data#best-practices/use-a-secure-text-entry-field` · `hig:entering-data#best-practices/never-prepopulate-a-password-field`
- **Apple asks:** Take passwords and other sensitive input in a secure field that hides what's typed, and never fill a password in for people; let them type it or use the keychain, a passkey or biometrics.
- **Find in code:** `TextField\(\s*(?:String\(localized:\s*)?"[^"]*(?i:password|passcode|\bpin\b|security code|cvv|cvc)` · `(?i)\b(?:var|let)\s+(?!\w*(?:label|placeholder|title|hint|key|prompt|message|error|rule)\b)\w*password\w*\s*(?::\s*String\s*)?=\s*"[^"]+"` · `(?i)\b\w*password\w*(?:Field|TextField)\.(?:text|stringValue)\s*=\s*(?!""|nil\b)\S`
- **Confirm:** The plain field takes a secret, or the prefilled value is a real or stored password. A value in a `#Preview` or a unit test is fine.
- **Find in app:** Password characters visible while typing; a sign-in screen that opens with the password already filled by the app rather than offered by AutoFill.
- **Fix (SwiftUI):** `SecureField("Password", text: $password).textContentType(.password)`, with `.newPassword` on sign-up so the system suggests a strong one; start from `@State private var password = ""`.
- **Fix (UIKit):** `field.isSecureTextEntry = true` and `field.textContentType = .password`; leave `text` empty.
- **Fix (AppKit):** `NSSecureTextField` with `contentType = .password`.

### CTRL-07 · Numbers go through a formatter, and forms validate as people type

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:text-fields#best-practices/use-a-number-formatter-to-help` · `hig:text-fields#best-practices/validate-fields-when-it-makes-sense` · `hig:entering-data#best-practices/dynamically-validate-field-values` · `hig:entering-data#best-practices/when-data-entry-is-necessary-make`
- **Apple asks:** Bind numeric fields to a formatter so they accept only numbers and display them in the person's locale. Check values as they're entered and report a problem right away, at the field. Keep Next or Continue unavailable until the required information is in.
- **Find in code:** `TextField\([^)]*text:\s*\$[\w.]*(?i:amount|price|cost|quantity|qty|age|weight|height|total|percent)\w*\s*\)` · `(?:Int|Double|Float|Decimal)\(\s*(?:string:\s*)?[\w.]*?(?:\b[Tt]|T)ext\b`
- **Confirm:** A numeric value typed into a `String` and parsed by hand, with no locale-aware format. For forms, look for errors raised only after submit, and a Continue button enabled while required fields are empty.
- **Find in app:** Typing 1,5 with a German region set saves 15 or fails; a long form lists its errors only after Submit; Continue is tappable with required fields blank.
- **Fix (SwiftUI):**

      TextField("Amount", value: $amount,
                format: .currency(code: Locale.current.currency?.identifier ?? "USD"))
          #if os(iOS)
          .keyboardType(.decimalPad)
          #endif
      Button("Continue") { next() }
          .disabled(!form.isComplete)

  Show a validation message directly under the field as soon as it's known, for example in the field's `Section` footer.
- **Fix (UIKit):** a `NumberFormatter` with `numberStyle = .decimal` and `locale = .current` to parse and display; validate in `textFieldDidEndEditing(_:)` (or on each change for user names and passwords) and set `continueButton.isEnabled`.

### CTRL-08 · Offer choices or system data instead of free typing

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:entering-data#best-practices/when-possible-offer-choices-instead-of` · `hig:entering-data#best-practices/get-information-from-the-system-whenever` · `hig:text-fields#watchos/present-a-text-field-only-when` · `hig:text-fields#best-practices/minimize-text-entry-in-your-tvos`
- **Apple asks:** When the possible answers are known, let people pick from a menu, picker or list rather than type, and don't ask for what the system or a permission can provide. On Apple Watch, show a text field only when there's no alternative.
- **Find in code:** `TextField\(\s*(?:String\(localized:\s*)?"(?i:country|region|state|province|gender|month|year|size|currency|language|time ?zone|category)\b[^"]*"`
- **Confirm:** The field accepts one of a fixed or knowable set of values. Free text for a name or an address line is fine.
- **Find in app:** Typing a country, month or size by hand; on Apple Watch, a keyboard or dictation where a short list would do.
- **Fix (SwiftUI):** `Picker("Size", selection: $size) { ForEach(Size.allCases) { Text($0.title).tag($0) } }` (menu style by default in a `Form`); prefill region and currency from `Locale.current.region` and `Locale.current.currency`.
- **Fix (UIKit):** a pop-up `UIButton` with `menu`, `showsMenuAsPrimaryAction = true` and `changesSelectionAsPrimaryAction = true`; a `UIPickerView` or a list for long sets.

### CTRL-09 · Switches stay in list rows and keep a readable tint

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:toggles#ios-ipados/outside-of-a-list-use-a` · `hig:toggles#ios-ipados/change-the-default-color-of-a` · `hig:toggles#macos/use-switches-checkboxes-and-radio-buttons`
- **Apple asks:** On iPhone and iPad, a switch belongs in a list row; elsewhere use a button that toggles. Keep the default green unless the accent color serves better, and make sure the on state still contrasts with off. On the Mac, place switches, checkboxes and radio buttons inside the window's content area, never in a toolbar or status bar.
- **Find in code:** `\.toggleStyle\(\.switch\)` · `onTintColor\s*=` · `SwitchToggleStyle\(tint:`
- **Confirm:** An explicit switch outside a `List` or `Form` (in a card, an overlay or a toolbar), or a tint (`onTintColor`, `SwitchToggleStyle(tint:)`) whose on state is hard to tell from off.
- **Find in app:** A switch floating in a card, toolbar or over an image; a pale tint where on and off look the same.
- **Fix (SwiftUI):** in lists, `Toggle("Wi-Fi Calling", isOn: $isOn)`; elsewhere `Toggle(isOn: $isFiltering) { Label("Filter", systemImage: "line.3.horizontal.decrease") }.toggleStyle(.button)`.
- **Fix (UIKit):** outside lists, a `UIButton` with `changesSelectionAsPrimaryAction = true` whose background changes with `isSelected`.

### CTRL-10 · Context menus are short, relevant and never the only way in

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:context-menus#best-practices/prioritize-relevancy-when-choosing-items-to` · `hig:context-menus#best-practices/aim-for-a-small-number-of` · `hig:context-menus#best-practices/always-make-context-menu-items-available` · `hig:context-menus#best-practices/hide-unavailable-menu-items-dont-dim` · `hig:context-menus#best-practices/show-keyboard-shortcuts-in-your-apps` · `hig:context-menus#best-practices/if-you-need-to-use-submenus` · `hig:context-menus#best-practices/follow-best-practices-for-using-separators` · `hig:context-menus#ios-ipados/provide-either-a-context-menu-or` · `hig:context-menus#best-practices/aim-to-place-the-most-frequently` · `hig:context-menus#content/represent-menu-item-actions-with-familiar`
- **Apple asks:** Keep a context menu to a few commands that matter for the item, in no more than about three groups and one level of submenu, with the most-used commands nearest the point where the menu opens and the system's familiar icons for common actions such as Copy, Share and Delete. Make each command reachable elsewhere too (toolbar, detail view, menu bar). Hide commands that don't apply rather than dimming them, leave keyboard shortcuts to the main menus, and don't give one item both a context menu and an edit menu.
- **Find in code:** `\.contextMenu\s*(?:\(|\{)` · `UIContextMenuConfiguration\(` · `func menu\(for event: NSEvent\)`
- **Confirm:** Read each menu. Findings: more than about eight items or three groups; a submenu inside a submenu; a `.disabled` item (Cut, Copy and Paste on the Mac excepted); `.keyboardShortcut` inside; a command that exists nowhere else in the app.
- **Find in app:** Touch and hold (or Control-click) each kind of item; count the items and check that each command can also be found without the menu.
- **Fix (SwiftUI):**

      .contextMenu {
          Button("Share", systemImage: "square.and.arrow.up") { share(item) }
          Button("Duplicate", systemImage: "plus.square.on.square") { duplicate(item) }
          if item.canMove {
              Button("Move…", systemImage: "folder") { move(item) }
          }
          Divider()
          Button("Delete", systemImage: "trash", role: .destructive) { delete(item) }
      }

- **Fix (UIKit):** `UIContextMenuConfiguration(actionProvider: { _ in UIMenu(children: [share, duplicate, UIMenu(options: .displayInline, children: [delete])]) })`, leaving out actions that don't apply.

### CTRL-11 · Swipe actions are shortcuts, not the only way

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:gestures#custom-gestures/use-shortcut-gestures-to-supplement-standard` · `hig:gestures#best-practices/give-people-more-than-one-way` · `hig:lists-and-tables#best-practices/let-people-edit-a-table-when`
- **Apple asks:** Gestures that speed things up should add to visible controls, not replace them, so people have more than one way to act. Where it makes sense, let people edit a list (reorder, delete) through an edit mode.
- **Find in code:** `\.swipeActions\(` · `UISwipeActionsConfiguration\(` · `trailingSwipeActionsConfigurationForRowAt`
- **Confirm:** The same action also appears in a context menu, an Edit mode, the item's detail view or toolbar, or a menu-bar command. Destructive swipe buttons use the destructive role (CTRL-02).
- **Find in app:** An action, such as delete, archive or pin, that you can find only by swiping a row.
- **Fix (SwiftUI):** keep the swipe and add a visible path:

      ForEach(items) { item in
          ItemRow(item)
              .swipeActions {
                  Button("Delete", systemImage: "trash", role: .destructive) { delete(item) }
              }
              .contextMenu {
                  Button("Delete", systemImage: "trash", role: .destructive) { delete(item) }
              }
      }
      .onDelete { delete(at: $0) }

  On iOS and iPadOS, add `EditButton()` to the toolbar so `.onDelete` and `.onMove` work in edit mode.
- **Fix (UIKit):** `UISwipeActionsConfiguration(actions: [UIContextualAction(style: .destructive, title: "Delete") { ... }])`, plus `navigationItem.rightBarButtonItem = editButtonItem`.

### CTRL-12 · Sliders and steppers make their value and direction obvious

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:steppers#best-practices/make-the-value-that-a-stepper` · `hig:steppers#best-practices/consider-pairing-a-stepper-with-a` · `hig:sliders#best-practices/use-familiar-slider-directions` · `hig:sliders#best-practices/consider-supplementing-a-slider-with-a` · `hig:sliders#ios-ipados/dont-use-a-slider-to-adjust`
- **Apple asks:** A stepper doesn't show a value, so show the number it changes right beside it, and add a field when values can vary widely. Sliders put the minimum on the leading side (bottom when vertical) and the maximum on the trailing side; for a wide range, add a field or stepper for exact values. On iPhone and iPad, control audio volume with the system volume view rather than a slider.
- **Find in code:** `Stepper\(\s*"[^"\\]*"\s*,\s*value:` · `(?i)Slider\(\s*value:\s*\$[\w.]*volume` · `(?i)\b\w*volume\w*\s*[:=]\s*UISlider\b`
- **Confirm:** For a stepper, its value also isn't shown in a neighboring `Text`. For a volume slider, it sets the playback output level (a stand-in for the system volume) rather than a relative mix level such as music versus effects in a game.
- **Find in app:** A stepper with no visible number; a slider whose maximum is on the leading side; a media player volume slider that doesn't move the system volume or offer the output route.
- **Fix (SwiftUI):** `Stepper("Copies: \(copies)", value: $copies, in: 1...99)`; label slider ends with `Slider(value: $size, in: 10...100) { Text("Size") } minimumValueLabel: { Image(systemName: "textformat.size.smaller") } maximumValueLabel: { Image(systemName: "textformat.size.larger") }`; for volume, wrap `MPVolumeView` in a `UIViewRepresentable` (iOS).
- **Fix (UIKit):** `MPVolumeView()` for volume; a `UIStepper` next to a `UILabel` updated on `.valueChanged`.

### CTRL-13 · Segmented controls switch a few related views, not app sections

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:segmented-controls#ios-ipados/consider-a-segmented-control-to-switch` · `hig:segmented-controls#best-practices/limit-the-number-of-segments-in` · `hig:segmented-controls#best-practices/keep-control-types-consistent-within-a` · `hig:segmented-controls#content/use-nouns-or-noun-phrases-for` · `hig:segmented-controls#macos/use-a-tab-view-in-the`
- **Apple asks:** Use a segmented control to flip between closely related subviews or options; separate sections of an app belong in a tab bar (on the Mac, a tab view in the window body). Stay around five segments on iPhone, five to seven in wide layouts, don't mix action segments into a selection control, and label segments with nouns in title case.
- **Find in code:** `\.pickerStyle\(\.segmented\)` · `UISegmentedControl\(items:\s*\[(?:[^,\]]+,){5,}` · `\.isMomentary\s*=\s*true`
- **Confirm:** The control swaps unrelated feature areas (Home, Search, Profile); it has more than about five cases on iPhone; a momentary (action) segment sits in a control that otherwise shows a selection; labels are verbs.
- **Find in app:** A segmented control acting as the app's main navigation; six or more segments with truncated titles on iPhone.
- **Fix (SwiftUI):** a `TabView` for sections; for related subviews `Picker("Item", selection: $kind) { Text("Event").tag(Kind.event); Text("Reminder").tag(Kind.reminder) }.pickerStyle(.segmented)`; for more options, `.pickerStyle(.menu)`.
- **Fix (UIKit):** `UITabBarController` for sections; `UISegmentedControl` with two to five noun segments for subviews.
- **Fix (AppKit):** `NSTabView` (or SwiftUI `TabView`) in the window body; segmented controls in toolbars and inspectors only.

### CTRL-14 · List rows use the right accessory and show selection

- **Severity:** Medium
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:lists-and-tables#ios-ipados-visionos/use-an-info-button-only-to` · `hig:lists-and-tables#ios-ipados-visionos/avoid-adding-an-index-to-a` · `hig:lists-and-tables#best-practices/provide-appropriate-feedback-when-people-select`
- **Apple asks:** The info button in a row only reveals more about that row; drilling into a hierarchy uses the disclosure indicator. Don't add a section index to a list whose rows have trailing controls. When people select a row, respond: keep the highlight when it navigates, or flash it and add a checkmark when it picks an option.
- **Find in code:** `accessoryType\s*=\s*\.detailDisclosureButton` · `accessoryButtonTappedForRowWith` · `func sectionIndexTitles\(for` · `Image\(systemName:\s*"chevron\.right"\)` · `selectionStyle\s*=\s*\.none\b`
- **Confirm:** The info accessory pushes a new level; a section index sits beside chevrons or switches; a hand-drawn chevron fakes a navigation row (or doubles the one `NavigationLink` adds); `selectionStyle = .none` leaves a tappable row with no highlight.
- **Find in app:** Tapping the info button navigates deeper; index letters overlap row accessories; tapping an option row gives no checkmark or highlight.
- **Fix (SwiftUI):** `NavigationLink(value: item) { ItemRow(item) }` for drill-down (the system adds the chevron); a separate `Button("Info", systemImage: "info.circle") { info = item }.labelStyle(.iconOnly).buttonStyle(.borderless)` that opens a sheet for details; `Picker(...).pickerStyle(.inline)` for option lists, which draws the checkmark.
- **Fix (UIKit):** `cell.accessoryType = .disclosureIndicator` for drill-down and `.checkmark` for the chosen option; `tableView.deselectRow(at: indexPath, animated: true)` after picking an option, keeping the default `selectionStyle`.

### CTRL-15 · Text people may want to copy is selectable

- **Severity:** Low
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:labels#best-practices/make-useful-label-text-selectable`
- **Apple asks:** When a label shows something people may want to paste elsewhere, such as an error message, an address, an IP address or an order number, let them select and copy it.
- **Find in code:** `(?s)^(?![^\n]*\b(?:title|message):)[^\n]*?\bText\(\s*(?:[\w.]*\.)?(?:localizedDescription|errorMessage|ipAddress|serialNumber|trackingNumber|orderNumber|confirmationCode|referenceNumber|accountNumber|address)\b(?!(?:[^\n]*\n[ \t]*(?=\.))*[^\n]*\.textSelection\()`
- **Confirm:** Neither the `Text` nor a container applies `.textSelection(.enabled)`. The scan skips one on the following modifier lines, and `Text` passed as an alert's title or message.
- **Find in app:** Touch and hold (or drag across) an order number or error message: nothing can be copied.
- **Fix (SwiftUI):** `Text(order.trackingNumber).textSelection(.enabled)`, or once on a container such as the details `Section`.
- **Fix (UIKit):** a `UITextView` with `isEditable = false` and `isSelectable = true` in place of the `UILabel`.
- **Fix (AppKit):** `label.isSelectable = true` on the `NSTextField`.

### CTRL-16 · Menus are grouped, ordered and show state

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:menus#labels/show-people-when-a-menu-item` · `hig:menus#organization/prefer-listing-important-or-frequently-used` · `hig:menus#organization/consider-grouping-logically-related-items` · `hig:menus#organization/be-mindful-of-menu-length` · `hig:menus#icons/apply-a-uniform-visual-treatment-across` · `hig:menus#submenus/limit-the-depth-and-length-of` · `hig:menus#submenus/make-sure-a-submenu-remains-available` · `hig:menus#toggled-items/consider-using-a-checkmark-to-show` · `hig:menus#toggled-items/consider-using-a-changeable-label-that`
- **Apple asks:** List the most-used items first, group related items with separators, and keep menus short: split a long one, or use a single level of submenu with about five items (lists of people's own content may grow and scroll). Within a group, give every item an icon or none. In regular menus, show unavailable items dimmed rather than removing them, and keep a menu or submenu openable even when everything in it is unavailable. Show on and off state with a checkmark, or with a label that changes, such as Show Sidebar and Hide Sidebar.
- **Find in code:** `\bMenu\s*(?:\(|\{)` · `UIMenu\(` · `NSMenu\(title:` · `CommandMenu\(`
- **Confirm:** Read each menu. Findings: a long ungrouped list; icons on some items of a group but not others; a submenu inside a submenu; state shown only by a label that doesn't change; unavailable commands removed from a menu-bar or pull-down menu instead of dimmed. Context menus are the exception and hide unavailable items (CTRL-10).
- **Find in app:** Open each menu and check order, separators, icons, and how the current state is shown.
- **Fix (SwiftUI):**

      Menu("View", systemImage: "eye") {
          Section {
              Toggle("Show Sidebar", isOn: $showsSidebar)
              Toggle("Show Completed", isOn: $showsCompleted)
          }
          Section {
              Picker("Sort By", selection: $sort) {
                  Text("Date").tag(Sort.date)
                  Text("Title").tag(Sort.title)
              }
              .pickerStyle(.menu)
          }
          Button("Export…") { export() }
              .disabled(items.isEmpty)
      }

  Toggles in a menu draw checkmarks; the menu-style picker becomes one submenu.
- **Fix (UIKit):** `UIMenu(options: .displayInline, children: [...])` for each group, `UIAction(title: "Show Sidebar", state: isOn ? .on : .off) { ... }` for state, `attributes: .disabled` for unavailable items.
- **Fix (AppKit):** `NSMenuItem.separator()` between groups, `item.state = .on` for checkmarks, and `validateMenuItem(_:)` returning false to dim.

### CTRL-17 · The keyboard fits the layout and Return moves people forward

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:virtual-keyboards#web-search/consider-customizing-the-return-key-type` · `hig:text-fields#best-practices/ensure-that-tabbing-between-multiple-fields` · `hig:virtual-keyboards#ios-ipados/use-the-keyboard-layout-guide-to` · `hig:virtual-keyboards#ios-ipados/place-custom-controls-above-the-keyboard`
- **Apple asks:** Label the Return key for what it does when that makes things clearer (Search, Next, Done, Send), and move focus between fields in a logical order. On iPhone and iPad, use the keyboard layout guide so the keyboard feels part of the interface and doesn't cover what people are editing. Controls above the keyboard must be relevant to the task; put them in a standard toolbar, which adopts Liquid Glass, or give a custom bar the same look, with standard padding.
- **Find in code:** `keyboardWillShowNotification|keyboardWillChangeFrameNotification|keyboardFrameEndUserInfoKey` · `\.inputAccessoryView\s*=` · `(?s)\b(?:TextField|SecureField)\((?=(?:[^\n]*\n[ \t]*(?=\.))*[^\n]*\.onSubmit\b)(?!(?:[^\n]*\n[ \t]*(?=\.))*[^\n]*\.submitLabel\()`
- **Confirm:** Keyboard-frame arithmetic instead of `view.keyboardLayoutGuide`; an accessory view with its own opaque background or unrelated actions; a field with `.onSubmit` and no `.submitLabel` on its modifier lines (the multi-line match), or one whose submit doesn't move focus to the next field.
- **Find in app:** Fill each form with the on-screen keyboard: Return says return everywhere, doesn't advance, or the keyboard hides the field being edited. With a hardware keyboard on iPad or Mac, Tab jumps out of order.
- **Fix (SwiftUI):**

      enum Field { case name, email }
      @FocusState private var focus: Field?

      TextField("Name", text: $name)
          .focused($focus, equals: .name)
          .submitLabel(.next)
          .onSubmit { focus = .email }
      TextField("Email", text: $email)
          .textContentType(.emailAddress)
          .focused($focus, equals: .email)
          .submitLabel(.done)

  Controls above the keyboard: `.toolbar { ToolbarItemGroup(placement: .keyboard) { Spacer(); Button("Done") { focus = nil } } }`.
- **Fix (UIKit):** `textView.bottomAnchor.constraint(equalTo: view.keyboardLayoutGuide.topAnchor).isActive = true`; `field.returnKeyType = .next` with the next field made first responder in `textFieldShouldReturn(_:)`; a `UIToolbar` as the `inputAccessoryView`.

### CTRL-18 · Mac help, square and image buttons stay in the window body

- **Severity:** Low
- **Platforms:** macOS
- **Enforces:** `hig:buttons#help-buttons/use-a-help-button-within-a` · `hig:buttons#help-buttons/include-no-more-than-one-help` · `hig:buttons#help-buttons/position-help-buttons-where-people-expect` · `hig:buttons#help-buttons/when-possible-open-the-help-topic` · `hig:buttons#help-buttons/avoid-displaying-text-that-introduces-a` · `hig:buttons#square-buttons/use-square-buttons-in-a-view` · `hig:buttons#square-buttons/prefer-using-a-symbol-in-a` · `hig:buttons#square-buttons/avoid-using-labels-to-introduce-square` · `hig:buttons#image-buttons/use-an-image-button-in-a`
- **Apple asks:** Help buttons, square (gradient) buttons and image buttons go inside a view, never in the toolbar or status bar, which take toolbar items instead. Give a window one help button at most, in a lower corner (opposite the dismissal buttons in a dialog), open the help topic for the current context, and don't introduce it with text. Square buttons carry a symbol rather than text, sit right next to the view they act on, and need no label.
- **Find in code:** `HelpLink\b` · `\.bezelStyle\s*=\s*\.(?:helpButton|smallSquare|shadowlessSquare|regularSquare)`
- **Confirm:** A help button placed in the toolbar or status bar, two in one window, one with a text label beside it, or one that opens the top of the help book when a specific topic exists; a square button with text, in the toolbar, or away from its table.
- **Find in app:** A question-mark button or plus and minus buttons in a window's toolbar; two help buttons in one settings pane.
- **Fix (SwiftUI):** `HelpLink { NSHelpManager.shared.openHelpAnchor("sync-settings", inBook: Bundle.main.object(forInfoDictionaryKey: "CFBundleHelpBookName") as? String) }` in the pane's lower trailing corner; add and remove buttons as symbols right under the table: `HStack(spacing: 0) { Button("Add", systemImage: "plus") { add() }; Button("Remove", systemImage: "minus") { remove() } }.labelStyle(.iconOnly).buttonStyle(.borderless)`.
- **Fix (AppKit):** an `NSButton` with `bezelStyle = .helpButton` in the pane's lower corner; `NSButton(image: NSImage(systemSymbolName: "plus", accessibilityDescription: "Add")!, target: self, action: #selector(add))` with `bezelStyle = .smallSquare` under the table.
