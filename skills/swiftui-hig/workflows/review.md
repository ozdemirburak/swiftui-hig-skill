# Review workflow

Use this for screenshots, mockups, Figma exports or a described design.

1. **Context.** Pin down the platform and device, the OS, what the app does, the single job of this
   screen, and what the user wants (a full review, one worry, or ideas for improvement). Infer what
   you can, and ask only if the answer changes the verdict.
2. **Inventory.** List everything on screen: navigation, bars, controls, text and its hierarchy,
   icons, colors, imagery, presentation (sheet, alert, full screen), and empty, loading and error
   states.
3. **Load Apple's rules for each item.** Print its checks (`python3 scripts/show.py --list --file <topic>`,
   then `python3 scripts/show.py <IDs>`), then read the matching Apple sections through
   `<DATA>/apple/headings.tsv`. For elements no check covers, `grep -i '<element>' <DATA>/apple/rules.tsv`
   and read those rules at their line in the page.
4. **Measure what you can.**
   - Contrast from real hex values. Show the ratio, and the threshold: 4.5:1 for body text, 3:1 for
     large or bold text (see `<DATA>/apple/hig/accessibility.md`).
   - Sizes in points: screenshot pixels ÷ scale (3× on most iPhones, 2× on iPad and Mac).
   - Mark every estimate as an estimate.
5. **Consistency pass.** With more than one screen, compare names, symbols, colors, type and placement
   of the same actions (`python3 scripts/show.py --list --file consistency`).
6. **Report** using `workflows/report.md`. A screenshot can't show Dynamic Type, VoiceOver, dark mode
   (unless provided), motion or the iPad layout, so list those under *Not checked* and offer the
   Simulator workflow when the app can be built.
