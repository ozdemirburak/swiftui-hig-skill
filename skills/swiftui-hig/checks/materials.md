# Liquid Glass and materials

Where Liquid Glass belongs and how much of it, color on glass, the clear variant, bar backgrounds
painted over the system's glass, the design-compatibility opt-out, custom translucency under Reduce
Transparency, and choosing standard materials. Draws on materials and on the Liquid Glass guidance in
color, layout, toolbars, tab-bars, buttons and scroll-views. The Liquid Glass APIs need iOS 26,
iPadOS 26, macOS 26 or watchOS 26, so every fix keeps a fallback for the iOS 18, macOS 15 and
watchOS 11 baseline.

### GLASS-01 · Liquid Glass stays in the controls layer

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:materials#liquid-glass/dont-use-liquid-glass-in-the` · `hig:materials#liquid-glass/use-liquid-glass-effects-sparingly` · `hig:layout#visual-hierarchy/differentiate-controls-from-content`
- **Apple asks:** Liquid Glass is a layer for controls and navigation that floats above the content. Keep it off content such as cards, rows and backgrounds, which use standard materials instead. System components adopt glass on their own; add it to custom controls sparingly, only for the most important ones.
- **Find in code:** `\.glassEffect\(` · `\.buttonStyle\(\.glass\)` · `UIGlassEffect\(` · `NSGlassEffectView\(`
- **Confirm:** The glass is on content (list rows, cards, grid cells, a text block, a screen background) rather than a control floating over content, or many custom controls on one screen carry it.
- **Find in app:** Cards or rows that refract like glass; a screen where so much is glass that the content no longer stands out.
- **Fix (SwiftUI):** content surfaces take a standard material; a floating custom control takes glass, with a fallback:

      extension View {
          @ViewBuilder func floatingControlBackground() -> some View {
              if #available(iOS 26, macOS 26, watchOS 26, *) {
                  glassEffect(.regular.interactive(), in: Capsule())
              } else {
                  background(.regularMaterial, in: Capsule())
              }
          }
      }
      // content card:
      CardView().background(.thinMaterial, in: RoundedRectangle(cornerRadius: 16))

- **Fix (UIKit):** content uses `UIVisualEffectView(effect: UIBlurEffect(style: .systemThinMaterial))`; a floating control uses `UIVisualEffectView(effect: UIGlassEffect(style: .regular))` inside `if #available(iOS 26, *)`, with the blur as the fallback.
- **Fix (AppKit):** `NSGlassEffectView` for a floating control on macOS 26, `NSVisualEffectView` for content and as the fallback.
- **Since:** iOS 26 · iPadOS 26 · macOS 26 · watchOS 26

### GLASS-02 · Color on glass is rare and goes behind one key action

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:color#liquid-glass-color/apply-color-sparingly-to-the-liquid` · `hig:color#liquid-glass-color/avoid-using-similar-colors-in-control` · `hig:buttons#style/avoid-applying-a-similar-color-to` · `hig:toolbars#compact/avoid-applying-a-similar-color-to` · `hig:tab-bars#best-practices/avoid-applying-a-similar-color-to`
- **Apple asks:** Tint glass only where emphasis really helps, such as a primary action or a status indicator, and put the color on the glass background rather than on the symbol or text; don't color the backgrounds of several controls. Over colorful content, keep bar and button labels in their default monochrome, or use an accent that clearly differs from the content.
- **Find in code:** `\.glassEffect\(\s*\.(?:regular|clear)\.tint\(` · `Glass\.(?:regular|clear)\.tint\(` · `\.buttonStyle\(\.glassProminent\)` · `[Gg]lass\w*\.tintColor\s*=`
- **Confirm:** More than one tinted glass element on screen at once; tint on the labels or symbols of glass controls instead of the background; or a tint that matches the content scrolling behind it.
- **Find in app:** Several colored glass buttons in one toolbar or screen; brand-colored bar icons over brand-colored content.
- **Fix (SwiftUI):** one prominent action, the rest plain glass:

      if #available(iOS 26, macOS 26, watchOS 26, *) {
          Button("Done") { finish() }
              .buttonStyle(.glassProminent)
      } else {
          Button("Done") { finish() }
              .buttonStyle(.borderedProminent)
      }

  Other buttons use `.buttonStyle(.glass)` (fallback `.bordered`) with no tint; in toolbars, standard items with no `.tint`.
- **Fix (UIKit):** `UIButton.Configuration.prominentGlass()` for the one key action and `.glass()` for the rest, inside `if #available(iOS 26, *)`.
- **Since:** iOS 26 · iPadOS 26 · macOS 26 · watchOS 26

### GLASS-03 · Clear glass only over rich media, dimmed when the media is bright

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:materials#liquid-glass/only-use-clear-liquid-glass-for`
- **Apple asks:** Most components, and anything with a lot of text, use the regular variant. Keep the clear variant for controls floating over photos, video and other visually rich backgrounds, and put a dark dimming layer of about 35% opacity under it when the media behind is bright.
- **Find in code:** `\.glassEffect\(\s*\.clear` · `Glass\.clear\b` · `UIGlassEffect\(style:\s*\.clear\)` · `\.(?:clearGlass|prominentClearGlass)\(\)`
- **Confirm:** The clear glass sits over ordinary UI or text, or over bright media with no dimming layer behind it.
- **Find in app:** Clear glass controls that are hard to read over a light photo, or clear glass on a plain list screen.
- **Fix (SwiftUI):**

      if #available(iOS 26, macOS 26, watchOS 26, *) {
          PlayerControls()
              .padding()
              .glassEffect(.clear, in: Capsule())
              .background(.black.opacity(0.35), in: Capsule())
      } else {
          PlayerControls()
              .padding()
              .background(.ultraThinMaterial, in: Capsule())
      }

  Anywhere else, `.glassEffect()` (regular).
- **Since:** iOS 26 · iPadOS 26 · macOS 26 · watchOS 26

### GLASS-04 · Bars and sheets keep the system's glass, with no opaque backgrounds painted under them

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:layout#visual-hierarchy/differentiate-controls-from-content` · `hig:toolbars#compact/reduce-the-use-of-toolbar-backgrounds` · `hig:scroll-views#scroll-edge-effects/prefer-the-automatic-scroll-edge-effect` · `hig:color#liquid-glass-color/be-aware-of-the-placement-of` · `hig:materials#watchos/use-materials-to-provide-context-in`
- **Apple asks:** Don't lay solid or semi-opaque color under toolbars, navigation bars and tab bars. Let Liquid Glass and the automatic scroll edge effect separate controls from content, and let the content layer carry the app's color, keeping its resting state legible under the controls. Full-screen backgrounds extend under bars and sidebars. On Apple Watch, keep the material background the system gives full-screen modal sheets.
- **Find in code:** `\.toolbarBackground\(\s*(?!\.hidden|\.automatic)` · `\.toolbarBackgroundVisibility\(\s*\.visible` · `configureWithOpaqueBackground\(\)` · `\b\w*[Aa]ppearance\.backgroundColor\s*=` · `\bbarTintColor\s*=` · `UI(?:NavigationBar|TabBar|Toolbar)\.appearance\(\)\.(?:barTintColor|backgroundColor|backgroundImage)` · `\.isTranslucent\s*=\s*false` · `\.presentationBackground\(`
- **Confirm:** The app builds with the iOS 26 (or macOS 26) SDK and the background applies there too. The same code inside an `#unavailable(iOS 26)` branch, kept for older systems, is fine. Bar item tint and scroll edge effects are NAV-07's. For `presentationBackground`, an opaque color replaces the sheet's glass (iOS 26) or its material (watchOS).
- **Find in app:** On iOS 26, a solid-colored navigation or tab bar instead of floating glass, or content that stops at a hard edge under the bar.
- **Fix (SwiftUI):** keep the old bar color only where glass doesn't exist (the navigation bar placement is iOS-only, so the helper sits inside `#if os(iOS)`), and drop `presentationBackground` from sheets:

      #if os(iOS)
      extension View {
          @ViewBuilder func legacyNavigationBarBackground(_ color: Color) -> some View {
              if #available(iOS 26, *) {
                  self
              } else {
                  toolbarBackground(color, for: .navigationBar)
              }
          }
      }
      #endif

  Put brand color in the content, such as a header that scrolls under the bar. If you need a firmer edge on iOS 26, `.scrollEdgeEffectStyle(.hard, for: .top)`; for a hero image beside a sidebar, `.backgroundExtensionEffect()`, both inside `if #available`.
- **Fix (UIKit):** wrap the appearance code in `if #unavailable(iOS 26) { ... }` so iOS 26 gets the default `UINavigationBarAppearance()` and `UITabBarAppearance()`.
- **Since:** iOS 26 · iPadOS 26 · macOS 26

### GLASS-05 · The app doesn't opt out of the current design

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:layout#visual-hierarchy/differentiate-controls-from-content`
- **Apple asks:** Use Liquid Glass on every platform that supports it to set controls apart from content. Apple's documentation describes the compatibility key as a temporary measure while you refine the interface, and says the system ignores it in apps built for iOS, iPadOS and macOS 27 or later (API docs).
- **Find in plist:** `<key>UIDesignRequiresCompatibility</key>`
- **Confirm:** The key is followed by `<true/>`. False or absent is the default.
- **Find in app:** On iOS 26 or macOS 26, opaque bars and pre-glass controls that look like iOS 18.
- **Fix (Info.plist):** delete the key, then fix what it was hiding: bar backgrounds (GLASS-04), custom controls in toolbars and tab bars, and colors on glass (GLASS-02). Test on both iOS 18 and iOS 26.

### GLASS-06 · Custom blur and translucency respect Reduce Transparency

- **Severity:** High
- **Platforms:** iOS, iPadOS, macOS, watchOS
- **Enforces:** `hig:materials#standard-materials/choose-materials-and-effects-based-on` · `hig:materials#liquid-glass/only-use-clear-liquid-glass-for` · `hig:dark-mode#best-practices/test-your-content-to-make-sure`
- **Apple asks:** Settings such as Reduce Transparency and Increase Contrast change how materials and both glass variants look, and the system's materials adapt by themselves. Translucency you build yourself has to adapt too, and text must stay legible with these settings on, alone and together.
- **Find in code:** `\.blur\(radius:\s*(?:[3-9]|\d{2,})` · `\.background\(\s*(?:Color\.)?\.?(?:white|black|gray)\.opacity\(0?\.\d+\)` · `(?:CIFilter\.gaussianBlur\(\)|"CIGaussianBlur")` · `backgroundColor\s*=\s*(?:UIColor|NSColor)?\.(?:white|black|systemBackground|windowBackgroundColor)\.withAlphaComponent\(0?\.\d+\)`
- **Confirm:** The translucent layer sits behind text or controls and the code never reads `accessibilityReduceTransparency` (SwiftUI), `UIAccessibility.isReduceTransparencyEnabled` (UIKit) or `NSWorkspace.shared.accessibilityDisplayShouldReduceTransparency` (AppKit). Blur applied to an image for its own sake, with nothing on top, is fine.
- **Find in app:** Turn on Reduce Transparency and Increase Contrast (Settings > Accessibility > Display & Text Size): custom panels stay see-through and the text on them is hard to read.
- **Fix (SwiftUI):** prefer a system material, which already turns opaque; otherwise switch on the setting:

      @Environment(\.accessibilityReduceTransparency) private var reduceTransparency

      Overlay()
          .background {
              if reduceTransparency {
                  Color.black
              } else {
                  Color.black.opacity(0.4)
              }
          }

- **Fix (UIKit):** `UIVisualEffectView(effect: UIBlurEffect(style: .systemMaterial))` adapts on its own; for custom layers check `UIAccessibility.isReduceTransparencyEnabled` and observe `UIAccessibility.reduceTransparencyStatusDidChangeNotification`.
- **Fix (AppKit):** check `NSWorkspace.shared.accessibilityDisplayShouldReduceTransparency`; `NSVisualEffectView` adapts on its own.

### GLASS-07 · Standard materials are chosen by purpose, with vibrant content on top

- **Severity:** Medium
- **Platforms:** iOS, iPadOS, macOS
- **Enforces:** `hig:materials#standard-materials/choose-materials-and-effects-based-on` · `hig:materials#standard-materials/help-ensure-legibility-by-using-vibrant` · `hig:materials#standard-materials/consider-contrast-and-visual-separation-when` · `hig:materials#macos/choose-a-background-blending-mode-that`
- **Apple asks:** Pick a material or vibrancy style for what the element is, not for the color it seems to add, because system settings change how materials look. Use vibrant colors on top of materials; choose thicker materials behind fine text and thinner ones to keep context visible; avoid the quaternary label level on thin and ultra-thin materials. On the Mac, choose the blending mode (behind window or within window) that fits.
- **Find in code:** `UIBlurEffect\(style:\s*\.(?:light|dark|extraLight|extraDark)\)` · `\.material\s*=\s*\.(?:light|dark|mediumLight|ultraDark|appearanceBased)\b` · `\.foregroundStyle\(\.quaternary\)`
- **Confirm:** A blur style picked for its look that doesn't adapt to the appearance (`.light`, `.dark`, `.extraLight`, `.extraDark`; `.regular` and `.prominent` adapt and aren't matched), a deprecated AppKit material, or quaternary text on a thin or ultra-thin material.
- **Find in app:** A blurred panel that stays light in Dark Mode; faint text over a thin material.
- **Fix (SwiftUI):** `.background(.thickMaterial)` behind small text, `.ultraThinMaterial` where context matters, and hierarchical styles on top (`.foregroundStyle(.secondary)`), which become vibrant on materials.
- **Fix (UIKit):** `let blur = UIBlurEffect(style: .systemMaterial)` (or `.systemThinMaterial`, `.systemThickMaterial`, `.systemChromeMaterial`), with labels in `UIVisualEffectView(effect: UIVibrancyEffect(blurEffect: blur, style: .secondaryLabel))`.
- **Fix (AppKit):** `NSVisualEffectView` with a semantic material such as `.sidebar`, `.headerView`, `.popover` or `.hudWindow`, and `blendingMode = .behindWindow` for window backgrounds or `.withinWindow` inside a window.
