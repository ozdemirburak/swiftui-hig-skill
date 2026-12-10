# App Review

App Store Review Guidelines that design and UI code can break: iPad support, purpose strings, accounts and
privacy, permissions, login services, payments and paywalls, notifications, recording, ads, placeholder
content, web wrappers, Mac App Store rules and Apple Pay disclosure. Draws on `apple/app-review/`
2-performance, 3-business, 4-design and 5-legal; rule IDs are `asrg:<number>`.

A violation here is a rejection risk, so most checks are Critical. App Review also looks at metadata and
business model, which no code check can see; read the guideline itself for those.

### REVIEW-01 · An iPhone app also works on iPad

- **Severity:** High
- **Platforms:** iOS, iPadOS
- **Enforces:** `asrg:2.4.1` · `asrg:2.4`
- **Apple asks:** iPhone apps should run on iPad whenever possible, and Apple encourages building apps for all of a person's devices.
- **Find in code:** `"[^"]*(?:not (?:available|supported) on iPad|iPhone only|only (?:works|available) on iPhone)[^"]*"`
- **Find in plist:** `<key>UIRequiresFullScreen</key>`
- **Confirm:** In `project.pbxproj`, `TARGETED_DEVICE_FAMILY = 1` means iPhone only (the app still runs scaled on iPad); `"1,2"` is universal. `UIRequiresFullScreen` opts out of iPad multitasking and needs a real reason (a camera-first or full-screen game experience). iPhone-only apps still run on iPad in compatibility mode, so check them there too. Messages telling iPad users the app isn't for them work against this guideline.
- **Find in app:** Run on an iPad simulator in both orientations: sign-in, purchase and every main screen work, nothing is cut off, and no sheet or keyboard hides required controls.
- **Fix (SwiftUI):** Set `TARGETED_DEVICE_FAMILY = "1,2"` and adapt with size classes: `NavigationSplitView` for list-detail screens, `@Environment(\.horizontalSizeClass)` for layout changes, and `.frame(maxWidth: 600)` for readable forms. Remove `UIRequiresFullScreen` unless the app truly can't share the screen.

### REVIEW-02 · Purpose strings say exactly what the data is used for

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `asrg:5.1.1` · `asrg:5.1.5` · `asrg:4.5.2` · `hig:wallet#identity-verification/clearly-and-succinctly-describe-the-reason`
- **Apple asks:** Every permission request needs a purpose string that clearly and completely describes how the app uses the data; location use must be explained in the app, and access to Apple Music data must be disclosed in its purpose string. App Review rejects vague strings and missing ones.
- **Confirm:** PRIV-02 lists every `NS…UsageDescription` key (in Info.plist and in `INFOPLIST_KEY_` build settings) and flags vague strings; read its matches for this check. The `<string>` under each key names the feature and the benefit, isn't empty or a placeholder, and matches what the app does. Each localization has its own string in `InfoPlist.xcstrings`. Location use is also explained in the app, access to Apple Music data is disclosed in its string, and `NSIdentityUsageDescription` (Verify with Wallet) is a short, direct sentence ending in a period that says why identity data is needed.
- **Find in app:** Trigger each permission alert: the message alone tells a person why to allow it.
- **Fix (plist):** `<key>NSCameraUsageDescription</key>` with `<string>The camera scans receipts so you can add expenses without typing.</string>`; request the permission from the feature that uses it, right before it's needed.

### REVIEW-03 · Accounts are optional unless needed, deletable in the app, and the privacy policy is one tap away

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `asrg:5.1.1`
- **Apple asks:** Apps without significant account-based features must work without a login. Any app that lets people create an account must also let them start deleting it inside the app. The privacy policy must be linked inside the app where people can find it, and basic contact details stay optional unless the core feature needs them.
- **Find in code:** `createUser\(withEmail:` · `\bfunc\s+(?:sign[Uu]p|register|createAccount|createUser)(?:With\w+|User|Account)?\s*\(` · `ASAuthorizationAppleIDProvider\(\)\.createRequest\(\)`
- **Confirm:** The function creates an account (the scan skips register functions for cells, notifications or background tasks); PRIV-07 reads these matches for its deletion check. Account settings contain Delete Account that deletes the account and its data (not only deactivation, and not only "email us"); with Sign in with Apple, deletion also revokes the user's token. Content that doesn't need an account is reachable signed out. A Privacy Policy link sits in settings or the account screen.
- **Find in app:** Create an account, then find and complete account deletion from inside the app. Launch fresh: can you use non-account features without signing in?
- **Fix (SwiftUI):** Add both items to account settings.

  ```swift
  Section("Account") {
      Link("Privacy Policy", destination: URL(string: "https://example.com/privacy")!)
      Button("Delete Account", role: .destructive) { confirmDelete = true }
  }
  .confirmationDialog("Delete your account and all its data?", isPresented: $confirmDelete,
                      titleVisibility: .visible) {
      Button("Delete Account", role: .destructive) { Task { await account.delete() } }
  }
  ```

### REVIEW-04 · The app keeps working when people decline permissions or tracking

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `asrg:5.1.1` · `asrg:5.1.2` · `asrg:2.4.4`
- **Apple asks:** Respect people's permission choices and don't trick, pressure or force them into granting access. Where possible offer an alternative when they decline (type an address instead of sharing location). Paid features can't depend on granting data access, and no feature, content or reward may require turning on notifications, location or tracking. Tracking needs App Tracking Transparency consent. Never ask people to restart the device or change system settings unrelated to the app's core function.
- **Find in code:** `requestTrackingAuthorization` · `"[^"]*(?:[Ee]nable|[Aa]llow|[Tt]urn on) (?:notifications|location|tracking|[Ll]ocation [Ss]ervices)[^"]*(?:to continue|to use|is required|required to)[^"]*"` · `"[^"]*\b(?:[Rr]estart your (?:device|iPhone|iPad|Mac|phone)|[Tt]urn off (?:Wi-?Fi|Bluetooth|Low Power Mode|iCloud Private Relay))\b[^"]*"`
- **Confirm:** The tracking prompt isn't preceded by a screen that rewards or pressures (unlock, discount, "tap Allow"), and denial changes nothing beyond ads. A string demanding a permission guards something that truly can't work without it, and offers the alternative where one exists.
- **Find in app:** Deny every prompt on first launch: the app stays usable, explains what's limited, and offers manual entry or a Settings link where it helps.
- **Fix (SwiftUI):** Branch on the denied state instead of blocking.

  ```swift
  switch locationStatus {
  case .denied, .restricted:
      AddressSearchField(text: $address)                  // manual alternative
      Button("Turn On Location in Settings") { openURL(URL(string: UIApplication.openSettingsURLString)!) }  // iOS
  default:
      NearbyResultsView()
  }
  ```

### REVIEW-05 · Third-party sign-in comes with an equivalent privacy-friendly option

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `asrg:4.8`
- **Apple asks:** If people can sign in to their main account with a third-party or social login, also offer an equal login service that limits data to name and email, lets them hide their email, and doesn't track them for ads without consent. Exemptions include apps that use only their own accounts, education or enterprise accounts, government ID, and clients for one specific third-party service.
- **Find in code:** `^\s*import\s+(?:GoogleSignIn|FBSDKLoginKit|FacebookLogin|LineSDK|KakaoSDKAuth)\b` · `GIDSignIn\.sharedInstance` · `LoginManager\(\)\.logIn\(`
- **Confirm:** The same sign-in screen offers Sign in with Apple (or another service meeting all three conditions) with equal prominence, unless an exemption applies.
- **Find in app:** On the sign-in and sign-up screens, compare the options' size and position.
- **Fix (SwiftUI):** `SignInWithAppleButton(.signIn) { $0.requestedScopes = [.fullName, .email] } onCompletion: { result in handle(result) }` beside the other providers, at the same height.

### REVIEW-06 · Push notifications are optional, and marketing pushes are opt-in with an in-app opt-out

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `asrg:4.5.4` · `asrg:4.5.3` · `hig:managing-notifications#sending-marketing-notifications/get-peoples-permission-if-you-want` · `hig:managing-notifications#sending-marketing-notifications/make-sure-people-can-manage-their`
- **Apple asks:** The app must work without push notifications, pushes must not carry sensitive personal information, and promotional pushes need explicit consent shown in the app's own UI plus an in-app way to opt out. Apple services, Live Activities included, are never for unsolicited messages.
- **Find in code:** `requestAuthorization\(options:`
- **Confirm:** The request isn't a gate (the app works if denied), and a separate, clearly worded opt-in for offers or news exists with a matching toggle in the app's settings that the server honors.
- **Find in app:** Decline notifications and use the app. In Settings inside the app, find the marketing notifications toggle.
- **Fix (SwiftUI):** `Toggle("Offers and News", isOn: $marketingOptIn)` in the app's notification settings, sent to the server; ask for authorization after an action that benefits from it (an order placed) rather than at launch.

### REVIEW-07 · Digital features are unlocked only with in-app purchase

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `asrg:3.1.1` · `asrg:3.1` · `asrg:3.1.3`
- **Apple asks:** Unlocking features or digital content (subscriptions, currencies, levels, premium content, full versions) uses in-app purchase, not license keys, QR codes or other mechanisms. Outside the storefronts and entitlements that allow it, the app may not include buttons or links that steer people to other ways to pay for digital goods. Physical goods and the listed exceptions may use other payment methods.
- **Find in code:** `import (?:Stripe|StripePaymentSheet|Braintree|PayPalCheckout)\b` · `"https?://[^"]*/(?:checkout|pricing|upgrade|subscribe|billing|buy)(?:[/?#][^"]*)?"` · `\blicen[cs]e[_-]?[Kk]ey\b`
- **Confirm:** The other payment method sells physical goods or services used outside the app, or the app has the relevant entitlement or a United States storefront exception. A web link to pricing or checkout for digital features is a rejection risk. A license key unlocking features is allowed only for plug-ins in Mac App Store apps.
- **Find in app:** Tap every Upgrade, Pro or Buy entry point: each goes to a StoreKit purchase.
- **Fix (SwiftUI):** `ProductView(id: "com.example.pro")` or `StoreView(ids: productIDs)` for one-time unlocks, `SubscriptionStoreView(groupID: groupID)` for subscriptions; unlock from `Transaction.currentEntitlements`.

### REVIEW-08 · Paywalls state what you get, the price and period, trial terms, and offer Restore

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `asrg:3.1.2` · `asrg:3.1.1` · `hig:apple-in-app-purchase#making-signup-effortless/give-people-more-information-in-your` · `hig:apple-in-app-purchase#making-signup-effortless/clearly-describe-how-a-free-trial`
- **Apple asks:** Before asking someone to subscribe, describe what they get for the price. The sign-up screen shows each option's name, duration, what's included and the localized billing amount, explains that a free trial turns into a paid renewal and what it costs, links the Terms of Service and Privacy Policy, and lets existing subscribers sign in or restore. Restorable purchases need a restore mechanism. Subscriptions can't be sold under false pretenses.
- **Find in code:** `SubscriptionStoreView\(` · `Product\.products\(for:`
- **Confirm:** With `SubscriptionStoreView`, the Restore button and policy links are visible (`.storeButton(.visible, for: .restorePurchases)`, `.subscriptionStorePolicyDestination`). A custom paywall built from `Product.products(for:)` shows all of the items above, calls `AppStore.sync()` from a Restore Purchases button, and doesn't make the close button hard to find.
- **Find in app:** On every paywall: price and period for each option, trial wording, Restore Purchases, Terms and Privacy links, and a visible way to close.
- **Fix (SwiftUI):** Let StoreKit draw the required parts.

  ```swift
  SubscriptionStoreView(groupID: groupID) { ProMarketingView() }
      .storeButton(.visible, for: .restorePurchases)
      .subscriptionStorePolicyDestination(url: termsURL, for: .termsOfService)
      .subscriptionStorePolicyDestination(url: privacyURL, for: .privacyPolicy)

  // Custom paywall
  Button("Restore Purchases") { Task { try? await AppStore.sync() } }
  ```

### REVIEW-09 · Recording the camera, microphone or screen needs consent and a visible indicator

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `asrg:2.5.14`
- **Apple asks:** Ask for explicit consent and give a clear visual or audible indication whenever the app records or logs activity, including the camera, microphone, screen and other inputs.
- **Find in code:** `RPScreenRecorder\.shared\(\)\.start(?:Recording|Capture)` · `AVAudioRecorder\(url:` · `AVCaptureMovieFileOutput\(\)` · `\.installTap\(onBus:`
- **Confirm:** Recording starts only from an explicit control, and the app shows its own recording state (a red dot, elapsed time, a stop button) for as long as it records.
- **Find in app:** Start a recording: a recording indicator and a stop control stay on screen until it ends.
- **Fix (SwiftUI):** `Label("Recording \(elapsed.formatted(.time(pattern: .minuteSecond)))", systemImage: "record.circle").foregroundStyle(.red)` in the toolbar while recording, next to `Button("Stop", systemImage: "stop.fill") { recorder.stop() }`.

### REVIEW-10 · Ads stay in the main app, are labeled, and can be closed and reported

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `asrg:2.5.18` · `asrg:2.5.16`
- **Apple asks:** Display ads belong only in the main app binary, not in extensions, widgets, notifications, keyboards, App Clips or watch apps. Interstitials must be marked as ads, can't trick people into tapping, and need a visible close or skip button that's easy to hit. People must be able to report inappropriate ads and see what targeted them, and sensitive data like health can't drive targeting. Widgets, extensions and notifications relate to the app's own content.
- **Find in code:** `import (?:GoogleMobileAds|AppLovinSDK|UnityAds|FBAudienceNetwork)\b` · `(?:GADInterstitialAd|InterstitialAd)\.load\(`
- **Confirm:** The import sits in the app target, not in a widget, notification, keyboard, App Clip or watch extension. Interstitials show an Ad label and a close button large enough to tap from the start.
- **Find in app:** Trigger an interstitial: the close button is visible and big, and there's a way to report the ad. Check widgets and notifications for ads.
- **Fix (SwiftUI):** Keep ad SDKs out of extension targets (check Target Membership); widgets and notifications show only the app's content.

### REVIEW-11 · The shipped app has no placeholder content or references to other platforms

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `asrg:2.1` · `asrg:2` · `asrg:2.2` · `asrg:2.3.10`
- **Apple asks:** Submit a finished app: no placeholder text, empty pages or temporary content, and no demo or beta versions (those go to TestFlight). Focus on the Apple platforms you support and don't show names, icons or imagery of other mobile platforms or app marketplaces.
- **Find in code:** `"[^"]*\b(?:[Ll]orem ipsum|TODO|FIXME|TBD|Coming [Ss]oon|[Pp]laceholder text)\b[^"]*"` · `"[^"]*\b(?:Android|Google Play|Play Store|Galaxy Store|Windows Phone)\b[^"]*"` · `"[^"]*\b(?:[Bb]eta [Vv]ersion|BETA|[Dd]emo [Vv]ersion|[Pp]review [Bb]uild)\b[^"]*"`
- **Confirm:** The string is visible to people (not a log or debug-only message). A Coming Soon feature or tab is a sign of incomplete content; hide it until it ships.
- **Find in app:** Walk every tab and empty state looking for dummy text, test data and "also on Android" messages.
- **Fix (SwiftUI):** Replace with real copy or remove the feature for this release; for genuinely empty lists use `ContentUnavailableView("No Trips Yet", systemImage: "airplane", description: Text("Trips you book appear here."))`.

### REVIEW-12 · The app is built from native features, not a wrapped website

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `asrg:4.2` · `asrg:4.2.2`
- **Apple asks:** An app needs features, content and UI beyond a repackaged website, and apart from catalogs it shouldn't be mainly marketing, ads, web clippings, aggregated content or a set of links.
- **Find in code:** `\.load\(URLRequest\(url:\s*URL\(string:\s*"https?://` · `WebView\(url:\s*URL\(string:\s*"https?://`
- **Confirm:** The web view shows a supporting page (an article, help or terms), not the app's main navigation or core feature.
- **Find in app:** Turn on Airplane Mode and use the app: the main screens are native views with real offline states, not a browser page.
- **Fix (SwiftUI):** Build the core screens natively (`NavigationStack`, `List`, `TabView`) from your API data; open supporting pages with `Link` or `SFSafariViewController`.

### REVIEW-13 · Mac App Store builds update through the store, launch at login only with consent, and show no license screen

- **Severity:** Critical
- **Platforms:** macOS
- **Enforces:** `asrg:2.4.5`
- **Apple asks:** Mac App Store apps are sandboxed, update only through the Mac App Store, don't start at login or keep processes running after quit without consent, don't add themselves to the Dock or desktop, and don't show a license screen, require license keys or add their own copy protection.
- **Find in code:** `import Sparkle\b` · `SPU(?:Standard)?UpdaterController` · `SMAppService\.mainApp\.register\(\)` · `SMLoginItemSetEnabled\(` · `"[^"]*(?:[Ee]nter (?:your )?[Ll]icen[cs]e(?: [Kk]ey)?|[Ss]erial [Nn]umber)[^"]*"`
- **Confirm:** Sparkle and license code compile only into the direct-download build (`#if !APPSTORE` or a separate target). `register()` runs only when the person turns on an Open at Login setting, never on first launch.
- **Find in app:** First launch of the store build: no license dialog, no update prompt, and no new Login Item in System Settings › General.
- **Fix (SwiftUI):** Tie the login item to a visible setting.

  ```swift
  Toggle("Open at Login", isOn: $openAtLogin)
      .onChange(of: openAtLogin) { _, enabled in
          try? enabled ? SMAppService.mainApp.register() : SMAppService.mainApp.unregister()
      }
  ```

### REVIEW-14 · Apple Pay purchases show all material terms first, and recurring payments disclose renewal and cancellation

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `asrg:4.9` · `hig:apple-pay#supporting-subscriptions-web/clarify-subscription-details-before-showing-the` · `hig:apple-pay#supporting-subscriptions-web/include-line-items-that-reiterate-billing` · `hig:apple-pay#supporting-subscriptions-web/clearly-communicate-trial-period-terms` · `hig:apple-pay#web/clearly-disclose-when-people-may-incur` · `hig:apple-pay#supporting-subscriptions-web/clarify-the-current-payment-amount-in` · `hig:apple-pay#supporting-subscriptions-web/only-show-the-payment-sheet-when`
- **Apple asks:** Show all material purchase information before the sale. For recurring Apple Pay payments, disclose at least the renewal term and that it continues until canceled, what each period provides, the actual charges, and how to cancel. Line items repeat the billing frequency, discounts, upfront fees and trial amounts, amounts that may change after authorization are marked as pending, the total shows what is charged today, and a plan change that costs the same or less needs no sheet.
- **Find in code:** `PKRecurringPaymentRequest\(` · `PKRecurringPaymentSummaryItem\(` · `PKDeferredPaymentSummaryItem\(` · `\.type\s*=\s*\.pending`
- **Confirm:** The screen before the sheet states the term, what's included, the charge and how to cancel; the sheet's line items include the frequency and, for trials, the trial amount, regular amount and start date; a pending total has a clear explanation. The cited `apple-pay#web…` rules apply to apps as well: Apple's page pairs iOS and Web headings, and in this copy the iOS ones hold only images, so the shared text sits under Web.
- **Find in app:** Start a subscription with Apple Pay: before the sheet you can read the price, term and cancellation path.
- **Fix (PassKit):** Describe the recurring charge in the request.

  ```swift
  let monthly = PKRecurringPaymentSummaryItem(label: "Meal kits, billed monthly", amount: 59)
  monthly.intervalUnit = .month
  monthly.startDate = trialEnd
  request.recurringPaymentRequest = PKRecurringPaymentRequest(
      paymentDescription: "Weekly meal kits, billed monthly until you cancel in Account",
      regularBilling: monthly, managementURL: URL(string: "https://example.com/account")!)
  request.paymentSummaryItems = [
      PKPaymentSummaryItem(label: "Free trial, 14 days", amount: 0),
      monthly,
      PKPaymentSummaryItem(label: "Fresh Table", amount: 0)
  ]
  ```

### REVIEW-15 · Required-reason APIs and tracking are declared in `PrivacyInfo.xcprivacy`

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `asrg:5.1.1` · `asrg:5.1.2` · `asrg:2.5.1`
- **Apple asks:** Apps must disclose data collection and tracking accurately, never reconstruct user profiles or fingerprint devices from system APIs, and use public APIs only for their intended purposes. App Store Connect requires a `PrivacyInfo.xcprivacy` privacy manifest declaring approved reasons for Required-Reason API categories — file timestamps, system boot time, disk space, active keyboards, and `UserDefaults` — plus tracking domains and collected data types (API docs).
- **Find in code:** `ProcessInfo\.processInfo\.systemUptime\b` · `volumeAvailableCapacity(?:ForImportantUsage|ForOpportunisticUsage)?Key\b` · `FileAttributeKey\.(?:creationDate|modificationDate)\b` · `URLResourceKey\.(?:contentModificationDateKey|creationDateKey)\b` · `UITextInputMode\.activeInputModes\b` · `UserDefaults\(\s*suiteName:`
- **Find in plist:** `<key>NSPrivacyAccessedAPITypes</key>` · `<key>NSPrivacyTracking</key>`
- **Confirm:** Check that the app target bundles a `PrivacyInfo.xcprivacy` file and that every Required-Reason API category used by the app (including `UserDefaults` / `@AppStorage` with reason `CA92.1` or `1C8F.1` for app groups) lists an approved reason code under `NSPrivacyAccessedAPITypes`. Also confirm `NSPrivacyTracking` and `NSPrivacyTrackingDomains` match the app's actual tracking behavior and App Store privacy nutrition labels.
- **Find in app:** Uploading a build that calls a Required-Reason API without declaring it in `PrivacyInfo.xcprivacy` triggers an automated App Store Connect rejection (ITMS-91053).
- **Fix (Xcode):** Add a `PrivacyInfo.xcprivacy` App Privacy file to the app target and declare each used category and approved reason code:

  ```xml
  <key>NSPrivacyAccessedAPITypes</key>
  <array>
      <dict>
          <key>NSPrivacyAccessedAPIType</key>
          <string>NSPrivacyAccessedAPICategoryUserDefaults</string>
          <key>NSPrivacyAccessedAPITypeReasons</key>
          <array><string>CA92.1</string></array>
      </dict>
  </array>
  ```
