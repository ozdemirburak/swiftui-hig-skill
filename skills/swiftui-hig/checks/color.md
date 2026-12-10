# Color

Adaptive and semantic colors, dark mode, the system appearance, the accent color and what colors mean.
Draws on color and dark-mode. Contrast and color-alone signals are in `accessibility.md` (A11Y-06,
A11Y-07); app-wide accent consistency is in `consistency.md`; color on Liquid Glass is in `materials.md`.

Test every screen in light and dark, each with Increase Contrast on and off (Xcode's Environment
Overrides switch all of them).

### COLOR-01 · Custom colors adapt to dark mode and Increase Contrast

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:color#best-practices/make-sure-all-your-apps-colors` · `hig:dark-mode#dark-mode-colors/embrace-colors-that-adapt-to-the` · `hig:color#system-colors/avoid-hard-coding-system-color-values` · `hig:dark-mode#best-practices/ensure-that-your-app-looks-good`
- **Apple asks:** Every color needs a light and a dark variant, each with a clearly stronger increased-contrast version; even a single-appearance app should supply both so Liquid Glass can adapt. Define custom colors as color sets in the asset catalog rather than fixed values, and never copy the published values of system colors, which change between releases; use the system color APIs.
- **Find in code:** `\b(Color|UIColor|NSColor)\(\s*(\.sRGB\w*,\s*|\.displayP3,\s*)?(red|white|hue|displayP3Red|calibratedRed|srgbRed|deviceRed|calibratedWhite|deviceWhite|genericGamma22White)\s*:` · `\b(Color|UIColor|NSColor)\(\s*hex(String)?\s*:` · `#colorLiteral\(` · `\b(?:Color|UIColor|NSColor)\(\s*(?:0x[0-9A-Fa-f]{6,8}\b|(?:rgb|rgba|argb|hexValue)\s*:)` · `(?s)\bself\.init\(\s*(?:\.sRGB\w*,\s*|\.displayP3,\s*)?(?:red|white|hue|displayP3Red|srgbRed)\s*:`
- **Confirm:** A fixed color used for interface text, backgrounds, borders or tints. It's fine inside a dynamic provider that returns per-appearance and per-contrast values, or for content that is meant to stay one color (a color the person picked, a photo's dominant color). A literal that reproduces a system color (such as 0, 122, 255 for blue) is a finding even if it looks right today. Hex and `rgb:` initializers, and `self.init(red:…)` inside a color extension, are fixed values too.
- **Find in app:** In Dark Mode with Increase Contrast on: brand-colored text that becomes unreadable, light cards glowing on a dark screen, borders that vanish, tints that don't change when Increase Contrast is toggled.
- **Fix (SwiftUI):** add a Color Set to Assets.xcassets with Appearances set to Any, Dark and High Contrast checked, then use `Color("BrandPrimary")`; use `Color.blue`, `Color.accentColor` and the other system colors instead of their RGB values.
- **Fix (UIKit):** `UIColor(named: "BrandPrimary")`, or `UIColor { traits in traits.userInterfaceStyle == .dark ? darkValue : lightValue }` with a branch for `traits.accessibilityContrast == .high`.
- **Fix (AppKit):** `NSColor(named: "BrandPrimary")`, or `NSColor(name: nil) { $0.bestMatch(from: [.aqua, .darkAqua]) == .darkAqua ? darkValue : lightValue }`.

### COLOR-02 · Text and backgrounds use semantic colors and system text views

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:dark-mode#text/use-the-system-provided-label-colors` · `hig:dark-mode#ios-ipados/prefer-the-system-background-colors` · `hig:accessibility#vision/prefer-system-defined-colors` · `hig:dark-mode#text/use-system-views-to-draw-text`
- **Apple asks:** Use the system label colors (primary through quaternary) for text and the system background colors for views; they adapt to appearance and accessibility settings. On iPhone and iPad the background colors also switch from base to elevated in dark mode for sheets, popovers and multitasking, a distinction a custom background loses. Show text in system views and controls rather than drawing it yourself, so it adjusts to vibrancy and every background.
- **Find in code:** `\.foreground(Style|Color)\(\s*(Color\.)?\.?black\s*\)` · `\.background\(\s*(Color\.)?\.?(white|black)\s*\)` · `(textColor|backgroundColor)\s*=\s*(UIColor|NSColor)?\.(black|white)\b` · `\.draw\((at|in):[^)]*withAttributes:` · `\b(CTFrameDraw|CTLineDraw)\(` · `\.fill\(\s*(?:Color\.)?\.?(?:white|black)\s*\)` · `(?:textColor|tintColor|backgroundColor)\s*=\s*(?:UIColor|NSColor)?\.(?:lightGray|darkGray|gray)\b` · `\bColor\(\s*(?:UIColor|NSColor)?\.(?:lightGray|darkGray)\s*\)` · `\.foreground(?:Style|Color)\(\s*(?:Color\.)?\.?gray\s*\)`
- **Confirm:** The black or white is on text or a surface that should follow the appearance. Gray text (`.gray`, `.lightGray`, `.darkGray`) is not a label color: SwiftUI's `gray` shifts only slightly with the appearance and UIKit's light and dark grays are fixed; secondary text uses `.secondary` or `.secondaryLabel`. White text on an accent-filled button and a deliberately fixed surface (a page preview that mimics paper, a dark media player) are fine. Hand-drawn text in a custom view is a finding when a `Text`, label or text view could show it; if drawing is unavoidable, its color must come from a semantic color resolved for the current appearance.
- **Find in app:** In Dark Mode: white panels, black text on dark backgrounds, sheets and popovers that look the same as the screen behind them.
- **Fix (SwiftUI):** `.foregroundStyle(.primary)` (or `.secondary`, `.tertiary`); `.background(.background)` for the system background, `Color(uiColor: .secondarySystemGroupedBackground)` for grouped content, `Color(nsColor: .windowBackgroundColor)` or `.textBackgroundColor` on the Mac.
- **Fix (UIKit):** `label.textColor = .label` (or `.secondaryLabel`); `view.backgroundColor = .systemBackground`, or `.systemGroupedBackground` for grouped tables; show text in a `UILabel` or `UITextView` rather than `draw(at:withAttributes:)`, and if you must draw, pass `.foregroundColor: UIColor.label` in the attributes.
- **Fix (AppKit):** `.labelColor`, `.secondaryLabelColor`, `.windowBackgroundColor`, `.controlBackgroundColor`, `.textBackgroundColor`; show text in an `NSTextField` or `NSTextView` rather than drawing it.

### COLOR-03 · The app follows the system appearance

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:dark-mode#best-practices/avoid-offering-an-app-specific-appearance` · `hig:dark-mode#best-practices/in-rare-cases-consider-using-only` · `hig:dark-mode#best-practices/ensure-that-your-app-looks-good`
- **Apple asks:** Don't add an in-app light and dark setting or lock the app to one appearance; people expect their systemwide choice, including Auto, which can switch while the app is open, and may think the app is broken when it ignores it. A permanently dark interface is for rare cases like immersive media viewing.
- **Find in code:** `\.preferredColorScheme\((?!\s*nil\s*\))` · `overrideUserInterfaceStyle\s*=\s*\.(light|dark)` · `\.appearance\s*=\s*NSAppearance\(named:` · `(?i)@AppStorage\("[^"]*(appearance|theme|colorscheme|darkmode)[^"]*"\)`
- **Find in plist:** `<key>UIUserInterfaceStyle</key>` · `<key>NSRequiresAquaSystemAppearance</key>`
- **Confirm:** The override covers the app or ordinary screens, or a settings screen offers Light / Dark / System. A photo viewer or video player that stays dark is the accepted exception.
- **Find in app:** Switch the system appearance in Control Center or System Settings > Appearance: the app doesn't follow, or it has its own appearance option.
- **Fix (SwiftUI):** remove `.preferredColorScheme` from the root and the theme setting, and design both appearances with semantic colors (COLOR-01, COLOR-02); keep `.preferredColorScheme(.dark)` only on an immersive media view.
- **Fix (UIKit):** delete `overrideUserInterfaceStyle` assignments and the `UIUserInterfaceStyle` Info.plist key.
- **Fix (AppKit):** delete `NSApp.appearance` assignments and the `NSRequiresAquaSystemAppearance` key.

### COLOR-04 · System colors are used for their stated purpose

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:color#system-colors/avoid-redefining-the-semantic-meanings-of`
- **Apple asks:** Dynamic system colors are defined by purpose (label, separator, background, link, placeholder), so use each only for that purpose: no separator color on text, no secondary-label color as a background.
- **Find in code:** `\.foreground(Style|Color)\(\s*Color\(\s*(uiColor:\s*|nsColor:\s*)?\.(separator|opaqueSeparator|separatorColor|systemBackground|secondarySystemBackground|tertiarySystemBackground|systemGroupedBackground|secondarySystemGroupedBackground|windowBackgroundColor|controlBackgroundColor|placeholderText|placeholderTextColor)\s*\)` · `\.(background|fill)\(\s*Color\(\s*(uiColor:\s*|nsColor:\s*)?\.(label|secondaryLabel|tertiaryLabel|quaternaryLabel|labelColor|secondaryLabelColor|tertiaryLabelColor|link|linkColor)\s*\)` · `(textColor|tintColor)\s*=\s*(UIColor|NSColor)?\.(separator|opaqueSeparator|separatorColor|systemBackground|secondarySystemBackground|systemGroupedBackground|windowBackgroundColor|placeholderText|placeholderTextColor)\b` · `backgroundColor\s*=\s*(UIColor|NSColor)?\.(label|secondaryLabel|tertiaryLabel|quaternaryLabel|labelColor|secondaryLabelColor|link|linkColor)\b`
- **Confirm:** The color does another color's job. The placeholder color on a custom field's placeholder and the separator color on a hairline divider are correct.
- **Find in app:** Dim captions that wash out with Increase Contrast (they borrowed a placeholder or separator color); fills that turn bright in dark mode because a label color was used as a background.
- **Fix (SwiftUI):** text uses `.primary`, `.secondary` or `.tertiary`; dividers use `Divider()`; fills use `Color(uiColor: .tertiarySystemFill)` or a background color such as `Color(uiColor: .secondarySystemBackground)`.
- **Fix (UIKit):** `.label` family for text, `.separator` only for hairlines, `.systemFill` family for fills, `.systemBackground` family for views.
- **Fix (AppKit):** `.labelColor` family for text, `.separatorColor` only for separators, `.controlBackgroundColor` or `.windowBackgroundColor` for surfaces.

### COLOR-05 · Each color has one meaning, and the accent marks what's interactive

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:color#best-practices/avoid-using-the-same-color-to` · `hig:color#liquid-glass-color/apply-color-sparingly-to-the-liquid`
- **Apple asks:** Use color consistently, above all when it signals status or interactivity: if the accent color marks something as tappable, don't put the same or a similar color on static text. Reserve color on controls for elements that need emphasis, such as status and the primary action, and emphasize a primary action by coloring its background rather than its label.
- **Find in code:** `(?s)\bText\((?:[^\n]*\n[ \t]*(?=\.))*?[^\n]*?\.foreground(?:Style|Color)\(\s*(?:Color\.)?\.?(?:accentColor|tint|blue)\s*\)` · `\.textColor\s*=\s*(UIColor|NSColor)?\.(systemBlue|link|linkColor|tintColor|controlAccentColor)\b`
- **Confirm:** The colored text isn't tappable (not inside a `Button`, `Link`, `NavigationLink` or a control), so it reads as a link that does nothing. Also look across screens for one color carrying two meanings (brand red for both sale prices and errors) and for several colored controls side by side.
- **Find in app:** Blue or accent-colored words that do nothing when tapped; the same color meaning error on one screen and highlight on another; a toolbar where several buttons are tinted.
- **Fix (SwiftUI):** static text uses `.primary` or `.secondary`; interactive text is a `Button` or `Link`, which takes the accent color on its own; set the accent once as `AccentColor` in the asset catalog; emphasize the primary action with `.buttonStyle(.borderedProminent)`, which colors the background.
- **Fix (UIKit):** static labels use `.label` or `.secondaryLabel`; links and buttons take the tint color from the window.

### COLOR-06 · Images and icons hold up in dark mode

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:dark-mode#icons-and-images/make-sure-full-color-images-and` · `hig:dark-mode#icons-and-images/design-separate-interface-icons-for-the` · `hig:dark-mode#dark-mode-colors/soften-the-color-of-white-backgrounds`
- **Apple asks:** Check full-color images and icons in both appearances. Keep one asset if it works in both; otherwise adjust it or add light and dark versions under one name in the asset catalog. Interface icons sometimes need separate versions (an outline needed only against one background). Slightly darken content images with white backgrounds so they don't glow in dark mode.
- **Find in code:** `\.renderingMode\(\.original\)` · `withRenderingMode\(\.alwaysOriginal\)` · `\.colorInvert\(\)`
- **Confirm:** The image keeps fixed colors (a logo, an illustration, a glyph) and its asset has only an Any appearance, or the app fakes a dark version by inverting colors. Check it against a dark background. Photos are usually fine; white-background product shots may need dimming.
- **Find in app:** In Dark Mode: dark logos or glyphs that disappear, illustrations in white boxes, product photos that glow.
- **Fix (Asset catalog):** in the image set, set Appearances to Any, Dark (and High Contrast if needed) and add the artwork; `Image("Logo")` and `UIImage(named: "Logo")` pick the right one. Monochrome glyphs should be template images or SF Symbols, tinted with `.foregroundStyle(.primary)`.
- **Fix (SwiftUI):** dim white-background content: `@Environment(\.colorScheme) private var colorScheme` and `.brightness(colorScheme == .dark ? -0.08 : 0)` on the image.
