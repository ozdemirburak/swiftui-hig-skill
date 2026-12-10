# Icons and images

SF Symbols, custom interface icons, standard action symbols, the app icon and image assets. Draws on
sf-symbols, icons, app-icons, images, image-views, dark-mode and typography. Labels for icons and
images are in `accessibility.md` (A11Y-01, A11Y-02); dark-mode variants of images in `color.md`
(COLOR-06); using the same symbol for the same action across the app in `consistency.md` (CONSIST-02).

### ICON-01 · Interface icons are SF Symbols or vector templates

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:dark-mode#icons-and-images/use-sf-symbols-wherever-possible` · `hig:image-views#best-practices/if-you-want-to-display-an` · `hig:icons#best-practices/if-you-create-a-custom-interface` · `hig:sf-symbols#custom-symbols/use-the-template-as-a-guide`
- **Apple asks:** Use SF Symbols for interface icons wherever one fits: they adapt to dark mode, the accent color, Dynamic Type and text weight. For an icon SF Symbols lacks, make a custom symbol from a similar symbol's template, matching the system's detail, weight and alignment, or a vector (PDF or SVG) template image rather than a bitmap.
- **Find in code:** `\bImage\("(ic|icon|ico|btn|tab|nav|toolbar)[-_A-Z0-9]` · `(UIImage|NSImage)\(named:\s*"(ic|icon|ico|btn|tab|nav|toolbar)[-_A-Z0-9]` · `Label\([^)]*,\s*image:\s*"(ic|icon|ico|btn|tab|nav|toolbar)[-_A-Z0-9]`
- **Confirm:** The asset is a one-color glyph (PNG, or PDF without a symbol set) used as a button, tab, toolbar or row icon. A custom symbol (a `.symbolset` in the asset catalog) is already right, and multicolor brand marks are images rather than interface icons.
- **Find in app:** Icons that look heavier or lighter than the text beside them, don't take the accent color, look blurry, or don't grow with text size.
- **Fix (SwiftUI):** `Image(systemName: "gearshape")` or `Label("Settings", systemImage: "gearshape")`; for a missing glyph, export a similar symbol's template from the SF Symbols app, edit it, import it as a symbol image set and use `Image("custom.gearshape.badge")`.
- **Fix (UIKit):** `UIImage(systemName: "gearshape")`.
- **Fix (AppKit):** `NSImage(systemSymbolName: "gearshape", accessibilityDescription: "Settings")`.

### ICON-02 · Standard actions use Apple's standard symbols

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:buttons#content/try-to-associate-familiar-actions-with` · `hig:icons#best-practices/create-a-recognizable-highly-simplified-design`
- **Apple asks:** Pair familiar actions with the icons people already know; the Icons page lists the SF Symbols Apple uses for common actions such as share, delete, search, filter, undo and print. Keep icons simple, recognizable metaphors tied directly to the action.
- **Find in code:** `(?i)"(share|export)[^"]*",\s*systemImage:\s*"(?!square\.and\.arrow\.up)` · `(?i)"delete[^"]*",\s*systemImage:\s*"(?!trash)` · `(?i)"search[^"]*",\s*systemImage:\s*"(?!magnifyingglass)` · `(?i)"filter[^"]*",\s*systemImage:\s*"(?!line\.3\.horizontal\.decrease)` · `(?i)"undo",\s*systemImage:\s*"(?!arrow\.uturn\.backward)` · `(?i)"redo",\s*systemImage:\s*"(?!arrow\.uturn\.forward)` · `(?i)"print[^"]*",\s*systemImage:\s*"(?!printer)` · `(?i)"archive",\s*systemImage:\s*"(?!archivebox)` · `(?i)"(copy|duplicate)",\s*systemImage:\s*"(?!(document|doc)\.on\.(document|doc)|plus\.square\.on\.square)`
- **Confirm:** The title names one of the standard actions in Apple's table (`hig/icons.md` › Standard icons) and the symbol is something else, such as a paper plane for Share or an X for Delete. Fill and circle variants of the standard symbol are fine.
- **Find in app:** Share shown as a paper plane or forward arrow, Delete as an X or minus, Filter as a funnel, Undo as a circular arrow.
- **Fix (SwiftUI):** `Label("Share", systemImage: "square.and.arrow.up")`, `Label("Delete", systemImage: "trash")`, `Label("Filter", systemImage: "line.3.horizontal.decrease")`, `Label("Undo", systemImage: "arrow.uturn.backward")`; for sharing, `ShareLink` brings the standard label with it.

### ICON-03 · Icons scale with text and match its weight

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:typography#supporting-dynamic-type/increase-the-size-of-meaningful-interface` · `hig:icons#best-practices/in-general-match-the-weights-of` · `hig:icons#best-practices/maintain-visual-consistency-across-all-interface`
- **Apple asks:** Interface icons that carry meaning should grow as text grows; SF Symbols do this automatically when they follow the font. Match an icon's weight to the text next to it unless you want to emphasize one of them, and keep size, detail, stroke and perspective consistent across all the app's icons.
- **Find in code:** `Image\(systemName:[^)]*\)\s*\.resizable\(\)` · `SymbolConfiguration\(pointSize:` · `\bImage\("[^"]+"\)\s*\.resizable\(\)\s*\.frame\(width:\s*([0-9]|[12][0-9]|3[0-2])(\.\d+)?,\s*height:`
- **Confirm:** The icon conveys information or is a control, not a decorative hero graphic. `.resizable()` with a frame makes a symbol ignore the font's size and weight; a fixed-point-size symbol configuration ignores Dynamic Type. On the Mac fixed point sizes are normal (no Dynamic Type), so check weight matching only.
- **Find in app:** At the largest text sizes, row and button icons stay small beside large text; icons look heavier or lighter than their labels.
- **Fix (SwiftUI):** size symbols with the font: `Image(systemName: "bell").font(.title3)` or `.imageScale(.large)`, and `.fontWeight(.semibold)` to match bold text; scale custom asset icons with `@ScaledMetric(relativeTo: .body) private var iconSize: CGFloat = 24` and `.frame(width: iconSize, height: iconSize)`; `Label` aligns icon and text for you.
- **Fix (UIKit):** `imageView.preferredSymbolConfiguration = UIImage.SymbolConfiguration(textStyle: .body, scale: .medium)` and `imageView.adjustsImageSizeForAccessibilityContentSizeCategory = true`.
- **Fix (AppKit):** `NSImage.SymbolConfiguration(textStyle: .body, scale: .medium)`.

### ICON-04 · The system draws the selected state

- **Severity:** Low
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:icons#best-practices/provide-a-selected-state-version-of`
- **Apple asks:** Tab bars, toolbars and buttons update an icon's selected appearance on their own, so supply separate selected and unselected versions only where a custom context needs them.
- **Find in code:** `\?\s*"([a-z0-9.]+)\.fill"\s*:\s*"\1"` · `\?\s*"([a-z0-9.]+)"\s*:\s*"\1\.fill"`
- **Confirm:** The switch sits in a system `TabView`, `.tabItem`, toolbar or button that already picks the variant (an iOS tab bar uses the fill variant, a toolbar the outline). In a custom control, such as a favorite heart or a checkbox, switching to the fill variant to show the on state is correct; leave it.
- **Find in app:** Tab icons that jump between different-looking variants, or a filled symbol in a toolbar where the system uses outlines.
- **Fix (SwiftUI):** `Tab("Home", systemImage: "house") { HomeView() }` or `.tabItem { Label("Home", systemImage: "house") }` and let the tab bar choose; in a custom toggle use `.symbolVariant(isOn ? .fill : .none)`.

### ICON-05 · The app icon is a full-bleed square with dark and tinted looks

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:app-icons#visionos-watchos/produce-appropriately-shaped-unmasked-layers` · `hig:app-icons#icon-formats/provide-your-icon-in-the-icon` · `hig:app-icons#appearances/design-dark-and-tinted-icons-that` · `hig:app-icons#appearances/keep-your-icons-features-consistent-across` · `hig:app-icons#visual-effects/let-the-system-handle-blurring-and` · `hig:app-icons#watchos/avoid-using-black-for-your-icons` · `hig:app-icons#appearances/consider-offering-alternate-app-icons` · `hig:app-icons#design/dont-use-replicas-of-apple-hardware`
- **Apple asks:** Provide square, unmasked artwork and let the system round or circle it; pre-masked edges spoil the highlights and look jagged. Prefer an Icon Composer file, which controls Liquid Glass and the default, dark, clear and tinted looks, and keep the same core features in every look. Leave highlights, shadows, bevels and blurs to the system. On Apple Watch, don't use a black background. Alternate icons each need their own dark, clear and tinted variants. Never depict Apple hardware.
- **Find in code:** `setAlternateIconName\(`
- **Find in plist:** `<key>CFBundleAlternateIcons</key>`
- **Confirm:** Open the app icon (the `.icon` file or the AppIcon set): artwork is square at 1024×1024 px (1088×1088 for watchOS), with no rounded corners or circular mask, opaque, with no baked-in gloss, drop shadow or bevel; dark and tinted looks are designed or previewed and keep the same shapes; the watchOS background isn't black; every alternate icon has its own variants. Also check the icon doesn't use SF Symbols or Apple hardware, which Apple's terms don't allow.
- **Find in app:** On the Home Screen, switch the icon style to Dark and then Tinted (touch and hold the Home Screen, Edit, Customize): the icon turns muddy, loses its features, or shows doubled corners or a halo.
- **Fix (Xcode):** build the icon in Icon Composer from layered, unmasked vector art, annotate the dark and mono appearances, and add the `.icon` file to the target as its App Icon (Xcode generates images for older OS versions); or keep an AppIcon asset with a single 1024-px square, opaque PNG for each of Any, Dark and Tinted.
- **Fix (UIKit):** `try await UIApplication.shared.setAlternateIconName("TeamBlue")`, where each alternate icon in the project has its own dark and tinted variants.

### ICON-06 · Bitmaps ship at every scale; icons are vectors

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:images#resolution/provide-high-resolution-assets-for-all` · `hig:icons#best-practices/if-you-create-a-custom-interface` · `hig:images#best-practices/include-a-color-profile-with-each` · `hig:color#color-management/apply-color-profiles-to-your-images`
- **Apple asks:** Provide high-resolution versions of every bitmap for each device you support (@2x and @3x for iPhone, @2x for iPad and Apple Watch, @1x and @2x for the Mac), each with a color profile. Make interface icons vector (PDF or SVG), which scale without extra versions.
- **Find in code:** `(UIImage|NSImage)\(named:\s*"[^"]+\.(png|jpe?g)"` · `\bImage\("[^"]+\.(png|jpe?g)"\)` · `(UIImage|NSImage)\(contentsOfFile:`
- **Confirm:** The image is a loose bundle file rather than an asset-catalog image set; check that each needed scale exists (`name@2x.png`, `name@3x.png`) or that it's a vector with Preserve Vector Data. `sips -g profile <file>` shows whether a color profile is embedded.
- **Find in app:** Blurry or jagged icons and illustrations on a 3× iPhone or a Retina Mac.
- **Fix (Asset catalog):** move images into Assets.xcassets as image sets with the needed scales, or a single PDF or SVG with Scales set to Single Scale and Preserve Vector Data on; load by name without an extension: `Image("Onboarding")`, `UIImage(named: "Onboarding")`, `NSImage(named: "Onboarding")`.
