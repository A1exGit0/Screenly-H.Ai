# Vom Stellenprofil zum Beleg

## Welche Kriterien gelten?

Ein Profil enthält einzeln bestätigte Anforderungen. Manuelle Eingabe ist immer möglich. Die installationsweite Extraktion lässt sich durch den Owner deaktivieren. Die Vorschau speichert keine Bewerbungen. Bei eingeschalteter Extraktion stehen zwei Wege zur Verfügung:

- Fachbegriffe: normalisierte, wörtliche Suche mit Wortgrenzen nach regulären Begriffen und Schwerpunkten. Je Begriff zählt die erste zulässige Zeile. Keine automatische Gleichsetzung verwandter Technologien.
- Listenmodus (sections=true): ohne Begriffsverzeichnis, für Text und PDF. Überschriften „Muss“ und „Muss-Kriterien“ ergeben Schwerpunkte. „Kann“, „Kann-Kriterien“, „Wünschenswert“, „Anforderungen“, „Dein Profil“, „Ihr Profil“ und „Das bringst du mit“ ergeben reguläre Vorschläge. Einträge beginnen mit -, •, * oder – plus Leerzeichen. Eine andere Textzeile oder die nächste Seite beendet den Abschnitt. Keine verlässliche Interpretation von Freitext, Tabellen oder umgebrochenen Listen. Bis 30 verschiedene Vorschläge, je höchstens 450 Zeichen.

Die Oberfläche zeigt Seite, Zeile und gegebenenfalls OCR-Hinweis. Vor der Übernahme sind Kontext, Fachbezug und mögliche irrelevante persönliche Merkmale manuell zu prüfen. Die spätere Änderung einer Regel ändert kein gespeichertes Profil. Eine automatische Prüfung der Zulässigkeit eines Kriteriums gibt es nicht.

## Bewerbungsportal

Der [stellenbezogene Abgleich](Bewerbungsportal.md) durchsucht die extrahierten Zeilen nach Begriffen und Synonymen. Der frühere Satzvergleich steht nur noch über die Demo-API für Owner und Tester zur Verfügung.

## Grenzen der Dokumentenverarbeitung

Indirekte Prompt Injection: Bei der Extraktion markiert ein Musterfilter bestimmte anweisende Zeilen und überspringt sie. Verneinungen werden zur Prüfung zurückgestellt. Es gibt Fehlalarme und übersehene Formulierungen. Entscheidend ist, dass keine Dokumentanweisung als Programmcode, Berechtigung oder Modellauftrag ausgeführt wird. Das dritte Vertriebsbeispiel demonstriert nur den Satzvergleich. Ein tatsächlicher KI-Pfad mit isoliertem Kontext, geprüften Ausgaben und Tests ist noch offen.

Die [lokale Dokumentprüfung](Dokumentpruefung.md) untersucht zusätzlich den Kontrast und versucht bei Bedarf einen unabhängigen OCR-Vergleich.
