# Accessibility

VoiceOver labels and image descriptions, button traits, alternatives to gestures, target size, color
alone, contrast, grouping, headings, announcements, timed UI and media. Draws on accessibility,
voiceover, inclusion, gestures, buttons, image-views, color, dark-mode, icons and sf-symbols. Dynamic
Type is in `typography.md`, Reduce Motion in `motion.md`.

Test with VoiceOver, Voice Control, Full Keyboard Access and Accessibility Inspector's audit. In UI
tests, `try XCUIApplication().performAccessibilityAudit()` (iOS 17, macOS 14) catches missing labels,
small hit regions and low contrast.

### A11Y-01 · Icon-only controls have a spoken label

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:voiceover#descriptions/provide-alternative-labels-for-all-key` · `hig:buttons#content/ensure-that-each-button-clearly-communicates` · `hig:accessibility#mobility/let-people-use-voice-control-to` · `hig:icons#best-practices/provide-alternative-text-labels-for-custom` · `hig:accessibility#vision/describe-your-apps-interface-and-content`
- **Apple asks:** Give every key control, custom ones included, a descriptive accessibility label that says what it does, and keep it current as the interface changes. VoiceOver and Voice Control both depend on these labels; system controls only get generic ones.
- **Find in code:** `(?s)label:\s*\{\s*Image\((?:(?!\.accessibilityLabel\()[^\n])*(?:\n[ \t]*\.(?:(?!\.accessibilityLabel\()[^\n])*)*\s*\}(?![^\n]*\.accessibilityLabel\()(?!(?:\n[ \t]*\.[^\n]*)*?\n[ \t]*\.accessibilityLabel\()` · `(?s)\bButton\s*\(\s*action:\s*(?:\{[^{}\n]*\}|[\w.]+(?:\([^()\n]*\))?)\s*\)\s*\{\s*Image\((?:(?!\.accessibilityLabel\()[^\n])*(?:\n[ \t]*\.(?:(?!\.accessibilityLabel\()[^\n])*)*\s*\}(?![^\n]*\.accessibilityLabel\()(?!(?:\n[ \t]*\.[^\n]*)*?\n[ \t]*\.accessibilityLabel\()` · `UIButton\.systemButton\(with:` · `(?s)\b(\w+)\s*=\s*UIBarButtonItem\(image:(?!.{0,600}?\b\1\??\.accessibilityLabel\s*=)` · `NSButton\(image:` · `\.accessibilityLabel\(\s*""\s*\)` · `accessibilityLabel\s*=\s*""` · `(?<!=\s)(?<!=)UIBarButtonItem\(image:` · `(?s)\b(\w*[Bb]utton)\.setImage\((?!.{0,600}?\b\1\.(?:accessibilityLabel\s*=|setTitle\(|configuration\s*=))` · `NSImage\(systemSymbolName:[^)]*accessibilityDescription:\s*nil\s*\)`
- **Confirm:** The control shows only an image and no `.accessibilityLabel` / `accessibilityLabel` / `setAccessibilityLabel` is set nearby. An SF Symbol alone gives at best its generic name ("gear"); an asset image is read by its file name. The label should name the action ("Add to Favorites"), not the picture ("Star"). The UIKit `setImage` and `UIBarButtonItem(image:)` matches already skip a button whose label, title or configuration is set in the following lines; one set earlier still counts. An `NSImage` made with `accessibilityDescription: nil` leaves its button unnamed.
- **Find in app:** With VoiceOver, swipe to each icon button: it reads a file name, a symbol name or just "Button". With Voice Control, say "Show names": the button has no usable name.
- **Fix (SwiftUI):** `Button("Add to Favorites", systemImage: "star") { add() }.labelStyle(.iconOnly)`, or keep the custom label and add `.accessibilityLabel("Add to Favorites")`; add `.accessibilityInputLabels(["Favorite", "Star"])` when people are likely to say a shorter word.
- **Fix (UIKit):** `button.accessibilityLabel = String(localized: "Add to Favorites")`; the same for a `UIBarButtonItem` created with an image.
- **Fix (AppKit):** `button.setAccessibilityLabel("Add to Favorites")` and `button.toolTip = "Add to Favorites"`.

### A11Y-02 · Meaningful images are described, decorative ones are hidden

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:voiceover#descriptions/describe-meaningful-images` · `hig:voiceover#descriptions/exclude-purely-decorative-images-from-voiceover` · `hig:voiceover#descriptions/make-charts-and-other-infographics-fully` · `hig:sf-symbols#custom-symbols/provide-alternative-text-labels-for-custom`
- **Apple asks:** Describe images that carry information, saying only what the image adds beyond nearby text, and keep purely decorative images out of VoiceOver. Charts and other infographics need a short summary, and any interaction they offer must work with VoiceOver too. Custom symbols need alternative text.
- **Find in code:** `(?s)\bImage\("[^"\n]+"\)(?!(?:[^\n]*\n[ \t]*(?=\.))*[^\n]*\.accessibility(?:Label|Hidden)\()` · `(?s)\bAsyncImage\(url:(?!(?:[^\n]*\n[ \t]*(?=\.))*[^\n]*\.accessibility(?:Label|Hidden)\()` · `\bCanvas\s*\{` · `\bCanvas\(`
- **Confirm:** Decide per image. Photos, product shots, status pictures and charts need a label saying what they show; backgrounds, ornaments and icons that repeat adjacent text should be hidden. In SwiftUI an asset image with no label is read by its asset name ("hero_banner_2"); a custom symbol by its dotted name. In UIKit a `UIImageView` is skipped unless `isAccessibilityElement = true`, so meaningful UIKit images are usually silent. A `Canvas` exposes nothing until you add children or a chart descriptor. Swift Charts is accessible by default.
- **Find in app:** VoiceOver reads file names, says "Image" with no description, stops on ornaments, or skips a hand-drawn chart entirely.
- **Fix (SwiftUI):** `Image("harbor", label: Text("Sunset over the harbor"))` · `Image(decorative: "divider")` · `AsyncImage(url: url).accessibilityLabel(photo.caption)`; for a drawn chart add `.accessibilityChartDescriptor(self)` (conform the view to `AXChartDescriptorRepresentable`) or `.accessibilityChildren { ForEach(points) { Rectangle().accessibilityLabel($0.label).accessibilityValue($0.valueText) } }`.
- **Fix (UIKit):** `imageView.isAccessibilityElement = true` and `imageView.accessibilityLabel = caption` for meaningful images; leave decorative image views as they are.
- **Fix (AppKit):** `imageView.setAccessibilityLabel(caption)`; for decorative ones `imageView.setAccessibilityElement(false)`.

### A11Y-03 · Tappable views are buttons, so assistive technologies can reach them

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:accessibility#mobility/support-mobility-related-assistive-technologies` · `hig:accessibility#speech/let-people-use-the-keyboard-alone` · `hig:accessibility#speech/support-switch-control` · `hig:image-views#best-practices/use-an-image-view-when-the` · `hig:image-views#macos/use-an-image-button-instead-of`
- **Apple asks:** Make the app work with VoiceOver, Switch Control, Full Keyboard Access and the other mobility technologies, and let people operate it with the keyboard alone. When an image needs to be clickable, show it in a system button (an image button on the Mac) instead of adding button behavior to an image view.
- **Find in code:** `\.onTapGesture\s*(\(\s*(count:\s*1\s*)?\))?\s*\{` · `\.onTapGesture\s*\(\s*perform:` · `UITapGestureRecognizer\(target:` · `NSClickGestureRecognizer\(target:` · `\.(?:gesture|simultaneousGesture|highPriorityGesture)\(\s*(?:Spatial)?TapGesture\(\s*(?:count:\s*1\s*)?\)`
- **Confirm:** The gesture makes a view behave like a button (opens, selects, toggles, submits). Without the button trait VoiceOver doesn't announce it as actionable, Full Keyboard Access and Switch Control may not reach it, and it has no press state. `.gesture(TapGesture())` is the same as `onTapGesture`. Tapping a background to dismiss the keyboard is fine. These matches also stand for CTRL-04 (no press state) and IPAD-03 (no pointer effect), so report one finding here.
- **Find in app:** With Full Keyboard Access (iPhone, iPad) or keyboard navigation (Mac), the item can't be focused; VoiceOver reads it as text or image with no "Button".
- **Fix (SwiftUI):** `Button { open(item) } label: { ItemRow(item) }.buttonStyle(.plain)`. If the gesture has to stay, add `.accessibilityAddTraits(.isButton)` and `.accessibilityAction { open(item) }`, but keyboard focus still needs a real `Button`.
- **Fix (UIKit):** a `UIButton(configuration: .plain(), primaryAction: UIAction { _ in open() })` showing the image, instead of a tap recognizer on a `UIImageView`; otherwise set `accessibilityTraits = .button` and override `accessibilityActivate()`.
- **Fix (AppKit):** `NSButton(image: image, target: self, action: #selector(open(_:)))` with `isBordered = false` and `button.setAccessibilityLabel("Open Photo")`.

### A11Y-04 · Every gesture has an on-screen or assistive alternative

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:accessibility#mobility/offer-alternatives-to-gestures` · `hig:gestures#best-practices/give-people-more-than-one-way` · `hig:gestures#custom-gestures/add-custom-gestures-only-when-necessary` · `hig:gestures#custom-gestures/use-shortcut-gestures-to-supplement-standard` · `hig:accessibility#mobility/support-simple-gestures-for-common-interactions` · `hig:gestures#macos/dont-use-touch-as-the-only` · `hig:accessibility#cognitive/keep-actions-simple-and-intuitive`
- **Apple asks:** Core features must work through more than one kind of physical input: if a swipe, long press, pinch or drag does something, offer an on-screen way to do it too. Use the simplest gesture for frequent actions, prefer the system's familiar gestures to ones people must learn, add custom gestures only when needed, and treat them as shortcuts beside standard controls, never as the only path. On a Mac with touch, everything must also work from keyboard and pointer.
- **Find in code:** `\.onLongPressGesture\b` · `\.onTapGesture\s*\(\s*count:\s*[2-9]` · `\b(DragGesture|MagnifyGesture|MagnificationGesture|RotateGesture|RotationGesture)\s*\(` · `UI(Swipe|LongPress|Pinch|Rotation|Pan)GestureRecognizer\(` · `NS(Magnification|Rotation|Pan|Press)GestureRecognizer\(` · `TapGesture\(\s*count:\s*[2-9]`
- **Confirm:** The gesture is the only way to do the action (delete, dismiss, reorder, zoom, change a value, reveal a menu). A gesture that duplicates a visible control, a standard `.swipeActions` or `.contextMenu`, or scrolling inside a system scroll view is fine.
- **Find in app:** With VoiceOver, open the Actions rotor on the element: the gesture's action isn't there. With Switch Control or a keyboard, the action can't be done at all.
- **Fix (SwiftUI):** add a visible control (toolbar button, menu item, Close button for swipe-to-dismiss) and expose the action with `.accessibilityAction(named: "Delete") { delete(item) }`; drag-to-adjust gets `.accessibilityAdjustableAction { direction in ... }`, pinch gets `.accessibilityZoomAction { action in ... }`; a long-press menu becomes `.contextMenu { ... }`.
- **Fix (UIKit):** a visible button plus `view.accessibilityCustomActions = [UIAccessibilityCustomAction(name: "Delete") { _ in delete(); return true }]`; use `UIContextMenuInteraction` instead of a long-press recognizer for menus.
- **Fix (AppKit):** a menu item (with keyboard shortcut) for every gesture action, and `setAccessibilityCustomActions([NSAccessibilityCustomAction(name: "Delete") { delete(); return true }])`.

### A11Y-05 · Controls are at least the platform's minimum size

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:accessibility#mobility/offer-sufficiently-sized-controls` · `hig:buttons#best-practices/make-buttons-easy-for-people-to` · `hig:gestures#macos/make-tap-targets-bigger-not-the`
- **Apple asks:** Each platform has a default and a minimum control size: on iPhone, iPad and Apple Watch the default is 44×44 pt and the minimum 28×28 pt, on the Mac 28×28 and 20×20 pt. A hit region below the minimum is too small for many people to use. On a Mac with touch, make the tap target bigger rather than the control.
- **Find in code:** `UIButton\(frame:\s*CGRect\(x:[^)]*width:\s*(?:(?:[0-9]|1[0-9]|2[0-7])(?:\.\d+)?\s*,\s*height:\s*(?:[0-9]|[1-3][0-9]|4[0-3])(?:\.\d+)?|(?:[0-9]|[1-3][0-9]|4[0-3])(?:\.\d+)?\s*,\s*height:\s*(?:[0-9]|1[0-9]|2[0-7])(?:\.\d+)?)\)` · `NSButton\(frame:\s*NSRect\(x:[^)]*width:\s*(?:(?:[0-9]|1[0-9])(?:\.\d+)?\s*,\s*height:\s*(?:[0-9]|1[0-9]|2[0-7])(?:\.\d+)?|(?:[0-9]|1[0-9]|2[0-7])(?:\.\d+)?\s*,\s*height:\s*(?:[0-9]|1[0-9])(?:\.\d+)?)\)` · `(?s)^([ \t]*)(?=\S)[^\n]*\bButton\b(?:(?!\bButton\b|\n(?!\1[ \t])[ \t]*[^\s.}]).){0,600}?\.frame\(\s*width:\s*(?:(?:[0-9]|1[0-9]|2[0-7])(?:\.\d+)?\s*,\s*height:\s*(?:[0-9]|[1-3][0-9]|4[0-3])(?:\.\d+)?|(?:[0-9]|[1-3][0-9]|4[0-3])(?:\.\d+)?\s*,\s*height:\s*(?:[0-9]|1[0-9]|2[0-7])(?:\.\d+)?)\s*\)(?!(?:\n[ \t]*\.[^\n]*)*?\n[ \t]*\.(?:frame\([^\n]*?(?:width|height):\s*(?:4[4-9]|[5-9]\d|\d{3})|contentShape\())` · `\b\w*[Bb]utton\w*\.frame\s*=\s*CGRect\(x:[^)]*width:\s*(?:(?:[0-9]|1[0-9]|2[0-7])(?:\.\d+)?\s*,\s*height:\s*(?:[0-9]|[1-3][0-9]|4[0-3])(?:\.\d+)?|(?:[0-9]|[1-3][0-9]|4[0-3])(?:\.\d+)?\s*,\s*height:\s*(?:[0-9]|1[0-9]|2[0-7])(?:\.\d+)?)\)` · `\b\w*[Bb]utton\w*\.(?:width|height)Anchor\.constraint\(equalToConstant:\s*(?:[0-9]|1[0-9]|2[0-7])(?:\.\d+)?\)`
- **Confirm:** Measure the hit region, not the glyph: a borderless SwiftUI button is only as big as its label, so a 17-pt symbol is a 17-pt target. These matches have a side under 28 pt (and both under 44); the SwiftUI match is dropped when a later 44-pt frame or a `contentShape` enlarges the target. In Mac code the minimum is 20 pt, so a 20 to 27 pt target there belongs to A11Y-13. Close buttons, inline info buttons, stepper-like +/- glyphs and toolbar icons in custom bars are the usual offenders. Targets from 28 pt up to the 44-pt default are A11Y-13.
- **Find in app:** Accessibility Inspector's audit flags small hit regions. In a screenshot, measure the tappable area in points: under 28 pt on iPhone, iPad or Apple Watch, or under 20 pt on the Mac, is below Apple's minimum.
- **Fix (SwiftUI):** keep the glyph small but grow the target, with a title for VoiceOver: `Button { dismiss() } label: { Label("Close", systemImage: "xmark").labelStyle(.iconOnly).frame(minWidth: 44, minHeight: 44).contentShape(Rectangle()) }`; prefer system styles (`.buttonStyle(.bordered)`) at the default `.controlSize(.regular)`.
- **Fix (UIKit):** `button.widthAnchor.constraint(greaterThanOrEqualToConstant: 44).isActive = true` and the same for `heightAnchor`, with the image centered by `UIButton.Configuration`.
- **Fix (AppKit):** standard `NSButton` sizes (`controlSize = .regular` or `.large`) instead of hand-set frames.

### A11Y-06 · Color is never the only signal

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:accessibility#vision/convey-information-with-more-than-color` · `hig:color#inclusive-color/avoid-relying-solely-on-color-to` · `hig:inclusion#accessibility/prioritize-simplicity-and-perceivability`
- **Apple asks:** Don't rely on color alone to show state, tell objects apart, mark what's interactive or carry essential information. Add a shape, symbol or text label so people with color blindness (red-green and blue-orange pairs are hard) get the same message.
- **Find in code:** `\?\s*(Color|UIColor|NSColor)?\.?(system)?([Rr]ed|[Gg]reen)\s*:\s*(Color|UIColor|NSColor)?\.?(system)?([Rr]ed|[Gg]reen|[Oo]range|[Yy]ellow|[Gg]ray|[Bb]lue)\b` · `(?i)circle\(\)\s*\.fill\([^)]*(status|state|online|active|valid|error)`
- **Confirm:** The color is the only place the state appears: a red or green dot, a red border on a field with no message, a green number without a sign or word, chart series told apart only by hue. If the same state also shows as text or a distinct symbol, it's fine.
- **Find in app:** Turn on Settings > Accessibility > Display & Text Size > Differentiate Without Color, then a grayscale color filter: states and series become indistinguishable.
- **Fix (SwiftUI):** `Label(isOnline ? "Online" : "Offline", systemImage: isOnline ? "checkmark.circle.fill" : "xmark.circle")`; read `@Environment(\.accessibilityDifferentiateWithoutColor)` to add shapes where you'd otherwise rely on hue; in Swift Charts add `.symbol(by: .value("Series", series))` beside `.foregroundStyle(by:)`.
- **Fix (UIKit):** pair the color with an image or text; check `UIAccessibility.shouldDifferentiateWithoutColor`.
- **Fix (AppKit):** check `NSWorkspace.shared.accessibilityDisplayShouldDifferentiateWithoutColor`.

### A11Y-07 · Text and icons meet contrast minimums in every appearance

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:accessibility#vision/strive-to-meet-color-contrast-minimum` · `hig:dark-mode#dark-mode-colors/aim-for-sufficient-color-contrast-in` · `hig:color#inclusive-color/avoid-using-colors-that-make-it` · `hig:dark-mode#best-practices/test-your-content-to-make-sure` · `hig:image-views#content/take-care-when-overlaying-text-on` · `hig:accessibility#vision/prefer-system-defined-colors`
- **Apple asks:** Keep at least 4.5:1 contrast for text up to 17 pt and 3:1 for 18 pt or bold text, aiming for 7:1 with custom colors and small text. Check light, dark, Increase Contrast and Reduce Transparency, alone and together. If the default palette can't reach the minimum, switch to a higher-contrast one when Increase Contrast is on; system colors already do. Text over images needs enough contrast, helped by a shadow or background.
- **Find in code:** `\.foreground(Style|Color)\([^)]*\.opacity\(0?\.[0-5]\d*\)` · `\.foreground(Style|Color)\(\s*(Color\.)?\.?yellow\s*\)` · `(text|title)Color\s*=.*withAlphaComponent\(0?\.[0-5]` · `\.background\(\s*(Color\.)?\.?(black|white)\.opacity\(`
- **Confirm:** Measure the foreground against its real background with Accessibility Inspector's Color Contrast Calculator, in light and dark, with Increase Contrast on and off. Opacity-faded text and system yellow on white usually fail. A fixed black or white scrim doesn't react to Reduce Transparency or Increase Contrast.
- **Find in app:** Accessibility Inspector's audit reports contrast failures. Look for pale gray captions, text on photos without a scrim, and text on translucent panels with Reduce Transparency on.
- **Fix (SwiftUI):** hierarchical styles instead of opacity (`.foregroundStyle(.secondary)`); custom colors as asset-catalog color sets with Any, Dark and High Contrast variants; read `@Environment(\.colorSchemeContrast)` (`.increased`) and `@Environment(\.accessibilityReduceTransparency)` for custom backgrounds; put text over images on `.background(.regularMaterial)`, which adapts to both settings.
- **Fix (UIKit):** `UIColor { $0.accessibilityContrast == .high ? strongColor : regularColor }`; check `UIAccessibility.isReduceTransparencyEnabled` before drawing a custom blur or scrim.
- **Fix (AppKit):** `NSWorkspace.shared.accessibilityDisplayShouldIncreaseContrast` and `accessibilityDisplayShouldReduceTransparency`.

### A11Y-08 · Related elements are grouped and read in order

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:voiceover#navigation/specify-how-elements-are-grouped-ordered` · `hig:voiceover#descriptions/provide-alternative-labels-for-all-key`
- **Apple asks:** Find places where elements belong together only visually (an image and its caption, a row's title, detail and badge) and describe that relationship to VoiceOver, so they're read together and in the reading order of the person's language.
- **Find in app:** VoiceOver stops on each fragment of a row or card ("Image", "Paris", "3 nights", "$420") instead of one coherent element; an image grid reads every image first and every caption after; overlays in a `ZStack` are read out of order.
- **Fix (SwiftUI):** `.accessibilityElement(children: .combine)` on the row or card; `.accessibilityElement(children: .ignore)` with an explicit `.accessibilityLabel` and `.accessibilityValue` when the combined reading is clumsy; `.accessibilitySortPriority(_:)` to fix the order of overlays.
- **Fix (UIKit):** make the cell one element (`isAccessibilityElement = true` with a composed `accessibilityLabel`), or set `shouldGroupAccessibilityChildren = true` on the container; set `accessibilityElements` to control order.
- **Fix (AppKit):** make the row view the element (`setAccessibilityElement(true)`, `setAccessibilityLabel(_:)`) and hide its parts with `setAccessibilityElement(false)`.

### A11Y-09 · Screens have titles and sections are marked as headings

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:voiceover#navigation/use-titles-and-headings-to-help` · `hig:voiceover#navigation/support-the-voiceover-rotor-when-possible`
- **Apple asks:** Give each screen a unique, concise title, and mark section headings accurately so people can picture the page's structure. Identify headings, links and other content types to the VoiceOver rotor so people can jump between them.
- **Find in code:** `(?s)\bText\([^)\n]*\)\s*\.font\(\.title[23]?\b[^)\n]*\)(?!(?:[^\n]*\n[ \t]*(?=\.))*[^\n]*isHeader)` · `\.font\s*=\s*\.preferredFont\(forTextStyle:\s*\.title[123]\)` · `\.font\s*=\s*UIFont\.preferredFont\(forTextStyle:\s*\.title[123]\)`
- **Confirm:** The text introduces a section (not a value or hero number) and has no `.accessibilityAddTraits(.isHeader)` / `.header` trait (the scan already skips one on the following modifier lines). `Section("…")` headers, list section headers and `.navigationTitle` are exposed already.
- **Find in app:** With VoiceOver, set the rotor to Headings and swipe up or down: nothing, or headings are missing. A pushed screen without a navigation title starts VoiceOver on an arbitrary element.
- **Fix (SwiftUI):** `.navigationTitle("Trips")` on every screen; `Text("Upcoming").font(.title2).accessibilityAddTraits(.isHeader)`, plus `.accessibilityHeading(.h2)` where levels help; for long content `.accessibilityRotor("Unread") { ForEach(unread) { AccessibilityRotorEntry($0.subject, id: $0.id) } }`.
- **Fix (UIKit):** `titleLabel.accessibilityTraits.insert(.header)`; set `navigationItem.title`; custom rotors with `UIAccessibilityCustomRotor`.

### A11Y-10 · Changes on screen are announced

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:voiceover#navigation/inform-voiceover-when-visible-content-or`
- **Apple asks:** When content or layout changes without the person moving there (a toast, an inline error, results that finish loading, a section that expands), tell VoiceOver, so their mental map of the screen stays accurate.
- **Find in code:** `(?i)\b(show|is|present)\w*(toast|snackbar|banner|hud)\w*\s*=\s*true\b` · `(?i)\b\w*error(message|text)\w*\s*=\s*"`
- **Confirm:** The change appears away from VoiceOver focus and no announcement, layout-changed or screen-changed notification is posted. System alerts, sheets and navigation pushes announce themselves.
- **Find in app:** With VoiceOver on, save, trigger a validation error or wait for a load: VoiceOver says nothing and focus stays on a stale element.
- **Fix (SwiftUI):** `AccessibilityNotification.Announcement("Saved to Favorites").post()`; move focus to an inline error with `@AccessibilityFocusState private var errorFocused: Bool` and `.accessibilityFocused($errorFocused)`; after a large layout change `AccessibilityNotification.LayoutChanged(nil).post()`.
- **Fix (UIKit):** `UIAccessibility.post(notification: .announcement, argument: "Saved to Favorites")`; `.layoutChanged` or `.screenChanged` with the element to focus as the argument.

### A11Y-11 · Nothing important disappears on a timer

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:accessibility#cognitive/minimize-use-of-time-boxed-interface`
- **Apple asks:** Keep auto-dismissing views and controls to a minimum; people who need more time to read, and people moving through the interface with assistive technology, may not reach them in time. Prefer views that close on an explicit action.
- **Find in code:** `(?i)asyncAfter\(deadline:.*(dismiss|toast|snackbar|banner|hud|hide)` · `(?s)\b(?:asyncAfter\(deadline:|Task\.sleep\(|sleep\(for:|scheduledTimer\(withTimeInterval:)(?:[^\n]*\n){0,3}?[^\n]*?\b\w*(?i:toast|snackbar|banner|hud)\w*\s*=\s*false\b` · `(?i)Timer\.scheduledTimer\(withTimeInterval:.*(dismiss|toast|banner|hide)`
- **Confirm:** A toast, banner, HUD, coach mark or control hides itself after a few seconds (the second pattern finds such a flag set back to false a few lines into an `asyncAfter`, `Task.sleep` or timer), especially one holding an action (Undo) or information people need. A short confirmation that duplicates something visible elsewhere is less serious, but should still stay while VoiceOver is running.
- **Find in app:** With VoiceOver on, an Undo toast vanishes before you can swipe to it.
- **Fix (SwiftUI):** keep it until dismissed with a Close button; at minimum skip the timer when `@Environment(\.accessibilityVoiceOverEnabled)` is true; put Undo in the standard undo manager so it's always reachable.
- **Fix (UIKit):** don't schedule the dismissal while `UIAccessibility.isVoiceOverRunning || UIAccessibility.isSwitchControlRunning`.

### A11Y-12 · Media doesn't autoplay without controls, and keeps captions

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:accessibility#cognitive/let-people-control-audio-and-video` · `hig:accessibility#hearing/support-text-based-ways-to-enjoy` · `hig:accessibility#cognitive/allow-people-to-opt-out-of`
- **Apple asks:** Don't start audio or video on its own without discoverable controls to stop it, and consider honoring a global autoplay opt-out. Make sure dialogue and key information don't depend on sound alone: offer captions, subtitles, audio descriptions or transcripts. Video playback should respond to the Dim Flashing Lights setting.
- **Find in code:** `\.onAppear\s*\{\s*[\w.]*\.play\(\)` · `\bAVPlayerLooper\(` · `appliesMediaSelectionCriteriaAutomatically\s*=\s*false`
- **Confirm:** Playback starts without a tap and there's no visible pause control, or it ignores the system's autoplay setting; or a custom player turns off automatic media selection, so captions the person enabled never appear.
- **Find in app:** Turn off Settings > Accessibility > Motion > Auto-Play Video Previews: video still starts. Turn on Settings > Accessibility > Subtitles & Captioning > Closed Captions + SDH: no captions appear.
- **Fix (SwiftUI):** `VideoPlayer(player: player)` for system controls and captions; start playback on tap, or only when `UIAccessibility.isVideoAutoplayEnabled` is true (iOS, iPadOS); leave `appliesMediaSelectionCriteriaAutomatically` at its default; if your content has flashing sequences you control, check `MADimFlashingLightsEnabled()` and observe `kMADimFlashingLightsChangedNotification`.
- **Fix (UIKit):** `AVPlayerViewController` with the same autoplay check.
- **Fix (AppKit):** `AVPlayerView` with visible controls; don't autoplay with sound.

### A11Y-13 · Controls reach the default size, with room around them

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:accessibility#mobility/offer-sufficiently-sized-controls` · `hig:buttons#best-practices/make-buttons-easy-for-people-to` · `hig:accessibility#mobility/consider-spacing-between-controls-as-important`
- **Apple asks:** Above the minimum (A11Y-05), aim for each platform's default control size: 44×44 pt on iPhone, iPad and Apple Watch, 28×28 pt on the Mac. Spacing counts as much as size: about 12 pt of padding around controls with a bezel and about 24 pt around borderless ones keeps a tap from landing on a neighbor.
- **Find in code:** `UIButton\(frame:\s*CGRect\(x:[^)]*width:\s*(?:2[89]|3[0-9]|4[0-3])(?:\.\d+)?\s*,\s*height:\s*(?:2[89]|3[0-9]|4[0-3])(?:\.\d+)?\)` · `NSButton\(frame:\s*NSRect\(x:[^)]*width:\s*2[0-7](?:\.\d+)?\s*,\s*height:\s*2[0-7](?:\.\d+)?\)` · `\.controlSize\(\.mini\)` · `(?s)^([ \t]*)(?=\S)[^\n]*\bButton\b(?:(?!\bButton\b|\n(?!\1[ \t])[ \t]*[^\s.}]).){0,600}?\.frame\(\s*width:\s*(?:2[89]|3[0-9]|4[0-3])(?:\.\d+)?\s*,\s*height:\s*(?:2[89]|3[0-9]|4[0-3])(?:\.\d+)?\s*\)(?!(?:\n[ \t]*\.[^\n]*)*?\n[ \t]*\.(?:frame\([^\n]*?(?:width|height):\s*(?:4[4-9]|[5-9]\d|\d{3})|contentShape\())` · `\b\w*[Bb]utton\w*\.frame\s*=\s*CGRect\(x:[^)]*width:\s*(?:2[89]|3[0-9]|4[0-3])(?:\.\d+)?\s*,\s*height:\s*(?:2[89]|3[0-9]|4[0-3])(?:\.\d+)?\)` · `\b\w*[Bb]utton\w*\.(?:width|height)Anchor\.constraint\(equalToConstant:\s*(?:2[89]|3[0-9]|4[0-3])(?:\.\d+)?\)`
- **Confirm:** The hit region sits between the minimum and the default: 28 to 43 pt on iPhone, iPad and Apple Watch, 20 to 27 pt on the Mac. In Mac code a 28-pt target meets the default, so drop it. Anything smaller is A11Y-05. Measure the hit region rather than the glyph's frame, and check the gap to neighboring controls. `.controlSize(.mini)` shrinks system controls below their default size.
- **Find in app:** Accessibility Inspector's audit flags small hit regions. In a screenshot, measure icon buttons in custom bars and rows: 28 to 43 pt on iPhone, iPad or Apple Watch (20 to 27 pt on the Mac), or neighbors closer than the padding above.
- **Fix (SwiftUI):** as in A11Y-05, grow the label to `.frame(minWidth: 44, minHeight: 44)` with `.contentShape(Rectangle())`, keep the default `.controlSize(.regular)`, and leave room between bezeled buttons, for example `HStack(spacing: 12)`.
- **Fix (UIKit):** width and height constraints `greaterThanOrEqualToConstant: 44`, or `UIButton.Configuration` content insets that bring the button to 44 pt.
- **Fix (AppKit):** `controlSize = .regular` or `.large` rather than `.small` or `.mini`.
