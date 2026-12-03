# Accessibility assessment · v1.0.0

**Target: WCAG 2.2 Level AA.** This is an assessment, not a conformance claim. Automated tools cover only part of WCAG,
and this release was not tested with assistive technology or on physical devices. The rest of this document says exactly
what was checked, how, and what was not.

## Method

| Check | Tool | Scope |
| --- | --- | --- |
| Automated rules | axe-core 4.10.3 (rule tags `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`, `best-practice`). It runs outside the repository and is not a project dependency. | 16 states × 2 viewports (1440, 390) = 32 scans. The states are all 11 routes plus answered ORACULUM, convened Choir, played Atlantis, a saved Sanctuary entry and the Quiet Room. Reduced motion is on. |
| Contrast, computed per text element | browser suite (`Release review: all visible text…`) | Every visible text node, blended through any ancestor opacity and measured against its actual ground. It covers every route plus eight used states: answers, boundary notices, convened lenses, a comparison, played fiction, a saved entry and filters switched off. |
| Keyboard | scripted traversal | Every route is Tabbed through to a full cycle. For each stop it checks for a visible focus indicator, that focus is not under the sticky header, and that there is no trap. |
| Reflow | scripted | Every route at 320 CSS px: no horizontal scrolling and no clipped text. |
| Text spacing (1.4.12) | scripted | WCAG's spacing overrides at 1280 and 390 px: no clipped text. |
| Resize text (1.4.4) | browser suite + scripted | Text at 200% at 1280 px: no horizontal scrolling on any route. |
| Target size (2.5.8) | axe + browser suite | Citation buttons, checkboxes, sliders and disclosure toggles. |
| Reduced motion | scripted | With reduced motion requested, no element has a running transition or animation. |
| Visual review | screenshots | All 11 routes at 1440 × 900, 834 × 1112 (tablet, touch) and 390 × 844 (phone, touch), inspected by eye. |
| Headings | scripted | Outline per route: one `h1`, no skipped levels. |

## Results

**axe-core: from 42 rule violations to none.**

- **Before** (imported candidate): 42 violations across 330 elements. They broke down by rule as:
  - colour contrast: 318 elements;
  - complementary landmark nested in `main`: 6;
  - nested interactive control: 2;
  - target size: 4.
- **After:** 0 violations in all 32 scans, with 1288 rule passes.
- **Still open:** 308 elements are "needs review" for contrast. These are cases axe cannot decide, mainly text over
  gradients and text with complex grounds. The per-element browser check covers flat grounds. Text over the Atlantis
  hero gradient was checked by eye in the screenshots and is cream on dark teal.

**Defects found and fixed in this release:**

| WCAG | Finding | Fix |
| --- | --- | --- |
| 1.4.3 Contrast | Dim gold text measured 3.15–4.12:1, and rubric text 3.76–4.43:1, on the raised surfaces. Opacity dimming pushed further text under 4.5:1 (abstaining cards, editorial rows, switched-off filters). | Text-only tokens `--gilt-text` and `--rubric-text`, which are ≥ 4.5:1 on all three grounds. Opacity dimming is replaced by dashed edges; switched-off filters stay struck through. |
| 2.4.7 Focus visible | The mandala's spheres suppressed the outline; the only cue was a 1.5px stroke changing shade, which disappears on the active (gold) sphere. | A 4px cream ring on keyboard focus. |
| 2.4.11 Focus not obscured | On phones the sticky header wrapped to four rows (about 290px) and stayed over the page. | The header is static at ≤ 700px. Wider screens get scroll padding under the sticky header. |
| 1.4.4 Resize text | At 200% the Geometria readout overflowed by 49px. | The readout stacks when enlarged. |
| 2.5.8 Target size | Citation buttons were 22 × 17px; checkboxes 13px; sliders 16px. | 24px citation buttons, sliders and toggles; 20px checkboxes with spacing. |
| 1.3.1 / 4.1.2 | Two complementary landmarks sat inside `main`. The neighbourhood graph was `role="img"` but contains focusable nodes. Example-question groups had labels but no role. | Labelled sections and groups. |
| Usability | After navigation, the focused view drew a gold rectangle around the whole page for every user. | A view focused as the reading start draws no ring; the next Tab lands on a control with a visible ring. |

**Every fix has a browser regression that fails on the imported candidate and passes on this release.**

**Confirmed in the final run:**

- **Keyboard:** every route can be fully traversed with no trap, and no focus stop is hidden under the header. Every
  stop has a visible indicator. The scripted check only reads CSS outlines, so it still lists the mandala spheres,
  whose indicator is an SVG stroke; the browser suite verifies that stroke directly.
- **Layout:** no reflow loss at 320px, no clipping under the text-spacing overrides, and no horizontal scrolling at
  200% text.
- **Motion and structure:** reduced motion leaves nothing animating, and heading levels are never skipped.

## Not tested, and what that means

- **Screen readers: not tested.** NVDA, JAWS, VoiceOver and TalkBack were not available. Roles, names, labels and live
  regions were checked by automated rules only.
- **Firefox and WebKit/Safari: not tested.** Only Chromium was available, and the release environment does not allow
  downloading other browsers. A static review found only widely supported features, with fallbacks where support
  varies:
  - **guarded:** clipboard writes fall back to a text box on failure, and audio uses `AudioContext` with the
    `webkitAudioContext` fallback;
  - **progressive enhancement:** `text-wrap: balance`.
- **Physical devices: not tested.** Phone and tablet results come from Chromium device emulation with touch enabled.
  No physical phone or tablet was used.
- **Cognitive and content criteria** (for example reading level and consistent help) were reviewed informally in the
  visual pass only.

## Recommendation

Before claiming WCAG 2.2 AA conformance, someone should:

1. run a screen-reader pass (NVDA + Firefox, and VoiceOver + Safari on iOS) through the Directory, Library, ORACULUM,
   Sanctuary and Atlantis;
2. run the browser suite in Firefox and WebKit;
3. try a physical phone and tablet.
