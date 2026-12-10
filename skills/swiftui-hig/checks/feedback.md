# Feedback

Telling people what's happening: progress, loading, failures, activity inside buttons, undo, rating
requests, tips and tooltips. Draws on feedback, loading, progress-indicators, undo-and-redo,
offering-help, ratings-and-reviews and buttons. Error and empty-state wording is in `writing.md`;
hand-built spinners are in `use-apple-components.md`.

### FDBK-01 · Work with a known size shows determinate progress and can be stopped

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:progress-indicators#best-practices/when-possible-use-a-determinate-progress` · `hig:progress-indicators#best-practices/when-possible-switch-a-progress-bar` · `hig:progress-indicators#best-practices/be-as-accurate-as-possible-when` · `hig:progress-indicators#best-practices/when-its-feasible-let-people-halt` · `hig:progress-indicators#best-practices/let-people-know-when-halting-a` · `hig:loading#showing-progress/clearly-communicate-that-content-is-loading` · `hig:progress-indicators#best-practices/dont-switch-from-the-circular-style`
- **Apple asks:** When you can measure a task (a download, upload, export or import), show a determinate indicator, switch to one as soon as the total becomes known, and keep its pace honest. Offer Cancel when stopping is harmless, add Pause when stopping would lose work, and confirm before a cancel throws progress away. Don't morph a spinner into a bar; the shapes differ too much.
- **Find in code:** `\.(?:download|upload)\((?:for|from):` · `\b(?:download|upload)Task\(with:` · `\.exportAsynchronously\b` · `AVAssetExportSession\(`
- **Confirm:** While that transfer or export runs, the screen shows `ProgressView()` with no value, or nothing at all, or offers no way to stop it.
- **Find in app:** A spinner during a long download or export, a bar that races to 90% and then sits, a spinner that turns into a bar midway, or no Cancel button.
- **Fix (SwiftUI):** show the task's own `Progress` and a way out:

      let task = session.downloadTask(with: url)
      // ...
      VStack {
          ProgressView(task.progress)
          Button("Cancel", role: .cancel) { task.cancel() }
      }

- **Fix (UIKit):** `progressView.observedProgress = task.progress` on a `UIProgressView`, plus a Cancel button that calls `task.cancel()`.
- **Fix (AppKit):** an `NSProgressIndicator` with `isIndeterminate = false`, its `doubleValue` driven by `task.progress.fractionCompleted`.

### FDBK-02 · Screens show something at once and stay usable while loading

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:loading#best-practices/show-something-as-soon-as-possible` · `hig:loading#best-practices/let-people-do-other-things-in` · `hig:loading#watchos/as-much-as-possible-avoid-showing` · `hig:feedback#watchos/avoid-displaying-an-indeterminate-progress-indicator` · `hig:feedback#best-practices/consider-integrating-status-feedback-into-your`
- **Apple asks:** Don't make people stare at an empty screen until everything has loaded: show placeholders or what you already have, fill in as content arrives, and keep the rest of the app usable. Status belongs near what it describes. On Apple Watch, aim to show content immediately; a brief indicator beats a blank screen, but avoid spinners for long waits and promise a notification instead.
- **Find in code:** `if\s+!?(?:self\.)?(?:\w+\.)?is(?:Loading|Fetching|Refreshing)\s*\{` · `\.disabled\(\s*(?:self\.)?(?:\w+\.)?is(?:Loading|Fetching)\s*\)`
- **Confirm:** The branch replaces the whole screen with a spinner or nothing, rather than showing placeholders or cached data; or the `disabled` covers a whole screen, tab view or navigation stack rather than one control.
- **Find in app:** Open each main screen on a slow network (Network Link Conditioner): a blank view or a lone centered spinner first, or tabs and navigation that stop responding while data loads. On Apple Watch, a spinner each time the app opens.
- **Fix (SwiftUI):** placeholders that take the shape of the content:

      List(items.isEmpty ? Item.placeholders : items) { item in
          ItemRow(item)
      }
      .redacted(reason: items.isEmpty && isLoading ? .placeholder : [])

  On watchOS, show the last cached values immediately and refresh them in the background.
- **Fix (UIKit):** apply a snapshot of cached or skeleton cells right away, then the real snapshot when it arrives; leave the tab bar and navigation enabled.

### FDBK-03 · Failures are shown to people, not only logged

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:feedback#best-practices/show-people-when-a-command-cant` · `hig:feedback#best-practices/make-sure-all-feedback-is-accessible` · `hig:feedback#best-practices/use-alerts-to-deliver-critical-and`
- **Apple asks:** When something people asked for can't be done, tell them, and help them understand why. Match the interruption to the importance: inline status for most problems, an alert only for critical and ideally actionable ones. Deliver feedback in more than one way (text plus color, sound or haptics) so it reaches everyone.
- **Find in code:** `catch\s*\{\s*\}` · `catch\s*\{\s*(?:print|debugPrint|NSLog|os_log)\(` · `(?<![.\w])(?:print|debugPrint|NSLog)\(\s*"[^"]*(?i:error|failed|failure|couldn['’]?t|unable)` · `try\?\s+await\s+[\w.]*\.(?:save|send|upload|delete|submit|post|purchase|signIn|login)\w*\(`
- **Confirm:** The failing work was started by the person (save, send, sign in, purchase, delete) and nothing on screen says it failed. Background work that retries on its own doesn't need UI.
- **Find in app:** Turn on Airplane Mode and repeat each main action: the app should say what failed and offer Try Again, not silently do nothing.
- **Fix (SwiftUI):** keep the error and show it where the action happened:

      do {
          try await outbox.send(message)
      } catch {
          sendError = error.localizedDescription   // shown inline under the message, with Try Again
          failureCount += 1
      }
      // on the view:
      .sensoryFeedback(.error, trigger: failureCount)

  Use `.alert` only when the failure needs a decision now.
- **Fix (UIKit):** an inline status label or `UIContentUnavailableConfiguration` with a retry button, plus `UINotificationFeedbackGenerator().notificationOccurred(.error)`.

### FDBK-04 · Buttons that start slow work show activity in place

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:buttons#ios-ipados/configure-a-button-to-display-an` · `hig:progress-indicators#macos/prefer-an-activity-indicator-spinner-to`
- **Apple asks:** When a tap starts something that doesn't finish at once, show an activity indicator inside the button, optionally with a changed label such as Checking Out…, so the wait is explained without extra interface. On the Mac, a small spinner next to the control does the same job.
- **Find in code:** `Button\([^)]*\)\s*\{\s*Task\s*\{` · `Button\s*\{\s*Task\s*\{`
- **Confirm:** While the task runs, the button shows no activity and still accepts taps.
- **Find in app:** On a slow network, tap Pay, Sign In or Send: the button looks idle, and a second tap sends twice.
- **Fix (SwiftUI):**

      Button {
          Task {
              isCheckingOut = true
              await checkout()
              isCheckingOut = false
          }
      } label: {
          if isCheckingOut {
              HStack { ProgressView(); Text("Checking Out…") }
          } else {
              Text("Check Out")
          }
      }
      .disabled(isCheckingOut)

- **Fix (UIKit):** while working, `button.configuration?.showsActivityIndicator = true`, `button.configuration?.title = "Checking Out…"` and `button.isEnabled = false`.
- **Fix (AppKit):** a small `NSProgressIndicator` with `style = .spinning` beside the button, and `button.isEnabled = false` until done.

### FDBK-05 · Progress and refresh labels add information

- **Severity:** Low
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:progress-indicators#best-practices/if-its-helpful-display-a-description` · `hig:progress-indicators#refresh-content-controls/supply-a-short-title-only-if` · `hig:progress-indicators#refresh-content-controls/perform-automatic-content-updates` · `hig:progress-indicators#macos/avoid-labeling-a-spinning-progress-indicator`
- **Apple asks:** A progress description is optional; when you add one, make it short and specific, never a vague word like loading or authenticating. A refresh control's title, if any, tells people something worth knowing (such as when content last updated), not how to pull. On the Mac, spinners rarely need a label. Refresh content automatically as well, so people don't have to pull for every update.
- **Find in code:** `ProgressView\(\s*"(?i:loading|please wait|authenticating|processing|working)(?:\.\.\.|…)?"\s*\)` · `(?i)"(?:pull|swipe)(?: down)? to refresh[.!]?"` · `(?i)"release to refresh[.!]?"`
- **Confirm:** The label repeats what the spinner already says, or explains the pull gesture.
- **Find in app:** Spinners captioned Loading…; a refresh control that says Pull to refresh; a feed that changes only when pulled.
- **Fix (SwiftUI):** `ProgressView()` with no caption, or a specific one such as `ProgressView("Downloading 3 of 12 Photos")`; `.refreshable { await feed.reload() }` plus a periodic update:

      .task {
          while !Task.isCancelled {
              await feed.reload()
              try? await Task.sleep(for: .seconds(300))
          }
      }

- **Fix (UIKit):** no `attributedTitle` on the `UIRefreshControl`, or one with value, such as `NSAttributedString(string: "Updated 5 minutes ago")`.

### FDBK-06 · Undo is unlimited, named, and on the standard commands

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:undo-and-redo#best-practices/help-people-predict-the-results-of` · `hig:undo-and-redo#best-practices/let-people-undo-multiple-times` · `hig:undo-and-redo#best-practices/show-the-results-of-an-undo` · `hig:undo-and-redo#best-practices/provide-undo-and-redo-buttons-only` · `hig:undo-and-redo#ios-ipados/avoid-redefining-standard-gestures-for-undo` · `hig:undo-and-redo#ios-ipados/briefly-and-precisely-describe-the-operation` · `hig:undo-and-redo#macos/place-undo-and-redo-commands-in` · `hig:undo-and-redo#best-practices/consider-giving-people-the-option-to`
- **Apple asks:** Let people undo every step back to a logical starting point, name what each undo reverses (Undo Typing, Redo Bold) so the result is predictable, and bring the restored content into view. Keep the system's routes: the Edit menu with Command-Z and Shift-Command-Z on the Mac, three-finger swipes and shake on iPhone. Add undo buttons only when they're really needed, with the standard symbols, in a toolbar. Where many small adjustments add up to one change, consider letting a single undo revert them together.
- **Find in code:** `levelsOfUndo\s*=\s*[1-9]` · `registerUndo\(withTarget:` · `applicationSupportsShakeToEdit\s*=\s*false` · `override func motionEnded\(` · `Button\(\s*"(?:Undo|Redo)"(?![^)]*arrow\.uturn)`
- **Confirm:** A `registerUndo` with no `setActionName` after it; a cap on undo levels; shake turned off or used for something else; undo buttons with nonstandard symbols or outside a toolbar.
- **Find in app:** Make three edits and undo three times; the Edit menu (or the shake alert on iPhone) should name each step. Shake an iPhone after editing: the undo alert should appear.
- **Fix (SwiftUI):**

      @Environment(\.undoManager) private var undoManager

      func rename(_ note: Note, to newTitle: String) {
          let oldTitle = note.title
          note.title = newTitle
          undoManager?.registerUndo(withTarget: note) { $0.title = oldTitle }
          undoManager?.setActionName("Rename")
      }

  Group a drag of a slider into one step with `undoManager?.beginUndoGrouping()` and `endUndoGrouping()`. With SwiftData, `.modelContainer(for: Note.self, isUndoEnabled: true)`. If buttons are needed: `Button("Undo", systemImage: "arrow.uturn.backward") { undoManager?.undo() }` in `.toolbar`.
- **Fix (UIKit):** leave `levelsOfUndo` at 0 (unlimited), call `setActionName(_:)` after every registration, and keep shake-to-undo on.
- **Fix (AppKit):** use the window's `undoManager` so the standard Edit menu items and shortcuts work, with `setActionName(_:)` for each change.

### FDBK-07 · Ratings come only from the system prompt

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:ratings-and-reviews#best-practices/prefer-the-system-provided-prompt` · `asrg:5.6.1`
- **Apple asks:** Ask for ratings with the system's review request, which checks for earlier feedback, lets people opt out and limits how often it appears. App Review doesn't allow custom review prompts.
- **Find in code:** `(?i)"[^"]*\b(?:rate us|rate (?:this|our) app|leave (?:us )?a review|enjoying [^"]*\?|(?:love|like) (?:this|the|our) app\?|do you (?:like|love|enjoy))`
- **Confirm:** A custom alert, sheet or banner asks for stars or a review, or a question such as Enjoying the app? decides whether the system prompt appears. A plain Write a Review row in Settings that opens the App Store page is allowed.
- **Find in app:** A home-made star dialog, or a two-step sheet that sends happy people to the system prompt and unhappy ones to a feedback form.
- **Fix (SwiftUI):** `@Environment(\.requestReview) private var requestReview`, then `requestReview()` at the right moment (FDBK-08).
- **Fix (UIKit):** `AppStore.requestReview(in: windowScene)`.

### FDBK-08 · The rating request waits for engagement and a natural pause

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:ratings-and-reviews#best-practices/ask-for-a-rating-only-after` · `hig:ratings-and-reviews#best-practices/avoid-interrupting-people-while-theyre-performing` · `hig:ratings-and-reviews#best-practices/avoid-pestering-people` · `hig:onboarding#additional-requests/prefer-letting-people-experience-your-app`
- **Apple asks:** Request a rating once people have clearly engaged with the app, for instance by finishing a level or a meaningful task; never at first launch or during onboarding. Wait for a natural break rather than interrupting a task, and let a week or two, at minimum, pass between requests.
- **Find in code:** `requestReview\(` · `SKStoreReviewController\.requestReview`
- **Confirm:** The call runs at launch, in the first screen's `onAppear` or `task`, in onboarding, in the middle of a task (editing, checkout), or from a button; or nothing gates it on engagement and time since the last request.
- **Find in app:** A rating prompt on first launch, during onboarding, or over a task in progress.
- **Fix (SwiftUI):**

      @Environment(\.requestReview) private var requestReview
      @AppStorage("completedTrips") private var completedTrips = 0
      @AppStorage("lastReviewRequest") private var lastReviewRequest = 0.0

      func tripFinished() {
          completedTrips += 1
          let now = Date().timeIntervalSince1970
          if completedTrips >= 5, now - lastReviewRequest > 14 * 24 * 3600 {
              lastReviewRequest = now
              requestReview()
          }
      }

- **Fix (UIKit):** the same gate around `AppStore.requestReview(in: windowScene)`, called after the task's completion screen appears.

### FDBK-09 · Tips and tooltips are short, targeted and paced

- **Severity:** Low
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:offering-help#creating-tips/define-rules-to-help-ensure-your` · `hig:offering-help#creating-tips/make-tips-short-actionable-and-engaging` · `hig:offering-help#creating-tips/use-tips-for-simple-features` · `hig:offering-help#creating-tips/if-theres-an-image-or-symbol` · `hig:offering-help#macos-visionos/explain-the-action-or-task-the` · `hig:offering-help#macos-visionos/in-general-avoid-repeating-a-controls` · `hig:offering-help#macos-visionos/use-sentence-case`
- **Apple asks:** Use tips for simple features, keep them to one or two action-oriented sentences with nothing promotional, and show them only to people who'll benefit, at a measured pace such as once a day. If a symbol is associated with the feature, include its filled variant. On the Mac, a tooltip briefly explains what the control does, starts with a verb, uses sentence case and doesn't repeat the control's name; aim for about 60 to 75 characters at most.
- **Find in code:** `Tips\.configure\(\s*\)` · `Tips\.showAllTipsForTesting\(\)` · `\.displayFrequency\(\.immediate\)` · `\.help\("[^"]{76,}"\)`
- **Confirm:** `Tips.configure()` without options shows tips immediately; `showAllTipsForTesting()` outside `#if DEBUG`; a `Tip` with no `rules`; a tooltip that is long, title-cased or just repeats the button's title.
- **Find in app:** Several tips at once on first launch; a tip for a feature already used; a Mac tooltip that only restates the button name.
- **Fix (SwiftUI):**

      try? Tips.configure([.displayFrequency(.daily)])

      struct FavoriteTip: Tip {
          @Parameter static var hasFavorited: Bool = false
          var title: Text { Text("Save as Favorite") }
          var message: Text? { Text("Tap the star to find this recipe again in Favorites.") }
          var image: Image? { Image(systemName: "star.fill") }
          var rules: [Rule] { #Rule(Self.$hasFavorited) { $0 == false } }
      }

  Mac tooltip: `.help("Show the files shared with you")`.
- **Fix (AppKit):** `button.toolTip = "Reset the sidebar to its original layout"`.

### FDBK-10 · Warnings are kept for unexpected, irreversible loss

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:feedback#best-practices/warn-people-when-they-initiate-a` · `hig:feedback#best-practices/when-it-makes-sense-confirm-that` · `hig:alerts#best-practices/avoid-displaying-alerts-for-common-undoable`
- **Apple asks:** Warn people when something they start could lose data in a way they wouldn't expect and can't undo; don't warn when the loss is the plain, expected result of the action, or when it can be undone. Likewise, confirm that a task finished only when it matters, because people assume success and mostly need to hear about failure.
- **Find in code:** `(?i)"(?:are you sure|do you really want)[^"]*"` · `(?i)"[^"]*\bsuccessfully (?:saved|updated|deleted|added|created)\b[^"]*"`
- **Confirm:** The warning guards an action whose result is expected (deleting the item the person just chose to delete) or undoable, or a success message interrupts a routine action. A warning before unexpected, permanent loss (overwriting a file, discarding unsaved work, deleting an account) is right. Alerts that only report success are PRES-02's match.
- **Find in app:** Delete one item: an Are you sure? alert every time even though Undo exists. Save: a Saved! alert after every save.
- **Fix (SwiftUI):** delete at once and offer undo (FDBK-06). Keep a dialog for large or permanent deletions:

      .confirmationDialog("Delete 24 Photos?", isPresented: $confirmDelete, titleVisibility: .visible) {
          Button("Delete 24 Photos", role: .destructive) { deleteSelection() }
      } message: {
          Text("This can’t be undone.")
      }

  Show routine success inline (a checkmark or a status line), or not at all.
