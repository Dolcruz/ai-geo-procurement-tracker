# Validation of match precision, November 2026

First sample-based check of how many matches of the fixed full-text queries are actually AI or geodata procurements. This check changes neither the queries nor the code nor the protocol. The recommendations in section 7 are proposals for a future, separately versioned series.

## Summary

- **Method: fallback procedure without full text.** The TED hosts could not be reached from the review environment. Coding used only the title (all language versions), the CPV codes and the buyer name. This is weaker than a full-text check: in 51 of 80 cases the triggering term is not visible, and "incidental" and "boilerplate" can mostly not be told apart.
- **AI channel:** 14 of 40 sampled matches are AI procurements by subject matter, **35.0% (Wilson 95%: 22.1% to 50.5%)**. Including incidental references at least 42.5% (28.5% to 57.8%).
- **Geodata channel:** 24 of 40, **60.0% (44.6% to 73.7%)**. Including incidental references at least 67.5% (52.0% to 79.9%).
- Extrapolated, about **107 of the 252 AI matches** (72 to 146) and **57 of the 208 geodata matches** (34 to 89) are off-topic judging by title and CPV; the term only appears somewhere in the remaining text.
- Triggers that are proven or strongly clustered: **search terms in buyer names** (e.g. "Delegación Territorial ... de Inteligencia Artificial", "Landesamt für Geoinformation"), **buyer-specific standard text** (14 geodata matches from the Lahr area, none with a geodata reference in the title), **AI as a product feature** (firewall, ultrasound, ophthalmology, radiotherapy planning, office software) and **"digital twin" without a spatial reference**.
- A search term that is visible in the title is a strong precision signal: 9 of 10 (AI) and 12 of 13 (geodata) such sampled matches are relevant, the rest have an incidental reference.

## 1. Question

README and report call matches "unconfirmed topic candidates" and require sample validation before drawing conclusions about the subject matter. What is checked here is the **precision** per channel: what share of matches concerns a procurement whose subject is AI/ML, or geodata, GIS, remote sensing, photogrammetry, surveying/cadastre or digital twins? **Completeness (recall)** is not measured here.

## 2. Data

| Item | Value |
|---|---|
| Source | `reports/notices.csv` on branch `data`, commit `c7fd807f36dfad9cb0eacbc413d4d1f5a8a8319d` |
| SHA-256 of the file | `869ee37642a07d61aa9c548540ff665259338c1fefd0faf21c1700ceedccb72d` |
| Series | `09fd3329b89aa099383f` (the only series in the file) |
| Publication days | 2026-09-03 to 2026-11-03 |
| Notices | 452 unique publication numbers |
| Channel `ai` | 252 (8 of them also in `geo`) |
| Channel `geo` | 208 (8 of them also in `ai`) |

The unit of analysis is the publication number, not the procedure. Several publications of the same procedure (e.g. three times "KI-Expertendienstleistungen") count separately, as in the reports.

## 3. Method

### 3.1 Sample

Stratified random sample with the two channels as strata; 40 notices per channel without replacement. Notices in both channels belong to both populations. Procedure (`scripts/validation_sample.py sample`):

1. Population per channel: all rows whose `retrieval_topics` contain the channel, sorted by (year, running number) of the publication number.
2. A single generator `random.Random(20261105)`; first `sample(ai, 40)`, then `sample(geo, 40)` (channel order as in `config.json`).
3. Run with CPython 3.13. Result: 80 rows, no notice in both subsamples.

Sampling fractions: 15.9% (ai) and 19.2% (geo). The sample is random; individual subgroups are over- or under-represented by chance (for example, the AI sample contains none of the 15 Norwegian AI matches).

### 3.2 Full-text retrieval and fallback procedure

The plan was to determine the triggering text for each notice through the TED Search API or the XML/HTML version. On 2026-11-05 the outbound proxy of the review environment refused connections to `api.ted.europa.eu`, `ted.europa.eu`, `docs.ted.europa.eu` and `data.europa.eu` (CONNECT 403, policy). After one attempt each, no further request was made and no workaround was tried. The stored observations on `data` contain only the eight configured fields and links, no full text.

Hence the **fallback procedure (weaker)**. Coding relied exclusively on

- the stored title in all 24 language versions. TED builds it as "country, label of the main CPV code, original title"; the CPV label is translated, the original title is not;
- all CPV codes of the notice;
- the buyer name;
- and, where helpful, titles of other notices by the same buyer in `notices.csv`.

### 3.3 Coding scheme

| Label | Meaning in the fallback procedure |
|---|---|
| `relevant` | Title or main CPV show that AI/ML, or geodata/GIS/remote sensing/photogrammetry/surveying/cadastre/digital twin, is the subject or core function of the procurement. |
| `incidental` | Positive evidence in title, CPV or a sibling notice that the topic is only a component, an occasion or context (e.g. a booth at an AI trade fair, a secondary GIS code in environmental planning, a project name). |
| `boilerplate` | Search term demonstrably in a standard field (here: buyer name) **and** the subject is clearly off-topic according to title/CPV. Standard clauses in running text cannot be proven without full text. |
| `incidental_or_boilerplate` | Additional label of the fallback procedure: the subject is clearly off-topic according to title/CPV, and the term is not visible in the title. The match therefore comes from the remaining text; whether as a secondary requirement or as standard text stays open. |
| `unclear` | Title/CPV too general (e.g. "Lote 10", a general IT framework contract, computing capacity without a stated purpose); the topic may or may not be the core. |

`matched_term`: the search term that occurs as a substring (case-insensitive) in the original title, only in the translated CPV label of the title, or in the buyer name; otherwise "nicht ermittelbar (Volltext nicht abrufbar)" (not determinable, full text not retrievable). One plural form was added by hand (705362-2026). `evidence_snippet`: the decisive passage with its origin in square brackets, at most 200 characters. The notes in these two columns of the sample file are in German.

For digital twins the given definition applies without checking for a spatial reference. A medical twin (705362-2026) is therefore `relevant`; section 4 also gives the figure without it.

Coding was done once, AI-assisted, without independent second coding. Borderline cases are justified in `evidence_snippet`.

### 3.4 Measures

- Strict precision: share of `relevant`.
- Precision including incidental references: share of `relevant` + `incidental`. In the fallback procedure this is a **lower bound**, because part of `incidental_or_boilerplate` may have an incidental reference.
- Sensitivity: `unclear` counted as relevant.
- 95% intervals after Wilson (z = 1.96), without finite population correction (the intervals are therefore slightly wider than necessary). Extrapolations: share and interval bounds times channel size.

## 4. Results

### 4.1 Label distribution

| Channel | N | n | relevant | incidental | incidental_or_boilerplate | boilerplate | unclear |
|---|---:|---:|---:|---:|---:|---:|---:|
| ai | 252 | 40 | 14 | 3 | 17 | 0 | 6 |
| geo | 208 | 40 | 24 | 3 | 10 | 1 | 2 |

### 4.2 Precision

| Channel | Measure | k/n | Share | Wilson 95% |
|---|---|---:|---:|---|
| ai | relevant | 14/40 | 35.0% | 22.1% to 50.5% |
| ai | relevant + incidental (lower bound) | 17/40 | 42.5% | 28.5% to 57.8% |
| ai | relevant, `unclear` counted as relevant | 20/40 | 50.0% | 35.2% to 64.8% |
| geo | relevant | 24/40 | 60.0% | 44.6% to 73.7% |
| geo | relevant + incidental (lower bound) | 27/40 | 67.5% | 52.0% to 79.9% |
| geo | relevant, `unclear` counted as relevant | 26/40 | 65.0% | 49.5% to 77.9% |
| geo | relevant, spatial twins only | 23/40 | 57.5% | 42.2% to 71.5% |

### 4.3 Extrapolation to the 452 notices

| Channel | Group | Sample | Estimated in N | Range (Wilson) |
|---|---|---:|---:|---|
| ai (N = 252) | relevant | 14/40 | 88 | 56 to 127 |
| ai | off-topic (`incidental_or_boilerplate` + `boilerplate`) | 17/40 | 107 | 72 to 146 |
| ai | not relevant (all other labels) | 26/40 | 164 | 125 to 196 |
| geo (N = 208) | relevant | 24/40 | 125 | 93 to 153 |
| geo | off-topic | 11/40 | 57 | 34 to 89 |
| geo | not relevant | 16/40 | 83 | 55 to 115 |

Across both channels roughly 160 channel assignments are therefore off-topic (only 8 notices are in both channels).

### 4.4 Robustness: search term in the title

Whether a search term appears in the title can be determined automatically for all 452 matches (substring, case-insensitive, all language versions) and is suitable for post-stratification:

| Channel | Term in title (population) | of which relevant (sample) | No term in title | of which relevant (sample) | Post-stratified precision |
|---|---:|---:|---:|---:|---:|
| ai | 49 of 252 | 9 of 10 (1 incidental) | 203 | 5 of 30 | approx. 31% |
| geo | 35 of 208 (17 of them only through the CPV label) | 12 of 13 (1 incidental) | 173 | 12 of 27 | approx. 53% |

Post-stratification confirms the order of magnitude from 4.2. Matches without a visible term are mostly off-topic in the AI channel (5 of 30 relevant).

## 5. What triggers the false matches

Without full text the triggering term is not directly visible for the off-topic cases. The following patterns are either demonstrable from the stored record (5.1, 5.2) or inferred from clusters (5.3 to 5.6).

### 5.1 Search term in the buyer name (proven)

The full-text index apparently includes the buyer name. In the population it contains a search term for **6 AI** and **17 geodata matches**:

- AI: four matches of the "Delegación Territorial de Empleo, Empresa y Trabajo Autónomo y de Inteligencia Artificial, Desarrollo Digital y Administración Pública" (Málaga, Cádiz) for vocational training lots such as "Productos Fitosanitarios" or "Electricidad"; one match of the "Consejería de Movilidad, Transformación Digital e Inteligencia Artificial" (Castilla y León) for web protection; one DFKI match for underwater robots. Five of them are off-topic or unclear according to the title.
- Geodata: surveying and geoinformation agencies ("Landesamt für Geoinformation und Landentwicklung", "Amt für Geoinformation", "Landesbetrieb Geoinformation und Vermessung" and others). 14 of the 17 matches are nevertheless relevant by subject (aerial surveys, official surveying, WebGIS). Off-topic: "(Voll) Robust Tablet" (750579-2026) and "Beschaffung einer Offsetdruckmaschine" (733970-2026); borderline: digitisation of cadastral files (698350-2026).

Spanish ministry names containing "Inteligencia Artificial" put every procurement by these bodies into the AI channel, whatever the subject. The risk grows as more authorities are renamed.

### 5.2 Term only in the translated CPV label (proven, harmless)

17 geodata matches contain "geographic information" or "photogrammetry/photogrammétrie" only in the translated label of the main CPV code (38221000 "Geographic information systems", 71355100 "Photogrammetry services"). All sampled cases found this way were relevant, because the buyer chose the code.

### 5.3 Buyer-specific clusters without a topic reference (inferred)

- **Lahr area, geodata channel:** 14 matches (12 "Stadt Lahr", one each "Bau- und Gartenbetrieb bei der Stadt Lahr" and "Zweckverband Industrie- und Gewerbepark Raum Lahr"), which is 6.7% of the geodata channel. Subjects: firefighting clothing, a fire engine, bus services, company bike leasing, corporate fitness, sewer and stormwater basin planning, fuel, water supply. No title has a geodata reference. Four of them are in the sample. Very probably a standard text of this buyer (or of its procurement platform) contains a German geodata term; which one remains open without full text.
- **AI channel, further clusters:** DLR Bremen, "Sanierung Labor- und Bürogebäude Robert-Hooke-Str. 5" (3 matches); Consip, out-of-court legal advice (3); Helmholtz-Zentrum Berlin, among others toroidal mirrors and laboratory equipment (3); MAZ (Spain) with two AI procurements and one general IT operations contract.
- **Norway, AI channel:** only 1 of 15 matches contains a search term in the title; the others concern, for example, IT security partners, care documentation, time recording and learning platforms. The titles are in English; a shared English standard sentence is plausible but not checked.
- **Germany, geodata channel:** 9 of the 11 off-topic sampled geodata cases come from German buyers (Lahr, the rugged tablet of the Landesamt für Geoinformation, HR software in Coburg, a truck for the Logistik Zentrum Niedersachsen, a heating network for NEW AG, media planning for EGC Cottbus). For German-language texts the likely candidates are "Geoinformation", "Fernerkundung" and "digitaler Zwilling". For engineering and construction services, BIM requirements with "digitaler Zwilling" are a likely source; this is a conjecture.

### 5.4 AI as a product feature (inferred, type "incidental")

A large part of the off-topic AI matches are procurements where AI is now often a product feature: firewall (658793-2026), ultrasound devices (616122-2026), ophthalmology (752962-2026), radiotherapy planning software (653976-2026), digital pathology (676917-2026), Google Workspace (665505-2026). For Hungarian and Latvian texts (733566-2026, 616122-2026) only an English or another listed term can have triggered the match, for example in a product description.

### 5.5 Topic as occasion instead of subject

A booth at an AI trade fair (742277-2026), communication support for a digital twin project (755171-2026), hardware for research projects with AI project names (660583-2026), refurbishment of a building for an AI centre (693094-2026, not in the sample). These cases often carry the term in the title; they explain why a title match is not relevant in every case.

### 5.6 Query semantics (inferred)

- **Diacritics are apparently ignored:** all 7 Portuguese AI matches carry "inteligência artificial" in the title, but only the Spanish form "inteligencia artificial" is queried (e.g. 728599-2026, 745258-2026). A normalisation of diacritics is the obvious explanation; it increases completeness for Portuguese.
- **Inflected forms are apparently merged:** "jumeaux numériques" (705362-2026) and "Urbane Digitale Zwillinge" (614640-2026) are matches for "jumeau numérique" and "digitaler Zwilling".

The TED documentation could not be reached from the review environment; both points are inferred from the matches.

### 5.7 Open

Without full text it stays open which clauses trigger the 27 `incidental_or_boilerplate` cases, whether there is a widespread standard clause in the AI channel (for example on the use of AI in preparing tenders), and how many of them have a real incidental reference.

## 6. Limits

- **Weaker procedure:** no view of descriptions, lots, award criteria or additional information. Relevant matches with an uninformative title may be classed as `unclear` or off-topic; matches with a topical title but a different core may count as `relevant`.
- **Single coding** without second coding and without an agreement measure.
- **Sample size:** 40 per channel give interval widths of about ±14 percentage points. Statements about subgroups (countries, buyers) rest on clusters in the population, not on estimates.
- **Snapshot:** state of the file at commit `c7fd807`; new publication days change the population.
- **Unit is the publication:** precision per procedure can differ, because some procedures are published several times.
- **No recall:** how many AI and geodata procurements the queries do not find (e.g. texts in languages that are not queried) is not part of this check.

## 7. Recommendations for a future protocol version

Any implementation changes the `protocol_id` and starts a new series. Running the old and the new version in parallel for at least 14 publication days is recommended, so that the series break can be quantified and explained.

1. **A second stage instead of cutting queries.** Keep the full-text query as the recall stage and compute and report flags per match: `term_in_title` (original or lot title), `term_only_in_buyer_name`, `topic_cpv` (see 4). Additionally report time series for "title-confirmed" matches. In this sample 21 of 23 title matches were relevant, the rest had an incidental reference.
2. **Check field-specific search.** Test whether the TED search allows queries on title and description fields of procedures and lots instead of `FT`. That would exclude buyer names and standard clauses. Check field names against the API's field list first and measure the loss of recall in parallel operation.
3. **Do not treat buyer names as evidence.** Excluding by buyer is unsuitable, because the same bodies also award relevant contracts (14 of 17 geodata cases). Instead, flag matches whose only occurrence is the name.
4. **CPV as an auxiliary signal.** Geodata: flag 38221000, 71354xxx, 71355xxx, 71351810 and 48326xxx as "CPV-confirmed". AI: there is no AI-specific CPV code; CPV can only serve as a hint for review (e.g. 33 medical equipment, 34 vehicles, 35 security equipment, 38 laboratory equipment, 45 construction work), not as an exclusion, because AI medical devices and AI computing hardware exist.
5. **Prove known standard texts first, then flag them.** After a full-text check, keep a versioned list of exact standard phrasings and flag matches whose only occurrence lies in such a phrasing. Check first: the Lahr area (14 geodata matches), DLR Bremen, Consip, Helmholtz-Zentrum Berlin, the Norwegian AI matches. No silent deletion; flagged matches stay in the raw data.
6. **Geodata term list.** Move "digital twin", "digitaler Zwilling" and "jumeau numérique" into their own sub-channel or count them only together with a spatial reference (report city, network, area, GIS and BIM separately); otherwise non-spatial twins (medicine, simulators) fall into the geodata channel. Keep "Geoinformation", but flag matches that come only from the authority name as in point 3.
7. **AI term list.** Do not add abbreviations such as "KI", "AI" or "IA" without context: they would find AI portals and LLM contracts with terse titles (628794-2026, 688976-2026), but they are ambiguous (Italian "ai sensi", 731537-2026). Portuguese is already covered through the normalisation of diacritics; add further languages only after a recall check of their own.
8. **Repeat the validation with full text.** Code the same sample (seed 20261105) again in an environment with TED access, to resolve `incidental_or_boilerplate` and to document the triggering phrasings; with independent second coding and an agreement measure. In addition, draw a recall sample, for example from notices with geodata CPV codes that no query found.

## 8. Reproduction

```sh
# Draw the sample (data branch checked out at commit c7fd807)
python scripts/validation_sample.py sample <data-checkout>/reports/notices.csv skeleton.csv --seed 20261105 --n 40
# Measures from the coded sample
python scripts/validation_sample.py summarize docs/validation-2026-11-sample.csv
```

`sample` writes the 80 rows with empty labels and a pre-filled `matched_term` (title only). The coded version is in `docs/validation-2026-11-sample.csv` (columns `notice_id`, `channel`, `label`, `matched_term`, `evidence_snippet`, `title`, `url`; `title` is the English title version). The script uses only the standard library, reads data and executes no content; it is not part of the hashed measurement code.
