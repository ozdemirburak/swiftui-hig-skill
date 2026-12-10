# System experiences

Widgets, Live Activities, notifications, Control Center and Lock Screen controls, Home Screen quick
actions and App Shortcuts: the places where the system shows your app's content outside your app.
Draws on widgets, live-activities, notifications, managing-notifications, controls,
home-screen-quick-actions and app-shortcuts.

Many patterns here (font sizes, date formatters, app icon images) also occur in ordinary app code.
Confirm that a match sits in a widget, Live Activity, notification or control target before reporting it
under this file; elsewhere the typography, color and privacy checks apply instead.

### SYS-01 · Widget and Live Activity text uses system text styles at 11 pt or larger

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:widgets#displaying-text-in-widgets/avoid-very-small-font-sizes` · `hig:widgets#displaying-text-in-widgets/prefer-using-the-system-font-text` · `hig:widgets#displaying-text-in-widgets/avoid-rasterizing-text` · `hig:live-activities#best-practices/ensure-text-is-easy-to-read`
- **Apple asks:** Keep widget text at 11 points or larger, prefer the system font, text styles and SF Symbols, and keep text as real text so it scales and VoiceOver can read it. Live Activities favor large text in medium weight or heavier, with small text used sparingly.
- **Find in code:** `ImageRenderer\(content:\s*Text\(`
- **Confirm:** The file belongs to a widget or Live Activity extension. Text under 11 pt and scale factors that push it there are matched by TYPE-03 (system and custom sizes, `minimumScaleFactor`); in a widget or Live Activity target, report those matches under this check. A rendered image of text (ImageRenderer, a PNG with words in it) can't scale or be read by VoiceOver.
- **Find in app:** On the Home Screen and Lock Screen, captions you have to squint at; text that stays the same size at larger Dynamic Type sizes; Live Activity values in light or regular weight.
- **Fix (SwiftUI):** Use text styles: `.font(.caption)` as the floor, `.font(.headline)` or `.font(.title2.weight(.semibold))` for key values. A custom font keeps scaling with `.font(.custom("Brand", size: 15, relativeTo: .subheadline))`. Use `Label` or `Image(systemName:)` beside text instead of drawn glyphs.

### SYS-02 · Tapping a widget or Live Activity opens the screen it shows

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:widgets#adding-interactivity/ensure-that-a-widget-interaction-opens` · `hig:live-activities#offering-interactivity/make-sure-tapping-the-live-activity` · `hig:live-activities#compact-presentation/link-to-relevant-app-content` · `hig:widgets#best-practices/aim-to-create-a-widget-that`
- **Apple asks:** A tap should land on the details the widget or Live Activity is showing, not on the app's root screen. Both halves of the compact Dynamic Island presentation lead to the same place.
- **Find in code:** `\bstruct\s+\w+\s*:\s*Widget\b` · `ActivityConfiguration\(for:`
- **Confirm:** The entry view (or each `Link` inside a medium or large widget) sets `.widgetURL(...)` with an item-specific URL, the `DynamicIsland` and the Lock Screen view set a URL for the same screen, and the app handles it in `.onOpenURL`. A widget with no URL, or a URL like `myapp://` with no path, opens the root screen.
- **Find in app:** Tap the widget, each row of a large widget, and each Live Activity presentation. Each should open on the matching item.
- **Fix (SwiftUI):** Attach a destination URL and route it in the app.

  ```swift
  TripEntryView(entry: entry)
      .widgetURL(URL(string: "myapp://trip/\(entry.trip.id)"))

  // ActivityConfiguration: dynamicIsland: { context in DynamicIsland { ... } compactLeading: { ... } compactTrailing: { ... } minimal: { ... }
  //     .widgetURL(URL(string: "myapp://order/\(context.attributes.orderID)")) }

  // In the app's root view
  .onOpenURL { url in router.open(url) }
  ```

### SYS-03 · Widgets keep standard margins, a removable background and container-shaped corners, and work in every rendering mode

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:widgets#choosing-margins-and-padding/in-general-use-standard-margins-to` · `hig:widgets#choosing-margins-and-padding/coordinate-the-corner-radius-of-your` · `hig:widgets#standby-and-carplay/limit-usage-of-rich-images-or` · `hig:widgets#accented/group-widget-components-into-an-accented` · `hig:widgets#using-color/use-full-color-images-judiciously` · `hig:widgets#using-color/convey-meaning-without-relying-on-specific` · `hig:widgets#full-color/support-light-and-dark-appearances` · `hig:widgets#vibrant/offer-enough-contrast-to-ensure-legibility` · `hig:widgets#vibrant/create-optimized-assets-for-the-best` · `hig:live-activities#creating-live-activity-layouts/use-consistent-margins-and-concentric-placement` · `hig:live-activities#lock-screen-presentation/use-standard-margins-to-align-your` · `hig:live-activities#standby-presentation/use-standard-margins-and-avoid-extending`
- **Apple asks:** Use the standard widget margin (16 pt for most widgets, about 11 pt for tight groupings), match inner corner radii to the widget with a container-relative shape, and let the system remove the background in StandBy and CarPlay. In tinted and clear appearances, split content into an accented and a primary group, don't rely on color alone, and keep full-color images for media such as album art. Use semantic or asset colors that adapt to light and dark, and on the Lock Screen (vibrant mode) draw content at full opacity in white and grays rather than translucent white. Live Activities use the 14 pt Lock Screen margin and keep graphics off the screen edge in StandBy.
- **Find in code:** `\.contentMarginsDisabled\(\)` · `\.containerBackgroundRemovable\(false\)` · `\.widgetAccentedRenderingMode\(\.fullColor\)`
- **Confirm:** With margins disabled, the content adds its own padding of about 16 pt (11 pt only for grouped shapes). A non-removable background is needed only for content that truly can't stand alone. Full-color images are media artwork, smaller than the widget. Inner rounded shapes use `ContainerRelativeShape`, not a hard-coded corner radius.
- **Find in app:** Add the widget in StandBy, on the Lock Screen, in dark mode and on a tinted and a clear Home Screen (edit the Home Screen › Customize). Content still reads, the key value is accented, status isn't shown by color alone, and no photo glares in full color.
- **Fix (SwiftUI):** Let WidgetKit supply margins and the removable background, and mark the accent group.

  ```swift
  VStack(alignment: .leading) {
      Label(entry.title, systemImage: "airplane")
          .widgetAccentable()
      Text(entry.gate).font(.title2.bold())
      ContainerRelativeShape().fill(.quaternary).frame(height: 6)
  }
  .containerBackground(.fill.tertiary, for: .widget)

  Image(entry.albumArtName)                       // media artwork only
      .widgetAccentedRenderingMode(.accentedDesaturated)
  ```

### SYS-04 · The system updates dates and timers; timelines reload only when data changes

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:widgets#updating-widget-content/use-system-functionality-to-refresh-dates` · `hig:widgets#updating-widget-content/keep-your-widget-up-to-date` · `hig:live-activities#starting-updating-and-ending-a-live-activity/update-a-live-activity-only-when`
- **Apple asks:** Widget refreshes are rationed, so let the system tick clocks, countdowns and relative times instead of spending refreshes on them. Choose a refresh rate that matches how often the data really changes, and update a Live Activity only when its content or status changes.
- **Find in code:** `RelativeDateTimeFormatter\(\)` · `DateComponentsFormatter\(\)` · `\.after\(\s*(?:Date\(\)|\.now|Date\.now)\.addingTimeInterval\(\s*(?:[1-9]|[1-9]\d|[1-5]\d\d)\s*\)\s*\)`
- **Confirm:** The match is in a `TimelineProvider`, widget view or Live Activity: a formatter that bakes "5 min ago" into a string, or a timeline that asks to reload in under 10 minutes so a clock or countdown stays current. In the main app these formatters are fine.
- **Find in app:** A countdown or "updated 3 min ago" in a widget that jumps in steps, freezes, or drains refreshes.
- **Fix (SwiftUI):** `Text(entry.departure, style: .relative)`, `Text(entry.departure, style: .timer)`, `Text(timerInterval: start...end, countsDown: true)` and `ProgressView(timerInterval: start...end)` update on their own. Reload the timeline with `.after(nextDataChange)` or `WidgetCenter.shared.reloadTimelines(ofKind:)` when the data changes; when people may look more often than you refresh, show when the data was last updated.

### SYS-05 · Live Activities start when people expect them, can be stopped in the app, alert rarely and end promptly

- **Severity:** High
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:live-activities#starting-updating-and-ending-a-live-activity/start-live-activities-at-appropriate-times` · `hig:live-activities#starting-updating-and-ending-a-live-activity/always-end-a-live-activity-immediately` · `hig:live-activities#starting-updating-and-ending-a-live-activity/alert-people-only-for-essential-updates` · `hig:live-activities#best-practices/offer-live-activities-for-tasks-and` · `asrg:4.5.3`
- **Apple asks:** Use a Live Activity for a task with a clear start and end (up to about eight hours), start it at a moment people expect, and give them a control in the matching screen to turn it off. Alert only for updates that need attention, never duplicate an update with a push notification, and end the activity as soon as the task ends with a dismissal time that fits (15 to 30 minutes usually). App Review also forbids using Live Activities for unsolicited messages.
- **Find in code:** `Activity(?:<[^>]+>)?\.request\(` · `dismissalPolicy:\s*\.default` · `AlertConfiguration\(`
- **Confirm:** `request` follows a person's action or an event they follow; the screen for that task has a Stop or Unfollow control that calls `end`; `end` runs when the task finishes, with `.after(...)` or `.immediate` rather than the default four hours; `AlertConfiguration` is used only for updates that need attention (driver arrived, score in a followed match), and the server doesn't also send a push for the same update. No ads or promotions in the activity.
- **Find in app:** Finish the task: the Live Activity should end within seconds and leave the Lock Screen within about half an hour. Count alerts during one task.
- **Fix (SwiftUI):** End promptly and offer a stop control.

  ```swift
  await activity.end(ActivityContent(state: finalState, staleDate: nil),
                     dismissalPolicy: .after(.now.addingTimeInterval(30 * 60)))

  // In the order screen
  Button("Stop Live Activity", systemImage: "xmark.circle") {
      Task { await activity.end(nil, dismissalPolicy: .immediate) }
  }
  ```

### SYS-06 · Live Activity colors work on any Lock Screen, in dark mode and on the Always-On display

- **Severity:** Medium
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:live-activities#lock-screen-presentation/make-sure-your-design-assets-and` · `hig:live-activities#lock-screen-presentation/verify-the-generated-color-of-the` · `hig:live-activities#choosing-colors/carefully-consider-using-a-custom-background` · `hig:live-activities#choosing-colors/tint-your-live-activitys-key-line` · `hig:live-activities#best-practices/if-you-include-a-logo-mark` · `hig:widgets#ios-ipados/support-the-always-on-display-on` · `hig:live-activities#lock-screen-presentation/choose-colors-that-work-well-on` · `hig:live-activities#best-practices/create-a-live-activity-that-matches` · `hig:live-activities#standby-presentation/verify-your-design-in-night-mode`
- **Apple asks:** A custom Lock Screen background needs enough contrast in light and dark appearances and at the dimmed Always-On luminance. Check the system-generated dismiss button color and adjust it if it clashes, tint the Dynamic Island key line to match your content, and show a logo mark without a container rather than the whole app icon. Keep the app's look in both appearances, use custom tints sparingly on personalized Lock Screens, and check contrast under StandBy's red Night Mode.
- **Find in code:** `\.activityBackgroundTint\(` · `Image\(\s*"(?:AppIcon|appIcon|app[-_]icon)\w*"`
- **Confirm:** The tint color is an asset with light and dark variants (or a material), `.activitySystemActionForegroundColor(...)` is set to match it, `DynamicIsland` uses `.keylineTint(...)`, and any logo is the bare mark, not an app icon image in a rounded square.
- **Find in app:** Lock Screen in light and dark, on a bright and a dark wallpaper, on an Always-On iPhone and in StandBy at night: text, the dismiss button and the progress element stay legible.
- **Fix (SwiftUI):** `.activityBackgroundTint(Color("ActivityBackground"))` with a dark variant in the asset catalog, plus `.activitySystemActionForegroundColor(Color("ActivityForeground"))`; `DynamicIsland { ... }.keylineTint(.accentColor)`; `Image("LogoMark").resizable().scaledToFit()` without a background shape.

### SYS-07 · Notifications have short, complete text, a hidden-preview summary and useful actions with symbols

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:notifications#content/provide-generically-descriptive-text-to-display` · `hig:notifications#notification-actions/avoid-providing-an-action-that-merely` · `hig:notifications#notification-actions/provide-a-simple-recognizable-interface-icon` · `hig:notifications#notification-actions/prefer-nondestructive-actions` · `hig:notifications#notification-actions/provide-beneficial-actions-that-make-sense` · `hig:notifications#content/create-a-short-title-if-it` · `hig:notifications#content/write-succinct-easy-to-read-notification` · `hig:notifications#content/avoid-including-your-app-name-or`
- **Apple asks:** Give a short title in title case without ending punctuation when it adds context (otherwise let the system show the app name), write the body in complete sentences without truncating it yourself, and leave out the app name and icon, which the system already shows. When people hide previews, show a short generic summary (New comment, Shipment) instead of the default Notification. Offer actions that finish a task without opening the app, never an action that only opens the app, give each one a simple SF Symbol, and avoid destructive actions unless the notification gives enough context.
- **Find in code:** `(?s)UNNotificationCategory\((?![^()]*(?:\([^()]*\)[^()]*)*hiddenPreviewsBodyPlaceholder)` · `(?s)UNNotificationAction\((?![^()]*(?:\([^()]*\)[^()]*)*\bicon:)` · `UNNotificationAction\(.*title:\s*(?:String\(localized:\s*)?"(?:Open|View|Launch|Show)\b` · `UNNotificationAction\(.*options:\s*\[?\s*\.destructive` · `content\.title\s*=\s*(?:String\(localized:\s*)?"[^"]+[.!]"` · `content\.body\s*=.*(?:\.prefix\(|(?:\.\.\.|…)"\s*$)` · `content\.title\s*=.*CFBundle(?:Display)?Name`
- **Confirm:** The scan reads the whole call across lines, so a missing `hiddenPreviewsBodyPlaceholder` or `icon:` is really missing. An Open or View action that only launches the app duplicates a tap on the notification. A destructive action (Delete, Decline) is backed by enough text in the notification to act safely. Titles don't end in a period, bodies aren't cut short with `prefix` or an ellipsis, and the title isn't just the app name.
- **Find in app:** Settings › Notifications › Show Previews › Never, then trigger a notification: the body still says what kind of notification it is. Long-press a notification: each action has a symbol and a short title-case label.
- **Fix (UserNotifications):** The same code serves SwiftUI, UIKit and AppKit apps.

  ```swift
  let reply = UNTextInputNotificationAction(identifier: "reply", title: "Reply", options: [],
      icon: UNNotificationActionIcon(systemImageName: "arrowshape.turn.up.left"),
      textInputButtonTitle: "Send", textInputPlaceholder: "Message")
  let like = UNNotificationAction(identifier: "like", title: "Like", options: [],
      icon: UNNotificationActionIcon(systemImageName: "hand.thumbsup"))
  let category = UNNotificationCategory(identifier: "comment", actions: [reply, like],
      intentIdentifiers: [], hiddenPreviewsBodyPlaceholder: String(localized: "New comment"),
      options: [])
  ```

### SYS-08 · Notifications use an interruption level that matches their urgency

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:managing-notifications#best-practices/build-trust-by-accurately-representing-the` · `hig:managing-notifications#best-practices/use-the-time-sensitive-interruption-level` · `hig:managing-notifications#sending-marketing-notifications/never-use-the-time-sensitive-interruption`
- **Apple asks:** Be honest about urgency. Time Sensitive is for something happening now or within the hour that affects the person, Critical needs an entitlement and is for health and safety, and marketing never breaks through a Focus or scheduled summary.
- **Find in code:** `interruptionLevel\s*=\s*\.(?:timeSensitive|critical)` · `"interruption-level"\s*:\s*"(?:time-sensitive|critical)"`
- **Confirm:** Each Time Sensitive notification is about an event now or within an hour (a delivery at the door, a security alert), never an offer, reminder to come back, or digest. Critical is used only with the entitlement for health or safety.
- **Find in app:** Turn on a Focus and trigger each notification type. Only the urgent ones break through.
- **Fix (UserNotifications):** `content.interruptionLevel = .passive` for things to read later, `.active` (the default) for most, `.timeSensitive` only for the now-or-within-an-hour cases; set `content.relevanceScore` to order summaries. Push payloads use `"interruption-level": "active"`.

### SYS-09 · The app icon badge counts only unread notifications and clears when they're read

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:notifications#badging/use-a-badge-only-to-show` · `hig:notifications#badging/keep-badges-up-to-date` · `hig:notifications#badging/make-sure-badging-isnt-the-only` · `hig:notifications#badging/avoid-creating-a-custom-image-or`
- **Apple asks:** The badge number is the count of unread notifications, nothing else (not scores, prices, temperatures or days left). Update it as soon as people read them, don't make it the only place important information appears, and don't draw look-alike badges that people can't turn off.
- **Find in code:** `setBadgeCount\(` · `applicationIconBadgeNumber\s*=` · `\.badge\s*=\s*(?:NSNumber|\d)`
- **Confirm:** The value set is the unread notification count, and the code path that marks items read lowers it. A badge isn't the only signal for something important (the screen also shows it).
- **Find in app:** Read every notification's content in the app: the badge goes to zero. Look for red number bubbles drawn on custom icons that mimic the system badge.
- **Fix (SwiftUI):** `try await UNUserNotificationCenter.current().setBadgeCount(unreadNotifications.count)` after marking items read; inside the app use `.badge(unread)` on tab items or list rows, which the system draws and people recognize.

### SYS-10 · Controls show their state with a symbol, tint and hint, and protect secure actions

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:controls#best-practices/choose-a-descriptive-symbol-that-suggests` · `hig:controls#best-practices/provide-hint-text-for-the-action` · `hig:controls#best-practices/require-authentication-for-actions-that-affect` · `hig:controls#best-practices/hide-sensitive-information-when-the-device` · `hig:controls#best-practices/select-a-tint-color-that-works` · `hig:controls#best-practices/help-people-provide-additional-information-the` · `hig:controls#best-practices/update-controls-when-someone-interacts-with` · `hig:controls#best-practices/if-your-control-title-or-value`
- **Apple asks:** On the Lock Screen a control shows only its symbol, so the symbol must say what it does, with a distinct symbol for on and off. Give a brand tint, a verb-led hint for the Action button, a prompt to configure on first add when the control needs a target, authentication for anything that affects security (locks, garage doors, cars), and redaction of personal values when locked. Keep the shown state current, and give a placeholder title and value for the controls gallery when the real ones depend on the situation.
- **Find in code:** `ControlWidgetToggle\(` · `ControlWidgetButton\(`
- **Confirm:** The toggle's label picks different symbols for its two states; `.tint(...)` is set; `.controlWidgetActionHint(...)` is present where the default hint is vague; configurable controls use `.promptsForUserConfiguration()`; the intent behind a security action declares `authenticationPolicy = .requiresAuthentication`; titles or values that reveal personal data are redacted when locked; the value provider's `previewValue` gives a meaningful placeholder.
- **Find in app:** Add the control to Control Center, the Lock Screen and the Action button. With the device locked, try a door or car control: it asks to unlock.
- **Fix (SwiftUI):** A garage door toggle in a control widget.

  ```swift
  ControlWidgetToggle("Garage Door", isOn: state.isOpen, action: SetGarageDoorIntent()) { isOpen in
      Label(isOpen ? "Open" : "Closed",
            systemImage: isOpen ? "door.garage.open" : "door.garage.closed")
          .controlWidgetActionHint(isOpen ? "Close garage" : "Open garage")   // takes a LocalizedStringResource
  }
  .tint(.orange)

  // In SetGarageDoorIntent
  static let authenticationPolicy: IntentAuthenticationPolicy = .requiresAuthentication
  ```
- **Since:** macOS 26 (controls on Mac; iOS and iPadOS 18 at baseline)

### SYS-11 · Home Screen quick actions use SF Symbols and short titles, at most four

- **Severity:** Low
- **Platforms:** iOS, iPadOS
- **Enforces:** `hig:home-screen-quick-actions#best-practices/provide-a-familiar-interface-icon-for` · `hig:home-screen-quick-actions#best-practices/dont-use-an-emoji-in-place` · `hig:home-screen-quick-actions#best-practices/for-each-quick-action-provide-a` · `hig:home-screen-quick-actions#best-practices/create-quick-actions-for-compelling-high` · `hig:home-screen-quick-actions#best-practices/avoid-making-unpredictable-changes-to-quick`
- **Apple asks:** Offer up to four high-value actions, each with a brief title that says what happens (no app name), a familiar interface icon, preferably an SF Symbol, and never an emoji, since quick action icons are monochrome and adapt to dark mode. Change dynamic actions only in ways people can predict.
- **Find in code:** `UIApplicationShortcutIcon\(templateImageName:` · `localizedTitle:\s*"[^"]*[☀-➿⬀-⯿\U0001F300-\U0001FAFF]`
- **Find in plist:** `<key>UIApplicationShortcutItemIconFile</key>` · `<string>[^<]*[☀-➿⬀-⯿\U0001F300-\U0001FAFF][^<]*</string>`
- **Confirm:** A custom template image is used only where no SF Symbol fits (it then follows Apple's quick action icon template). No more than four app-defined items in total.
- **Find in app:** Touch and hold the app icon: each item has a monochrome symbol and a short title, in both light and dark mode.
- **Fix (UIKit):** `UIApplicationShortcutItem(type: "com.example.compose", localizedTitle: "New Message", localizedSubtitle: nil, icon: UIApplicationShortcutIcon(systemImageName: "square.and.pencil"))`; static items use `UIApplicationShortcutItemIconSymbolName` in Info.plist. SwiftUI apps set `UIApplication.shared.shortcutItems` when the scene moves to the background.

### SYS-12 · App Shortcuts cover the key tasks, in order of importance, and the app shows them

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, watchOS
- **Enforces:** `hig:app-shortcuts#best-practices/make-app-shortcuts-discoverable-in-your` · `hig:app-shortcuts#best-practices/offer-app-shortcuts-for-your-apps` · `hig:app-shortcuts#ios-ipados/order-shortcuts-based-on-importance` · `hig:app-shortcuts#editorial-guidelines/provide-brief-memorable-activation-phrases-and` · `hig:live-activities#starting-updating-and-ending-a-live-activity/offer-an-app-shortcut-that-starts` · `hig:app-shortcuts#responding-to-app-shortcuts/provide-enough-detail-for-interaction-on` · `hig:app-shortcuts#editorial-guidelines/when-referring-to-individual-shortcuts-not`
- **Apple asks:** Offer App Shortcuts for the app's most common tasks (and for starting its Live Activity), list the most useful first because that order seeds Spotlight and the Shortcuts app, keep phrases short and memorable with natural variants, and point people to the shortcuts from inside the app. Spoken dialog carries all the critical information for people on AirPods or HomePod. In copy, App Shortcuts and the Shortcuts app are capitalized, an individual shortcut is lowercase.
- **Find in code:** `:\s*AppShortcutsProvider\b` · `dialog:\s*(?:IntentDialog\()?"(?:Done|OK|Success|Completed|Finished)[.!]?"` · `"[^"]*\b(?:a|the|this|your|new) Shortcut\b[^"]*"`
- **Confirm:** The first `AppShortcut` is the most generally useful; each has a short phrase plus variants that include the app name and a `systemImageName`; somewhere near the related action the app shows a `SiriTipView` or `ShortcutsLink`. Apps in a domain Apple covers with app schemas may adopt those instead. A result dialog of just Done tells someone listening on AirPods nothing; say what happened (Logged 250 ml of water).
- **Find in app:** Search the app name in Spotlight: the top shortcuts are the ones people need most. Look for a Siri tip after doing the common task.
- **Fix (SwiftUI):** Order the provider and surface a tip.

  ```swift
  struct ShortcutsProvider: AppShortcutsProvider {
      static var appShortcuts: [AppShortcut] {
          AppShortcut(intent: LogWaterIntent(),
                      phrases: ["Log water in \(.applicationName)", "Add a glass in \(.applicationName)"],
                      shortTitle: "Log Water", systemImageName: "drop.fill")
      }
  }

  // After the person logs water in the app
  SiriTipView(intent: LogWaterIntent(), isVisible: $showTip)
  ```

### SYS-13 · Notifications for the screen people are on arrive quietly, and errors use alerts

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:notifications#best-practices/handle-notifications-gracefully-when-your-app` · `hig:notifications#best-practices/use-an-alert-not-a-notification`
- **Apple asks:** When the app is in front, show new information in a discoverable but unobtrusive way, such as inserting it into the current view or bumping a badge, instead of a banner about what people are already looking at. Report errors with an alert, not a notification.
- **Find in code:** `completionHandler\(\s*\[\s*\.(?:banner|alert|list)` · `return\s*\[\s*\.(?:banner|alert|list)\b` · `content\.title\s*=\s*(?:String\(localized:\s*)?"[^"]*(?:[Ee]rror|[Ff]ailed|[Ff]ailure)`
- **Confirm:** In `userNotificationCenter(_:willPresent:)`, a banner is returned only for content unrelated to the visible screen (a message from another conversation), and `[]` or `[.badge]` otherwise. A local notification whose title announces an error should be an alert when the app is active.
- **Find in app:** With a conversation or list open, trigger a notification for it: the item appears in place without a banner.
- **Fix (UserNotifications):** Decide per notification in the delegate.

  ```swift
  func userNotificationCenter(_ center: UNUserNotificationCenter, willPresent notification: UNNotification)
      async -> UNNotificationPresentationOptions {
      let threadID = notification.request.content.threadIdentifier
      if await router.isShowing(thread: threadID) {
          await inbox.insert(notification.request.content)    // update the visible list
          return []
      }
      return [.banner, .sound]
  }
  ```

### SYS-14 · Live Activities and notifications keep private details off the Lock Screen

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:live-activities#best-practices/avoid-displaying-sensitive-information` · `hig:notifications#best-practices/avoid-including-sensitive-personal-or-confidential` · `hig:notifications#short-looks/keep-privacy-in-mind` · `asrg:4.5.4`
- **Apple asks:** Anyone nearby can see the Lock Screen, Always-On display and a watch's short look, so show an innocuous summary there and keep sensitive details (balances, health results, message contents marked private) for the app, or redact them and let people choose to show them. App Review forbids sending sensitive personal or confidential information in push notifications.
- **Find in code:** `content\.(?:title|subtitle|body)\s*=.*\\\((?:[\w.]*\.)?(?:balance|diagnosis|password|accountNumber|cardNumber|ssn)\b`
- **Confirm:** Report it when the notification or Live Activity shows the private value where a summary would do (Payment received, instead of the amount and account). In widget and Live Activity views, sensitive values carry `.privacySensitive()` so the system redacts them when the device is locked.
- **Find in app:** Lock the device with previews on and look at each Live Activity and notification type: nothing private is readable.
- **Fix (SwiftUI):** `Text(context.state.balance, format: .currency(code: "EUR")).privacySensitive()` in the Live Activity or widget view; notification bodies say "Your statement is ready" and open the details in the app.

### SYS-15 · Widget gallery entries have one verb-first description, a recognizable placeholder and a realistic preview

- **Severity:** Low
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:widgets#previews-and-placeholders/write-a-succinct-widget-description` · `hig:widgets#previews-and-placeholders/group-your-widgets-sizes-together-and` · `hig:widgets#previews-and-placeholders/design-placeholder-content-that-helps-people` · `hig:widgets#previews-and-placeholders/design-a-realistic-preview-to-display`
- **Apple asks:** Start the gallery description with a verb (See your next flight and gate), not "This widget shows", in sentence case. Offer the sizes of one widget as one gallery group with one description. Show realistic data in the gallery preview (simulated if real data is slow), and a placeholder made of the static layout plus soft shapes where the data will go.
- **Find in code:** `\.description\(\s*(?:Text\()?"(?:This widget|Use this widget|Add this widget|A widget|Widget (?:that|to))` · `\.supportedFamilies\(\[\s*\.system\w+\s*\]\)`
- **Confirm:** A one-size `supportedFamilies` list belongs to a widget that is really different, not one size of a widget split across several kinds. `placeholder(in:)` returns sample content rendered with `.redacted(reason: .placeholder)`, and the gallery snapshot (`context.isPreview`) uses realistic sample data, not an empty or loading state.
- **Find in app:** Open the widget gallery: one entry per widget with all its sizes, a verb-first description, and previews that look like real use.
- **Fix (SwiftUI):** One configuration with all its sizes and a verb-first description.

  ```swift
  StaticConfiguration(kind: "NextFlight", provider: FlightProvider()) { entry in
      FlightView(entry: entry)
  }
  .configurationDisplayName("Next Flight")
  .description("See your next flight, gate and boarding time.")
  .supportedFamilies([.systemSmall, .systemMedium, .accessoryRectangular])

  // In FlightProvider
  func placeholder(in context: Context) -> FlightEntry { .sample }   // shown redacted by the system
  ```
