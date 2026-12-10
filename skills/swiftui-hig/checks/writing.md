# Writing

The words in the interface: capitalization of buttons and menus, action labels and links, ellipses,
error messages, empty states, field labels and hints, and pointers to settings. Draws on writing and
on the label guidance in buttons, menus, segmented-controls, lists-and-tables and text-fields.
App-wide consistency of terms and case is in `consistency.md`.

### WRITE-01 · Buttons and menu items use title-style capitalization

- **Severity:** Low
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:buttons#content/consider-using-text-when-a-short` · `hig:menus#labels/to-be-consistent-with-platform-experiences` · `hig:segmented-controls#content/use-nouns-or-noun-phrases-for` · `hig:lists-and-tables#content/use-descriptive-column-headings-in-a` · `hig:writing#best-practices/adopt-capitalization-rules-that-align-with`
- **Apple asks:** Button titles, menu items, segment labels and column headings follow title-style capitalization, not all capitals: every word capitalized except articles, coordinating conjunctions and short prepositions, with the last word always capitalized (Style Guide). Other text picks one capitalization style per kind of element and keeps it everywhere.
- **Find in code:** `(?:Button\(|Menu\(|UIAction\(\s*title:|UIAlertAction\(\s*title:|UIBarButtonItem\(\s*title:|NSMenuItem\(\s*title:|\.setTitle\()\s*(?:String\(localized:\s*|NSLocalizedString\(\s*)?"[A-Z][^"]*? (?!(?:a|an|the|and|but|or|nor|for|so|yet|as|at|by|in|of|off|on|per|to|up|via|from|into|onto|over|than|with)\b)[a-z][a-z'’]*\b[^"]*"` · `(?:Button\(|Menu\(|UIAction\(\s*title:|UIAlertAction\(\s*title:|NSMenuItem\(\s*title:)\s*(?:String\(localized:\s*|NSLocalizedString\(\s*)?"[A-Z][^"]* (?:a|an|the|and|but|or|for|as|at|by|in|of|off|on|to|up|with)"` · `(?:Button\(|Menu\(|UIAction\(\s*title:|UIAlertAction\(\s*title:|UIBarButtonItem\(\s*title:|NSMenuItem\(\s*title:|\.setTitle\()\s*(?:String\(localized:\s*|NSLocalizedString\(\s*)?"[A-Z]{3,}(?:[ -][A-Z]{2,})*[!.]?"` · `(?s)(?:\bButton\b[^{\n]*|label:\s*)\{\s*Text\((?:[^)\n]*\.uppercased\(\)|[^\n]*\)\s*\.textCase\(\s*\.uppercase\s*\))` · `\.setTitle\([^,\n]*\.uppercased\(\)`
- **Confirm:** The string is a button, menu item or segment title, not body text. Product names with fixed casing (iPhone, macOS), acronyms (PDF, FAQ) and Apple's fixed title Sign in with Apple are exceptions. All-capital titles, typed that way or made with `uppercased()` or `.textCase(.uppercase)`, are findings too.
- **Find in app:** Add to bag next to Save for Later, Learn more in one place and Learn More in another, or buttons shouting GET STARTED.
- **Fix (SwiftUI):** `Button("Add to Bag") { add() }`, `Button("Learn More") { showInfo() }`, `Button("Sign In") { signIn() }`.
- **Fix (UIKit):** `UIAction(title: "Move to Folder", ...)`, `UIAlertAction(title: "Keep Editing", style: .cancel)`.

### WRITE-02 · Labels name the action, and links name the destination

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:writing#best-practices/be-action-oriented` · `hig:buttons#content/ensure-that-each-button-clearly-communicates` · `hig:menus#labels/for-each-menu-item-write-a` · `hig:offering-help#best-practices/use-relevant-and-consistent-language-and`
- **Apple asks:** Label buttons and menu items with a verb that says what happens, plainly rather than cleverly. Make link text say where it leads instead of click here, which matters most to people using screen readers.
- **Find in code:** `(?i)"[^"]*\b(?:click|tap) here\b[^"]*"` · `(?:Button|Link)\(\s*"(?:Let['’]s [^"]*|Do it!?|Go!|Yes!|Sure!?|Yep!?|Okay!)"`
- **Confirm:** The label is vague or playful (Let's go!, Do it!), or link text says click here or tap here instead of naming where it leads. Describing gestures by device is WRITE-08.
- **Find in app:** Read every button and link aloud: playful or vague labels, and links that say click here.
- **Fix (SwiftUI):** `Button("Send") { send() }` instead of a cheerful phrase; `Link("Read the Privacy Policy", destination: policyURL)`.

### WRITE-03 · An ellipsis marks menu items that need more input

- **Severity:** Low
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:menus#labels/append-an-ellipsis-to-a-menu`
- **Apple asks:** End a menu item's label with the ellipsis character when the command needs more information or choices, usually in another view, before it can finish. Mac push buttons follow the same convention (WRITE-09).
- **Find in code:** `(?:Button\(|Menu\(|Label\(|UIAction\(\s*title:|UIBarButtonItem\(\s*title:|NSMenuItem\(\s*title:)\s*(?:String\(localized:\s*|NSLocalizedString\(\s*)?"[^"]*\.\.\."` · `(?:UIAction\(\s*title:|UICommand\(\s*title:|UIKeyCommand\(\s*title:|NSMenuItem\(\s*title:)\s*(?:String\(localized:\s*|NSLocalizedString\(\s*)?"(?:Export|Import|Rename|Save As|Print|Open|Find|Customize|Move To|Move to|Choose File|Add Account|Edit)"` · `(?s)(?:\.contextMenu|\bMenu\b[^{\n]*|\bCommand(?:Menu|Group)\b[^{\n]*)\s*\{(?:[^{}]|\{[^{}]*\})*?\bButton\(\s*(?:String\(localized:\s*)?"(?:Export|Import|Rename|Save As|Print|Open|Find|Customize|Move To|Move to|Choose File|Add Account|Edit)"`
- **Confirm:** Three periods instead of the single ellipsis character; or a menu command that opens a sheet, dialog, panel or picker for more input but has no ellipsis (the SwiftUI match is reported at the menu that holds it). Commands that act at once (Delete, Duplicate) get none, and buttons outside menus on iPhone and iPad don't use one.
- **Find in app:** Export or Rename in a menu opens a dialog but has no ellipsis; dotted text that VoiceOver reads as three periods.
- **Fix (SwiftUI):** `Button("Export…") { showExporter = true }` and `Button("Rename…") { isRenaming = true }` inside the `Menu`, `.contextMenu` or `CommandMenu`; `UIAction(title: "Rename…")` in UIKit menus. On a Mac keyboard, Option-semicolon types the ellipsis.

### WRITE-04 · Error messages say what happened and how to fix it

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:writing#best-practices/write-clear-error-messages` · `hig:writing#best-practices/use-possessive-pronouns-sparingly` · `hig:writing#best-practices/show-hints-in-text-fields` · `hig:writing#getting-started/match-your-tone-to-the-context`
- **Apple asks:** Place an error next to what caused it, don't blame people, and tell them what to do about it. Skip interjections such as oops, avoid we (it's never clear who that is), and swap terse verdicts like Invalid name for an instruction on how to enter the value.
- **Find in code:** `(?i)"(?:oops|whoops|uh[- ]?oh|yikes|oh no)\b` · `"Invalid [A-Za-z ]+[.!]?"` · `(?i)"[^"]*\bwe(?:['’]re| are| were|['’]ve| could(?:n['’]t| not))\b[^"]*"` · `(?i)"(?:something went wrong|an (?:unknown |unexpected )?error (?:has )?occurred|error)[.!]?"`
- **Confirm:** The text is shown to people (alert, inline message, banner), not a log line.
- **Find in app:** Trigger validation and network errors: a bare Error title, blame (you entered), an oops, or a message with no next step.
- **Fix (SwiftUI):** the instruction sits under the field, in plain words:

      Section {
          SecureField("Password", text: $password)
      } footer: {
          if !password.isEmpty && password.count < 8 {
              Text("Use at least 8 characters.")
                  .foregroundStyle(.red)
          }
      }

  For failures: `.alert("Couldn’t Load Messages", isPresented: $showError) { Button("Try Again") { reload() }; Button("Cancel", role: .cancel) {} } message: { Text("Check your internet connection and try again.") }`.

### WRITE-05 · Empty states say what to do next

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:writing#best-practices/provide-clear-next-steps-on-any`
- **Apple asks:** A blank screen, such as an empty list or a finished to-do list, should point people to what they can do next, ideally with a button or link that does it. Empty states come and go, so don't put crucial information only there.
- **Find in code:** `ContentUnavailableView\(\s*(?:String\(localized:\s*)?"[^"]*"\)?\s*,\s*systemImage:\s*"[^"]*"\s*\)` · `Text\(\s*"(?:No|Nothing) [^"]*"\s*\)`
- **Confirm:** The empty view has a title only: no description of what to do and no action. A search with no results is fine with `ContentUnavailableView.search`.
- **Find in app:** Install fresh and open every list: each empty one should explain how to add the first item and offer the button.
- **Fix (SwiftUI):**

      ContentUnavailableView {
          Label("No Trips", systemImage: "airplane")
      } description: {
          Text("Trips you plan will appear here.")
      } actions: {
          Button("Plan a Trip") { showNewTrip = true }
              .buttonStyle(.borderedProminent)
      }

- **Fix (UIKit):** `var config = UIContentUnavailableConfiguration.empty()` with `text`, `secondaryText` and a `button`, assigned to `contentUnavailableConfiguration`.

### WRITE-06 · Text fields keep a visible label and a format hint

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:text-fields#best-practices/show-a-hint-in-a-text` · `hig:writing#best-practices/show-hints-in-text-fields` · `hig:entering-data#best-practices/be-clear-about-the-data-you`
- **Apple asks:** Label every field, and use placeholder text as a hint to what goes in and in what format, such as an example address. The placeholder disappears once people type, so a separate label keeps the purpose visible.
- **Find in code:** `TextField\(\s*""` · `SecureField\(\s*""` · `\.placeholder\s*=\s*""`
- **Confirm:** No visible label near the field (a `Text` above it, a `LabeledContent`, a form label on the Mac), or a placeholder that names the field without hinting at the format.
- **Find in app:** Type into each field of a form: once the placeholder vanishes, can you still tell what each field was for?
- **Fix (SwiftUI):** `LabeledContent("Email") { TextField("name@example.com", text: $email).textContentType(.emailAddress) }`; on the Mac, `TextField("Email", text: $email, prompt: Text("name@example.com")).textContentType(.emailAddress)` in a `Form` shows both.
- **Fix (UIKit):** a `UILabel` above or beside the field, with `placeholder = "name@example.com"`.

### WRITE-07 · Settings labels are plain, and the Settings app opens from a button

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:writing#best-practices/keep-settings-labels-clear-and-simple` · `hig:settings#system-settings/add-only-the-most-rarely-changed` · `asrg:2.5.1`
- **Apple asks:** Label settings plainly, and explain what a setting does when it's on if the label isn't enough. When the app's settings live in the Settings app, consider a button that opens them directly rather than only describing the path. Open them through the public settings URL: private schemes such as App-Prefs aren't public API, and App Review allows only public APIs.
- **Find in code:** `(?i)"[^"]*\b(?:settings|preferences)\s*(?:>|→|›|->)\s*[a-z]` · `"(?:App-Prefs|prefs):`
- **Confirm:** For a path, the string is shown in the UI and nothing next to it opens that place. An `App-Prefs:` or `prefs:` URL is a finding wherever it appears.
- **Find in app:** Deny a permission, then read the recovery message: a Settings > Privacy > Camera path with no button beside it is worth a button.
- **Fix (SwiftUI):** on iOS and iPadOS:

      @Environment(\.openURL) private var openURL

      Button("Open Settings") {
          if let url = URL(string: UIApplication.openSettingsURLString) {
              openURL(url)
          }
      }

  For notification settings, `UIApplication.openNotificationSettingsURLString`. On the Mac, `SettingsLink { Text("Settings…") }` opens the app's own settings window.

### WRITE-08 · Touch screens say tap, not click

- **Severity:** Low
- **Platforms:** iOS, iPadOS, watchOS
- **Enforces:** `hig:writing#best-practices/write-for-how-people-use-each`
- **Apple asks:** Keep the wording consistent across devices but describe gestures the way people perform them on each one: tap on iPhone, iPad and Apple Watch, click on the Mac.
- **Find in code:** `"[^"]*\b[Cc]lick(?:ing|ed)?\b[^"]*"`
- **Confirm:** The string is shown to people in an iOS, iPadOS or watchOS build, not a log line or an analytics name. Copy shared with a Mac target needs its own string per platform or a neutral verb. The opposite mistake, tap in a Mac app, takes a read through the Mac strings.
- **Find in app:** Read instructions, empty states and tips on iPhone and iPad: none says click.
- **Fix (SwiftUI):** `Text("Tap a note to open it")`; in shared copy a neutral verb such as Choose, Select or Open, or `#if os(macOS)` around the Mac string.

### WRITE-09 · Mac push buttons that open another window or view end with an ellipsis

- **Severity:** Low
- **Platforms:** macOS
- **Enforces:** `hig:buttons#push-buttons/append-a-trailing-ellipsis-to-the`
- **Apple asks:** On the Mac, a push button that opens another window, view or app ends its title with an ellipsis, the system-wide sign that people will give more input there.
- **Find in code:** `(?:Button\(|NSButton\(title:)\s*(?:String\(localized:\s*|NSLocalizedString\(\s*)?"(?:Export|Import|Rename|Save As|Print|Open|Find|Customize|Move To|Move to|Choose File|Add Account|Edit)"`
- **Confirm:** The button opens a sheet, panel, window or another app before the command completes. One that acts at once, such as an Export that writes straight to a default folder, gets no ellipsis. Menu items are WRITE-03's.
- **Find in app:** In settings panes and dialogs, buttons that open another view (Edit, Choose File, Customize) end with an ellipsis.
- **Fix (SwiftUI):** `Button("Choose File…") { showImporter = true }`, `Button("Edit…") { isEditing = true }`.
- **Fix (AppKit):** `NSButton(title: "Customize…", target: self, action: #selector(customize(_:)))`.
