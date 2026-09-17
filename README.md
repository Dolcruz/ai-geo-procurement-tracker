# KI- und Geodatenprojekte auf TED

Offizielle TED Search API, ohne Account und ohne kostenpflichtige API. Täglich **06:49 Europe/Berlin**, bis 17. September 2027.

## Erhebung

Feste Volltextabfragen mit englischen, deutschen, französischen, spanischen und italienischen Begriffen bilden zwei Kanäle: KI und Geodaten. Die Liste steht in `config.json`. Dies ist ein dokumentierter Ausschnitt, keine vollständige Erhebung der europäischen Beschaffung.

Jeder Publikationstag wird getrennt bis zum Ende des Scroll-Ergebnisses abgefragt. Ein Kontrollabruf des Gesamtkatalogs schützt vor fälschlichen Nullreihen bei einer nicht funktionierenden Suche. `checkQuerySyntax` bleibt für Datensuchen **false**. Duplikate, Zeitüberschreitungen, Zähldifferenzen und vorzeitiges Ende bleiben sichtbare Fehler.

Der erste Abruf umfasst 3.–16. September 2026 als historischen Backfill. Danach werden die letzten 14 abgeschlossenen Tage erneut geprüft. Frühere Lücken werden innerhalb des täglichen Anfragebudgets nachgeholt. Der laufende Tag wird nicht als vollständig behandelt. Eine erfolgreiche Syntaxprüfung ist kein erfolgreicher Datenabruf.

## Auswertung

`publication_daily.csv` und `publication_weekly.csv` zeigen den Verlauf nach Publikationsdatum. Nur sieben vollständig abgefragte Tage ergeben eine vollständige Woche. `notices.csv` enthält Käufer, Länder, Titel, CPV-Klassen, Typen, Verfahrenskennungen und Links. Treffer sind unbestätigte Themenkandidaten: Allgemeine KI-Formulierungen können ebenfalls Treffer auslösen. Vor fachlichen Schlüssen sind Stichproben zu validieren.

Identität ist die Publikationsnummer. Mehrere Veröffentlichungen können dasselbe Verfahren betreffen. Planung, Wettbewerb, Ergebnis und Änderungen werden getrennt. Soweit vorhanden werden Käufer und Verfahrenskennung kombiniert. Ausgeschriebene, vergebene und ausgegebene Beträge sind verschieden. Diese Version behauptet **keine Auftragswert- oder Ausgabensumme**; dafür ist eine gesonderte geprüfte eForms-Auswertung je Verfahren und Los nötig.

## Automatisch auf GitHub

Kein Download und kein eingeschalteter PC nötig. Code auf `main`, automatisch committene Beobachtungen auf `data`. [Berichte](https://github.com/Dolcruz/ai-geo-procurement-tracker/tree/data/reports) · [Läufe](https://github.com/Dolcruz/ai-geo-procurement-tracker/actions/workflows/collect.yml).

Die README auf `data` zeigt die letzte Auswertung. `reports/` enthält zusätzlich `SUMMARY.md`, `latest.json`, `daily.csv`, `source_coverage.csv` und ein eigenständiges HTML-Dashboard. Wochenvergleiche ohne vollständige passende Basisdaten bleiben leer. Für die Nachfrageentwicklung sind die Publikationszeitreihen maßgeblich, nicht die Anzahl der Treffer eines sich ändernden Abruffensters.

`observations/YYYY-MM-DD/*.json.gz` enthält unveränderliche Beobachtungen einschließlich originaler TED-Datenfelder. Wiederholungen überschreiben nichts. Konfiguration und Messcode bilden die `protocol_id`; Änderungen erzeugen getrennte Reihen. `protocols/` archiviert die Konfiguration. Tatsächlicher Abrufzeitpunkt, Publikationsdatum und first_seen bleiben getrennt.

Fehler und Teilergebnisse werden zuerst gespeichert, danach bleibt ein unvollständiger Lauf sichtbar rot. Kein fehlender Wert wird als Null gezählt. Zeitpläne können auf GitHub verspätet starten; ein Softwaretest allein beweist keine vollständige Quellenabdeckung.

## Bedienung und Entwicklung

Sofortabruf: **Actions → Daily observation → Run workflow**. Stoppen durch Deaktivieren des Workflows; die Daten bleiben erhalten. Konfiguration über `config.json`. Details in `SECURITY.md`.

Python 3.11+ Standardbibliothek, keine zusätzlichen Pakete. Tests: `python -m unittest discover -v`, einschließlich tatsächlichem Git-Speicher-/Wiederherstellungszyklus. GitHub Actions nutzt die für das Konto geltenden Kontingente; keine Dienste werden gekauft.

## Primärquellen und Attribution

Daten: **TED / Amt für Veröffentlichungen der Europäischen Union**, https://ted.europa.eu/.

https://docs.ted.europa.eu/api/latest/search.html

https://docs.ted.europa.eu/ODS/latest/reuse/search-api.html

https://ted.europa.eu/en/help/search-browse

https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
