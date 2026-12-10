# Typography

Text styles, Dynamic Type, custom fonts, minimum sizes, weights and layouts at large sizes. Draws on
typography and the vision section of accessibility. macOS has no Dynamic Type, so the scaling checks
apply to iPhone, iPad and Apple Watch; TYPE-07 covers Mac text.

Test at the largest accessibility size (Settings > Accessibility > Display & Text Size > Larger Text,
or Xcode's Environment Overrides) and with Bold Text on.

### TYPE-01 · Text uses text styles so it scales with Dynamic Type

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, watchOS
- **Enforces:** `hig:typography#using-system-fonts/consider-using-the-built-in-text` · `hig:accessibility#vision/support-larger-text-sizes`
- **Apple asks:** Use the system text styles (body, headline, caption and the rest) so text follows Dynamic Type, including the larger accessibility sizes. People should be able to enlarge text to at least 200 percent, or 140 percent on Apple Watch.
- **Find in code:** `\.system\(size:\s*[0-9]` · `^(?!.*(scaledFont|NSFont)).*\.(systemFont|boldSystemFont|italicSystemFont|monospacedSystemFont|monospacedDigitSystemFont)\(ofSize:`
- **Confirm:** Readable text (or a meaningful icon) set with a literal point size. Sizes held in an `@ScaledMetric` variable scale and don't match. On a Mac-only target this isn't a Dynamic Type failure; use TYPE-07 instead.
- **Find in app:** At the largest accessibility size, text that doesn't grow while the system's text does.
- **Fix (SwiftUI):** `.font(.body)`, `.font(.headline)`, `.font(.title2.weight(.semibold))`; for a different design `.font(.system(.body, design: .rounded))`; for an in-between size `@ScaledMetric(relativeTo: .body) private var size: CGFloat = 15` with `.font(.system(size: size))`.
- **Fix (UIKit):** `label.font = .preferredFont(forTextStyle: .body)` and `label.adjustsFontForContentSizeCategory = true`; a custom size or weight goes through `UIFontMetrics(forTextStyle: .body).scaledFont(for: .systemFont(ofSize: 15, weight: .semibold))`.

### TYPE-02 · Custom fonts scale and respond to Bold Text

- **Severity:** Critical
- **Platforms:** iOS, iPadOS, watchOS
- **Enforces:** `hig:typography#using-custom-fonts/implement-accessibility-features-for-custom-fonts` · `hig:typography#using-custom-fonts/make-sure-custom-fonts-are-legible` · `hig:typography#supporting-dynamic-type/maintain-a-consistent-information-hierarchy-regardless`
- **Apple asks:** A custom font has to do what system fonts do on their own: grow with Dynamic Type, keep the information hierarchy at every text size, and get heavier when Bold Text is on. Keep it legible at every viewing distance, with Apple's recommended minimum sizes as the floor.
- **Find in code:** `\.custom\([^)]*fixedSize:` · `\.custom\("[^"]*",\s*size:\s*(?:[2-9]\d|\d{3})(?:\.\d+)?\s*\)` · `^(?!.*scaledFont).*UIFont\(name:`
- **Confirm:** In SwiftUI, `fixedSize:` doesn't scale at all. `.custom(_:size:)` scales, but always at the body style's rate; `.custom(_:size:relativeTo:)` scales with the chosen style. So a title-sized custom font (20 pt or more, the pattern's threshold, judgment) without `relativeTo:` is a finding: in Apple's iOS tables Body grows from 17 to 53 pt at AX5 (x3.1) but Title 1 only from 28 to 58 pt (x2.1), so a 28 pt custom title that follows body reaches about 87 pt and the hierarchy no longer matches the system's. Below 20 pt, `.custom(_:size:)` for body-like text is fine. In UIKit, a `UIFont(name:size:)` must pass through `UIFontMetrics` (possibly on the next line) and the label needs `adjustsFontForContentSizeCategory`. Then check Bold Text: custom-font text should get heavier when it's on.
- **Find in app:** At accessibility sizes the brand-font text stays small; with Bold Text on, system text gets bold but the custom font doesn't.
- **Fix (SwiftUI):** `.font(.custom("Brand-Regular", size: 17, relativeTo: .body))`, and for a title `.font(.custom("Brand-Heavy", size: 28, relativeTo: .title))`; for Bold Text read `@Environment(\.legibilityWeight) private var legibilityWeight` and use `.custom(legibilityWeight == .bold ? "Brand-Bold" : "Brand-Regular", size: 17, relativeTo: .body)`.
- **Fix (UIKit):** `label.font = UIFontMetrics(forTextStyle: .body).scaledFont(for: UIFont(name: "Brand-Regular", size: 17)!)` with `label.adjustsFontForContentSizeCategory = true`; choose the bold face when `traitCollection.legibilityWeight == .bold`, and refresh on `UIAccessibility.boldTextStatusDidChangeNotification`.

### TYPE-03 · No text below the platform's minimum size

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:typography#ensuring-legibility/use-font-sizes-that-most-people` · `hig:accessibility#vision/use-recommended-defaults-for-custom-type`
- **Apple asks:** Follow each platform's default and minimum text sizes, for custom and system fonts alike: 17 pt default and 11 pt minimum on iPhone and iPad, 13 and 10 pt on the Mac, 16 and 12 pt on Apple Watch.
- **Find in code:** `(system\(size|ofSize|fixedSize|custom\("[^"]*",\s*size|Font\(name:\s*[^,]+,\s*size):\s*([0-9]|10)(\.\d+)?\s*[,)]` · `\.minimumScaleFactor\(\s*0?\.[0-5]\d*\s*\)` · `minimumScaleFactor\s*=\s*0?\.[0-5]`
- **Confirm:** The size is below the minimum for the platform the code runs on: under 11 pt on iPhone and iPad, under 10 pt on the Mac, under 12 pt on Apple Watch (so also check 11-pt text in watch code). A `minimumScaleFactor` at or below 0.5 can shrink body text to about 8 pt. Legal footnotes and badges are not exempt.
- **Find in app:** In a screenshot at 1× points, footnotes, badges or tab labels below the minimum; text visibly squeezed to fit.
- **Fix (SwiftUI):** use the smallest text style instead of a literal (`.font(.caption2)` is 11 pt on iPhone and 10 pt on the Mac at the default size); drop a low `minimumScaleFactor` and let the text wrap.
- **Fix (UIKit):** `.preferredFont(forTextStyle: .caption2)`; `label.numberOfLines = 0` instead of `adjustsFontSizeToFitWidth` with a low `minimumScaleFactor`.
- **Fix (AppKit):** `NSFont.preferredFont(forTextStyle: .caption2)` or `NSFont.systemFont(ofSize: NSFont.smallSystemFontSize)`.

### TYPE-04 · Light font weights are avoided

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:typography#ensuring-legibility/in-general-avoid-light-font-weights` · `hig:accessibility#vision/bear-in-mind-that-font-weight`
- **Apple asks:** Prefer Regular, Medium, Semibold or Bold; Ultralight, Thin and Light are hard to see, particularly at small sizes. If a custom font only comes in a thin weight, set it larger than the recommended sizes.
- **Find in code:** `\.(fontWeight|weight)\(\s*\.(ultraLight|thin|light)\s*\)` · `weight:\s*\.(ultraLight|thin|light)\b` · `(UIFont|NSFont)\.Weight\.(ultraLight|thin|light)\b` · `(custom\(|name:\s*)"[^"]*(Thin|Light|ExtraLight|UltraLight|Hairline)"`
- **Confirm:** Body-size or smaller text in a light weight. Very large display figures (a big timer or temperature) can use a lighter weight if they stay clearly legible.
- **Find in app:** Hairline text that breaks up at small sizes or against bright backgrounds.
- **Fix (SwiftUI):** `.fontWeight(.regular)` or a heavier style such as `.font(.title.weight(.medium))`; Bold Text then adds weight automatically for system fonts.
- **Fix (UIKit):** `UIFontMetrics(forTextStyle: .body).scaledFont(for: .systemFont(ofSize: 17, weight: .regular))`.
- **Fix (AppKit):** `NSFont.systemFont(ofSize: NSFont.systemFontSize, weight: .regular)`.

### TYPE-05 · Text wraps and layouts adapt at large sizes

- **Severity:** High
- **Platforms:** iOS, iPadOS, watchOS
- **Enforces:** `hig:typography#supporting-dynamic-type/keep-text-truncation-to-a-minimum` · `hig:typography#supporting-dynamic-type/consider-adjusting-your-layout-at-large` · `hig:typography#supporting-dynamic-type/make-sure-your-apps-layout-adapts` · `hig:typography#conveying-hierarchy/prioritize-important-content-when-responding-to` · `hig:typography#supporting-dynamic-type/maintain-a-consistent-information-hierarchy-regardless` · `hig:typography#conveying-hierarchy/adjust-font-weight-size-and-color`
- **Apple asks:** Check that every screen stays readable at the largest accessibility sizes. Show as much useful text there as at the largest standard size, and don't truncate text in scrolling content unless people can open the full text. When space runs out, stack inline items under the text, use fewer columns, and keep the primary items at the top, with headings still distinct from body text. Grow the content people care about; secondary chrome such as tab titles needn't grow.
- **Find in code:** `\.lineLimit\(1\)` · `numberOfLines\s*=\s*1\b`
- **Confirm:** A one-line limit on content text (titles, messages, descriptions, addresses) truncates at large sizes; on a short label that always fits it's fine. Dynamic Type caps (`.dynamicTypeSize` ranges, `maximumContentSizeCategory`) are LAYOUT-08's.
- **Find in app:** At AX5, look for truncation with "…", overlapping or clipped text, buttons cut off, and side-by-side rows that should have stacked.
- **Fix (SwiftUI):** remove `lineLimit(1)` or allow a range such as `.lineLimit(1...3)`; switch layout with `@Environment(\.dynamicTypeSize) private var typeSize` and `let layout = typeSize.isAccessibilitySize ? AnyLayout(VStackLayout(alignment: .leading)) : AnyLayout(HStackLayout())`, or use `ViewThatFits`.
- **Fix (UIKit):** `label.numberOfLines = 0`; `stack.axis = traitCollection.preferredContentSizeCategory.isAccessibilityCategory ? .vertical : .horizontal`.

### TYPE-06 · System fonts come from the system, varied with traits

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:typography#using-system-fonts/modify-the-built-in-text-styles` · `hig:typography#using-system-fonts/consider-using-the-built-in-text`
- **Apple asks:** Create variations of the built-in text styles with symbolic traits (bold, tighter or looser leading) and the system's font designs (rounded, serif New York, monospaced) instead of loading other fonts; get SF and New York through the system font APIs rather than bundling them. Avoid tight leading on text of three or more lines.
- **Find in code:** `(custom\(|name:\s*)"\.?(SF ?Pro|SFPro|SF-Pro|SF ?Compact|SFCompact|SF-Compact|SF ?Mono|SFMono|SF-Mono|New ?York|NewYork|AppleSystemUIFont)[^"]*"` · `\.leading\(\.tight\)` · `traitTightLeading`
- **Find in plist:** `<string>(SF-?Pro|SF-?Compact|SF-?Mono|New-?York)[^<]*\.(otf|ttf)</string>`
- **Confirm:** A system font is loaded by name or bundled in the app, or tight leading is applied to text that can wrap to three or more lines.
- **Fix (SwiftUI):** `.font(.system(.body, design: .rounded))`, `.font(.system(.title, design: .serif))` for New York, `.fontDesign(.monospaced)`, `.bold()`, `.font(.body.leading(.loose))`.
- **Fix (UIKit):** `let descriptor = UIFont.preferredFont(forTextStyle: .body).fontDescriptor.withDesign(.rounded)!` then `UIFont(descriptor: descriptor, size: 0)`; traits via `withSymbolicTraits(.traitBold)` or `.traitLooseLeading`.
- **Fix (AppKit):** `NSFont.preferredFont(forTextStyle: .body).fontDescriptor.withDesign(.rounded)` and `NSFont(descriptor:size:)`.

### TYPE-07 · Mac text matches the system's control fonts

- **Severity:** Medium
- **Platforms:** macOS
- **Enforces:** `hig:typography#macos/when-necessary-use-dynamic-system-font`
- **Apple asks:** On the Mac, when text needs to look like the text in standard controls, use the system's dynamic font variants (control content, label, menu, message, tooltip, user document and so on) so it matches other apps on the platform.
- **Find in code:** `NSFont\.(systemFont|boldSystemFont)\(ofSize:\s*[0-9]+(\.[0-9]+)?\s*[,)]` · `NSFont\(name:\s*"(Helvetica|HelveticaNeue|Lucida ?Grande|Arial)` · `\.font\(\s*\.system\(size:\s*\d`
- **Confirm:** A literal size or a legacy face on interface text that sits with controls (labels beside controls, table cells, inspector rows, tooltips). Document text in an editor can use any font. `.font(.system(size:))` in Mac code fixes a size the same way; on iPhone, iPad and Apple Watch that pattern is TYPE-01's.
- **Find in app:** Labels, table rows or inspector text that are a point off from the system's controls next to them.
- **Fix (AppKit):** `NSFont.systemFont(ofSize: NSFont.systemFontSize(for: control.controlSize))`, `NSFont.labelFont(ofSize: NSFont.labelFontSize)`, `NSFont.messageFont(ofSize: NSFont.systemFontSize)`, or `NSFont.preferredFont(forTextStyle: .body)`.
- **Fix (SwiftUI):** text styles (`.font(.body)`, `.font(.callout)`) and `.controlSize(_:)`, which pick the Mac sizes for you.
