# Audit workflow

Use this for a codebase, a folder, a pull request or a diff.

1. **Targets.** Find the platforms and deployment targets in `project.pbxproj`
   (`IPHONEOS_DEPLOYMENT_TARGET`, `MACOSX_DEPLOYMENT_TARGET`, `WATCHOS_DEPLOYMENT_TARGET`,
   `TARGETED_DEVICE_FAMILY`) or `Package.swift`. Fixes must compile there. If there's no project file,
   assume the baseline and say so under *Not checked*.
2. **Run every pattern:** `python3 scripts/scan.py <project>`.
   - If the header says "for all platforms", rerun with `--platform` for what the code targets, so
     Mac-only checks don't fire on an iPhone app.
   - Each match comes with its check's Apple rule IDs and **Confirm** line. Apply that line to drop
     false positives.
   - Every lead that its Confirm line confirms is a finding, Low ones included: severity orders the
     report, it doesn't filter it. A lead you drop goes under *Not checked* with the reason.
   - To read a whole check, use `python3 scripts/show.py <ID>`, never the check file.
   - Use `--check ID,ID` to rerun a few, and `--limit N` for more matches.
3. **Pull requests and diffs.** Limit the scan to the changed files or folders, and report only findings
   in changed lines unless something elsewhere is Critical.
4. **What patterns can't find.** Open the main screens: the root view, navigation, settings,
   onboarding and sign-in, paywall or checkout, and empty and error states. For each element:
   - walk the checks for that component (`python3 scripts/show.py --list --file <topic>`);
   - for an element no check covers, `grep -i '<element>' <DATA>/apple/rules.tsv` and read those rules
     at their line in the page;
   - read layout code for fixed sizes and missing adaptivity.
5. **App-wide consistency.** The CONSIST-* matches in the scan are inventories: every tint, symbol,
   font, haptic and context menu. Compare the matches within each one for the same thing done two ways
   (`python3 scripts/show.py CONSIST-02` explains each).
6. **Configuration.** In `Info.plist`, `PrivacyInfo.xcprivacy`, and the build settings (`INFOPLIST_KEY_*` in `project.pbxproj`):
   - check that every permission the code requests has its purpose string; a missing one crashes the app;
   - verify Required-Reason APIs and tracking are declared in `PrivacyInfo.xcprivacy` (REVIEW-15);
   - look at `UIRequiresFullScreen`, `UIDesignRequiresCompatibility`, `UISupportedInterfaceOrientations`
     and `TARGETED_DEVICE_FAMILY`;
   - check the launch screen and the app icon set.
7. **Optional runtime check.** If the project builds, also follow `workflows/simulator.md`.
8. **Report** using `workflows/report.md`, with `path:line` on every code finding.
