# Presentation

How Apple's modal components are used: alerts, confirmation dialogs (action sheets), sheets, full-screen
modals and popovers. Draws on `modality`, `sheets`, `alerts`, `action-sheets` and `popovers`.
Hand-built alert or dialog views are in `use-apple-components.md`; destructive button roles in general
are in `controls.md`.

### PRES-01 · An alert when the app opens

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:alerts#best-practices/avoid-showing-an-alert-when-your` · `hig:alerts#best-practices/use-alerts-sparingly`
- **Apple asks:** Don't greet people with an alert at startup. Make news discoverable in place, and when something is wrong at launch, such as no connection, show cached or placeholder content with a quiet message instead.
- **Find in code:** `\.(?:onAppear|task)\b.*\{.*\b\w*(?:[Aa]lert|Error|Welcome|Warning|WhatsNew)\w* *= *true` · `\.alert\([^)]*isPresented: *\.constant\(true\)`
- **Confirm:** The view is the first screen (the root of the `WindowGroup` or the first tab) and the alert isn't an answer to something the person just did. System permission prompts are covered in `privacy-onboarding.md`.
- **Find in app:** Delete and reinstall, then launch normally and again with networking off: no alert appears before the first interaction.
- **Fix (SwiftUI):** Show the state in the content, for example a `Section { Label("Offline. Showing saved items.", systemImage: "wifi.slash") }` at the top of the list, or `ContentUnavailableView` when there's nothing cached; keep alerts for responses to actions.
- **Fix (UIKit):** Show cached data with a status label in the table header (or `contentUnavailableConfiguration` when empty) instead of presenting a `UIAlertController` from `viewDidAppear`.

### PRES-02 · Alert that only informs, or has a vague title

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:alerts#best-practices/avoid-using-an-alert-merely-to` · `hig:alerts#best-practices/avoid-displaying-alerts-for-common-undoable` · `hig:alerts#content/write-a-title-that-clearly-and` · `hig:alerts#content/include-informative-text-only-if-it` · `hig:alerts#platform-considerations-macos/use-a-caution-symbol-sparingly`
- **Apple asks:** Use an alert only when people need to act on something important. Confirmations such as saved or copied belong in context, everyday deletions people can undo need no alert, and the title states what happened rather than a bare word like Error or a code. On the Mac, keep the caution symbol for the rare alert that warns of unexpected data loss.
- **Find in code:** `\.alert\(\s*"(?:Error|Success|Saved!?|Done!?|Oops!?|Alert|Warning|Info|Notice|Are you sure\??)"` · `Alert\(title: *Text\("(?:Error|Success|Saved!?|Done!?|Oops!?|Alert|Warning|Info|Notice|Are you sure\??)"\)` · `UIAlertController\(title: *"(?:Error|Success|Saved!?|Done!?|Oops!?|Alert|Warning|Info|Notice|Are you sure\??)"` · `\.messageText *= *"(?:Error|Warning|Are you sure\??)"` · `\.alertStyle *= *\.critical\b` · `(?i)\.alert\(\s*(?:String\(localized:\s*)?"[^"]*\b(?:saved|updated|added|created|sent|exported|copied|uploaded|completed?|success(?:ful(?:ly)?)?|thank(?:s| you))\b[^"]*"` · `(?i)(?:UIAlertController\(\s*title:|\.messageText\s*=)\s*(?:NSLocalizedString\(\s*)?"[^"]*\b(?:saved|updated|added|created|sent|exported|copied|uploaded|completed?|success(?:ful(?:ly)?)?|thank(?:s| you))\b[^"]*"`
- **Confirm:** An alert that offers a real decision keeps its alert but needs a specific title. One that just reports success with a single OK button should become inline feedback. The success-word patterns catch alerts that only report that something worked (Profile Updated, Thank You). A critical (caution) `NSAlert` is right only when the action could lose data unexpectedly, not for a routine save or empty trash.
- **Find in app:** Save, copy, delete and fail on purpose: success shows in place, routine undoable deletes don't ask, and error alerts name what failed and what to do next.
- **Fix (SwiftUI):** Report success in place (a checkmark or a changed label), offer undo through `@Environment(\.undoManager)` for deletes, and give real errors a specific title:

      .alert("Couldn't Upload Photo", isPresented: $uploadFailed) {
          Button("Try Again") { upload() }
          Button("Cancel", role: .cancel) { }
      } message: {
          Text("Check your connection and try again.")
      }

- **Fix (UIKit):** `UIAlertController(title: "Couldn't Upload Photo", message: "Check your connection and try again.", preferredStyle: .alert)`, and inline feedback for success.
- **Fix (AppKit):** `alert.messageText = "Couldn't Upload Photo"` with `alert.informativeText` explaining the next step, keeping the default `alertStyle` (`.warning`) unless the action could lose data unexpectedly.

### PRES-03 · Alert buttons titled Yes or No, or OK for a decision

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:alerts#buttons/create-succinct-logical-button-titles` · `hig:alerts#buttons/avoid-using-ok-as-the-default` · `hig:alerts#content/avoid-explaining-alert-buttons`
- **Apple asks:** Title alert buttons with a short verb for what happens (Delete, Reply, Try Again); OK is only for a purely informational alert, Yes and No are never used, and the cancelling button is always called Cancel. Clear titles mean the message doesn't have to explain the buttons.
- **Find in code:** `Button\(\s*"(?:Yes|No|Nope|Never ?mind)"` · `UIAlertAction\(title: *"(?:Yes|No|Nope|Sure|Never ?mind)"` · `UIAlertAction\(title: *"OK", *style: *\.destructive` · `Button\(\s*"OK", *role: *\.destructive` · `addButton\(withTitle: *"(?:Yes|No)"\)` · `\.default\(Text\("(?:Yes|No)"\)\)`
- **Confirm:** The match is inside an alert or confirmation dialog; Yes and No as options in a form picker are a different matter.
- **Find in app:** Every alert's buttons read as actions, and the button that backs out says Cancel.
- **Fix (SwiftUI):** `Button("Discard Draft", role: .destructive) { discard() }` with `Button("Cancel", role: .cancel) { }`.
- **Fix (UIKit):** `UIAlertAction(title: "Discard Draft", style: .destructive) { _ in self.discard() }` with `UIAlertAction(title: "Cancel", style: .cancel)`.
- **Fix (AppKit):** `alert.addButton(withTitle: "Discard Draft")` then `alert.addButton(withTitle: "Cancel")`.

### PRES-04 · Cancel missing, renamed, styled wrong or made the default

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:alerts#buttons/if-theres-a-destructive-action-include` · `hig:alerts#buttons/place-buttons-where-people-expect` · `hig:alerts#buttons/provide-alternative-ways-to-cancel-an` · `hig:action-sheets#best-practices/if-necessary-provide-a-cancel-button` · `hig:action-sheets#best-practices/make-destructive-choices-visually-prominent`
- **Apple asks:** Whenever a choice can destroy something, include a button titled Cancel as the safe way out, never make it the default, and let the system place it (leading in a row, bottom of a stack or action sheet) so Escape and Command-Period cancel too; destructive choices sit on top of an action sheet with the destructive style.
- **Find in code:** `UIAlertAction\(title: *"Cancel", *style: *\.(?:default|destructive)` · `Button\(\s*"Cancel", *role: *\.destructive` · `\.preferredAction *= *\w*[Cc]ancel` · `(?s)^([ \t]*)(?=\S)[^\n]*\.alert\([^\n]*\{(?=(?:(?!\n\1\}).)*?(?:role:\s*\.destructive|\.destructive\())(?!(?:(?!\n\1\}).)*?(?:role:\s*\.cancel|\.cancel\(|"Cancel"))` · `(?s)UIAlertController\((?=(?:(?!\bpresent\().)*?style:\s*\.destructive)(?!(?:(?!\bpresent\().)*?style:\s*\.cancel)`
- **Confirm:** For SwiftUI `.alert`, the system adds no cancel button of its own: an alert with a destructive button needs `Button("Cancel", role: .cancel)`. The multi-line matches are an `.alert` or a `UIAlertController` with a destructive button and no cancel button. A `.confirmationDialog` adds a dismiss action unless you supply one with the cancel role.
- **Find in app:** In every delete or discard confirmation, a Cancel button is present in the cancel position, Escape (with a hardware keyboard) cancels, and Return doesn't trigger the destructive action.
- **Fix (SwiftUI):** Give the cancelling button the cancel role and the destructive one the destructive role:

      .confirmationDialog("Delete 3 photos?", isPresented: $confirmingDelete, titleVisibility: .visible) {
          Button("Delete Photos", role: .destructive) { deletePhotos() }
          Button("Cancel", role: .cancel) { }
      }

- **Fix (UIKit):** `UIAlertAction(title: "Cancel", style: .cancel)` and `style: .destructive` for the destructive action; don't assign the cancel action to `preferredAction`.
- **Fix (AppKit):** Add the action button first (it gets Return) and then `alert.addButton(withTitle: "Cancel")`, which NSAlert maps to Escape.

### PRES-05 · Action sheet not anchored to its control on iPad

- **Severity:** Critical
- **Platforms:** iPadOS
- **Enforces:** `hig:popovers#best-practices/position-popovers-appropriately` · `hig:action-sheets#best-practices/use-an-action-sheet-not-an` · `asrg:2.1`
- **Apple asks:** On iPad an action sheet appears as a popover whose arrow points straight at the control that opened it, and App Review rejects builds that crash.
- **Find in code:** `preferredStyle: *\.actionSheet`
- **Confirm:** Before `present`, the same code sets `popoverPresentationController?.sourceItem` (iOS 16+), `barButtonItem`, or `sourceView` plus `sourceRect`. With none of them, UIKit raises an exception on iPad and the app crashes.
- **Find in app:** On iPad, trigger every action sheet: each appears as a popover from its button, with no crash.
- **Fix (SwiftUI):** Use `.confirmationDialog(...)` attached to the button (or the view holding it) that triggers it; SwiftUI anchors it.
- **Fix (UIKit):** `sheet.popoverPresentationController?.sourceItem = sender` (a `UIBarButtonItem` or `UIView`, iOS 16+) before `present(sheet, animated: true)`.

### PRES-06 · Full-screen or custom modal without a visible way out

- **Severity:** High
- **Platforms:** iOS, iPadOS, watchOS
- **Enforces:** `hig:modality#best-practices/always-give-people-an-obvious-way` · `hig:modality#best-practices/consider-using-a-full-screen-modal` · `hig:modality#best-practices/make-it-easy-to-identify-a` · `hig:sheets#best-practices/for-complex-or-prolonged-user-flows` · `hig:sheets#final-step/prefer-using-the-page-or-form`
- **Apple asks:** Every modal view needs an obvious exit, normally a button in the top toolbar, and a title naming its task; a full-screen modal suits media, camera views or a complex multistep task, while short tasks fit a sheet. On iPad, a sheet-style task uses the page or form sheet style.
- **Find in code:** `\.fullScreenCover\(` · `modalPresentationStyle *= *\.(?:fullScreen|overFullScreen|overCurrentContext|currentContext|custom)\b`
- **Confirm:** The presented view shows a Cancel, Close or Done button (a full-screen cover can't be swiped away) and a title, and its content justifies covering the screen. A custom or over-current-context style for an ordinary task on iPad should be `.pageSheet` or `.formSheet`.
- **Find in app:** Open each full-screen modal: you can leave without finishing, and the title says what it's for.
- **Fix (SwiftUI):** Wrap the content in `NavigationStack` with `.navigationTitle("Edit Photo")` and `.toolbar { ToolbarItem(placement: .cancellationAction) { Button("Cancel") { dismiss() } } }`, or present a short task with `.sheet` instead.
- **Fix (UIKit):** Embed the view controller in a `UINavigationController` and set `navigationItem.leftBarButtonItem = UIBarButtonItem(systemItem: .cancel, primaryAction: UIAction { [weak self] _ in self?.dismiss(animated: true) })`.

### PRES-07 · Sheet with Done alone, or Cancel and Done in the wrong places

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:sheets#best-practices/provide-an-alternative-to-the-done` · `hig:toolbars#item-groupings/group-navigation-controls-and-critical-actions` · `hig:toolbars#actions/use-the-prominent-style-for-key` · `hig:modality#best-practices/always-give-people-an-obvious-way`
- **Apple asks:** Pair Done with Cancel, or with Back in a multistep flow, and don't show all three; in iPhone and iPad sheets, Cancel goes at the leading edge of the top toolbar and Done at the trailing edge as the one prominent action.
- **Find in code:** `placement: *\.(?:navigationBarLeading|topBarLeading)\)\s*\{\s*Button\(\s*"(?:Done|Save|Add)"` · `placement: *\.(?:navigationBarTrailing|topBarTrailing)\)\s*\{\s*Button\(\s*"(?:Cancel|Close)"` · `leftBarButtonItem *= *UIBarButtonItem\((?:barButtonSystemItem|systemItem): *\.(?:done|save)\b` · `rightBarButtonItem *= *UIBarButtonItem\((?:barButtonSystemItem|systemItem): *\.cancel\b`
- **Confirm:** Single-line toolbar items are matched; also read each sheet's toolbar for a Done or Save with no Cancel or Back.
- **Find in app:** Open every sheet: Done or Save never appears without Cancel or Back, Cancel is on the leading side and Done on the trailing side.
- **Fix (SwiftUI):** `ToolbarItem(placement: .cancellationAction) { Button("Cancel") { dismiss() } }` and `ToolbarItem(placement: .confirmationAction) { Button("Done") { save(); dismiss() } }`; the semantic placements put them where each platform expects.
- **Fix (UIKit):** `navigationItem.leftBarButtonItem = UIBarButtonItem(systemItem: .cancel, primaryAction: cancelAction)` and `navigationItem.rightBarButtonItem = UIBarButtonItem(systemItem: .done, primaryAction: doneAction)`, adding `doneItem.style = .prominent` behind `if #available(iOS 26, *)`.
- **Since:** iOS 26 (only for `UIBarButtonItem.Style.prominent`)

### PRES-08 · Swipe to dismiss turned off, or unsaved work lost when a sheet closes

- **Severity:** High
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:sheets#final-step/support-swiping-to-dismiss-a-sheet` · `hig:modality#best-practices/when-necessary-help-people-avoid-data` · `hig:popovers#best-practices/always-save-work-when-automatically-closing`
- **Apple asks:** Let people swipe a sheet down to close it. Only when that would throw away their changes, hold the sheet and ask with an action sheet that offers to save or discard; a popover that closes by tapping outside keeps what people entered.
- **Find in code:** `\.interactiveDismissDisabled\(\s*(?:true)?\s*\)` · `isModalInPresentation *= *true`
- **Confirm:** An unconditional disable traps people even with nothing to lose; it should depend on unsaved changes and come with a confirmation.
- **Find in app:** Open a sheet, change nothing, swipe down: it closes. Edit something, swipe or tap Cancel: you're asked whether to discard or save. Type in a popover and tap outside: the text is kept.
- **Fix (SwiftUI):** `.interactiveDismissDisabled(hasChanges)` alone makes the sheet bounce back with no question. SwiftUI has no callback for the attempt, so a small bridge to `presentationControllerDidAttemptToDismiss(_:)` shows the same dialog that Cancel shows:

      struct DismissAttemptHandler: UIViewControllerRepresentable {
          var onAttempt: () -> Void
          func makeCoordinator() -> Coordinator { Coordinator() }
          func makeUIViewController(context: Context) -> UIViewController { UIViewController() }
          func updateUIViewController(_ controller: UIViewController, context: Context) {
              context.coordinator.onAttempt = onAttempt
              DispatchQueue.main.async { context.coordinator.attach(to: controller.presentationController) }
          }
          final class Coordinator: NSObject, UIAdaptivePresentationControllerDelegate {
              var onAttempt: () -> Void = {}
              weak var original: UIAdaptivePresentationControllerDelegate?
              func attach(to presentation: UIPresentationController?) {
                  guard let presentation, presentation.delegate !== self else { return }
                  original = presentation.delegate          // keep SwiftUI's own handling
                  presentation.delegate = self
              }
              func presentationControllerDidAttemptToDismiss(_ presentation: UIPresentationController) { onAttempt() }
              override func responds(to selector: Selector!) -> Bool {
                  super.responds(to: selector) || (original?.responds(to: selector) ?? false)
              }
              override func forwardingTarget(for selector: Selector!) -> Any? { original }
          }
      }

      // In the sheet's content
      EditorForm(draft: $draft)
          .interactiveDismissDisabled(hasChanges)
          .background(DismissAttemptHandler { confirmingDiscard = true })
          .confirmationDialog("Discard changes?", isPresented: $confirmingDiscard) {
              Button("Save Changes") { save(); dismiss() }
              Button("Discard Changes", role: .destructive) { dismiss() }
          }

  The toolbar's Cancel button sets `confirmingDiscard = true` when `hasChanges`, and dismisses at once otherwise.
- **Fix (UIKit):** `isModalInPresentation = hasChanges`, and in `presentationControllerDidAttemptToDismiss(_:)` (`UIAdaptivePresentationControllerDelegate`) present an action sheet with Save, Discard Changes and Cancel.

### PRES-09 · More than one modal on screen at a time

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:modality#best-practices/let-people-dismiss-a-modal-view` · `hig:sheets#best-practices/display-only-one-sheet-at-a` · `hig:popovers#best-practices/show-one-popover-at-a-time` · `hig:popovers#best-practices/dont-show-another-view-over-a` · `hig:modality#best-practices/take-care-to-avoid-creating-a`
- **Apple asks:** Close one sheet or popover before showing the next, never cascade popovers or cover one with anything but an alert, and never show two alerts at once; a modal task with steps follows one clear path back.
- **Find in code:** `presentedViewController\??\.present\(`
- **Confirm:** In SwiftUI, also look for a `.sheet` or `.popover` inside the content of another sheet or popover, and several `.alert` modifiers on one view that can be true together.
- **Find in app:** From each sheet and popover, trigger whatever presents something else: the first one closes before the next appears.
- **Fix (SwiftUI):** Drive presentation from one optional `Identifiable` enum, `@State private var activeSheet: ActiveSheet?` with `.sheet(item: $activeSheet) { sheet in … }`; to chain, set `activeSheet = nil` and present the next from `onDismiss:`.
- **Fix (UIKit):** `dismiss(animated: true) { self.present(next, animated: true) }`.

### PRES-10 · Popover kept at compact width

- **Severity:** Medium
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:popovers#ios-ipados/avoid-displaying-popovers-in-compact-views` · `hig:popovers#best-practices/avoid-making-a-popover-too-big`
- **Apple asks:** In compact widths, present the content as a sheet or full-screen modal that uses the whole screen; keep popovers for wide layouts and size them only as large as their content.
- **Find in code:** `\.presentationCompactAdaptation\([^)]*\.(?:popover|none)\b` · `func adaptivePresentationStyle\(for`
- **Confirm:** The adaptation keeps a popover on iPhone or in a narrow iPad window (UIKit: the delegate returns `.none`). A tiny tip bubble is a judgment call; anything with controls or a list should adapt.
- **Find in app:** On iPhone and in a narrow iPad window, each popover appears as a sheet.
- **Fix (SwiftUI):** Remove the override so `.popover` becomes a sheet in compact width, or state it with `.presentationCompactAdaptation(.sheet)` and add `.presentationDetents([.medium, .large])` when half height suits the content.
- **Fix (UIKit):** Remove the `adaptivePresentationStyle(for:traitCollection:)` override or return `.pageSheet` for compact traits.

### PRES-11 · Resizable sheet without a grabber

- **Severity:** Medium
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:sheets#final-step/include-a-grabber-in-a-resizable` · `hig:sheets#final-step/in-an-iphone-app-consider-supporting`
- **Apple asks:** A sheet that rests at more than one height shows a grabber, which tells people it resizes, lets them tap through the detents, and lets VoiceOver users resize it; consider a medium detent on iPhone when the first half of the content is useful on its own.
- **Find in code:** `^(?!.*prefersGrabberVisible).*\.detents *= *\[[^\]]*\.medium` · `\.presentationDragIndicator\(\s*\.hidden\s*\)`
- **Confirm:** UIKit's `prefersGrabberVisible` defaults to false, so a sheet with several detents needs it set. In SwiftUI, a hidden drag indicator on a sheet with several detents is the problem.
- **Find in app:** Open each half-height sheet: a grabber shows at the top, and with VoiceOver you can adjust the sheet's size.
- **Fix (SwiftUI):** `.presentationDetents([.medium, .large])` with `.presentationDragIndicator(.visible)`.
- **Fix (UIKit):** `if let sheet = controller.sheetPresentationController { sheet.detents = [.medium(), .large()]; sheet.prefersGrabberVisible = true }`.

### PRES-12 · Follow-up choices shown as an alert or a menu, or a dialog that scrolls

- **Severity:** Medium
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:alerts#ios-ipados/use-an-action-sheet-not-an` · `hig:action-sheets#ios-ipados/use-an-action-sheet-not-a` · `hig:action-sheets#ios-ipados/avoid-letting-an-action-sheet-scroll` · `hig:alerts#ios-ipados/when-possible-avoid-displaying-an-alert` · `hig:action-sheets#best-practices/aim-to-keep-titles-short-enough`
- **Apple asks:** When an action people started needs a follow-up choice (cancelling an edited draft, for example), offer the options in an action sheet rather than an alert, and not in a menu, which people expect to open themselves; keep titles to one line and buttons few so neither alerts nor action sheets scroll, even at large text sizes.
- **Find in app:** Cancel an edited draft, delete something with options, sign out: the choices come as an action sheet (a popover on iPad), not a three-button alert or a menu that opens by itself. At the largest accessibility text size, no alert or action sheet scrolls.
- **Fix (SwiftUI):** Use a confirmation dialog for the follow-up choice:

      .confirmationDialog("Discard this draft?", isPresented: $confirmingCancel, titleVisibility: .visible) {
          Button("Delete Draft", role: .destructive) { deleteDraft() }
          Button("Save Draft") { saveDraft() }
      }

- **Fix (UIKit):** `UIAlertController(title: nil, message: nil, preferredStyle: .actionSheet)` with the choices and a `.cancel` action, anchored as in PRES-05.
