# Simulator workflow

Check the running app instead of guessing from code or screenshots. This needs the Claude app's iOS
Simulator tool. Claude's command sandbox blocks `xcrun simctl`, so any `simctl` command below runs in
the app's terminal panel, with the user's approval. Without the Simulator tool (for example in the
Claude Code CLI), skip this workflow and list it under *Not checked*.

1. **Open, build, launch.** Attach the Simulator panel first, then build the app (with the Simulator
   build tool or `xcodebuild` in the terminal panel) and launch it.
2. **Look at every main screen in each state that matters:**
   - light and dark (the Simulator tool's appearance setting);
   - portrait and landscape (rotate);
   - iPhone and iPad when the app supports iPad (`TARGETED_DEVICE_FAMILY` includes 2);
   - the largest accessibility text size: `xcrun simctl ui booted content_size accessibility-extra-extra-extra-large`
     in the terminal panel. Reset it afterwards with `xcrun simctl ui booted content_size large`.
     Alternatively, in a debug build, apply `.environment(\.dynamicTypeSize, .accessibility5)` to the
     root view temporarily;
   - Increase Contrast: `xcrun simctl ui booted increase_contrast enabled`, then `disabled`.
3. **Walk the main flows** by tapping through them: onboarding, the core task, settings, errors. At each
   screen, apply the **Find in app** lines of the relevant checks.
4. **Measure from screenshots:** points = pixels ÷ scale (3× on most iPhones, 2× on iPad). Compute
   contrast from sampled colors and say it's sampled.
5. **Apple's own accessibility audit.** If the project has a UI test target, or the user agrees to add
   one, use this test:

   ```swift
   func testAccessibilityAudit() throws {
       let app = XCUIApplication()
       app.launch()
       try app.performAccessibilityAudit()
   }
   ```

   Run it in the terminal panel:
   `xcodebuild test -scheme <Scheme> -destination 'platform=iOS Simulator,name=<device>'`.
   This needs iOS 17 or later and Xcode 15 or later. Report each issue it raises.
6. **Reset** any setting you changed, such as the text size or contrast.
