# Apple technologies

How Apple Pay, In-App Purchase, Wallet, custom share-sheet activities, generative AI, Maps, Game Center
and HealthKit should look and behave inside an app. Draws on apple-pay, apple-in-app-purchase, wallet,
activity-views, generative-ai, maps, game-center and healthkit.

Replacing hand-drawn Apple Pay, Sign in with Apple, share and subscription-management UI with Apple's
components is covered by `use-apple-components.md` (APPLE-02, APPLE-03, APPLE-04, APPLE-08). The checks
here assume Apple's components are in place and cover how they are offered, sized, worded and wired up.

### TECH-01 · Apple Pay appears only where it works, is never hidden or disabled, and leads when a card is set up

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:apple-pay#offering-apple-pay/offer-apple-pay-on-all-devices` · `hig:apple-pay#offering-apple-pay/make-apple-pay-the-primary-payment` · `hig:apple-pay#offering-apple-pay/dont-hide-an-apple-pay-button` · `hig:apple-pay#streamlining-checkout/if-apple-pay-is-available-assume` · `hig:apple-pay#streamlining-checkout/collect-necessary-information-like-color-and` · `hig:apple-pay#streamlining-checkout/avoid-requiring-account-creation-before-purchase`
- **Apple asks:** Offer Apple Pay on every device that supports it and nowhere else. If you check whether a card is set up, Apple Pay must then be the primary option in that flow, not a separate step. Never hide the button or show it as unavailable because something (size, color) is missing; point out the problem after the tap. Don't make people create an account before buying.
- **Find in code:** `canMakePayments\(usingNetworks:` · `(?:PKPaymentButton|PayWithApplePayButton|[Aa]pplePayButton)\b.*(?:\.disabled\(|\.isEnabled\s*=\s*false|\.isHidden\s*=\s*true|\.opacity\(0)`
- **Confirm:** Where the app asks about cards, Apple Pay is listed first, preselected or larger than the other methods, on the same screen. The button stays enabled; tapping it with an option missing scrolls to and highlights the missing field. The device check is `canMakePayments()`, which hides Apple Pay only where it can't work.
- **Find in app:** Open a product without choosing a size: the Apple Pay button is visible and enabled, and tapping it explains what's missing. Check out as a guest: no sign-up wall before the payment sheet.
- **Fix (SwiftUI):** Gate on device support only, keep the button live, and validate on tap.

  ```swift
  if PKPaymentAuthorizationController.canMakePayments() {
      PayWithApplePayButton(.buy) {
          guard let size = selectedSize else { focusedField = .size; showSizeHint = true; return }
          startApplePay(size: size)
      }
      .payWithApplePayButtonStyle(.automatic)
      .frame(height: 48)
  }
  ```
- **Fix (UIKit):** Keep `PKPaymentButton` enabled; in its action, validate and scroll to the missing field before presenting `PKPaymentAuthorizationController`.

### TECH-02 · The Apple Pay button has the right label and style, full size, and the right position

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:apple-pay#button-size-and-position/prominently-display-the-apple-pay-button` · `hig:apple-pay#button-size-and-position/position-the-apple-pay-button-correctly` · `hig:apple-pay#button-size-and-position/maintain-the-minimum-button-size-and` · `hig:apple-pay#button-size-and-position/adjust-the-corner-radius-to-match` · `hig:apple-pay#offering-apple-pay/use-apple-pay-buttons-only-to`
- **Apple asks:** Make the Apple Pay button at least as large as any other payment button and visible without scrolling. Put it to the right of Add to Cart side by side, or above it when stacked. Keep at least 140 by 30 points for labeled types (100 by 30 for the plain one) and clear space of a tenth of its height; long localized titles need room. Match the corner radius of nearby buttons, and use the button only to pay or to set up Apple Pay.
- **Find in code:** `paymentButtonStyle:\s*\.(?:black|white|whiteOutline)\b` · `\.payWithApplePayButtonStyle\(\.(?:black|white|whiteOutline)\)` · `(?s)\b(?:PayWithApplePayButton|PKPaymentButton)\b[^{\n]*(?:\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})?(?:\s*\.\w+(?:\([^()\n]*(?:\([^()\n]*\)[^()\n]*)*\))?)*?\s*\.frame\([^)]*height:\s*(?:[0-9]|[12][0-9])(?:\.\d+)?\s*[,)]`
- **Confirm:** A fixed black or white style is used only where the background never changes with dark mode; otherwise `.automatic`. Height is at least 30 pt (match the other buttons, usually 44 to 50). The label type fits the flow (`.buy`, `.checkout`, `.book`, `.subscribe`, `.donate` only for approved nonprofits).
- **Find in app:** In light and dark mode and in a long-title language (German), check the button's size against the other payment buttons, its position next to Add to Cart, and that it isn't below the fold.
- **Fix (SwiftUI):** `HStack { addToCartButton; PayWithApplePayButton(.buy) { pay() }.payWithApplePayButtonStyle(.automatic) }.frame(height: 50)`; stacked layouts put the Apple Pay button first.
- **Fix (UIKit):** `let button = PKPaymentButton(paymentButtonType: .buy, paymentButtonStyle: .automatic)` with `button.cornerRadius = 12` to match neighbors, and Auto Layout constraints of at least 140 by 30 pt.

### TECH-03 · Apple Pay is written correctly and its mark is shown only to say it's accepted

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:apple-pay#referring-to-apple-pay/capitalize-apple-pay-in-text-as` · `hig:apple-pay#offering-apple-pay/use-the-apple-pay-mark-graphic` · `hig:apple-pay#apple-pay-mark/use-only-the-artwork-provided-by` · `hig:apple-pay#apple-pay-mark/maintain-a-minimum-clear-space-around` · `hig:apple-pay#referring-to-apple-pay/in-a-payment-selection-context-you` · `hig:apple-pay#referring-to-apple-pay/coordinate-the-font-face-and-size` · `asrg:4.9`
- **Apple asks:** Write Apple Pay as two words with capital A and P, in English, never plural or possessive, in your app's own font. The Apple Pay mark only signals acceptance: it is never a button, never altered beyond its height, at least as tall as other payment marks, with clear space of a tenth of its height. A text-only Apple Pay option is allowed only when every payment option is text-only. App Review checks Apple Pay branding.
- **Find in code:** `"[^"]*(?:\bApplePay\b|\bApple pay\b|\bapple pay\b|\bAPPLE PAY\b|\bApple-Pay\b)[^"]*"`
- **Confirm:** The string is shown to people (not an analytics key or identifier). For the mark, read the view: no `.onTapGesture` or Button label around it, no `.shadow`, `.rotationEffect`, stretched frame or extra text, and enough padding.
- **Find in app:** In the payment method list, compare the mark's height with the card brand marks and check whether other methods show logos (then Apple Pay needs its mark, not text).
- **Fix (SwiftUI):** `Text("Pay with Apple Pay")` in the app's text style; the mark as `Image("ApplePayMark").resizable().scaledToFit().frame(height: 26).padding(3)` inside the payment option row, with selection handled by the row.

### TECH-04 · The payment sheet asks only for what the order needs and explains every charge in short line items

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:apple-pay#customizing-the-payment-sheet/only-present-and-request-essential-information` · `hig:apple-pay#customizing-the-payment-sheet/use-line-items-to-explain-additional` · `hig:apple-pay#web/keep-line-items-short` · `hig:apple-pay#web/if-youre-not-the-end-merchant` · `hig:apple-pay#supporting-donations/use-a-line-item-to-identify` · `hig:apple-pay#streamlining-checkout/support-coupons-and-promotional-codes-in` · `hig:apple-pay#customizing-the-payment-sheet/display-the-active-coupon-or-promotional` · `hig:apple-pay#streamlining-checkout/display-an-order-confirmation-or-thank`
- **Apple asks:** Request only the contact and shipping fields the order needs (no shipping address for an emailed gift card). Use short, one-line items for charges, discounts, fees, donations and pending amounts, not for listing the products; end with a total labeled with the business name on people's statements, naming both businesses when you sell for another merchant. Let people enter or see their promo code on the sheet, and show a confirmation page afterwards.
- **Find in code:** `requiredShippingContactFields\s*=\s*\[[^\]]*\.(?:postalAddress|phoneNumber)` · `PKPaymentSummaryItem\(label:\s*"[^"]{36,}"` · `supportsCouponCode\s*=\s*false`
- **Confirm:** A shipping address or phone number is requested only for orders that are delivered or need a call (not e-gift cards, tickets or downloads). Long labels fit on one line. The last item is the total with the business name (or "Seller (via Marketplace)"). If the store has promo codes, `supportsCouponCode` is true and an already applied code is set in `couponCode`. The cited `apple-pay#web…` rules apply to apps as well: Apple's page pairs iOS and Web headings, and in this copy the iOS ones hold only images, so the shared text sits under Web.
- **Find in app:** Buy a digital item: no shipping address requested. Apply a promo code before checkout: the sheet shows it.
- **Fix (PassKit):** Ask for less and keep line items to charges.

  ```swift
  request.requiredShippingContactFields = [.emailAddress]          // delivered by email
  request.supportsCouponCode = true
  request.couponCode = appliedCode
  request.paymentSummaryItems = [
      PKPaymentSummaryItem(label: "Subtotal", amount: 40),
      PKPaymentSummaryItem(label: "Delivery", amount: 5),
      PKPaymentSummaryItem(label: "SPRING10", amount: -4),
      PKPaymentSummaryItem(label: "Bean & Leaf Coffee", amount: 41)  // total, with the business name
  ]
  ```

### TECH-05 · Payment problems are reported in the sheet with specific messages, validation is forgiving, and cancellations stop the payment

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:apple-pay#handling-problems-data-validation-errors-web/accurately-report-problems-to-the-system` · `hig:apple-pay#handling-problems-data-validation-errors-web/explain-the-problem-clearly-and-succinctly` · `hig:apple-pay#streamlining-checkout/report-transaction-results-in-the-payment` · `hig:apple-pay#web/handle-data-entry-and-payment-errors` · `hig:apple-pay#handling-problems-data-validation-errors-web/avoid-forcing-compliance-with-your-business` · `hig:apple-pay#payment-processing-problems/handle-interruptions-correctly` · `hig:apple-pay#web/defer-to-the-payment-sheet-for`
- **Apple asks:** Report each problem to the sheet with the right error and a short, specific noun phrase (Zip code doesn't match city, Shipping not available for this state; about 128 characters at most) so the field is highlighted. Accept reasonable input instead of enforcing your format (ZIP+4, phone numbers with or without dashes), let the sheet show progress rather than adding spinners, and cancel any in-progress payment when the sheet is dismissed or times out.
- **Find in code:** `PKPaymentAuthorizationResult\(status:\s*\.failure,\s*errors:\s*(?:nil|\[\s*\])` · `localizedDescription:\s*"(?:[Ii]nvalid(?: address| input| data)?|[Ee]rror|[Aa]ddress is invalid|Something went wrong)\.?"`
- **Confirm:** Failures carry `PKPaymentRequest.payment...Error` values with field-specific messages. The finish callback (`paymentAuthorizationControllerDidFinish` or the SwiftUI completion) cancels server-side work that hasn't completed. No `ProgressView` or HUD is shown over the sheet. The cited `apple-pay#web…` rules apply to apps as well: Apple's page pairs iOS and Web headings, and in this copy the iOS ones hold only images, so the shared text sits under Web.
- **Find in app:** Enter a ZIP+4 code and a phone number with dashes: accepted. Enter an unserviceable address: that field is flagged with a reason. Cancel during authorization: no charge goes through.
- **Fix (PassKit):** Return per-field errors.

  ```swift
  let error = PKPaymentRequest.paymentShippingAddressInvalidError(
      withKey: CNPostalAddressPostalCodeKey, localizedDescription: "Zip code doesn't match city")
  completion(PKPaymentAuthorizationResult(status: .failure, errors: [error]))
  ```

### TECH-06 · In-app purchase prices come from StoreKit and show the full billing amount and period

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:apple-in-app-purchase#best-practices/display-the-total-billing-price-for` · `hig:apple-in-app-purchase#making-signup-effortless/provide-clear-distinguishable-subscription-options` · `hig:apple-in-app-purchase#making-signup-effortless/give-people-more-information-in-your` · `hig:apple-in-app-purchase#best-practices/use-simple-succinct-product-names-and` · `asrg:3.1.2`
- **Apple asks:** Show the total amount people will be billed for every purchase, localized for their storefront and currency, with the duration of each subscription option. For an introductory offer, show its price, its length and the regular price that follows. Product names stay short and distinct. App Review requires that people know what they get for the price before subscribing.
- **Find in code:** `"[^"]*[$€£¥₹₺]\s?\d+(?:[.,]\d{1,2})?[^"]*"` · `"[^"]*\d+(?:[.,]\d{2})?\s?(?:USD|EUR|GBP|TRY|JPY)\b[^"]*"`
- **Confirm:** The literal is a price shown on a paywall, store or upgrade button (not sample data or an Apple Pay summary amount). Monthly breakdowns ("only $2.49/month") appear smaller than the billed total, never instead of it.
- **Find in app:** Switch the sandbox storefront to another country: every price and currency on the paywall changes. Each option shows the billed amount and period, and the trial or intro terms.
- **Fix (SwiftUI):** `SubscriptionStoreView(groupID: groupID)` renders localized prices and terms for you. In a custom paywall use `Text(product.displayPrice)` with `product.subscription?.subscriptionPeriod`, and for offers `product.subscription?.introductoryOffer?.displayPrice` and `.period`.

### TECH-07 · The store appears only when people can pay, never re-sells to subscribers, and keeps the system purchase sheet

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:apple-in-app-purchase#best-practices/display-your-store-only-when-people` · `hig:apple-in-app-purchase#free-trial/encourage-a-new-subscription-only-when` · `hig:apple-in-app-purchase#best-practices/use-the-default-confirmation-sheet` · `hig:apple-in-app-purchase#best-practices/let-people-experience-your-app-before` · `hig:apple-in-app-purchase#free-trial/prompt-people-to-subscribe-at-relevant` · `hig:apple-in-app-purchase#making-signup-effortless/include-a-sign-up-opportunity-in`
- **Apple asks:** Hide the store, or explain why it's unavailable, when purchases are restricted. Don't pitch a subscription to someone who already has it, since they may think it lapsed. Let people try the app before asking for money, prompt at relevant moments, and include a way to subscribe in the app's settings. Don't modify or imitate the system's purchase confirmation sheet.
- **Find in code:** `\.(?:alert|confirmationDialog)\(\s*(?:String\(localized:\s*)?"[^"]*(?:Confirm (?:Purchase|Subscription)|Are you sure you want to (?:buy|purchase|subscribe))` · `SKPaymentQueue\.default\(\)\.add\(` · `\.purchase\((?:options:[^)]*)?\)`
- **Confirm:** No custom "Confirm purchase" step duplicates Apple's sheet. Before showing a paywall the code checks `AppStore.canMakePayments` and `Transaction.currentEntitlements` (or `subscriptionStatusTask`). StoreKit 1 `SKPaymentQueue` code still works but is a sign to review the whole flow.
- **Find in app:** Turn on Screen Time › Content & Privacy Restrictions › In-app Purchases › Don't Allow: the store hides or says why. Subscribe in the sandbox, relaunch: no paywall or "Go Premium" banner appears. Before subscribing, Settings or Account offers a way to subscribe.
- **Fix (SwiftUI):** Gate the store on both conditions and let StoreKit confirm.

  ```swift
  .task {
      isSubscribed = await hasActiveEntitlement()     // iterate Transaction.currentEntitlements
      canPay = AppStore.canMakePayments
  }
  if !isSubscribed {
      if canPay { UpgradeButton() } else { Text("Purchases are turned off in Screen Time.") }
  }
  // Purchase: try await product.purchase(); no extra confirmation alert
  ```

### TECH-08 · Refunds and offer codes use StoreKit's sheets, and subscription details are easy to find

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:apple-in-app-purchase#providing-help/make-it-easy-for-people-to` · `hig:apple-in-app-purchase#providing-help/use-a-simple-title-for-the` · `hig:apple-in-app-purchase#providing-help/provide-help-that-customers-can-view` · `hig:apple-in-app-purchase#providing-help/help-people-find-the-problematic-purchase` · `hig:apple-in-app-purchase#supporting-offer-codes/help-people-benefit-from-unlocked-content` · `hig:apple-in-app-purchase#providing-help/avoid-characterizing-or-providing-guidance-on` · `hig:apple-in-app-purchase#supporting-offer-codes/consider-supporting-offer-redemption-within-your` · `hig:apple-in-app-purchase#helping-people-manage-their-subscriptions/provide-summaries-of-the-customers-subscriptions` · `hig:apple-in-app-purchase#helping-people-manage-their-subscriptions/always-make-it-easy-for-customers`
- **Apple asks:** Put a plainly titled Refund or Request a Refund item where people look for purchase help, list recent purchases with name, image and date so people can pick the right one, open the system refund flow without extra screens in the way, and don't predict Apple's decision. Redeem offer codes through the system sheet and unlock the content as soon as redemption completes. Show the current plan and renewal date near the manage-subscription option, and never bury the way to cancel.
- **Find in code:** `reportaproblem\.apple\.com` · `Button\(\s*(?:String\(localized:\s*)?"[^"]*[Rr]efund[^"]*"` · `TextField\(\s*(?:String\(localized:\s*)?"[^"]*(?:[Pp]romo|[Oo]ffer|[Rr]edeem|[Cc]oupon) [Cc]ode`
- **Confirm:** The refund button opens `refundRequestSheet` for the chosen transaction (not a web page or email), and its title is simply Refund or Request a Refund. An offer-code text field for App Store subscription offers should be replaced by the redemption sheet (a field for your own server's coupons is outside this check). Manage subscription itself is APPLE-08.
- **Find in app:** From Settings › Account, count taps to the refund flow and to cancel; the renewal date is visible there.
- **Fix (SwiftUI):** `.refundRequestSheet(for: transaction.id, isPresented: $showRefund)` (iOS 15, macOS 14); `Button("Redeem Code") { showRedeem = true }.offerCodeRedemption(isPresented: $showRedeem) { _ in Task { await refreshEntitlements() } }` (iOS 16, macOS 15); list the current plan and its `Transaction.expirationDate` (from `Transaction.currentEntitlements`) beside the manage-subscription item.

### TECH-09 · Custom share-sheet activities have a short verb title and a symbol, and fit the context

- **Severity:** Low
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:activity-views#best-practices/write-a-succinct-descriptive-title-for` · `hig:activity-views#best-practices/consider-using-a-symbol-to-represent` · `hig:activity-views#best-practices/make-sure-activities-are-appropriate-for` · `hig:activity-views#share-and-action-extensions/avoid-placing-a-modal-view-above` · `hig:activity-views#share-and-action-extensions/use-your-main-app-to-denote`
- **Apple asks:** Title a custom activity with a single verb or short verb phrase, without your company or product name, and give it an SF Symbol. A custom activity that resembles a system one gets a specific name (Print Transaction). Exclude system activities that make no sense in your app. Share and action extensions don't stack extra modals, and long work continues in the main app, which shows its status.
- **Find in code:** `:\s*UIActivity\s*\{` · `override var activityTitle:` · `excludedActivityTypes\s*=`
- **Confirm:** `activityTitle` is short with no app name, `activityImage` is an SF Symbol (`UIImage(systemName:)`), it doesn't duplicate Copy, Print or Save, and `excludedActivityTypes` removes only actions that don't apply.
- **Find in app:** Open the share sheet: your actions read as plain verbs with monochrome symbols, and nothing appears twice.
- **Fix (UIKit):** `override var activityTitle: String? { String(localized: "Print Transaction") }` and `override var activityImage: UIImage? { UIImage(systemName: "printer") }`; pass it with `UIActivityViewController(activityItems: items, applicationActivities: [PrintTransactionActivity()])`.

### TECH-10 · Wallet passes are added together, linked from the app, and never removed without asking

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, watchOS
- **Enforces:** `hig:wallet#passes/add-related-passes-as-a-group` · `hig:wallet#passes/always-get-permission-before-deleting-passes` · `hig:wallet#passes/let-people-jump-from-your-app` · `hig:wallet#passes/display-an-add-to-apple-wallet` · `hig:wallet#passes/offer-to-add-new-passes-to` · `hig:wallet#identity-verification/present-a-wallet-verification-option-only` · `hig:wallet#identity-verification/choose-the-system-provided-verification-button` · `hig:wallet#identity-verification/ask-only-for-the-data-you` · `hig:wallet#identity-verification/clearly-indicate-whether-you-will-keep` · `hig:wallet#identity-verification/ask-for-identity-information-only-at` · `hig:wallet#passes/help-people-add-a-pass-created`
- **Apple asks:** Add related passes (all legs of a trip) in one step, offer an Add to Apple Wallet button wherever pass details appear and the pass isn't in Wallet yet, link to a pass that is in Wallet with a View in Wallet item, and get permission before removing passes. Suggest adding a pass made elsewhere once, and don't ask again after a no. Show Verify with Wallet only on supported devices, at the moment the task needs it, with the button type that fits, the minimum data (an age threshold, not a birth date) and a stated retention period.
- **Find in code:** `\.removePass\(` · `PKAddPassesViewController\(pass:` · `VerifyIdentityWithWalletButton\(` · `(?:PKIdentityElement\.dateOfBirth|addElements\(\[[^\]]*\.dateOfBirth\b)`
- **Confirm:** Removal follows a setting or a confirmation the person gave. A single-pass controller isn't called in a loop for a multi-leg trip. The verification button has a fallback view for unsupported devices, appears during the transaction rather than at sign-up, requests `.age(atLeast:)` when only a threshold matters, and declares how long data is kept.
- **Find in app:** Book a two-leg trip: one prompt adds both boarding passes. Open a booking whose pass is already in Wallet: there's a View in Wallet item.
- **Fix (SwiftUI):** `AddPassToWalletButton(passes) { added in passAdded = added }` for a group; for an existing pass `if let url = pass.passURL { Button("View in Wallet") { openURL(url) } }`.
- **Fix (UIKit):** `PKAddPassesViewController(passes: legs)` or `PKPassLibrary().addPasses(legs)` once for the whole group.

### TECH-11 · Generative AI features are labeled, reversible, private by default, and have a fallback

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:generative-ai#transparency/communicate-where-your-app-uses-ai` · `hig:generative-ai#best-practices/ensure-a-great-experience-even-when` · `hig:generative-ai#outputs/make-it-easy-for-people-to` · `hig:generative-ai#privacy/ask-permission-before-using-personal-information` · `hig:generative-ai#privacy/clearly-disclose-how-your-app-and` · `hig:generative-ai#inputs/consider-consequences-and-get-permission-before` · `hig:generative-ai#outputs/consider-giving-specific-reassuring-feedback-during` · `hig:generative-ai#outputs/factor-processing-time-into-your-design` · `hig:generative-ai#outputs/help-people-improve-requests-when-blocked` · `hig:generative-ai#best-practices/keep-people-in-control` · `hig:generative-ai#continuous-improvement/let-people-share-feedback-on-outputs` · `hig:generative-ai#inputs/guide-people-on-how-to-use` · `hig:generative-ai#transparency/set-clear-expectations-about-what-your` · `hig:generative-ai#inputs/raise-awareness-about-and-minimize-the` · `asrg:5.1.2`
- **Apple asks:** Say where AI is used and never let people think AI content came from a person. Keep the feature usable, or offer a non-AI path, when the model isn't available or people opt out. Put Edit, Undo, Retry or similar next to generated results, confirm before acting on someone's behalf in ways that are hard to undo, describe what is happening while it generates, and ask before using personal data. Set expectations with example prompts and known limits, and say that results can contain mistakes where facts matter. App Review requires explicit permission before sending personal data to third-party AI.
- **Find in code:** `LanguageModelSession\(` · `SystemLanguageModel\.default` · `api\.openai\.com|api\.anthropic\.com|generativelanguage\.googleapis\.com|api\.mistral\.ai` · `\.imagePlaygroundSheet\(`
- **Confirm:** Availability is checked and an unavailable model leads to a fallback, not a dead button. Results carry an AI label and nearby revert or retry controls. A server model is disclosed and consented to before personal data leaves the device. Progress text is specific (Summarizing your notes), not Processing, and long generations don't block the rest of the app. A blocked request (`LanguageModelSession.GenerationError.guardrailViolation`) explains how to rephrase. A simple thumbs up or down lets people give feedback voluntarily.
- **Find in app:** Turn off Apple Intelligence (or use an unsupported device): the feature explains itself or offers the manual path. Generate, then undo: the original returns. An empty prompt offers example requests, and factual output carries a note that it may contain mistakes.
- **Fix (SwiftUI):** Check the model and keep a manual path.

  ```swift
  #if canImport(FoundationModels)                   // not available on watchOS
  if #available(iOS 26, macOS 26, *) {
      switch SystemLanguageModel.default.availability {
      case .available: SummarizeButton()            // shows "Summarizing your notes…", then Undo
      case .unavailable: ManualSummaryEditor()
      }
  } else {
      ManualSummaryEditor()
  }
  #else
  ManualSummaryEditor()
  #endif

  Label("Written with Apple Intelligence", systemImage: "sparkles").font(.caption)
  ```
- **Since:** iOS 26 · macOS 26 (Foundation Models)

### TECH-12 · Maps stay interactive and keep the Apple logo and Legal link visible

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:maps#best-practices/in-general-make-your-map-interactive` · `hig:maps#best-practices/help-people-see-the-apple-logo` · `hig:maps#best-practices/cluster-overlapping-points-of-interest-to` · `hig:maps#custom-information/make-sure-theres-enough-contrast-between`
- **Apple asks:** Let people pan, zoom and select on a map, keep the Apple logo and Legal link uncovered, cluster overlapping annotations, and give custom map controls enough contrast against the map.
- **Find in code:** `interactionModes:\s*\[\s*\]` · `[Mm]apView\.(?:isScrollEnabled|isZoomEnabled)\s*=\s*false` · `Map\(.*\)\s*\.allowsHitTesting\(false\)`
- **Confirm:** A frozen map is a deliberate thumbnail that opens a full, interactive map on tap. Overlays at the bottom of the map don't cover the logo or Legal link. Annotations that can overlap use clustering.
- **Find in app:** Try to pan and zoom every map; look at the bottom corners for the logo and Legal link with any cards or buttons shown.
- **Fix (SwiftUI):** `Map(position: $position) { ... }.mapControls { MapUserLocationButton(); MapCompass() }` with bottom cards added through `.safeAreaInset(edge: .bottom) { PlaceCard() }` so MapKit lays out its attribution above them.
- **Fix (UIKit):** Set `annotationView.clusteringIdentifier = "places"` on `MKMarkerAnnotationView`, and keep `isScrollEnabled` and `isZoomEnabled` on.

### TECH-13 · The Game Center access point shows only on menu screens

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:game-center#integrating-the-access-point/display-the-access-point-in-menu` · `hig:game-center#integrating-the-access-point/avoid-placing-controls-near-the-access` · `hig:game-center#integrating-the-access-point/consider-pausing-your-game-while-the` · `asrg:4.5.5`
- **Apple asks:** Show the access point on main and pause menus, hide it during play, keep your own controls away from its corner, and consider pausing the game while the Game Center overlay or dashboard is up. App Review forbids showing Game Center player IDs in the app.
- **Find in code:** `GKAccessPoint\.shared\.isActive\s*=\s*true` · `GKAccessPoint\.shared\.location\s*=` · `Text\([^)]*\b(?:gamePlayerID|teamPlayerID)\b`
- **Confirm:** The access point is turned off when gameplay starts and on again in menus; no button sits in the chosen corner; the game pauses while `GKAccessPoint.shared.isPresentingGameCenter` is true; players appear by `displayName`, never by player ID.
- **Find in app:** Start a level: the access point disappears. Open the menu: it returns, clear of other buttons.
- **Fix (SwiftUI):** `.onAppear { GKAccessPoint.shared.location = .topLeading; GKAccessPoint.shared.isActive = true }` on the menu view and `.onAppear { GKAccessPoint.shared.isActive = false }` on the game view.

### TECH-14 · Health access is requested in context, and Activity rings and the Health icon are used only as Apple allows

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, watchOS
- **Enforces:** `hig:healthkit#privacy-protection/request-access-to-health-data-only` · `hig:healthkit#privacy-protection/manage-health-data-sharing-solely-through` · `hig:healthkit#activity-rings/use-activity-rings-for-move-exercise` · `hig:healthkit#activity-rings/differentiate-other-ring-like-elements-from` · `hig:healthkit#apple-health-icon/dont-use-the-apple-health-icon` · `asrg:5.2.5`
- **Apple asks:** Ask for Health data when a feature needs it, not at launch, and let the system's privacy settings be the only place sharing is managed. Activity rings show only one person's Move, Exercise and Stand progress, never decoration or branding, and other ring-shaped graphics must look clearly different. The Apple Health icon is never a button. App Review rejects Activity data drawn to look like Apple's Activity control.
- **Find in code:** `requestAuthorization\(toShare:` · `HKActivityRingView\(` · `Image\("[^"]*(?:AppleHealth|apple[-_]?health|HealthApp)[^"]*"\)`
- **Confirm:** The request runs from the screen that uses the data. No in-app toggle claims to turn Health sharing off (point people to Settings › Health instead). Ring views show only Move, Exercise and Stand for the current person; custom progress rings use different colors and shapes.
- **Find in app:** First launch shows no Health sheet; it appears when you open the feature. Compare any ring graphics with Activity's colors.
- **Fix (SwiftUI):** `.healthDataAccessRequest(store: store, shareTypes: [workoutType], readTypes: [heartRate], trigger: startTapped) { result in ... }` on the feature's view (iOS 17, watchOS 10.2); use `HKActivityRingView` (UIKit) only for Activity data.
