# Validierung der Trefferpräzision, November 2026

Erste Stichprobenprüfung der Frage, wie viele Treffer der festen Volltextabfragen tatsächlich KI- bzw. Geodatenbeschaffungen sind. Diese Prüfung ändert weder Abfragen noch Code noch Protokoll. Empfehlungen in Abschnitt 7 sind Vorschläge für eine künftige, getrennt versionierte Messreihe.

## Kurzfassung

- **Methode: Ersatzverfahren ohne Volltext.** Die TED-Hosts waren aus der Prüfumgebung nicht erreichbar. Kodiert wurde nur nach Titel (alle Sprachfassungen), CPV-Codes und Auftraggebername. Das ist schwächer als eine Volltextprüfung: Der auslösende Begriff ist in 51 von 80 Fällen nicht sichtbar, und „incidental“ und „boilerplate“ lassen sich meist nicht trennen.
- **KI-Kanal:** 14 von 40 Stichprobentreffern sind fachlich KI-Beschaffungen, **35,0 % (Wilson 95 %: 22,1 % bis 50,5 %)**. Mit Nebenbezug („incidental“) mindestens 42,5 % (28,5 % bis 57,8 %).
- **Geo-Kanal:** 24 von 40, **60,0 % (44,6 % bis 73,7 %)**. Mit Nebenbezug mindestens 67,5 % (52,0 % bis 79,9 %).
- Hochgerechnet sind etwa **107 der 252 KI-Treffer** (72 bis 146) und **57 der 208 Geo-Treffer** (34 bis 89) nach Titel und CPV fachfremd; der Begriff steht dort nur irgendwo im übrigen Text.
- Belegte oder stark gehäufte Auslöser: **Suchbegriffe in Auftraggebernamen** (z. B. „Delegación Territorial ... de Inteligencia Artificial“, „Landesamt für Geoinformation“), **auftraggeberbezogene Standardtexte** (14 Geo-Treffer aus dem Raum Lahr, sämtlich ohne Geobezug im Titel), **KI als Produktmerkmal** (Firewall, Ultraschall, Ophthalmologie, Bestrahlungsplanung, Bürosoftware) und **„digitaler Zwilling“ außerhalb des Raumbezugs**.
- Ein im Titel sichtbarer Suchbegriff ist ein starkes Präzisionssignal: 9 von 10 (KI) und 12 von 13 (Geo) solcher Stichprobentreffer sind relevant, der Rest hat Nebenbezug.

## 1. Fragestellung

README und Bericht bezeichnen Treffer als „unbestätigte Themenkandidaten“ und verlangen vor fachlichen Schlüssen eine Stichprobenvalidierung. Geprüft wird die **Präzision** je Kanal: Welcher Anteil der Treffer betrifft eine Beschaffung, deren Gegenstand KI/ML bzw. Geodaten, GIS, Fernerkundung, Photogrammetrie, Vermessung/Kataster oder digitale Zwillinge ist? Die **Vollständigkeit (Recall)** wird hier nicht gemessen.

## 2. Datengrundlage

| Merkmal | Wert |
|---|---|
| Quelle | `reports/notices.csv` auf Branch `data`, Commit `c7fd807f36dfad9cb0eacbc413d4d1f5a8a8319d` |
| SHA-256 der Datei | `869ee37642a07d61aa9c548540ff665259338c1fefd0faf21c1700ceedccb72d` |
| Messreihe | `09fd3329b89aa099383f` (einzige Reihe in der Datei) |
| Publikationstage | 2026-09-03 bis 2026-11-03 |
| Bekanntmachungen | 452 eindeutige Publikationsnummern |
| Kanal `ai` | 252 (davon 8 auch in `geo`) |
| Kanal `geo` | 208 (davon 8 auch in `ai`) |

Untersuchungseinheit ist die Publikationsnummer, nicht das Verfahren. Mehrere Veröffentlichungen desselben Verfahrens (z. B. dreimal „KI-Expertendienstleistungen“) zählen einzeln, wie in den Berichten.

## 3. Methode

### 3.1 Stichprobe

Geschichtete Zufallsstichprobe, Schichten sind die beiden Kanäle; je Kanal 40 Bekanntmachungen ohne Zurücklegen. Bekanntmachungen in beiden Kanälen gehören zu beiden Grundgesamtheiten. Ablauf (`scripts/validation_sample.py sample`):

1. Grundgesamtheit je Kanal: alle Zeilen, deren `retrieval_topics` den Kanal enthält, sortiert nach (Jahr, laufende Nummer) der Publikationsnummer.
2. Ein einziger Generator `random.Random(20261105)`; zuerst `sample(ai, 40)`, dann `sample(geo, 40)` (Reihenfolge der Kanäle wie in `config.json`).
3. Ausgeführt mit CPython 3.13. Ergebnis: 80 Zeilen, keine Bekanntmachung in beiden Teilstichproben.

Auswahlsätze: 15,9 % (ai) und 19,2 % (geo). Die Stichprobe ist zufällig; einzelne Teilgruppen sind darin zufällig über- oder unterrepräsentiert (z. B. enthält die KI-Stichprobe keine der 15 norwegischen KI-Treffer).

### 3.2 Volltextabruf und Ersatzverfahren

Vorgesehen war, den auslösenden Text je Bekanntmachung über die TED Search API oder die XML-/HTML-Fassung zu ermitteln. Am 2026-11-05 lehnte der ausgehende Proxy der Prüfumgebung Verbindungen zu `api.ted.europa.eu`, `ted.europa.eu`, `docs.ted.europa.eu` und `data.europa.eu` ab (CONNECT 403, Richtlinie). Nach je einem Versuch wurde nicht erneut angefragt und keine Umgehung versucht. Die gespeicherten Beobachtungen auf `data` enthalten nur die acht konfigurierten Felder und Links, keinen Volltext.

Daher **Ersatzverfahren (schwächer)**: Kodiert wurde ausschließlich aus

- dem gespeicherten Titel in allen 24 Sprachfassungen. TED bildet ihn als „Land, Bezeichnung des Haupt-CPV-Codes, Originaltitel“; die CPV-Bezeichnung ist übersetzt, der Originaltitel nicht;
- allen CPV-Codes der Bekanntmachung;
- dem Auftraggebernamen;
- sowie, wo hilfreich, Titeln anderer Bekanntmachungen desselben Auftraggebers in `notices.csv`.

### 3.3 Kodierschema

| Label | Bedeutung im Ersatzverfahren |
|---|---|
| `relevant` | Titel oder Haupt-CPV zeigen, dass KI/ML bzw. Geodaten/GIS/Fernerkundung/Photogrammetrie/Vermessung/Kataster/digitaler Zwilling Gegenstand oder Kernfunktion der Beschaffung ist. |
| `incidental` | Positiver Beleg in Titel, CPV oder Schwesterbekanntmachung, dass das Thema nur Bestandteil, Anlass oder Kontext ist (z. B. Messestand für eine KI-Messe, GIS-Nebencode in einer Umweltplanung, Projektname). |
| `boilerplate` | Suchbegriff nachweisbar in einem Standardfeld (hier: Auftraggebername) **und** Gegenstand laut Titel/CPV eindeutig fachfremd. Standardklauseln im Fließtext sind ohne Volltext nicht nachweisbar. |
| `incidental_or_boilerplate` | Zusatzlabel des Ersatzverfahrens: Gegenstand laut Titel/CPV eindeutig fachfremd, Begriff nicht im Titel sichtbar. Der Treffer stammt also aus dem übrigen Text, ob als Nebenanforderung oder Standardtext, bleibt offen. |
| `unclear` | Titel/CPV zu allgemein (z. B. „Lote 10“, allgemeiner IT-Rahmenvertrag, Rechenleistung ohne Zweckangabe); das Thema kann Kern sein oder nicht. |

`matched_term`: Suchbegriff, der als Teilzeichenkette (ohne Groß-/Kleinschreibung) im Originaltitel, nur in der übersetzten CPV-Bezeichnung des Titels oder im Auftraggebernamen vorkommt; sonst „nicht ermittelbar (Volltext nicht abrufbar)“. Eine Pluralform wurde von Hand nachgetragen (705362-2026). `evidence_snippet`: entscheidende Fundstelle mit Herkunft in eckigen Klammern, höchstens 200 Zeichen.

Für digitale Zwillinge gilt die vorgegebene Definition ohne Raumbezugsprüfung. Ein medizinischer Zwilling (705362-2026) ist daher `relevant`; Abschnitt 4 nennt die Zahl ohne ihn.

Kodiert wurde einmal, KI-gestützt, ohne unabhängige Zweitkodierung. Grenzfälle sind in `evidence_snippet` begründet.

### 3.4 Kennzahlen

- Präzision streng: Anteil `relevant`.
- Präzision mit Nebenbezug: Anteil `relevant` + `incidental`. Im Ersatzverfahren eine **Untergrenze**, weil ein Teil von `incidental_or_boilerplate` Nebenbezug haben kann.
- Sensitivität: `unclear` als relevant gezählt.
- 95-%-Intervalle nach Wilson (z = 1,96), ohne Endlichkeitskorrektur (die Intervalle sind daher etwas breiter als nötig). Hochrechnungen: Anteil und Intervallgrenzen mal Kanalgröße.

## 4. Ergebnisse

### 4.1 Labelverteilung

| Kanal | N | n | relevant | incidental | incidental_or_boilerplate | boilerplate | unclear |
|---|---:|---:|---:|---:|---:|---:|---:|
| ai | 252 | 40 | 14 | 3 | 17 | 0 | 6 |
| geo | 208 | 40 | 24 | 3 | 10 | 1 | 2 |

### 4.2 Präzision

| Kanal | Maß | k/n | Anteil | Wilson 95 % |
|---|---|---:|---:|---|
| ai | relevant | 14/40 | 35,0 % | 22,1 % bis 50,5 % |
| ai | relevant + incidental (Untergrenze) | 17/40 | 42,5 % | 28,5 % bis 57,8 % |
| ai | relevant, `unclear` als relevant | 20/40 | 50,0 % | 35,2 % bis 64,8 % |
| geo | relevant | 24/40 | 60,0 % | 44,6 % bis 73,7 % |
| geo | relevant + incidental (Untergrenze) | 27/40 | 67,5 % | 52,0 % bis 79,9 % |
| geo | relevant, `unclear` als relevant | 26/40 | 65,0 % | 49,5 % bis 77,9 % |
| geo | relevant, nur raumbezogene Zwillinge | 23/40 | 57,5 % | 42,2 % bis 71,5 % |

### 4.3 Hochrechnung auf die 452 Bekanntmachungen

| Kanal | Gruppe | Stichprobe | geschätzt in N | Bereich (Wilson) |
|---|---|---:|---:|---|
| ai (N = 252) | relevant | 14/40 | 88 | 56 bis 127 |
| ai | fachfremd (`incidental_or_boilerplate` + `boilerplate`) | 17/40 | 107 | 72 bis 146 |
| ai | nicht relevant (alle übrigen Labels) | 26/40 | 164 | 125 bis 196 |
| geo (N = 208) | relevant | 24/40 | 125 | 93 bis 153 |
| geo | fachfremd | 11/40 | 57 | 34 bis 89 |
| geo | nicht relevant | 16/40 | 83 | 55 bis 115 |

Über beide Kanäle sind damit grob 160 Kanalzuordnungen fachfremd (nur 8 Bekanntmachungen liegen in beiden Kanälen).

### 4.4 Robustheit: Suchbegriff im Titel

Ob ein Suchbegriff im Titel steht, ist für alle 452 Treffer automatisch bestimmbar (Teilzeichenkette, ohne Groß-/Kleinschreibung, alle Sprachfassungen) und eignet sich zur Nachschichtung:

| Kanal | Begriff im Titel (Grundgesamtheit) | davon relevant (Stichprobe) | ohne Begriff im Titel | davon relevant (Stichprobe) | nachgeschichtete Präzision |
|---|---:|---:|---:|---:|---:|
| ai | 49 von 252 | 9 von 10 (1 incidental) | 203 | 5 von 30 | ca. 31 % |
| geo | 35 von 208 (davon 17 nur über die CPV-Bezeichnung) | 12 von 13 (1 incidental) | 173 | 12 von 27 | ca. 53 % |

Die Nachschichtung bestätigt die Größenordnung aus 4.2. Treffer ohne sichtbaren Begriff sind im KI-Kanal überwiegend fachfremd (5 von 30 relevant).

## 5. Auslöser der Fehltreffer

Ohne Volltext ist der auslösende Begriff für die fachfremden Fälle nicht direkt sichtbar. Die folgenden Muster sind entweder am gespeicherten Datensatz nachweisbar (5.1, 5.2) oder aus Häufungen erschlossen (5.3 bis 5.6).

### 5.1 Suchbegriff im Auftraggebernamen (nachgewiesen)

Der Volltextindex umfasst offenbar den Auftraggebernamen. In der Grundgesamtheit enthält er bei **6 KI-** und **17 Geo-Treffern** einen Suchbegriff:

- KI: vier Treffer der „Delegación Territorial de Empleo, Empresa y Trabajo Autónomo y de Inteligencia Artificial, Desarrollo Digital y Administración Pública“ (Málaga, Cádiz) zu Berufsbildungslosen wie „Productos Fitosanitarios“ oder „Electricidad“; ein Treffer der „Consejería de Movilidad, Transformación Digital e Inteligencia Artificial“ (Castilla y León) zu Webschutz; ein DFKI-Treffer zu Unterwasserrobotern. Fünf davon sind laut Titel fachfremd oder unklar.
- Geo: Vermessungs- und Geoinformationsämter („Landesamt für Geoinformation und Landentwicklung“, „Amt für Geoinformation“, „Landesbetrieb Geoinformation und Vermessung“ u. a.). 14 der 17 Treffer sind trotzdem fachlich relevant (Befliegungen, amtliche Vermessung, WebGIS). Fachfremd: „(Voll) Robust Tablet“ (750579-2026) und „Beschaffung einer Offsetdruckmaschine“ (733970-2026); Grenzfall: Digitalisierung von Katasterakten (698350-2026).

Spanische Ressortbezeichnungen mit „Inteligencia Artificial“ lassen jede Beschaffung dieser Stellen in den KI-Kanal fallen, unabhängig vom Gegenstand. Das Risiko wächst mit weiteren Umbenennungen von Behörden.

### 5.2 Begriff nur in der übersetzten CPV-Bezeichnung (nachgewiesen, unschädlich)

17 Geo-Treffer enthalten „geographic information“ oder „photogrammetry/photogrammétrie“ nur in der übersetzten Bezeichnung des Haupt-CPV-Codes (38221000 „Geographic information systems“, 71355100 „Photogrammetry services“). Alle so gefundenen Stichprobenfälle waren relevant, weil der Auftraggeber den Code selbst gewählt hat.

### 5.3 Auftraggeberbezogene Häufungen ohne Themenbezug (erschlossen)

- **Raum Lahr, Geo-Kanal:** 14 Treffer (12 „Stadt Lahr“, je einer „Bau- und Gartenbetrieb bei der Stadt Lahr“ und „Zweckverband Industrie- und Gewerbepark Raum Lahr“), das sind 6,7 % des Geo-Kanals. Gegenstände: Feuerschutzkleidung, Löschfahrzeug, Busverkehr, Dienstradleasing, Firmenfitness, Kanal- und Regenklärbeckenplanung, Kraftstoff, Wasserversorgung. Kein Titel hat einen Geobezug. Vier davon liegen in der Stichprobe. Sehr wahrscheinlich enthält ein Standardtext dieses Auftraggebers (oder seiner Vergabeplattform) einen deutschen Geo-Begriff; welcher, ist ohne Volltext offen.
- **KI-Kanal, weitere Häufungen:** DLR Bremen, „Sanierung Labor- und Bürogebäude Robert-Hooke-Str. 5“ (3 Treffer); Consip, außergerichtliche Rechtsberatung (3); Helmholtz-Zentrum Berlin, u. a. Toroid-Spiegel und Laborausstattung (3); MAZ (Spanien) mit zwei KI-Beschaffungen und einem allgemeinen IT-Betriebsauftrag.
- **Norwegen, KI-Kanal:** nur 1 von 15 Treffern enthält einen Suchbegriff im Titel; die übrigen betreffen z. B. IT-Sicherheitspartner, Pflegedokumentation, Arbeitszeiterfassung, Lernplattformen. Die Titel sind englisch; ein gemeinsamer englischer Standardsatz ist plausibel, aber nicht geprüft.
- **Deutschland, Geo-Kanal:** 9 der 11 fachfremden Geo-Stichprobenfälle stammen von deutschen Auftraggebern (Lahr, Robust-Tablet des Landesamts für Geoinformation, HR-Software Coburg, LKW für das Logistik Zentrum Niedersachsen, Wärmenetz NEW AG, Medienplanung EGC Cottbus). Bei deutschsprachigen Texten kommen vor allem „Geoinformation“, „Fernerkundung“ und „digitaler Zwilling“ in Frage. Für Ingenieur- und Bauleistungen liegen BIM-Anforderungen mit „digitaler Zwilling“ nahe; das ist eine Vermutung.

### 5.4 KI als Produktmerkmal (erschlossen, Typ „incidental“)

Ein großer Teil der fachfremden KI-Treffer sind Beschaffungen, bei denen KI heute häufig Produktmerkmal ist: Firewall (658793-2026), Ultraschallgeräte (616122-2026), Ophthalmologie (752962-2026), Bestrahlungsplanungssoftware (653976-2026), digitale Pathologie (676917-2026), Google Workspace (665505-2026). Bei ungarischen und lettischen Texten (733566-2026, 616122-2026) kann nur ein englischer oder anderer gelisteter Begriff ausgelöst haben, etwa in einer Produktbeschreibung.

### 5.5 Thema als Anlass statt Gegenstand

Messestand auf einer KI-Messe (742277-2026), Kommunikationsbegleitung eines Digital-Twin-Projekts (755171-2026), Hardware für Forschungsprojekte mit KI-Projektnamen (660583-2026), Sanierung eines Gebäudes für ein KI-Zentrum (693094-2026, nicht in der Stichprobe). Diese Fälle tragen den Begriff oft im Titel; sie erklären, warum ein Titeltreffer nicht in allen Fällen relevant ist.

### 5.6 Abfragesemantik (erschlossen)

- **Diakritika werden offenbar ignoriert:** Alle 7 portugiesischen KI-Treffer tragen „inteligência artificial“ im Titel, abgefragt wird aber nur die spanische Form „inteligencia artificial“ (z. B. 728599-2026, 745258-2026). Naheliegend ist eine Normalisierung der Diakritika; das erhöht die Vollständigkeit für Portugiesisch.
- **Flexion wird offenbar zusammengeführt:** „jumeaux numériques“ (705362-2026) und „Urbane Digitale Zwillinge“ (614640-2026) sind Treffer zu „jumeau numérique“ bzw. „digitaler Zwilling“.

Die TED-Dokumentation war aus der Prüfumgebung nicht erreichbar; beides ist aus den Treffern erschlossen.

### 5.7 Offen

Ohne Volltext bleibt offen, welche Klauseln die 27 `incidental_or_boilerplate`-Fälle auslösen, ob es für den KI-Kanal eine verbreitete Standardklausel gibt (etwa zur KI-Nutzung bei der Angebotserstellung) und wie viele davon echten Nebenbezug haben.

## 6. Grenzen

- **Schwächeres Verfahren:** keine Sicht auf Beschreibungen, Lose, Zuschlagskriterien oder Zusatzinformationen. Relevante Treffer mit nichtssagendem Titel können als `unclear` oder fachfremd eingestuft sein; Treffer mit thematischem Titel, aber anderem Kern, können als `relevant` gelten.
- **Einfachkodierung** ohne Zweitkodierung und ohne Übereinstimmungsmaß.
- **Stichprobenumfang:** 40 je Kanal ergeben Intervallbreiten von etwa ±14 Prozentpunkten. Aussagen über Teilgruppen (Länder, Auftraggeber) stützen sich auf Häufungen in der Grundgesamtheit, nicht auf Schätzungen.
- **Momentaufnahme:** Stand der Datei bei Commit `c7fd807`; neue Publikationstage ändern die Grundgesamtheit.
- **Einheit Veröffentlichung:** Präzision je Verfahren kann abweichen, weil manche Verfahren mehrfach veröffentlicht sind.
- **Kein Recall:** Wie viele KI- und Geodatenbeschaffungen die Abfragen nicht finden (z. B. Texte in nicht abgefragten Sprachen), ist nicht Gegenstand dieser Prüfung.

## 7. Empfehlungen für eine künftige Protokollversion

Jede Umsetzung ändert die `protocol_id` und erzeugt eine neue Reihe. Empfohlen wird ein Parallelbetrieb von alter und neuer Version über mindestens 14 Publikationstage, damit der Reihenbruch beziffert und erklärt werden kann.

1. **Zweite Stufe statt Abfragekürzung.** Die Volltextabfrage als Recall-Stufe behalten und je Treffer Kennzeichen berechnen und berichten: `term_in_title` (Original- oder Lostitel), `term_only_in_buyer_name`, `topic_cpv` (siehe 4). Zeitreihen zusätzlich für „titelbestätigte“ Treffer ausweisen. In dieser Stichprobe waren 21 von 23 Titeltreffern relevant, der Rest hatte Nebenbezug.
2. **Feldbezogene Suche prüfen.** Testen, ob die TED-Suche Abfragen auf Titel- und Beschreibungsfelder von Verfahren und Losen statt `FT` erlaubt. Das würde Auftraggebernamen und Standardklauseln ausschließen. Feldnamen vorher gegen die Feldliste der API prüfen und den Recall-Verlust im Parallelbetrieb messen.
3. **Auftraggebernamen nicht als Beleg werten.** Ein Ausschluss nach Auftraggeber ist ungeeignet, weil dieselben Stellen auch relevante Aufträge vergeben (14 von 17 Geo-Fällen). Stattdessen Treffer kennzeichnen, deren einzige Fundstelle der Name ist.
4. **CPV als Hilfssignal.** Geo: 38221000, 71354xxx, 71355xxx, 71351810 und 48326xxx als „CPV-bestätigt“ kennzeichnen. KI: Es gibt keinen KI-spezifischen CPV-Code; CPV kann nur als Prüfhinweis dienen (z. B. 33 Medizintechnik, 34 Fahrzeuge, 35 Sicherheitsausrüstung, 38 Laborgeräte, 45 Bauleistungen), nicht als Ausschluss, weil es KI-Medizinprodukte und KI-Rechentechnik gibt.
5. **Bekannte Standardtexte erst belegen, dann kennzeichnen.** Nach einer Volltextprüfung eine versionierte Liste exakter Standardformulierungen führen und Treffer kennzeichnen, deren einzige Fundstelle in einer solchen Formulierung liegt. Zuerst prüfen: Raum Lahr (14 Geo-Treffer), DLR Bremen, Consip, Helmholtz-Zentrum Berlin, norwegische KI-Treffer. Kein stilles Löschen; gekennzeichnete Treffer bleiben in den Rohdaten.
6. **Begriffsliste Geo.** „digital twin“, „digitaler Zwilling“ und „jumeau numérique“ in einen eigenen Unterkanal verschieben oder nur zusammen mit Raumbezug zählen (Stadt, Netz, Gebiet, GIS, BIM getrennt ausweisen); nicht raumbezogene Zwillinge (Medizin, Simulatoren) fallen sonst in den Geo-Kanal. „Geoinformation“ beibehalten, aber Treffer nur über den Behördennamen nach Punkt 3 kennzeichnen.
7. **Begriffsliste KI.** Abkürzungen wie „KI“, „AI“ oder „IA“ nicht ohne Kontext aufnehmen: Sie würden zwar KI-Portale und LLM-Aufträge mit knappem Titel finden (628794-2026, 688976-2026), sind aber mehrdeutig (italienisch „ai sensi“, 731537-2026). Portugiesisch ist über die Diakritika-Normalisierung bereits abgedeckt; weitere Sprachen nur nach einer eigenen Recall-Prüfung.
8. **Validierung mit Volltext wiederholen.** Dieselbe Stichprobe (Seed 20261105) in einer Umgebung mit TED-Zugriff erneut kodieren, um `incidental_or_boilerplate` aufzulösen und die auslösenden Formulierungen zu belegen; mit unabhängiger Zweitkodierung und Übereinstimmungsmaß. Zusätzlich eine Recall-Stichprobe, z. B. aus Bekanntmachungen mit Geo-CPV-Codes, die keine Abfrage gefunden hat.

## 8. Reproduktion

```sh
# Stichprobe ziehen (data-Branch auf Commit c7fd807 ausgecheckt)
python scripts/validation_sample.py sample <data-checkout>/reports/notices.csv skeleton.csv --seed 20261105 --n 40
# Kennzahlen aus der kodierten Stichprobe
python scripts/validation_sample.py summarize docs/validation-2026-11-sample.csv
```

`sample` schreibt die 80 Zeilen mit leeren Labels und vorbelegtem `matched_term` (nur Titel). Die kodierte Fassung liegt in `docs/validation-2026-11-sample.csv` (Spalten `notice_id`, `channel`, `label`, `matched_term`, `evidence_snippet`, `title`, `url`; `title` ist die englische Titelfassung). Das Skript nutzt nur die Standardbibliothek, liest Daten und führt keine Inhalte aus; es ist nicht Teil des gehashten Messcodes.
