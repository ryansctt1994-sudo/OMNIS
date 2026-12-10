# OMNIS Creature Atlas audit 003

10 Dec 2026. An independent source audit of the **122 OMN records** that audits 001 and 002 did not
reach. With it, every one of the atlas's 225 OMN records has an independent grade.

The method is the same as audit 002 (`OMNIS Creature Atlas audit 002`, 7 Dec), so the two can be read
together. For each record I opened the page that federated checkpoint 004 cites for it, once, on
10 Dec. I checked it against the record's identification, region, period, form, habitat, roles and
locator. Grades are **proposals to the atlas owner**. Every OMN id is kept, and nothing in checkpoint
004 was edited.

Files in this folder:
- `grades.csv`: 122 rows. Grade, V-level, the record's provisional V before audit, source class,
  access, the cited URL and its HTTP status, and what the page shows.
- `corrections.csv`: 82 proposed corrections, CA003-001 to CA003-082.
- `followups_002.csv`: five items that close or update audit 002's open entries.

`tools/creature_audit_003.py` checks these files and writes `kb/sources/creature_audit_003.json`.
The check confirms that the set of graded ids is exactly the 122 unaudited ids in
`federated_atlas.json`. The Bestiary now shows all 225 records.

## Summary

- **122 graded:** V4 22, V3 29, V2 31, V1 40, V0 0.
- **V3 or better:** 51 of 122 (42%). Of the 82 pages that could be read, 51 reach V3 (62%).
- **Nothing is contradicted by its source.** As in audits 001 and 002, the misses are of four kinds:
  - details carried from general knowledge;
  - the wrong passage cited;
  - index pages counted as descriptions;
  - pages that could not be opened.
- **The labels run the wrong way.** The 98 "research candidates" do better than the 24 "partially
  corroborated" records.
  - Research candidates: 42 of 98 reach V3 or better.
  - Partially corroborated: 9 of 24.
  - The reason: checkpoint 003 gave most candidates a page that describes the being, while nine
    partials rest on a manuscript index that only lists names and folios.
- **Against the record's own provisional V:** 50 rise, 8 fall and 34 stay the same, out of 92.
  The other 30 records had no provisional V.
- **The whole atlas (225 OMN):**

  | Level | V0 | V1 | V2 | V3 | V4 | V5 |
  |---|---|---|---|---|---|---|
  | Records | 3 | 45 | 50 | 80 | 45 | 2 |

  - V3 or better: 127 of 225 (56%).
  - Audit 003's follow-ups would move three Norse records from V3 to V4. They are proposals and are
    not counted here.

## What could not be read (40 at V1)

| Host | Records | Why |
|---|---|---|
| metmuseum.org | 6 | 429 rate limit, to direct requests and to the web fetcher |
| nichibun.ac.jp | 6 | refuses automated readers, and is a database landing page in any case |
| ctext.org | 5 | asks scrapers to stop; not fetched, out of respect for that |
| academia.edu | 4 | refuses automated readers |
| sefaria.jewishencyclopedia.com | 3 | outside this session's allowed network |
| spurlock.illinois.edu | 3 | timed out; 503 twice through the web fetcher |
| iranicaonline.org | 2 | refuses automated readers |
| theme.npm.edu.tw | 2 | timed out; 503 twice |
| researchgate.net | 2 | refuses automated readers |
| sagepub, Worcester, NMAI, Orkney ferries | 1 each | refuse automated readers |
| isamveri.org | 1 | a scanned PDF with no text layer |
| florentinecodex.getty.edu | 1 | a script-driven viewer; only its cookie notice is served as text |
| folklore.usc.edu | 1 | timed out; 503 twice |

A failed fetch is not proof that a page is gone. All 40 should be checked in a browser before any is
called dead.

## Most important findings

1. **Ladon is not named where the record says (OMN-00032).** Theogony 333–336 describes a "terrible
   serpent" that guards the golden apples, but gives it no name. The *Ladon* in Hesiod, at line 344,
   is a **river**, one of the children of Tethys. The dragon's name comes from later authors. The
   name matched on the page, but it belongs to a different being. Museum exhibit M-35.
2. **Campbell separates the kelpie from the water-horse (OMN-00053, 00054).** His *Superstitions of
   the Highlands* (1900) says that "the Kelpie that swells torrents and devours women and children has
   no representative in Gaelic superstition", and that the two are "distinctly separate". The
   each-uisge record reaches V4 on Campbell's chapter V. The kelpie record does not: the horse form it
   gives is not Campbell's.
3. **Medjed's image is younger than the record says (OMN-00016).** The cited article (Arts 14(4):87,
   2025) finds Medjed's image only in the 21st Dynasty: one coffin and nine papyri. It calls the image
   "unknown in the funerary art of the New Kingdom and Late Period". The spell is older than the
   picture.
4. **Three records cite the wrong text:**
   - Homunculus (OMN-00171) cites Goethe's *Faust II* for a claim about the Paracelsian *De natura
     rerum*.
   - Vṛtra (OMN-00093) cites Rigveda 10.152.3 for a claim about 1.32.
   - Rākṣasa (OMN-00095) cites the same Vedic verse for claims about the epics.
   - Hùndùn (OMN-00105) cites the Shanhaijing for a Zhuangzi parable. It is also unreachable, so it is
     graded V1 rather than counted here.
5. **Nine bestiary records rest on an index.** Bonnacon, Yale, Leucrota, Monocerus, Amphisbaena,
   Scitalis, Seps, Phoenix and Salamander cite the Aberdeen MS 24 index on bestiary.ca. It confirms
   each name and folio, and nothing else. All nine are V2 until the folios are transcribed. One small
   gain: the index lists the Monocerus apart from the unicorn, as the record says it should be.
6. **The four Paracelsian elementals rest on one sentence.** Sylph, undine, gnome and salamander cite
   Wootton's *Chronicles of Pharmacy* (1910), whose one sentence says Paracelsus "believed in gnomes in
   the interior of the earth, undines in the seas, sylphs in the air, and salamanders in fire". That
   makes all four V2. *Liber de nymphis* is named in the records' locators but cited for none of them.
7. **Later forms show up as later.** Several records flag a form as later development, and the early
   source agrees:
   - Grootslang (OMN-00143): the 1920 prospector's account has a huge snake in a river rock, but no
     elephant parts.
   - Ghūl (OMN-00077): the cited source is the corpse-eating Aminê of the *Arabian Nights*, which is
     exactly the convention the record warns against generalising.
   - Akaname (OMN-00121): has an older witness than the record gives, a 1686 text before Sekien's 1776
     picture.
8. **Weak source classes, as in audit 002:**
   - Menehune rests on one student's archive entry (as Duppy did, CA002-029).
   - Nuckelavee and Adze rest on a popular site retelling Dennison and Spieth.
   - Ninki Nanka rests on a heritage project's promotional page.
   - Nang Tani rests on a magazine piece.

   Each is graded on what the page says, with a note recommending the primary source.

## Follow-ups to audit 002

The Wikisource Prose Edda page that audit 002 found dead on 7 Dec (S11, CA002-005) is **live again**.
Read in full, it settles three of audit 002's open details and two of its open leads:

| ID | Record | Closes | Finding |
|---|---|---|---|
| CA003-F01 | Fenrir | CA002-005 | ch. XXXIV: the binding with Gleipnir. V3 → V4 proposed |
| CA003-F02 | Jörmungandr | CA002-006 | ch. LI: Thor kills the Midgard Serpent. V3 → V4 proposed |
| CA003-F03 | Sleipnir | CA002-007 | ch. XLII: Loki as the mare bears the eight-legged foal; ch. XLIX: Hermóðr's ride. V3 → V4 proposed |
| CA003-F04 | Sasabonsam | CA002-049 | Cambridge MAA 1936.205 replaces the failed Smithsonian lead (V3) |
| CA003-F05 | Menehune | CA002-050 | graded on its own cited source; the C18 point stands |

## Sacred and restricted material

Barong, Rangda and Leyak are living Balinese religious categories, and their cited museum page could
not be opened. Nothing was recorded beyond the records' own cautions. The Adze record's warning against
validating accusations against living people is kept. No restricted material was sought.

## Method and limits

- Each cited URL was fetched once, from this session, on 10 Dec 2026.
- Pages that timed out or were rate-limited were retried once through a separate web fetcher. That
  recovered two: ORACC's Tiamat and the Korean culture ministry's gumiho feature.
- Refusals were not worked around, and no substitute sources were searched for. Repairs are suggested
  only where another file in the atlas already names a better page.
- Texts were read in English, Spanish, Portuguese, Norwegian, German and Hindi, as the pages gave them.
- One reading per page. No paywalled texts and no oral sources.
- Agreement between AI branches counts for nothing.
- A V-level grades the record's sources. It never grades whether a being exists. Bigfoot and the
  Chupacabra are marked as reports only. Cthulhu and the Jabberwock are marked as fiction.
