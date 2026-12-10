# Motion and haptics

Reduce Motion, purposeful and interruptible animation, symbol effects, and haptics that match their
meaning. Draws on motion, playing-haptics, sf-symbols and the cognitive and hearing sections of
accessibility. Using the same haptic for the same event across the app is in `consistency.md`
(CONSIST-05).

### MOTION-01 · Animations respect Reduce Motion

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:accessibility#cognitive/be-cautious-with-fast-moving-and` · `hig:motion#best-practices/make-motion-optional`
- **Apple asks:** Go easy on fast-moving and blinking effects. When Reduce Motion is on, cut back automatic and repeating animation such as zooming, scaling and peripheral motion: tighten springs, track gestures directly, don't animate depth or blurs, and swap slides for fades. Motion must never be the only way important information gets across; back it up with haptics or sound.
- **Find in code:** `\.repeatForever\(` · `\.transition\(\s*\.(scale|move|slide|offset|push)` · `\.(phaseAnimator|keyframeAnimator)\(` · `repeatCount\s*=\s*(\.infinity|Float\.infinity|\.greatestFiniteMagnitude)` · `options:\s*\[[^\]]*\.repeat\b`
- **Confirm:** The view doesn't read `accessibilityReduceMotion` (or `UIAccessibility.isReduceMotionEnabled`, or `NSWorkspace.shared.accessibilityDisplayShouldReduceMotion`) and has no calmer variant. System transitions (navigation pushes, sheets) adapt on their own; custom ones don't.
- **Find in app:** Turn on Settings > Accessibility > Motion > Reduce Motion (System Settings > Accessibility > Display on the Mac): custom slides, zooms, parallax, bounces and loops still play.
- **Fix (SwiftUI):** read the setting and swap movement for a fade:

  ```swift
  @Environment(\.accessibilityReduceMotion) private var reduceMotion

  content
      .transition(reduceMotion ? .opacity : .move(edge: .bottom))
  withAnimation(reduceMotion ? nil : .spring(duration: 0.35, bounce: 0.3)) { isOpen.toggle() }
  ```

- **Fix (UIKit):** check `UIAccessibility.isReduceMotionEnabled` and observe `UIAccessibility.reduceMotionStatusDidChangeNotification`; cross-fade with `UIView.transition(with: view, duration: 0.25, options: .transitionCrossDissolve, animations: update)`.
- **Fix (AppKit):** check `NSWorkspace.shared.accessibilityDisplayShouldReduceMotion` and skip or fade the animation.

### MOTION-02 · Feedback motion is brief and never makes people wait

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:motion#providing-feedback/let-people-cancel-motion` · `hig:motion#providing-feedback/aim-for-brevity-and-precision-in` · `hig:motion#providing-feedback/in-apps-generally-avoid-adding-motion` · `hig:motion#best-practices/add-motion-purposefully-supporting-the-experience` · `hig:motion#providing-feedback/strive-for-realistic-feedback-motion-that`
- **Apple asks:** Add motion only where it helps. Keep feedback animation short and precise, skip extra motion on interactions people repeat often (standard controls already animate subtly), make motion follow the gesture that caused it, and don't make people wait for an animation to finish before they can act.
- **Find in code:** `\.(easeInOut|easeIn|easeOut|linear|spring|smooth|snappy|bouncy)\(\s*duration:\s*([1-9]|0?\.[6-9])` · `withDuration:\s*([1-9]|0?\.[6-9])` · `\.allowsHitTesting\(\s*!\s*\w*[Aa]nimat` · `\.disabled\(\s*\w*[Aa]nimat` · `beginIgnoringInteractionEvents\(`
- **Confirm:** The animation runs on a frequent interaction (every tap, row, tab switch or keystroke) or holds people up: a launch or transition they must sit through, or input blocked until it ends. A one-time animation of that length with a clear purpose is fine. Also check direction: a view revealed by sliding down should be dismissed by sliding up, not sideways.
- **Find in app:** Tap quickly through a flow: you wait on animations, taps during a transition are ignored, or a launch animation plays every time.
- **Fix (SwiftUI):** use short system animations (`withAnimation { }`, `.snappy`, `.smooth`); SwiftUI animations are interruptible, so don't gate input on them; make drags follow the finger with `.interactiveSpring()` and gesture-driven offsets.
- **Fix (UIKit):** `UIViewPropertyAnimator` (interruptible and scrubbable), or `UIView.animate(withDuration: 0.25, delay: 0, options: [.allowUserInteraction, .beginFromCurrentState]) { ... }`.

### MOTION-03 · Haptics match their meaning and accompany visible feedback

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:playing-haptics#best-practices/use-system-provided-haptic-patterns-according` · `hig:playing-haptics#best-practices/prefer-using-haptics-to-complement-other` · `hig:playing-haptics#best-practices/avoid-overusing-haptics` · `hig:playing-haptics#best-practices/in-most-apps-prefer-playing-short` · `hig:accessibility#hearing/use-haptics-in-addition-to-audio` · `hig:accessibility#hearing/augment-audio-cues-with-visual-cues`
- **Apple asks:** Use each system haptic only for its documented meaning: notification patterns for the outcome of a task, selection while a value changes, impact for things physically meeting. If no pattern's meaning fits, use a generic one. Keep haptics in step with the visual and audio feedback they accompany, keep them short and tied to discrete events, and don't overuse them. Pair audio cues with a matching haptic and a visual cue, so people who can't hear them still get the message.
- **Find in code:** `\.notificationOccurred\(` · `\.impactOccurred\(` · `\.selectionChanged\(\)` · `\.sensoryFeedback\(` · `WKInterfaceDevice\.current\(\)\.play\(` · `NSHapticFeedbackManager\.defaultPerformer` · `AudioServicesPlaySystemSound\(`
- **Confirm:** Success, warning and error play for outcomes that really happened, not as a generic tap; selection plays only while a value changes; nothing buzzes on every keystroke, scroll step or view appearance; no extra haptic is added to toggles, pickers or sliders, which already play their own; a sound cue has a matching haptic and something visible on screen.
- **Find in app:** Haptics on plain navigation taps, an error buzz on success, constant buzzing while scrolling, a chime with no haptic, or a sound that is the only sign something happened (try it muted).
- **Fix (SwiftUI):** `.sensoryFeedback(.success, trigger: saveCount)`, `.sensoryFeedback(.error, trigger: errorCount)`, `.sensoryFeedback(.selection, trigger: selectedValue)`; remove haptics added on top of standard controls.
- **Fix (UIKit):** `UINotificationFeedbackGenerator().notificationOccurred(.success)` when the save completes; `UISelectionFeedbackGenerator().selectionChanged()` as a custom picker's value changes.
- **Fix (WatchKit):** `WKInterfaceDevice.current().play(.success)`, choosing from Apple's watchOS types by meaning (success, failure, retry, start, stop, up, down, click, notification).
- **Fix (AppKit):** `NSHapticFeedbackManager.defaultPerformer.perform(.alignment, performanceTime: .default)` when a dragged item snaps into alignment.

### MOTION-04 · Custom haptics are optional and don't disturb recording

- **Severity:** Low
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:playing-haptics#best-practices/make-haptics-optional` · `hig:playing-haptics#best-practices/be-aware-that-playing-haptics-might`
- **Apple asks:** Let people turn haptics off or mute them, and make sure the app still works well without them. Don't let haptic vibration interfere with the camera, gyroscope or microphone.
- **Find in code:** `CHHapticEngine\(` · `setAllowHapticsAndSystemSoundsDuringRecording\(\s*true\s*\)`
- **Confirm:** Custom Core Haptics patterns play with no in-app way to turn them off, or information is carried only by the haptic; or the app allows haptics while it records audio or video.
- **Find in app:** No setting turns the app's custom haptics off; vibration is audible in a recording made in the app.
- **Fix (SwiftUI):** keep custom haptics behind a setting such as `@AppStorage("playsHaptics") private var playsHaptics = true` and start the `CHHapticEngine` only when it's on; give every haptic a visual or audio counterpart.
- **Fix (UIKit):** leave `AVAudioSession.sharedInstance().setAllowHapticsAndSystemSoundsDuringRecording(_:)` at its default of `false` unless the haptic is essential during capture.

### MOTION-05 · Symbol effects run only while they mean something

- **Severity:** Low
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:sf-symbols#animations/apply-symbol-animations-judiciously` · `hig:sf-symbols#animations/make-sure-that-animations-serve-a` · `hig:sf-symbols#animations/use-symbol-animations-to-communicate-information`
- **Apple asks:** Use symbol animations sparingly, each with a clear purpose that fits what its movement suggests; too many overwhelm the interface. Use them to show compactly that something happened or is in progress.
- **Find in code:** `\.symbolEffect\(\s*\.(pulse|breathe|wiggle|rotate|variableColor|bounce|scale)[\w.]*\s*\)` · `\.symbolEffect\([^)]*options:\s*\.repeat(ing|\(\s*\.continuous)`
- **Confirm:** The effect runs all the time (no `isActive:` or `value:`), several symbols on screen animate at once, or the movement contradicts the meaning (a wiggle on something that doesn't need attention).
- **Find in app:** Icons that pulse, breathe or bounce while nothing is happening.
- **Fix (SwiftUI):** `.symbolEffect(.pulse, isActive: isSyncing)`, `.symbolEffect(.bounce, value: unreadCount)`, and `.contentTransition(.symbolEffect(.replace))` for state changes.
- **Fix (UIKit):** `imageView.addSymbolEffect(.pulse)` when the activity starts and `imageView.removeSymbolEffect(ofType: .pulse)` when it ends.
