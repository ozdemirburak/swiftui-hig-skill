# Privacy, launch, onboarding and accounts

Permission requests and purpose strings, pre-permission and tracking screens, the launch screen,
onboarding, sign-in timing, account deletion, Sign in with Apple placement and data, biometric
wording, keychain storage, and settings that duplicate the system's. Draws on privacy, launching,
onboarding, managing-accounts, sign-in-with-apple and settings, plus App Review 4.8, 5.1.1 and 5.1.2.
Drawing the Sign in with Apple button itself is in `use-apple-components.md`.

### PRIV-01 · Permission is requested in context, and only for what the feature needs

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:privacy#requesting-permission/request-permission-only-when-your-app` · `hig:privacy#requesting-permission/avoid-requesting-permission-at-launch-unless` · `hig:privacy#best-practices/request-access-only-to-data-that` · `hig:onboarding#additional-requests/if-your-app-or-game-needs` · `hig:privacy#location-button/consider-using-the-location-button-to` · `asrg:5.1.1`
- **Apple asks:** Ask for access when people first use the feature that needs it, not at launch, unless the app can't work at all without it (then onboarding can explain why first). Ask for no more than the feature needs, as narrowly as possible, and where you can, use out-of-process pickers or the location button instead of broad access.
- **Find in code:** `\.request(?:WhenInUse|Always)Authorization\(\)` · `\.requestAccess\((?:for|to):` · `PHPhotoLibrary\.requestAuthorization\(` · `\.requestAuthorization\(options:` · `requestFullAccessTo(?:Events|Reminders)\(` · `\.requestAuthorization\(toShare:` · `ATTrackingManager\.requestTrackingAuthorization` · `requestRecordPermission\b`
- **Find in plist:** `<key>NSLocationAlways\w*UsageDescription</key>` · `<key>NSPhotoLibraryUsageDescription</key>` · `<key>NSContactsUsageDescription</key>`
- **Confirm:** The request runs from `application(_:didFinishLaunchingWithOptions:)`, the `App` initializer, the first screen's `onAppear` or `task`, or a batch of requests in a row, rather than from the action that needs the data. For the plist leads: Always location without a background feature, or full photo or contact access where `PhotosPicker`, `PHPickerViewController` or `CNContactPickerViewController` would do.
- **Find in app:** Fresh install: system permission alerts before you've touched any feature, or several in a row.
- **Fix (SwiftUI):** request from the feature, or avoid the request entirely:

      Button("Scan Receipt", systemImage: "camera") {
          Task {
              if await AVCaptureDevice.requestAccess(for: .video) { showScanner = true }
          }
      }
      PhotosPicker("Choose Photo", selection: $item, matching: .images)   // no library permission

  For one-time location, `LocationButton(.currentLocation) { manager.requestLocation() }` (CoreLocationUI, iOS and watchOS).
- **Fix (UIKit):** call `locationManager.requestWhenInUseAuthorization()` from the action that needs location; `CLLocationButton` for one-off use.

### PRIV-02 · Purpose strings explain the specific use

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:privacy#requesting-permission/write-copy-that-clearly-describes-how` · `hig:privacy#best-practices/be-transparent-about-how-your-app` · `asrg:5.1.1`
- **Apple asks:** The text in a permission alert (the purpose string) says exactly how the app uses the data or capability, in one brief, complete, specific sentence: sentence case, active voice, ending with a period. App Review expects purpose strings to describe the use clearly and completely.
- **Find in plist:** `<key>NS\w+UsageDescription</key>` · `(?:<string>|</key>\s*")(?i:(?:this app |we |the app |\$\(\w+\) )?(?:needs?|requires?|uses?|wants?|would like) (?:access to |to access |to use )?(?:your |the )?(?:camera|microphone|location|photos?|photo library|contacts|calendars?|reminders|bluetooth|health data|motion data)\.?)(?:</string>|")`
- **Confirm:** Read every usage string (also in `InfoPlist.xcstrings`; the scan shows `INFOPLIST_KEY_NS…UsageDescription` build settings from `project.pbxproj` as the same keys). A finding is a string that names the resource but not the feature, is empty or a placeholder, isn't a full sentence, or is in passive voice. REVIEW-02 reads these same matches for App Review's purpose-string rules.
- **Find in app:** Each permission alert: does it say what you get, such as scanning receipts or tagging photo locations?
- **Fix (Info.plist):** `<key>NSCameraUsageDescription</key><string>The camera scans receipts so you can add expenses without typing.</string>`; localize it in `InfoPlist.xcstrings`.

### PRIV-03 · Screens before a permission or tracking alert don't steer the answer

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:privacy#pre-alert-screens-windows-or-views/include-only-one-button-and-make` · `hig:privacy#pre-alert-screens-windows-or-views/dont-include-additional-actions-in-your` · `hig:privacy#tracking-requests/never-precede-the-system-provided-alert` · `asrg:5.1.2`
- **Apple asks:** A custom screen shown before a system permission alert has a single button, titled with a neutral word such as Continue or Next, that opens the alert; never Allow or anything that mimics the alert's own button, and no other action such as Close or Not Now unless it's needed to obtain a legal consent. Before the tracking alert, never use incentives, fake alerts, pictures of the alert or arrows pointing at its buttons; App Review rejects these, and features can't depend on granting tracking. A consent screen shown before or after the tracking alert to comply with local privacy law is allowed.
- **Find in code:** `Button\(\s*(?:String\(localized:\s*)?"(?:Allow|Allow Access|Allow Tracking|Grant Access|Enable Tracking)\b` · `(?i)"[^"]*\btrack(?:ing)?\b[^"]*\b(?:reward|coins?|bonus|free|unlock|discount|points)\b[^"]*"` · `(?i)Image\("[^"]*(?:att|tracking|permission)[^"]*(?:alert|prompt|popup)[^"]*"\)`
- **Confirm:** The match is on a custom pre-permission or pre-tracking screen. Look at the whole screen for a second button (Not Now, Skip, Close), an incentive, or an image of the system alert. A second control that exists only to obtain a legally required consent, or a consent screen that local privacy law requires before or after the tracking alert, is allowed.
- **Find in app:** Before each permission alert: a screen with two choices, an Allow button that isn't the system's, a reward for allowing tracking, or a drawing of the alert with an arrow.
- **Fix (SwiftUI):** one neutral button that triggers the system request:

      VStack(spacing: 16) {
          Image(systemName: "bell.badge")
              .font(.largeTitle)
          Text("Get a reminder when your order is ready for pickup.")
          Button("Continue") {
              Task { _ = try? await UNUserNotificationCenter.current().requestAuthorization(options: [.alert, .sound]) }
          }
          .buttonStyle(.borderedProminent)
      }

  Keep tracking-gated features working whatever people choose.

### PRIV-04 · The launch screen mirrors the first screen, and launch isn't padded

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:launching#best-practices/if-the-platform-requires-it-provide` · `hig:launching#launch-screens/downplay-the-launch-experience` · `hig:launching#launch-screens/design-a-launch-screen-thats-nearly` · `hig:launching#launch-screens/avoid-including-text-on-your-launch` · `hig:launching#best-practices/if-you-need-a-splash-screen` · `hig:onboarding#additional-content/briefly-display-a-splash-screen-if` · `hig:launching#best-practices/restore-the-previous-state-when-your` · `hig:launching#ios-ipados/launch-in-the-appropriate-orientation` · `hig:launching#launch-screens/dont-advertise` · `hig:launching#best-practices/launch-instantly`
- **Apple asks:** Launch instantly. On iPhone and iPad, provide a launch screen that looks almost exactly like the first screen, in the current orientation and appearance, with no text; it exists only to make launch feel instant and isn't a place to advertise, so no logo or branding unless it's a fixed part of that first screen. If you need a splash screen, show it briefly at the start of onboarding, not as a delay on every launch. When the app restarts, bring people back to where they were.
- **Find in plist:** `<key>UILaunchScreen</key>` · `<key>UILaunchStoryboardName</key>` · `<key>UIImageName</key>`
- **Find in code:** `(?i)struct\s+\w*(?:splash|launchscreen|intro)\w*\s*:\s*View` · `(?i)\b(?:showSplash|isShowingSplash|splashFinished|splashDone|isSplashActive)\b`
- **Confirm:** The launch screen shows a logo image (`UIImageName`), a wordmark or text, or a color that differs from the first screen; or a splash view holds the app for a fixed time on every launch.
- **Find in app:** Cold-launch in light and dark mode and in both orientations: a flash between launch screen and first screen, a logo, or a timed splash. Quit from a detail screen and relaunch: the app should return there.
- **Fix (Info.plist):** a `UILaunchScreen` dictionary with `UIColorName` set to the first screen's background color (and `UINavigationBar` or `UITabBar` entries if the first screen has them), and no `UIImageName` logo.
- **Fix (SwiftUI):** remove the timed splash; restore state with `@SceneStorage("selectedTab") private var selectedTab = Tab.home` and `@SceneStorage` for the navigation path.

### PRIV-05 · Onboarding is brief, optional and findable later

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:onboarding#best-practices/if-you-need-to-present-a` · `hig:onboarding#best-practices/if-it-makes-sense-to-offer` · `hig:onboarding#best-practices/consider-providing-a-collection-of-context` · `hig:onboarding#best-practices/keep-onboarding-content-focused-on-the` · `hig:onboarding#additional-content/avoid-displaying-licensing-details-within-your` · `hig:onboarding#additional-requests/postpone-nonessential-setup-flows-or-customization`
- **Apple asks:** If onboarding is needed, keep it short and about your app, not about how the device works. Make a tutorial skippable, don't show it again once skipped, and keep it available in help or settings. Prefer tips in context to a long up-front flow, leave licenses and disclaimers to the App Store, and put off optional setup by choosing good defaults.
- **Find in code:** `@AppStorage\(\s*"(?i:[^"]*(?:onboard|walkthrough|tutorial|welcome|intro|firstlaunch|hasLaunched|hasSeen)[^"]*)"`
- **Confirm:** Follow the flag to the flow it controls. Findings: no Skip; more than a few screens; terms or license text inside it; setup questions that could have defaults; no way to see it again later; system or device instructions.
- **Find in app:** Fresh install: count screens before real content; look for Skip; then look for the tutorial in Settings or Help.
- **Fix (SwiftUI):** a short `TabView` with `.tabViewStyle(.page)` (`.verticalPage` on watchOS; on the Mac, one view with Back and Continue buttons) and a Skip button in the toolbar on every page, the flag set when it's skipped or finished, a Show Tutorial row in the app's settings, and TipKit tips for features people meet later.

### PRIV-06 · Sign-in waits until an account is needed

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:managing-accounts#best-practices/delay-sign-in-for-as-long` · `hig:sign-in-with-apple#offering-sign-in-with-apple/delay-sign-in-as-long-as` · `hig:managing-accounts#best-practices/explain-the-benefits-of-creating-an` · `hig:sign-in-with-apple#offering-sign-in-with-apple/ask-people-to-sign-in-only` · `hig:sign-in-with-apple#offering-sign-in-with-apple/in-a-commerce-app-wait-until` · `asrg:5.1.1`
- **Apple asks:** Let people explore before asking them to commit to an account, and ask only when the account brings them something, saying briefly what. Commerce apps wait until after the purchase (guest checkout first). App Review expects apps without significant account-based features to work without a login.
- **Find in code:** `(?i)\bif\s+!?\s*[\w.]*(?:isLoggedIn|isSignedIn|isAuthenticated|loggedIn|signedIn|hasSession)\b` · `^\s*(?:Login|LogIn|SignIn|Auth)\w*View\(\)\s*$`
- **Confirm:** The check or the sign-in view sits at the root (`App` body or the root view) and puts sign-in in front of everything, including content that doesn't need an account. A sign-in sheet opened from an account-only action is the right pattern.
- **Find in app:** Fresh install: does the first screen demand sign-in before showing anything? Does the sign-in screen explain what an account gives you?
- **Fix (SwiftUI):** show the content and ask at the point of need:

      Button("Save to Favorites", systemImage: "heart") {
          if account.isSignedIn { favorites.add(item) } else { showSignIn = true }
      }
      .sheet(isPresented: $showSignIn) {
          SignInView(reason: "Sign in to keep favorites on all your devices.")
      }

### PRIV-07 · Accounts can be deleted from inside the app

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:managing-accounts#deleting-accounts/provide-a-clear-way-to-initiate` · `hig:managing-accounts#deleting-accounts/tell-people-when-account-deletion-will` · `hig:managing-accounts#deleting-accounts/if-you-support-in-app-purchases` · `hig:managing-accounts#deleting-accounts/provide-a-consistent-account-deletion-experience` · `asrg:5.1.1`
- **Apple asks:** If people can create an account in the app, they must be able to start deleting it there, which means deleting, not just deactivating. If deletion finishes on a website, link straight to that page, not to a policy document. Say when deletion will be complete and confirm when it is, and explain that an App Store subscription keeps billing until it's canceled.
- **Find in code:** `(?i)"[^"]*\bdeactivate (?:my |your )?account\b[^"]*"`
- **Confirm:** Account creation is REVIEW-03's match (sign-up functions, `createUser(withEmail:)`, Sign in with Apple requests); for each, search the account or settings screens for a Delete Account action that really deletes. This check's own match is a string that offers to deactivate the account instead. If Sign in with Apple was used, the server revokes the user's tokens on deletion.
- **Find in app:** Settings or Account: is Delete Account there, within a couple of taps, without a support email?
- **Fix (SwiftUI):**

      Section {
          Button("Delete Account", role: .destructive) { confirmDelete = true }
      } footer: {
          Text("Deleting your account removes your data within 30 days. Subscriptions bought through the App Store continue until you cancel them.")
      }
      .confirmationDialog("Delete Account?", isPresented: $confirmDelete, titleVisibility: .visible) {
          Button("Delete Account", role: .destructive) { Task { await account.delete() } }
      }

  Link to `.manageSubscriptionsSheet(isPresented:)` (iOS) next to it.

### PRIV-08 · Sign in with Apple is as prominent as other options and respects what people share

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:sign-in-with-apple#displaying-buttons/prominently-display-a-sign-in-with` · `hig:sign-in-with-apple#collecting-data/avoid-asking-for-a-personal-email` · `hig:sign-in-with-apple#collecting-data/dont-ask-people-to-supply-a` · `hig:sign-in-with-apple#offering-sign-in-with-apple/as-soon-as-sign-in-with` · `hig:sign-in-with-apple#offering-sign-in-with-apple/indicate-when-people-are-currently-signed` · `hig:sign-in-with-apple#collecting-data/clarify-whether-the-additional-data-you` · `hig:sign-in-with-apple#collecting-data/give-people-a-chance-to-engage` · `hig:sign-in-with-apple#collecting-data/be-transparent-about-the-data-you` · `asrg:4.8`
- **Apple asks:** Show the Sign in with Apple button at least as large as any other sign-in button, without scrolling. When it completes, welcome people straight into their account; don't ask for a password, don't ask for a personal email when they chose a private relay address, and mark any extra data as required or optional; ask for optional details later, as people discover a use for them, and never lock features behind them. Use the name or email people shared (for example, to welcome them) so they see what you received. Show the sign-in method in account settings. App Review requires an equivalent privacy-preserving login (such as Sign in with Apple) when third-party or social logins set up the primary account.
- **Find in code:** `SignInWithAppleButton\(` · `ASAuthorizationAppleIDButton\(` · `privaterelay\.appleid\.com`
- **Confirm:** The Apple button is smaller than, or below the fold of, other sign-in buttons; after sign-in the app asks for a password or an email; relay addresses are detected to ask for a real one. Third-party login code (Google, Facebook, LINE, Kakao) is REVIEW-05's match; read it together with this check when it shares the sign-in screen.
- **Find in app:** The sign-in screen at the largest text size: are all buttons the same size and visible? After Sign in with Apple, any further form?
- **Fix (SwiftUI):** the same frame for every provider:

      VStack(spacing: 12) {
          SignInWithAppleButton(.signIn) { $0.requestedScopes = [.fullName, .email] } onCompletion: { handle($0) }
              .frame(height: 50)
          Button { showEmailSignIn = true } label: {
              Text("Continue with Email").frame(maxWidth: .infinity, minHeight: 50)
          }
          .buttonStyle(.bordered)
      }

  Afterwards, greet by the shared name and show Using Sign in with Apple in account settings.

### PRIV-09 · Biometric sign-in names the real method, and says passcode only for the device

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:managing-accounts#best-practices/always-identify-the-authentication-method-you` · `hig:managing-accounts#best-practices/refer-only-to-authentication-methods-that` · `hig:managing-accounts#best-practices/in-general-avoid-offering-an-app` · `hig:managing-accounts#best-practices/if-you-dont-use-sign-in` · `hig:privacy#protecting-data/avoid-inventing-custom-authentication-schemes` · `hig:privacy#protecting-data/avoid-relying-solely-on-passwords-for` · `hig:managing-accounts#best-practices/avoid-using-the-term-passcode-to`
- **Apple asks:** Label sign-in buttons with the method they use (Sign In with Face ID rather than a generic Sign In), and mention only methods this device has. Avoid an in-app switch for turning biometrics on, since people manage that in the system. Don't call your app's secret a passcode, which people associate with their device. Prefer passkeys or Sign in with Apple to custom schemes; if passwords stay, add two-factor authentication.
- **Find in code:** `"[^"]*\b(?:Face ID|Touch ID|Optic ID)\b[^"]*"` · `Toggle\(\s*(?:String\(localized:\s*)?"[^"]*(?i:face id|touch id|biometric)` · `(?i)"[^"]*\bpass ?code\b[^"]*"`
- **Confirm:** For Face ID and Touch ID strings, the text is chosen from `LAContext().biometryType` rather than hard-coded. For passcode, the word refers to the app's own PIN or password rather than the device passcode.
- **Find in app:** On a Touch ID device (or one without biometrics), sign-in that mentions Face ID; an app setting to enable Face ID; a field labeled Passcode.
- **Fix (SwiftUI):**

      let context = LAContext()
      _ = context.canEvaluatePolicy(.deviceOwnerAuthenticationWithBiometrics, error: nil)
      let title = switch context.biometryType {
          case .faceID: "Sign In with Face ID"
          case .touchID: "Sign In with Touch ID"
          case .opticID: "Sign In with Optic ID"
          default: "Sign In"
      }

  Call the app's secret a password or PIN.

### PRIV-10 · Secrets live in the keychain

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:privacy#protecting-data/store-sensitive-information-in-a-keychain` · `hig:privacy#protecting-data/never-store-passwords-or-other-secure`
- **Apple asks:** Keep passwords, tokens and other sensitive values in the keychain, never in plain files or other unencrypted storage, even with restricted file permissions.
- **Find in code:** `(?:UserDefaults[\w.]*|\b\w*[Dd]efaults)\.set\(\s*[\w.]*(?i:password|passwd|token|secret|apikey|api_key|credential|pincode|\bpin\b)\w*\s*,` · `(?:UserDefaults[\w.]*|\b\w*[Dd]efaults)\.set\([^)]*forKey:\s*"(?i:[^"]*(?:password|passwd|token|secret|api_?key|credential)[^"]*)"` · `@AppStorage\(\s*"(?i:[^"]*(?:password|passwd|token|secret|api_?key|credential)[^"]*)"`
- **Confirm:** The stored value is a credential or secret. A non-secret flag whose key merely contains token (such as a push-registration timestamp) is fine.
- **Find in app:** Not visible in the app; inspect the app container's `Library/Preferences` plist in the Simulator for secrets.
- **Fix (Swift):** store with the Security framework:

      let query: [String: Any] = [
          kSecClass as String: kSecClassGenericPassword,
          kSecAttrService as String: "com.example.app",
          kSecAttrAccount as String: account,
          kSecValueData as String: Data(token.utf8),
          kSecAttrAccessible as String: kSecAttrAccessibleAfterFirstUnlock
      ]
      SecItemDelete(query as CFDictionary)
      SecItemAdd(query as CFDictionary, nil)

### PRIV-11 · App settings don't duplicate system settings

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:settings#best-practices/respect-peoples-systemwide-settings-and-avoid` · `hig:settings#best-practices/avoid-using-settings-to-ask-for` · `hig:settings#best-practices/minimize-the-number-of-settings-you` · `hig:settings#task-specific-options/when-possible-prefer-letting-people-modify`
- **Apple asks:** Respect the systemwide choices people make (appearance, accessibility, text size, authentication) instead of offering your own copies of them, don't ask for what the app can detect, keep settings few, and put task options such as sorting, filtering or showing parts of a view on the screen they affect.
- **Find in code:** `Toggle\(\s*(?:String\(localized:\s*)?"[^"]*(?i:dark mode|dark theme|night mode)` · `(?i)"(?:text|font) size"`
- **Confirm:** An in-app control that duplicates a system setting app-wide: a dark mode switch, a text-size slider, a Face ID switch. A reader's per-document typeface or size control inside the reading view is a task option, not a duplicate. The appearance overrides themselves (`.preferredColorScheme`, `overrideUserInterfaceStyle`) are COLOR-03's matches.
- **Find in app:** The app's settings: a dark mode switch, a text-size slider, a Face ID switch; sort and filter options that live only in Settings instead of on the list.
- **Fix (SwiftUI):** remove the duplicate setting and follow the system: Dynamic Type text styles for size and, for appearance, COLOR-03's fix; move sort and filter into the list's toolbar with a `Menu` and `Picker`.
