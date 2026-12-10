# watchOS

What an Apple Watch app needs beyond the shared checks: Always On, vertical paging with the Digital
Crown, toolbar buttons, complications in tinted mode, short action sheets, crown input, workout sessions
and button rows. Draws on `designing-for-watchos`, `always-on`, `complications`, `digital-crown` and
`workouts`, plus the watchOS sections of `buttons`, `layout`, `action-sheets`, `page-controls`,
`scroll-views` and `split-views` (`grep -i 'watchos' apple/headings.tsv`). Checks in other files whose
**Platforms** line includes watchOS still apply. Fixes target watchOS 11.

Every check here is watchOS-only. In a project that also builds for iPhone, iPad or the Mac, confirm that a
match is compiled for the watch target before reporting it.

### WATCH-01 · Always On hides private data, dims the rest and keeps the layout

- **Severity:** High
- **Platforms:** watchOS
- **Enforces:** `hig:always-on#best-practices/hide-sensitive-information` · `hig:always-on#best-practices/keep-other-types-of-personal-information` · `hig:always-on#best-practices/keep-important-content-legible-and-dim` · `hig:always-on#best-practices/maintain-a-consistent-layout` · `hig:always-on#best-practices/gracefully-transition-motion-to-a-resting` · `hig:complications#best-practices/keep-privacy-in-mind`
- **Apple asks:** When the wrist drops, the watch keeps showing the frontmost app and the complications at low brightness, where other people can see them. Redact what people wouldn't want a passerby to read, such as balances or health data, while keeping glanceable values like pace and heart rate during a workout. Dim secondary text, images and fills so the important content stands out, keep the layout the same (show an inactive control as unavailable instead of removing it), update rarely, and let motion settle rather than stop abruptly.
- **Find in code:** `(?s)\bText\([^\n]*?\b(?:balance|accountBalance|accountNumber|cardNumber|heartRate|bloodOxygen|bloodPressure|glucose|diagnosis|medication|salary)\w*\b(?!(?:[^\n]*\n[ \t]*(?=\.))*[^\n]*\.(?:privacySensitive|redacted)\()`
- **Confirm:** The value is personal (money, health, messages) and its screen can be frontmost when the wrist drops. It needs `.privacySensitive()` plus `.redacted(reason: .privacy)` while `isLuminanceReduced` is true (API docs: privacy-sensitive views are redacted under the privacy reason), or a redacted look of its own; a container that already applies the redaction is fine, and so are workout values people expect to glance at. Also read the screen for bright fills and images that stay at full strength, and controls that disappear instead of dimming. In a complication, mark the value `.privacySensitive()` as well (SYS-14 covers widget redaction).
- **Find in app:** On an Apple Watch with Always On, open each screen and lower your wrist: balances and health readings are hidden or replaced, secondary content dims, controls stay in place, and nothing jumps or freezes mid-animation.
- **Fix (SwiftUI):** mark the private values and redact them, and dim the rest, when luminance is reduced:

      @Environment(\.isLuminanceReduced) private var isLuminanceReduced

      VStack(alignment: .leading) {
          Text("Checking")
          Text(account.balance, format: .currency(code: account.currencyCode))
              .font(.title2)
              .privacySensitive()
          Text(account.lastTransaction)
              .foregroundStyle(.secondary)
              .opacity(isLuminanceReduced ? 0.6 : 1)
      }
      .redacted(reason: isLuminanceReduced ? .privacy : [])

### WATCH-02 · Multiple pages scroll vertically with the Digital Crown

- **Severity:** Medium
- **Platforms:** watchOS
- **Enforces:** `hig:page-controls#watchos/use-vertical-pagination-to-separate-multiple` · `hig:scroll-views#watchos/use-tab-views-to-provide-page` · `hig:scroll-views#watchos/prefer-vertically-scrolling-content` · `hig:split-views#watchos/if-your-app-displays-multiple-detail` · `hig:digital-crown#apple-watch/anchor-your-apps-navigation-to-the`
- **Apple asks:** Since watchOS 10, turning the Digital Crown is the main way to move through an app, so lists, scroll views and pages run vertically, with touch as a backup. Split content into a few purposeful pages in a vertical tab view rather than horizontal pages or deep navigation; the system shows a page indicator beside the crown. Detail pages of a list-detail layout go in a vertical tab view too.
- **Find in code:** `\.tabViewStyle\(\s*(?:\.page\b|PageTabViewStyle\()` · `\bScrollView\(\s*\.horizontal\b`
- **Confirm:** The match is compiled for watchOS (a shared view's `.page` style is fine on iPhone). Horizontal pages are a finding; a horizontal scroll view is one when it holds the screen's main content rather than a small strip of items. Also read each `TabView` in watch code: several pages use `.tabViewStyle(.verticalPage)`.
- **Find in app:** Turn the Digital Crown on each screen: it scrolls the content and moves between pages, with the page indicator beside the crown, and no main content needs a sideways swipe.
- **Fix (SwiftUI):** a vertical tab view, one purpose per page:

      TabView(selection: $page) {
          SummaryView().tag(Page.summary)
          HeartRateView().tag(Page.heartRate)
          ControlsView().tag(Page.controls)
      }
      .tabViewStyle(.verticalPage)

### WATCH-03 · Corner buttons are toolbar items

- **Severity:** Medium
- **Platforms:** watchOS
- **Enforces:** `hig:buttons#watchos/use-a-toolbar-to-place-buttons` · `hig:buttons#watchos/use-toolbar-buttons-to-provide-either`
- **Apple asks:** Put buttons that belong in the screen's corners in the toolbar: the system moves the time and title out of their way and gives them the Liquid Glass look that separates them from content. Use these buttons for navigation to related areas or for actions on the view's content.
- **Find in code:** `(?s)\.(?:overlay|background)\(\s*alignment:\s*\.(?:top|bottom)(?:Leading|Trailing)\s*\)\s*\{\s*(?:Button|NavigationLink)\b` · `(?s)\bZStack\(\s*alignment:\s*\.(?:top|bottom)(?:Leading|Trailing)\s*\)\s*\{(?:[^{}]|\{[^{}]*\})*?\b(?:Button|NavigationLink)\b`
- **Confirm:** A button pinned to a corner with an overlay or an aligned `ZStack` competes with the time and title and lacks the toolbar's placement and glass. A badge or decoration in a corner, rather than a control, is fine.
- **Find in app:** On the smallest and largest watch, controls in the top corners sit beside the time without overlapping it, and bottom corner buttons look like the system's toolbar buttons.
- **Fix (SwiftUI):** toolbar placements for the corners:

      NavigationStack {
          TimerList()
              .toolbar {
                  ToolbarItem(placement: .topBarTrailing) {
                      Button("New Timer", systemImage: "plus") { addTimer() }
                  }
                  ToolbarItemGroup(placement: .bottomBar) {
                      Button("Reset", systemImage: "arrow.counterclockwise") { reset() }
                      Spacer()
                      Button("Start", systemImage: "play.fill") { start() }
                  }
              }
      }

### WATCH-04 · Complications read well in tinted mode, with lines at least 2 pt

- **Severity:** Medium
- **Platforms:** watchOS
- **Enforces:** `hig:complications#visual-design/make-sure-images-look-good-in` · `hig:complications#visual-design/recognize-that-people-might-prefer-to` · `hig:color#watchos/recognize-that-people-might-prefer-graphic` · `hig:complications#visual-design/when-creating-complication-content-generally-use` · `hig:complications#best-practices/support-all-complication-families-when-possible` · `hig:complications#best-practices/define-a-different-deep-link-for`
- **Apple asks:** Many people choose tinted complications, where the system desaturates the content and colors it with one tint, so a complication has to say the same thing in tinted mode: don't carry meaning in color alone, and supply a tinted version of any full-color image that doesn't survive desaturation. Draw lines 2 pt or thicker so they read at a glance. Support as many families as you can (an image of the app is enough where you have no data), and give each complication a deep link to its own part of the app.
- **Find in code:** `\.supportedFamilies\(\[[^\]]*\.accessory(?:Circular|Rectangular|Inline|Corner)` · `\blineWidth:\s*(?:0?\.\d+|1(?:\.\d+)?)\s*[,)]`
- **Confirm:** For a complication's family list, read its views: the part that should take the tint has `.widgetAccentable()`, status shows by shape or text as well as color, and `@Environment(\.widgetRenderingMode)` gives `.accented` its own look where needed. A list missing families the data could fill is a lead. Each complication sets its own `.widgetURL` (SYS-02 matches the widget itself). Thin `lineWidth` values matter in complication views; in app screens they're a design call. Full-color image rendering (`.widgetAccentedRenderingMode(.fullColor)`) is SYS-03's match.
- **Find in app:** On a watch face set to a tinted color, each complication still shows its data clearly, rings and gauges stay readable, and tapping each opens its own screen.
- **Fix (SwiftUI):** accent the data, keep lines thick, and link each complication to its screen:

      Gauge(value: entry.fraction) {
          Image(systemName: "figure.walk")
      } currentValueLabel: {
          Text("\(entry.percent)%")
      }
      .gaugeStyle(.accessoryCircular)
      .widgetAccentable()
      .widgetURL(URL(string: "myapp://steps"))

  Custom rings use `Circle().trim(from: 0, to: entry.fraction).stroke(.tint, lineWidth: 2)` or thicker, and the configuration lists `.supportedFamilies([.accessoryCircular, .accessoryCorner, .accessoryRectangular, .accessoryInline])`.

### WATCH-05 · Action sheets have at most four buttons, Cancel included

- **Severity:** Medium
- **Platforms:** watchOS
- **Enforces:** `hig:action-sheets#watchos/avoid-displaying-more-than-four-buttons`
- **Apple asks:** On Apple Watch, an action sheet shows four buttons at most, counting the Cancel button it always needs, so offer three choices or fewer; with fewer buttons people see every option at once.
- **Find in code:** `(?s)\.confirmationDialog\([^{\n]*\{(?!(?:[^{}]|\{[^{}]*\})*?role:\s*\.cancel)(?:(?:[^{}]|\{[^{}]*\})*?\bButton\b){4}` · `(?s)\.confirmationDialog\([^{\n]*\{(?:(?:[^{}]|\{[^{}]*\})*?\bButton\b){5}`
- **Confirm:** Count the buttons the dialog really shows, including one per item of a `ForEach`. A dialog includes a standard dismiss action unless one of its buttons has the cancel role (API docs), so four buttons of your own and no cancel role make five.
- **Find in app:** Open each confirmation on the watch: no more than four buttons, Cancel included, and none needs scrolling to reach.
- **Fix (SwiftUI):** three choices at most, with the rest one step further:

      .confirmationDialog("Share Workout", isPresented: $showShare) {
          Button("Messages") { share(.messages) }
          Button("Mail") { share(.mail) }
          Button("More…") { showAllShareOptions = true }
      }

### WATCH-06 · Digital Crown input shows its effect and keeps the default haptics

- **Severity:** Low
- **Platforms:** watchOS
- **Enforces:** `hig:digital-crown#apple-watch/provide-visual-feedback-in-response-to` · `hig:digital-crown#apple-watch/update-your-interface-to-match-the` · `hig:digital-crown#apple-watch/use-the-default-haptic-feedback-when` · `hig:digital-crown#apple-watch/consider-using-the-digital-crown-to`
- **Apple asks:** When the crown changes a value, show the change as it turns, at a pace that follows how fast people turn it, so they can stop exactly where they want. Keep the system's haptic detents unless they clash with your animation. Where the crown doesn't need to scroll, it can inspect data, such as moving through time.
- **Find in code:** `\.digitalCrownRotation\(` · `\bisHapticFeedbackEnabled:\s*false\b` · `\bWKCrownSequencer\b`
- **Confirm:** The bound value drives something visible on the same screen (a number, a gauge, a time) that updates while the crown turns; the view is `.focusable()` so it receives crown input (API docs); `by:` and `sensitivity:` let people land on a value; haptics are off only where the detents fight the animation. `WKCrownSequencer` is WatchKit's older API, and the same questions apply.
- **Find in app:** Turn the crown slowly and then quickly on each crown-driven control: the value on screen follows at once, faster turns move it faster, and the detents feel like the system's.
- **Fix (SwiftUI):** a visible value bound to the crown, with the default haptics:

      VStack {
          Text("Volume")
          Text(volume, format: .number.precision(.fractionLength(0)))
              .font(.largeTitle)
      }
      .focusable()
      .digitalCrownRotation($volume, from: 0, through: 10, by: 1, sensitivity: .medium)

### WATCH-07 · Workouts keep easy controls, end with a summary and drop sessions of a few seconds

- **Severity:** Medium
- **Platforms:** watchOS
- **Enforces:** `hig:workouts#best-practices/in-a-watchos-fitness-app-use` · `hig:workouts#best-practices/avoid-distracting-people-from-a-workout` · `hig:workouts#best-practices/use-a-distinct-visual-appearance-to` · `hig:workouts#best-practices/provide-workout-controls-that-are-easy` · `hig:workouts#best-practices/provide-a-summary-at-the-end` · `hig:workouts#best-practices/discard-extremely-brief-workout-sessions` · `hig:workouts#best-practices/make-sure-text-is-legible-for`
- **Apple asks:** Run workouts in a workout session, so the app stays on screen between wrist raises, and show the data people care about most. Give the active session a look people recognize at a glance, keep pause, resume and end easy to find and tap, and make it clear when the session starts and stops. Leave out anything unrelated during the workout, and use large, high-contrast text people can read while moving. End with a summary of what was recorded, and when a session ends a few seconds after it began, discard it or ask whether to keep it.
- **Find in code:** `\.finishWorkout\(` · `\bHKWorkoutSession\(healthStore:`
- **Confirm:** Before `finishWorkout`, the code checks the elapsed time and calls `discardWorkout()` (or asks) for a session of a few seconds; the threshold is a judgment call. After it, a summary screen shows the recorded values. The session's screens put pause, resume and end on their own page or in the toolbar (WATCH-02, WATCH-03), and the metrics page leaves out the app's other navigation. Activity rings in the summary are TECH-14's.
- **Find in app:** Start a workout and end it within five seconds: nothing is saved, or the app asks. Start a real one: the metrics page looks distinct and reads at arm's length while moving, and pause and end are one swipe or tap away. End it: a summary appears.
- **Fix (HealthKit):** discard accidental sessions and show a summary:

      func endWorkout() async throws {
          session.end()
          try await builder.endCollection(at: .now)
          if builder.elapsedTime < 10 {          // judgment: a session this short was started by mistake
              builder.discardWorkout()
              return
          }
          if let workout = try await builder.finishWorkout() {
              summary = WorkoutSummary(workout)  // shown as the next screen
          }
      }

  `builder` is the session's `HKLiveWorkoutBuilder`.

### WATCH-08 · Primary actions span the width, and rows hold at most two text or three glyph buttons

- **Severity:** Low
- **Platforms:** watchOS
- **Enforces:** `hig:buttons#watchos/prefer-buttons-that-span-the-width` · `hig:buttons#watchos/use-the-same-height-for-vertical` · `hig:layout#watchos/avoid-placing-more-than-two-or`
- **Apple asks:** Give a primary action a button that spans the screen, which looks better and is easier to tap. Put no more than three glyph buttons, or two text buttons, side by side; two short text buttons can share a row on a screen that doesn't scroll, at the same height and with short titles or images. Stacked one- and two-line text buttons share one height.
- **Find in code:** `(?s)\bHStack\b[^{\n]*\{(?:(?:[^{}]|\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})*?\bButton\b){3}`
- **Confirm:** Three or more buttons in one row: text buttons allow two per row, glyph-only buttons three. Two text buttons side by side are fine only on a screen that doesn't scroll, and they share a height. A primary action shown as a small button rather than a full-width one is also a finding.
- **Find in app:** On the smallest supported watch, button rows don't truncate their titles, primary actions run edge to edge, and stacked buttons line up at one height.
- **Fix (SwiftUI):** a full-width primary action and a row of three glyph buttons:

      VStack {
          Button { start() } label: {
              Text("Start Workout").frame(maxWidth: .infinity)
          }
          HStack {
              Button("Lap", systemImage: "flag") { lap() }
              Button("Pause", systemImage: "pause.fill") { pause() }
              Button("End", systemImage: "xmark") { end() }
          }
          .labelStyle(.iconOnly)
      }
