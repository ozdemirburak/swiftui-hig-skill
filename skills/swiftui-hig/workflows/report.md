# Report format

Use this for reviews and audits. A build gets only the short *Apple guidelines* note described in
`build.md`.

```markdown
## Apple design review: <app or screen>

**Rating:** Excellent | Good | Needs work | Critical issues
**Platform:** iOS 18+ (iPhone, iPad) · **Checked with:** code, simulator, screenshots
<One or two sentences: the overall state and the most important thing to fix.>

### Findings

#### 1. [Critical] <short title>: `Sources/Home/HomeView.swift:42` (or a screen area)
- **Checks:** TYPE-01 (also A11Y-02)
- **Apple:** `hig:<page>#<section>/<rule>` (`hig/<page>.md › <Heading>`). Apple's ask in your own words.
- **Problem:** what is wrong, with numbers (sizes, ratios, counts).
- **Fix:** the Swift change.
- **Verified by:** code | simulator | screenshot | judgment

#### 2. [High] …

### Consistent with Apple
- Specific things done right, so they survive the next change.

### Not checked
- What this review could not verify, and what would verify it.
- Scan leads that were dropped, and why (one line each).
```

## Severity

- **Use the check's severity.** A finding that groups several checks takes the highest severity among
  them.
- **Use this table only for findings no check covers:**

| Level | Meaning |
| --- | --- |
| Critical | Accessibility failure (text doesn't scale, no label, contrast below threshold, a control below Apple's minimum size), App Review rejection risk, or a broken convention that confuses people |
| High | Real friction, a hand-built replacement for an important Apple component, or any departure from Apple with no stated reason |
| Medium | A missed system component or behavior, or an inconsistency within the app |
| Low | Polish |

## Rating

Use the first row that matches:

| Rating | When |
| --- | --- |
| Critical issues | Any Critical finding |
| Needs work | Three or more High findings |
| Good | One or two High findings, or only Medium and Low findings with at least three Medium |
| Excellent | At most two Medium findings, and nothing above Medium |

## Rules

- Every finding cites a rule ID (or a section `hig:<page>#<anchor>`) and `file › heading`. If no Apple
  rule covers it, write `Judgment` in the **Apple** line and say why it matters. Mark facts from outside
  the HIG with their source (API docs, Style Guide).
- **One place, one finding.** When one line or element matches several checks (a tap gesture fires
  A11Y-03, CTRL-04 and IPAD-03), write a single finding under the most severe check, list the other
  IDs in **Checks**, and name every distinct problem they raise there (a custom title font can be both a
  second typeface and a font that scales at the wrong rate).
- **One problem, one finding.** Combine repeated instances of a problem into one finding that lists the
  locations.
- Put Apple's ask in your own words. Quote Apple word for word at most once per report.
- Don't pad with filler text: a strong app gets a short report. Every confirmed finding stays in it,
  Low ones included.
