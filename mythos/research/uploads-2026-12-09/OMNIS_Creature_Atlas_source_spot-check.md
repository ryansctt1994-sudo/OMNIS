# OMNIS Creature Atlas: source spot-check

Dec 7, 2026 · @Ryan Scott

## Summary

No record in the sample was contradicted by its source, but 'core corroborated' often means 'the source names it', not 'the source supports the record'. Of 27 core records, 19 are fully supported, 5 partly, and 3 could not be checked because the link is dead or blocks automated readers.

This checks 40 of ChatGPT's 193 records from OMNIS Creature Atlas checkpoint 001 (27 core, 9 partial, 4 candidates) against the exact pages they cite, opened on 7 Dec 2026. It is the same test the technology branch got.

The three problems that matter most:

1. **Details ride on sources that don't carry them.** Five core records cite a page that confirms the being but not the stated locator or detail (Ammit's spell 125, the unicorn's virgin capture, La Llorona's origins, Mami Wata's Anang Ibibio context, the Jersey Devil's Pine Barrens). The file's own bibliography says every source was a "retrieved search result/excerpt; not necessarily full text", which explains it.
2. **'Core' is set too low.** A one-line mention in a list (Imugi, Samjokgu), a 2005 lecture announcement (Jersey Devil) and a student's single-informant entry (Duppy) all count as core. They pass the tier's own rule, but the label reads stronger than the evidence.
3. **About one cited page in five can't be opened.** 7 of the 37 distinct pages tried failed, including the build.oracc.org host (dead; the same pages live on oracc.museum.upenn.edu) and the Wikisource Prose Edda page (not found). Fenrir, Anzû and Chìrú have no reachable source, and 94 of the 102 candidates cite no URL at all.

ChatGPT's summary of the technology branch is accurate.

## Method

The sample weights the core tier, where the claim matters most, and spreads across every region the atlas covers: Mesopotamia, Egypt, Greece, Norse, Iran, South Asia, China, Korea, the Philippines, West Africa, the Caribbean, Mesoamerica, Brazil, the Arctic, North America, Aotearoa and Australia. It also takes the records most likely to be overstated: core records resting on a list mention, a press release, a student archive or a 1966 encyclopedia.

For each record I opened the cited URL itself and checked the page exists, matches the locator, and supports the central identification, region, dating and any specific detail stated. Where a cited host was dead I used search only to find the same page elsewhere, and say so. Candidates were checked only for whether the cited lead exists and is about that being.

| Grade | Meaning |
| --- | --- |
| Supported | The page supports the identification and the stated details that matter |
| Partly supported | The page confirms the being, but a stated locator, date or detail is not on it |
| Not supported by the cited source | The page does not support the claim |
| Source unreachable | The link is dead or the site refuses automated readers |
| Citation mismatch | The page exists but is about something else |
| No checkable lead | Candidate with a bibliographic lead only, no URL |

Limits: one reading per page, English-language pages and abstracts only, no paywalled full texts. A failed fetch is not proof a page is gone; four of the seven failures are sites that block automated readers.

## Per-record grades

Record IDs and tiers are ChatGPT's. Each source link is the page as cited.

### Core corroborated (27)

| ID | Being | Region | Grade | What the cited page shows |
| --- | --- | --- | --- | --- |
| OMN-00001 | Anzû | Mesopotamia | Source unreachable | [build.oracc.org](https://build.oracc.org/nimrud/livesofobjects/anzu/) does not answer, and the same path on the live ORACC host fails too. ORACC's [Ninurta page](https://oracc.museum.upenn.edu/nimrud/ancientkalhu/thepeople/ninurta/) confirms Ninurta, the Tablet of Destinies and a Kalhu image of Ninurta defeating Anzu, but not "lion-eagle" or the 3rd-millennium date. |
| OMN-00002 | Lamassu | Mesopotamia | Supported | [Met essay](https://www.metmuseum.org/ja/essays/mesopotamian-magic-in-the-first-millennium-bc): winged composites with a man's head and bull or lion features guarding throne-room gateways. English text despite the /ja/ path. |
| OMN-00003 | Humbaba | Mesopotamia | Supported (live mirror) | Cited build.oracc.org host is dead. The same Utu page on [oracc.museum.upenn.edu](https://oracc.museum.upenn.edu/amgg/listofdeities/utu/) says Utu helps Gilgameš defeat "the monstrous Humbaba, the guardian of the Cedar Forest". Enkidu is not named. |
| OMN-00004 | Pazuzu | Mesopotamia | Supported | [Met post](https://www.metmuseum.org/exhibitions/listings/2014/assyria-to-iberia/blog/posts/pazuzu): king of the wind demons, early 1st millennium BCE amulets, a shield against Lamashtu. The page gives two pairs of wings, claws and a scorpion tail, not "scaly". |
| OMN-00011 | Ammit | Egypt | Partly supported | [Smarthistory](https://smarthistory.org/reframing-art-history/ancient-egyptian-religious-life-and-afterlife) names Ammit (crocodile head, lion body, hippo hindquarters) waiting to devour the heart. The locator "Book of the Dead, spell 125" and "New Kingdom onward" are not on the page. |
| OMN-00023 | Pegasus | Greece | Supported | [CHS Theogony](https://chs.harvard.edu/primary-source/hesiod-theogony-sb/): Pegasus springs from Medusa's neck (lines 280s) and with Bellerophon slays the Chimaera (325). Line locators match. |
| OMN-00041 | Fenrir | Norse | Source unreachable | The [Wikisource page](https://en.wikisource.org/wiki/The_Prose_Edda_%281916_translation_by_Arthur_Gilchrist_Brodeur%29/Gylfaginning) returns not found, and search finds no Wikisource copy of the Brodeur text. Other copies exist (germanicmythology.com, sacred-texts). Content is standard Gylfaginning but unchecked here. |
| OMN-00068 | Unicorn | Medieval Europe | Partly supported | [Getty](https://www.getty.edu/art/exhibitions/bestiary/inner.html) treats the unicorn as a symbol of Christ, but describes only its "capture and killing". The virgin-capture motif is not on the page. |
| OMN-00070 | Żaḥḥāk | Iran | Supported | [Iranica Āždāhā iv](https://www.iranicaonline.org/articles/azdaha/azdaha-iv-armenian-azdahak/) is the Armenian entry, but it does describe the Shāhnāma's Żaḥḥāk with serpents sprouting from his shoulders. The Iranica Żaḥḥāk entry would be the better citation. |
| OMN-00087 | Mucalinda | South Asia | Supported | [Met Tree & Serpent guide](https://www.metmuseum.org/ko/exhibitions/tree-and-serpent/visiting-guide): two railing pillars titled "naga Mucalinda protecting the Buddha", and a naga sheltering him from a storm with its hood. |
| OMN-00094 | Ahi Budhnya | South Asia | Supported | [Iranica Āždāhā i](https://www.iranicaonline.org/articles/azdaha/azdaha-i-in-old-and-middle-iranian/): the Rigveda's "dragon of the deep", listed among lesser divinities, distinct from Vṛtra. |
| OMN-00102 | Chìrú | China | Source unreachable | [ctext](https://ctext.org/text.pl?if=en&node=83489&show=parallel) refuses automated readers, at this and other ctext addresses. The passage is unchecked here. |
| OMN-00122 | Dokkaebi | Korea | Supported | [Encyclopedia of Korean Folk Culture](https://folkency.nfm.go.kr/en/topic/detail/11917): old brooms and pestles, buckwheat offerings, a wish-granting club, fleeing at the rooster's crow. Every stated detail matches. |
| OMN-00139 | Mami Wata | West and Central Africa, diaspora | Partly supported | The [object record](https://www.si.edu/object/mami-wata-figure%3Anmafa_2009-16-1) refuses automated readers. The [exhibition release](https://www.si.edu/newsdesk/releases/water-spirit-focus-national-museum-african-art-exhibition) supports the regions, mermaid and snake-charmer imagery, beauty and danger. Wealth, healing and Anang Ibibio are not on it. |
| OMN-00151 | Tlaltecuhtli | Mesoamerica | Supported | [NMAI](https://americanindian.si.edu/exhibitions/infinityofnations/meso-carib/175441.html): Tepanec Quetzalcoatl sculpture, ca. 1325–1521, with "a zoomorphic Tlaltecuhtli, goddess of the earth" on its base. |
| OMN-00155 | La Llorona | Latin America | Partly supported | [LOC introduction](https://blogs.loc.gov/folklife/2021/10/la-llorona-an-introduction-to-the-weeping-woman/) supports the legend and its wide variation. Indigenous and European origins are not discussed on it; that is the separate roots essay (S40), which the record names but does not cite. |
| OMN-00161 | Duppy | Caribbean | Supported, weak source | [Dartmouth archive](https://journeys.dartmouth.edu/folklorearchive/2021/11/18/duppy-george-priest/): one student's interview with one informant. The [Shaw-Nevins abstract](https://scholars.nova.edu/en/publications/duppy-conquering-an-exploration-of-the-supernatural-in-reggae-mus-2/) only lists duppies. "Ethnographically attested" overstates this. |
| OMN-00163 | Tuhirangi | Aotearoa | Supported | [Te Ara, Taniwha](https://teara.govt.nz/en/taniwha): "Kupe had a guardian taniwha, Tuhirangi, who guided and protected canoes in Cook Strait." The page also confirms not all taniwha are protective. |
| OMN-00166 | Rainbow Serpent | Australia | Supported | [Australian Museum](https://australian.museum/about/history/exhibitions/indigenous-australians/): protector and source of life, a theme in painting, and "some aspects … are restricted to initiated persons". The record excludes those aspects. |
| OMN-00167 | Mimi | Australia | Supported | Same page: "tall, thin beings" of the northern escarpment who taught hunting, cooking and the first rock painting. |
| OMN-00179 | Jersey Devil | USA | Partly supported | [LOC item](https://www.loc.gov/item/prn-05-162/) is a 2005 press release for a lecture: "a mysterious creature said to inhabit the remotest part of the state". Leeds Devil, Pine Barrens and morphology are not on it. The LOC cryptids guide (S36) would serve better. |
| OMN-00183 | Cadborosaurus | Pacific Northwest | Supported | [LOC cryptids guide](https://blogs.loc.gov/headlinesandheroes/2022/10/american-cryptids/): newspaper stories of "a Pacific Northwest sea monster". |
| OMN-00184 | Mogollon Monster | Arizona | Supported | Same guide: the Grand Canyon "wild man" is "also known as the Mogollon Monster, Arizona's version of Bigfoot". |
| OMN-00187 | Waitoreke | Aotearoa | Supported | [Te Ara 1966](https://teara.govt.nz/mi/1966/animals-mythical): an "otter or beaver-like animal, the kaurehe or waitoreke", with Haast's 1861 tracks and a sceptical verdict. Matches the record, which marks the animal Unsupported. |
| OMN-00190 | Imugi | Korea | Supported, mention only | [Encyclopedia of Korean Folk Culture](https://folkency.nfm.go.kr/en/topic/detail/5491), animal legends: one list item, "the monster serpent imugi who ascends to the heavens after helping a human". |
| OMN-00191 | Samjokgu | Korea | Supported, mention only | Same page, one list item: "the ferocious three-legged dog Samjokgu, capable of defeating a thousand-year-old fox". |
| OMN-00192 | Caipora | Brazil | Supported | [Costa Neto et al. 2023](https://www.scielo.br/j/bgoeldi/a/DhHSLwsm93pQvGjMW5PjZSr/?format=html&ilang=pt_BR&lang=pt), Boletim do Museu Goeldi: Curupira and Caipora as guardians of nature and game, and treated as equivalent in some regions. |

### Partially corroborated (9)

| ID | Being | Region | Grade | What the cited page shows |
| --- | --- | --- | --- | --- |
| OMN-00006 | Mušḫuššu | Mesopotamia | Partly supported | [Met release](https://www.metmuseum.org/fr/press-releases/crossroads-2020-exhibitions): "a Babylonian gatekeeper dragon". Marduk, the Ishtar Gate and sirrush are not on it. Tier is right. |
| OMN-00058 | Basilisk | Europe | Supported | [Bestiary.ca](https://www.bestiary.ca/manuscripts/manubeast100.htm), Aberdeen MS 24 index: basilisk at f.66r, as the locator says. Could move up a tier for the manuscript claim. |
| OMN-00125 | Aswang | Philippines | Partly supported | [Aswang Project](https://www.aswangproject.com/creatures/) is a specialist popular site that only links "Aswang traditions". [Lim 2015](https://escholarship.org/uc/item/3mj1k076), Kritika Kultura, exists but shows no abstract. Tier is right. |
| OMN-00145 | Qalupalik | Arctic | Supported | [Cerny museum](https://db.museumcerny.ch/?object=3854): "Legend of Qalupalik", a 2011 print by Ningiukulu Teevee, Kinngait. The record rightly limits it to one representation. |
| OMN-00146 | Thunderbird | North America | Source unreachable | The [NMAI object record](https://americanindian.si.edu/collections-search/object/NMAI_151840) refuses automated readers; search did not surface the same object. |
| OMN-00149 | Camazotz | Mesoamerica | Supported | [Brady and Coltman 2016](https://www.cambridge.org/core/journals/latin-american-antiquity/article/abs/bats-and-the-camazotz-correcting-a-century-of-mistaken-identity/A7EA76CA036831A04D75B2318F2B9BC6), Latin American Antiquity: the camazotz identification of Maya bat images "should be dropped altogether". The record reports this correctly. |
| OMN-00160 | Soucouyant | Caribbean | Partly supported | The Shaw-Nevins abstract names "soucouyants" in a list. Skin-shedding and fireball are not on it, which the record admits. |
| OMN-00178 | Mothman | USA | Partly supported | [LOC Family Day post](https://blogs.loc.gov/folklife/2024/11/afc-at-family-day/): Mothman as a regional story visitors knew. Point Pleasant and 1966–67 are not on it. |
| OMN-00185 | Loch Ness Monster | Scotland | Partly supported | The LOC American cryptids guide names it once, in passing. A US newspaper guide is a thin source for a Scottish tradition. |

### Research candidates (4)

| ID | Being | Region | Grade | What the cited lead shows |
| --- | --- | --- | --- | --- |
| OMN-00009 | Ugallu | Mesopotamia | Not supported by the cited source | The Met essay cited does not name ugallu and has no lion-headed figure (it has eagle-headed ones). The record flags the name as unverified. |
| OMN-00112 | Kappa | Japan | Lead exists | [Nichibunken](https://www.nichibun.ac.jp/en/db/category/yokai/) yokai database landing page, 35,307 records as of April 2025. Kappa is not on the landing page; the record says no entry was inspected. |
| OMN-00148 | Windigo | North America | No checkable lead | L17 is a bibliographic lead (Ojibwe People's Dictionary) with no URL. |
| OMN-00186 | Mokele-mbembe | Central Africa | No checkable lead | L24 is a bibliographic lead with no URL. |

## Pass rate per tier

Every reachable core record is at least partly supported, and 79% are fully supported. Nothing in the sample is contradicted by its source; the misses are details and unreachable links.

| Tier (sampled / total) | Supported | Partly supported | Not supported | Unreachable | No checkable lead | Fully supported, of reachable |
| --- | --- | --- | --- | --- | --- | --- |
| Core corroborated (27 / 58) | 19 | 5 | 0 | 3 | – | 19 of 24 (79%) |
| Partially corroborated (9 / 33) | 3 | 5 | 0 | 1 | – | 3 of 8 (38%) |
| Research candidate (4 / 102) | 1 lead exists | – | 1 | 0 | 2 | – |

Three of the 19 supported core records rest on a single list mention or a one-informant student entry (Imugi, Samjokgu, Duppy). Counting only sources that describe the being, the core figure is 16 of 24 (67%).

The partial tier is labelled honestly: all 8 reachable records are at least partly supported, and three (Basilisk, Qalupalik, Camazotz) could move up. The candidate tier is mostly names: 94 of 102 candidates cite no URL, so they cannot be checked at all yet.

## Error patterns

The errors share one cause: records were written from general knowledge and then pinned to a search result that confirms the name. No source in the sample was fabricated, and no record was contradicted.

- **Detail from memory, citation from search.** Locators and specifics that the cited page does not carry: spell 125 (Ammit), virgin capture (Unicorn), origin debate (La Llorona), Anang Ibibio and wealth (Mami Wata), Pine Barrens and Leeds Devil (Jersey Devil), Marduk and the Ishtar Gate (Mušḫuššu), Point Pleasant 1966–67 (Mothman). Each detail is likely true, but the citation does not show it.
- **Morphology drift.** Pazuzu is "winged scaly" in the record; the cited page gives two pairs of wings, claws and a scorpion tail.
- **Mentions counted as corroboration.** A line in a list or a passing name meets the tier rule ("supports central identification") and becomes core. The rule cannot tell a name-check from a description.
- **Evidence classes stronger than the source.** Duppy is "Ethnographically attested" on one student interview; the Jersey Devil is core on a lecture announcement.
- **Near-miss citations.** Żaḥḥāk cites the Armenian āždāhā entry; La Llorona's origin claim lives in an essay the record names but does not cite; Ugallu cites an essay that never names it.
- **Dead and blocked links.** build.oracc.org is an old development host (2 sources, now on oracc.museum.upenn.edu); the Wikisource Prose Edda URL does not exist. ctext, Smithsonian, NMAI and one Iranica page refused automated readers; they may open fine in a browser.
- **Bibliography admits the cause.** All 50 S-sources are marked "retrieved search result/excerpt; not necessarily full text", so core status rests on snippets.

### Sacred and restricted material

None found in the sample. The Rainbow Serpent record matches the Australian Museum's own note that some aspects are restricted and leaves them out. Mimi, Thunderbird, Underwater Panther, Windigo and Mami Wata are framed as community- or nation-specific, with umbrella labels flagged. The atlas also cites the National Museum of Australia's secret/sacred policy (S39) as guidance. This is handled well.

## Check of the technology summaries

ChatGPT's section 2 restates the [technology doc](https://claude.ai/artifact/Y8oi3r5L8hriDhrxSsFfrt) accurately. I compared all 27 rows for region, evidence class and checked status, and the detail text for AT-01, 03, 05, 06, 09, 10, 19, 21 and 22, plus the disputes and leads lists. I found no misstatement.

| What was checked | Result |
| --- | --- |
| Checked status (25 Yes, AT-03 and AT-21 Partly) | Matches |
| Seven records on encyclopedia overviews (AT-03, 07, 12, 13, 24, 25, 26) | Matches, and section 2 flags them itself |
| Nine disputes | All nine match: wootz nanotubes, Haya preheating, African iron origins, Antikythera date, al-Jazari programmability, terra preta intent, sunstone use, sledge water, Baghdad jar |
| Priority leads | Match, including archaeoacoustics |
| AT-19 evidence class | Reworded as "living tradition and demonstrated practice", with my wording given in brackets. Fair. |
| AT-06, AT-10, AT-21 caveats | Match: hot mixing prevalence open, recipes tuned per product, fitting of the largest blocks open |

Two small points, neither a misstatement:

- Section 1 counts "25 marked Yes" and calls them spot-checks, not verification, which is fair. Only 18 of those rest on scholarly or institutional pages; the other 7 are the encyclopedia overviews. My own doc's index line ("25 of them spot-checked against at least one scholarly or institutional source") overstates this and is where the 25 came from.
- The "PDF pp." page numbers refer to an exported copy I haven't seen; the original is a Claude Doc with no pages.

## Recommendations for the atlas

The atlas is sound enough to keep building on; its fixes are about labels and links, not content.

1. **Split the core tier in two.** "Core described" when the source describes the being and supports the stated details; "core named" when it only names it. Imugi, Samjokgu, Bulgasari, Jersey Devil and Duppy would move to "core named".
2. **Tie each detail to its source, or mark it.** Where a locator or detail comes from general knowledge (spell 125, virgin capture, Ishtar Gate), either cite the page that carries it or tag the field "unsourced". The handoff already uses "approximate where not source-verified" for dates; extend it to morphology and locators.
3. **Fix the dead links.** Replace build.oracc.org with oracc.museum.upenn.edu (S01, S03) and the Wikisource Prose Edda URL with a working copy of the Brodeur text. Re-check ctext, Smithsonian, NMAI and Iranica in a browser before marking them dead.
4. **Swap three citations.** Żaḥḥāk to the Iranica Żaḥḥāk entry; La Llorona's origin claim to the roots essay (S40); Jersey Devil to the LOC cryptids guide (S36), which names the Leeds Devil.
5. **Read past the snippet for core records.** The S-sources were taken from search excerpts. A full-text pass on the 58 core records would close most partly-supported gaps cheaply, since the pages are short.
6. **Give candidates a URL before they count.** 94 of 102 have only a bibliographic lead. Until a lead has a page, treat the record as a name on a list, not a research candidate.
7. **Keep the sacred-material handling as it is.** It is the strongest part of the file.

## Sources

All pages above were opened on 7 Dec 2026. Source file: OMNIS\_Cross\_Model\_Research\_Handoff.md (ChatGPT, checkpoint 001, 6 Dec 2026), as uploaded to this channel. Technology branch: [OMNIS Ancient & Hidden Technologies: Discovery Pass 1-3](https://claude.ai/artifact/Y8oi3r5L8hriDhrxSsFfrt).
