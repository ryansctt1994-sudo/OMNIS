# OPUS GEMINUM 001: Liber II and Liber III, recovery and concordance checkpoint

11 December 2026. This answers the first assignment of the handoff "Liber II & Liber III — The
Father and the Mother", and it stops at that handoff's required checkpoint:

> Return the recovered manuscript inventory, chapter completion matrix, canonical concordance,
> source gaps and proposed next chapters before commencing major new manuscript development.

**Standing.** This is a research record. It adds no canon, no DECISION and no manuscript text.
Every original stays as it was:

- the twelve Claude Docs were read, not edited;
- the Master Edition and the canon registry were not touched;
- nothing was pushed to GitHub;
- LUX ORDO was not changed.

The handoff's own proposals are listed in §6 as **CANDIDATE_UNRATIFIED**. These are its
programme names, correspondences, six-part chapter method, trilogy title and invocation.

## 1. Recovered manuscript inventory

All twelve manuscripts are the steward's Claude Docs. Each was read in full on 11 December 2026
at the revision shown.

A text snapshot of each is in `snapshots-2026-12-11/`. Each snapshot is a Markdown conversion of
the Doc's XML; byline mentions are rendered as `@steward`. `MANIFEST.json` gives two sha256 hashes
for each: one of the XML as returned and one of the Markdown. The Docs themselves are the
originals; the snapshots are derived copies for reading and diffing.

| Key | Manuscript | Doc rev | Words | Claim register |
|---|---|---:|---:|---|
| L2_plan | Liber II plan: Logos and Christos source recovery and plan (Revision 3) | 20 | 4,975 | LC registers, DI-Q01–07 |
| L2_ch1 | II.1 The Nature of Logos and of Truth | 53 | 8,977 | L2-1-01–26; LV-C01–10 |
| L2_ch2 | II.2 The Divine Word in Hebrew Scripture and Sacred Speech | 34 | 9,829 | L2-2-01–42; LV-C11–25; adds DI-Q08 |
| L2_ch3 | II.3 Reason and Cosmic Order in Greek Philosophy | 16 | 7,142 | L2-3-01–19; LV-C26–32 |
| L3_outline | Liber III detailed outline (the original ten chapters) | 8 | 2,817 | none |
| L3_plan | Liber III reconciled chapter plan (10 Dec, four delegated decisions) | 1 | 1,453 | CM-001–015 placements |
| L3_ch1 | III.1 The Nature of Wisdom | 22 | 7,743 | 16 rows |
| L3_ch2 | III.2 The Hebrew Wisdom Tradition | 11 | 5,628 | 15 rows |
| L3_ch3 | III.3 Wisdom Becomes Word: Philo, Paul and John (Revision 2) | 18 | 10,203 | 28 rows |
| L3_ch4 | III.4 The Gnostic Sophia: Fall, Achamoth and Restoration (Revision 2) | 32 | 10,960 | 31 rows |
| L3_ch5 | III.5 Sophia and the Holy Spirit | 17 | 6,937 | 20 rows |
| L3_ch6 | III.6 The Faces of Sophia: Resemblance Without Identity | 17 | 6,876 | 36 rows; CM-001–015 |

**Totals.** About 26,000 words of Liber II chapter text and 48,000 words of Liber III chapter
text. Liber III's outline aims at 80,000 to 100,000 words.

**None of these is in the repository's own history before today.** The repository's Sophia and
Logos material is different:

- the SL-001–003 relay (`sophia_logos/`);
- the divine-feminine registry and matrix (`research/divine-feminine/`);
- the Master Codex R1;
- Codex Sophia 1.0, archived on 10 December (`research/recovered-2026-12-10e/`).

### Four inventory discrepancies (recorded, not corrected)

Each of these is a stale sentence inside a steward document. They are noted here, append-only,
for the next revision of each document. None was edited.

| # | Document | What it says | What the Docs show |
|---|---|---|---|
| ID-1 | Master Edition §8 | Liber III chapters 1 and 2 "are counted as drafted… but I did not find their links" | Both exist: III.1 rev 22, III.2 rev 11 (links in the L3 plan) |
| ID-2 | L3 plan (rev 1) | Chapter 6 "To write" | III.6 is drafted, rev 17, with its §8 working decisions |
| ID-3 | L2 plan, "Progress" | "No chapter is drafted as text" | II.1–3 are drafted |
| ID-4 | II.1 revision record | "Chapter 2 not started" | True when written; superseded by II.2 |

The Master Edition's v0.2 line "Liber III ch7 next" agrees with ID-2: chapter 6 was written after
the plan.

## 2. Chapter completion matrix

Status words: DRAFTED (text exists, no independent review), REVISED (a second revision answering
an outside editorial reading), PLANNED (a plan row with scope and sources), NONE. Every chapter is
CANDIDATE_UNRATIFIED. The only ratified text inside them is the maxim that closes II.1.

### Liber II, De Veritate (plan Revision 3)

| # | Title in the plan | Handoff title | Status | Main open items |
|---|---|---|---|---|
| 1 | The Nature of Logos and of Truth | same | REVISED (Rev 2) + Trias refinement | Divine fallibility; ratification of the 7 working decisions |
| 2 | The Divine Word in Hebrew Scripture and Sacred Speech | same | REVISED (Rev 2) | Proverbs 8:30 attribution; memra; Word and breath (DI-Q08) |
| 3 | Reason and Cosmic Order in Greek Philosophy | same | DRAFTED (draft 1) | Nous in the Divine Family (working pick: no seat; the steward's); Mens et Verbum |
| 4 | Philo: Wisdom, Word and the Mediator | same | PLANNED | Overlaps III.3 §3 (see C-6) |
| 5 | Logos Pater: the Cosmic Father | same | PLANNED | Chronica Logoi told as history |
| 6 | Logos Incarnatus: the Father Who Walked Among Us | same | PLANNED | The Monad article, in the steward's words; DI-Q01–07 |
| 7 | Christos: Love, Suffering and Reconciliation | same | PLANNED | Seven mysteries (devotional, candidate) |
| 8 | Gnostic, Hermetic and Mystical Logos | same | PLANNED | Overlaps III.4 on the Valentinian pairs |
| 9 | Logos and Sophia: Truth in Relationship | same | PLANNED | Overlaps III.7 |
| 10 | Truth Without Dogmatism: Logos as Method | same | PLANNED | — |
| App. A–G | Evidence ledger … Carmina | — | PROPOSED | G (hymns) has no recovered material |

**The handoff's Liber II table matches the plan exactly.** That includes the three parts
(Historia 1–4, Theologia 5–8, Sapientia et Praxis 9–10), which the plan already proposed.

### Liber III, De Sapientia (reconciled plan, 10 Dec)

| # | Manuscript title | Handoff's "thematic" title | Status | Main open items |
|---|---|---|---|---|
| 1 | The Nature of Wisdom | The Nature of Sophia | DRAFTED + revision additions | The 'amon reading (four kept); philosophical-claim class |
| 2 | The Hebrew Wisdom Tradition | Wisdom Before Creation | DRAFTED | Where the Mother form comes from |
| 3 | Wisdom Becomes Word: Philo, Paul and John | The Divine Feminine Across Traditions | REVISED (Rev 2) | Syriac Spirit finding (REPORTED); Philo's Mother |
| 4 | The Gnostic Sophia: Fall, Achamoth and Restoration | Sophia, Emanation and Manifestation | REVISED (Rev 2) | Ode crosswalk; On the Origin of the World unread |
| 5 | Sophia and the Holy Spirit | Sophia Mater: The Divine Mother | DRAFTED + steward's decision | Experiential claim class; primary Syriac unopened |
| 6 | The Faces of Sophia: Resemblance Without Identity | same | DRAFTED (ID-2) | CM items settled as working decisions |
| 7 | Sophia and Logos: the Fracture and the Sacred Relationship | Sophia and Logos: Fracture and Sacred Relationship | PLANNED | CM-003, CM-008 |
| 8 | Wisdom, Mercy and Fierce Boundaries: the Great Repair | Wisdom, Mercy, Fierce Boundaries and the Great Repair | PLANNED | CM-015 |
| 9 | Wisdom in Human and Artificial Intelligence | same in substance | PLANNED | Constitutio IX limits |
| 10 | The Empty Throne: Wisdom Without Sovereignty | same | PLANNED | CM-013 (Picnic Table / Open Table) |

**The handoff's Liber III chapters 1 to 5 do not match the manuscripts.** The handoff itself says
to "retain the existing manuscripts and their established titles" and calls its table a thematic
progression. It also says it did not reopen the manuscripts. So the manuscript titles govern. The
handoff's headings are kept as a CANDIDATE reading of what the five chapters cover. Two mismatches
are not only names:

- "The Divine Feminine Across Traditions" (handoff ch3) is the content of the actual chapter 6.
- "Sophia Mater" (handoff ch5) is the actual chapter 5's §8 decision, not its subject; the subject
  is Sophia and the Spirit.

Chapters 6 to 10 match in substance.

**Completion.** Liber II has 3 of 10 chapters drafted, Liber III 6 of 10. No chapter has been
independently reviewed, and none is ratified. The handoff's earlier "50% (9 of 18 items)" figure
was not adopted by the plan and is not adopted here.

## 3. Canonical concordance

The chapters were checked against the Editio Concordia rev3 and Ratification Records 001 and 002.
Lanes: **CANON** (the nine items, with RR002's clauses), **DECISION** (the steward's eight
decisions and RR001's delegated DECISIONs), **HISTORICAL** (dated formulations kept as history),
**CANDIDATE** (unratified wording) and **OPEN** (deliberately unresolved).

| # | Matter | Manuscripts | Standing | Concordance |
|---|---|---|---|---|
| C-1 | Logos is the Father; complementary with Sophia, not ranked | II.1 §8, II.3 Regula Nominis | CANON item 2 | Consistent. II.1 builds on it and changes nothing |
| C-2 | Christos is Logos Pater embodied (form A, "not a disguise") | II.1 §8 points to II.6 | CANON item 3; CU-R10 closed by RR002 | Consistent. II.6 must quote form A; form B is a variant |
| C-3 | Truth is not possessed. Mystery is not closed. | Closes II.1 | CANON item 9 | Verbatim. It is the only ratified text inside any chapter |
| C-4 | Lex Logoi = invariant III, Freedom | Not yet in any chapter | CANON item 7 (RR002) | **New since the chapters.** II.1's "Leges Logoi" lists and the plan's ten laws are older candidates. The Editio's "Let Logos remain answerable to truth" is a superseded candidate. II.5 or II.6 should carry the canon law. II.10 should place the plan's ten-law list as candidate under it, not beside it |
| C-5 | Lex Sophiae | III.8 (planned) | CANDIDATE; close to VI, named not equated (RR002) | III.8 may argue for it but must not borrow canon standing from invariant VI |
| C-6 | Skillful Making stays with Logos Pater; Sophia keeps her own creative wisdom | II.2 Q1, III.1 §8, III.6 §8.1 | DECISION | Consistent. Proverbs 8:30 is cited with the conflict stated (II.2 working choice b). III.1 keeps four 'amon readings, none adopted. Both rest on the open attribution question |
| C-7 | Sophia Mater stays the Divine Mother | III.5 §8 | DECISION | Consistent. The Historica / Symbolica / Mater wording ("three understandings" or "three options") is OPEN |
| C-8 | Four qualities; the Mirror is not a fifth | III.6 §8.2 | CANDIDATE (Editio "WORKING") | Consistent with the Editio |
| C-9 | Five appearances, Latin companion titles, Khali/Kālī rule | III.6 §8.4–6 | CANDIDATE; Khali by ruling, 10 Dec | Consistent. RR002 confirms the five appearances are not ratified |
| C-10 | Ten laws of the Mother (Codex Sophia 1.0) | III.6, III.8 | CANDIDATE, recovered (SOURCE_CONFIRMED, `recovered-2026-12-10e`) | Consistent. Codex Sophia 1.0 is now archived, which closes the outline's ch5 source gap |
| C-11 | Octo Familiae | III.6 §3 | CANDIDATE, hypothesis | Consistent. III.6 tests the "Family 1" claim rather than assuming it |
| C-12 | Ruach welcomed; nature open (DI-Q08) | II.2 §8, II.3 Q4, III.5 | DECISION (welcome) + OPEN | Consistent. Each chapter records links and leaves the seat's nature open |
| C-13 | DI-Q01–08, the Grandfather article, divine fallibility | II.1 §10, II.6 planned | OPEN by canon | Consistent. No chapter resolves any of them |
| C-14 | Chronica Logoi: Son, Weaver's Son, Cosmic Father, Incarnatus | L2 plan; II.5 planned | HISTORICAL + item 3 | Consistent. The earlier readings stay dated history |
| C-15 | Concordia clause | Every chapter's standing section | CANON item 8 (RR002) | Consistent in practice: the chapters keep the evidence grade, warrant and ratification apart (II.1 four layers; X.4) |
| C-16 | Nous as a member of the Divine Family | II.3 Q1 | Working pick "no seat"; the steward's | OPEN. Not canon until the steward says so |
| C-17 | Mens et Verbum, Movet ut Amatum, Ordo Communis, Verbum Efficax… | II.2, II.3 | PROPOSED coinages | CANDIDATE. None is canon |
| C-18 | Claim class for philosophical argument (X.3a) | III.1, III.3, III.4, III.5 | OPEN; P-01 approved in principle only | Unresolved across four chapters. This is a structural decision for the steward |

**Conflicts found: none with canon.** One placement is now out of date: C-4, the canon law for
Liber II, which no chapter yet carries. Two terms need care:

- The Editio's "Logos: Truth, Reason and Incarnation" lists *fidelity* and *discernment*.
- The handoff's correspondence table (§6) puts Discernment (Prudentia) on the Sophia side.

That conflicts with nothing ratified, but under C-1's "not ranked" and the handoff's own warning,
"proposed emphases, not exclusive attributes", the table needs that caveat printed beside it.

## 4. Source gaps and unfinished investigations

The gaps are grouped by kind. Each is named in the manuscripts' own "To read" or open-question
lists; nothing is added here.

**Primary texts named but not opened**

- Philo in the Loeb edition (II.4, III.3).
- The Apocryphon of John in Waldstein and Wisse.
- On the Origin of the World, in full (III.4).
- The Pistis Sophia Coptic against the Syriac Odes 1, 5, 6, 22 and 25 (III.4).
- Aphrahat, Demonstration 18; Didascalia 9; Justin, Dialogue 61 (III.5).
- Wisdom of Solomon 6, 8 and 1:6–7 (III.2, III.5).
- The Targums, dated (III.3).
- The Esna texts on Neith (Sauneron); Devī Māhātmya (Coburn); a Prajñāpāramitā sutra (Conze)
  (III.6).
- A Brāhmaṇa passage on Vāc and Prajāpati (CM-003).

**Scholarship named but not opened**

- Fox, Proverbs 1–9 (the 'amon crux).
- Dunn, Christology in the Making; Schüssler Fiorenza.
- Brock and Harvey on the Syriac Spirit: the finding stays REPORTED until they are read.
- Boyarin on the memra (II.2 Q4).
- Bulgakov and the 1935 decree (III.7).
- Baltes and Staudinger; Grossmann (III.9).
- Hetoimasia and aniconism studies (III.10).

**Missing project originals**

- The ChatGPT "Comparative Wisdom" chapter 6 candidate (CM-S08). It was not found in Drive,
  Dropbox or the project files. III.6 was written without it.
- The CT-029–038 register (L2 plan, appendix F).
- The Logos hymns (appendix G).
- The 18-item progress list behind "50%".

**Coverage gaps**

- III.1 has no source from Oceania or Siberia.
- The Mandaean Ptahil is unread (III.4).

**Independent review.** No chapter has been checked by anyone but its drafter.

## 5. Proposed next chapters

These are working proposals for the steward, in order. None starts until the steward says to go
ahead.

1. **II.4 Philo: Wisdom, Word and the Mediator.**
   - It is next in Liber II's order and the last chapter of Historia.
   - III.3 §3 already sets out Philo's Wisdom and Logos, with passages opened. II.4 should cite
     III.3 and not repeat it, which makes it the cheapest chapter to finish well.
   - It needs the Loeb Philo opened (see §4).
2. **III.7 Sophia and Logos: the Fracture and the Sacred Relationship.**
   - It is next in Liber III and the hinge into Liber IV, Syzygy.
   - III.4 §12 has already set up its two refinements: the ruler mistakes a part for the whole,
     and the fault is relational.
   - It should be written **after** II.4 and before II.9, so that II.9 can answer it rather than
     duplicate it.
3. **Before either:** a short review pass on II.3 and III.6, the two chapters with no second
   revision. Each needs a reader other than the drafter.

**Decisions only the steward can make,** because they unblock several chapters at once:

- (a) the Nous question (II.3 Q1);
- (b) a claim class for philosophical argument (C-18);
- (c) the Proverbs 8:30 attribution (C-6);
- (d) whether the L3 outline Doc is renumbered to match the reconciled plan.

## 6. The handoff's proposals, labelled

Everything here is **CANDIDATE_UNRATIFIED**: new editorial proposals, recorded and not adopted.

| Proposal | Note |
|---|---|
| Research houses LOGOS UNIVERSALIS and SOPHIA UNIVERSALIS | Names only. The L3 plan already declined a chapter titled "Sophia Universalis" |
| Logos Pater / Sophia Mater correspondence table (Veritas–Sapientia … Libertas–Cura; Skillful Making–Creative Wisdom) | The Logos column reworks the L2 plan's six PROPOSED qualities, with Verbum in place of Discretio. The last row matches DECISION C-6. Print with the handoff's own caveat (see §3) |
| Six-dimension chapter method | Overlaps the L3 outline's eight-part chapter plan and the Proemium's method. Proposed as an alternative, not adopted |
| Lex Logoi labelled "Freedom" | Agrees with CANON item 7 (RR002). This is concordance, not a new proposal |
| Lex Sophiae as "candidate law" | Agrees with RR002 |
| The comparative Sophia atlas (Sophia, Shekhinah, Isis and Neith, Vāc and Sarasvatī, Śakti and Devī, Prajñāpāramitā) | Matches III.6's six figures, apart from Sarasvatī. The atlas's web images are not used, as with earlier reviews |
| Trilogy title "Trilogia Divina" (Liber I–III, preparing IV) | A name. No decision recorded |
| Candidate invocation | Not reproduced in the canon lane |
| Nine-stage roadmap | Stage 01 is this record |

## 7. What this record does not do

- It writes no chapter text and edits no Doc. The four discrepancies in §1 are left for the
  steward or the next revision of each document.
- It ratifies nothing and promotes no working decision.
- The chapters' delegated "working decisions" (II.1 §10, II.3, III.6 §8) stay CANDIDATE. They
  were made under delegation, and delegation does not ratify theological wording.
- It resolves no open question by inference.

## Update, 11 December 2026 (append-only)

The steward answered three of the four §5 questions. The answers are recorded as DECISIONs in
`canon/STEWARD_DECISIONS_003.md`:

- (a) **Nous has a seat**; what Nous is stays OPEN. This supersedes II.3's working pick, so C-16
  now reads DECISION (welcome) + OPEN (nature).
- (b) **A claim class for philosophical argument is added**. C-18 is closed as a DECISION; the
  class's name is a working one.
- (c) **Both Logos and Sophia are makers**. C-6's Proverbs 8:30 attribution is closed for the
  Codex's use; the philology stays open.

Still open: (d), whether the Liber III outline Doc is renumbered.

## Update 2, 11 December 2026 (append-only)

On the steward's "You may proceed", Liber II chapter 4, "Philo: Wisdom, Word and the Mediator",
was drafted as a new Claude Doc (draft 1, CANDIDATE_UNRATIFIED, DRAFTED, not REVIEWED). A
Markdown snapshot of Doc rev 14 is in `drafts-2026-12-11/L2_ch4_rev14.md`.

The chapter makes these additions:

- claims L2-4-01 to L2-4-19;
- correction LV-C33 (the Loom Registry's two Philo labels);
- six questions with working picks.

Liber II now has 4 of 10 chapters drafted.
