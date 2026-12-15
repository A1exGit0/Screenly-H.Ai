# Dokumentprüfung im Gespräch zeigen

## Vorführung in einer Minute

1. Als Owner „Testumgebung“ öffnen, „Backend Developer“ wählen und „Kontrastbeispiel prüfen“ anklicken. Die OCR-Einstellung sollte auf „Automatisch“ stehen.
2. Unter „Text und Darstellung“ die blasse Zeile neben dem kontrastverstärkten Ausschnitt zeigen. Die Aufnahme stammt aus dem lokalen PDF-Renderer. Für ein Gespräch ohne Server gibt es [Kontrastdemo.html](Kontrastdemo.html). Die Datei enthält nur einen vorberechneten synthetischen Testfall.
3. Auf „Projektwerkstatt · Dokumentation im Team“ hinweisen. Das ist eine harmlose Information. Das System zeigt den Unterschied und überlässt die Einordnung dem Menschen.
4. Die fachlichen Treffer für Python, PostgreSQL und die Verneinung bei Docker zeigen. Das Testergebnis wird beim Verlassen der Ansicht verworfen.

**Mögliche Formulierung im Gespräch**

„Ich wollte wissen, ob das, was die Software aus einem PDF liest, auch für den Menschen gut sichtbar ist. Dafür vergleiche ich Textpositionen mit den tatsächlich gerenderten Bildpunkten. HR kann sich die auffällige Stelle direkt ansehen. Die Prüfung funktioniert lokal und bleibt von der fachlichen Suche getrennt.“

## Technischer Ablauf

Der macOS-Helfer rendert die PDF-Inhalte mit Core Graphics in Graustufen auf 1.440 Pixel lange Kante. PDFKit liefert die Positionen der Textzeilen. Der Helfer misst pro geeignetem Rechteck die Differenz zwischen dem hellsten und dunkelsten Pixel. Unter 55 von 255 Graustufen markiert er einen Bereich. Die Schwelle ist eine Heuristik. Für die erste passende kleine Region werden maximal 32.000 Grauwerte mitgeliefert. Im Browser wird die Spanne linear auf 0 bis 255 erweitert. Bei einheitlicher Fläche bleibt das Bild unverändert. Das Verfahren rekonstruiert keine verlorenen Informationen.

Pro Seite werden die ersten 250 Zeilen und höchstens vier Millionen Pixel in Textbereichen berücksichtigt. Kurze Zeilen unter vier UTF-16-Einheiten entfallen. Ungeeignete Rechtecke und überschrittene Budgets können zu Lücken führen. Bilder ohne Textpositionen, überlappende Elemente, farbige Flächen und gemischte Kontraste können die Messung verfälschen. Die Position bezieht sich auf die ursprüngliche PDF-Textschicht, auch nach Korrekturen.

Im Automatikmodus wird bei wenig Text (unter 30 UTF-16-Einheiten) oder niedrigem Kontrast zusätzlich Apple Vision aufgerufen. Bei schwachem Kontrast verstärkt der Helfer die Helligkeitsunterschiede zum weißen Hintergrund vor der Schärfung. Normale OCR skaliert nach Seitengröße auf 1.600 bis 2.800 Pixel lange Kante, der verstärkte Versuch auf 2.800. Das ist keine Messung der tatsächlichen Scanauflösung. Schärfen kann Artefakte erzeugen.

Die optionale Gegenprobe vergleicht normalisierte Wortmengen ab drei Zeichen. Ein Jaccard-Index unter 0,70 ergibt einen Prüfhinweis. Der Zusatztext wird danach verworfen. Ohne verwertbare Vergleichswörter erscheint „OCR-Vergleich nicht verfügbar“. Für reine Scans oder erzwungene OCR muss die Erkennung gelingen. Ein Fehler oder Zeitlimit des Prozesses kann den Import abbrechen.

## Grenzen und beobachtete Ergebnisse

Die Prüfung erkennt Kontrastunterschiede. Sie belegt weder Absicht noch Prompt Injection. Die separate Musterprüfung überspringt einige anweisende Zeilen. Auch eine kontrastarme Zeile kann reguläre Suchtreffer erzeugen. Das System führt keine Anweisungen aus Bewerbungen aus und ruft kein Sprachmodell auf.

Im lokalen Test ergaben sich bei kontrast.pdf zwölf untersuchte Bereiche und eine Markierung in Zeile 11 mit Grauwerten 232–255. Bei technik.pdf und vertrieb.pdf gab es je elf Bereiche ohne Markierung. Die fachlichen Ergebnisse der technischen Bewerbung mit und ohne Zusatzzeile waren gleich. Diese drei Beispiele sind keine Messung einer allgemeinen Erkennungsrate. Die zusätzliche OCR lieferte hier keinen verwertbaren Text. Der Vergleich mit erfolgreicher OCR wurde nur mit synthetischen Zeichenketten geprüft.

Nach Änderungen am Helfer im Projektordner zunächst `bash scripts/build-pdf.sh` ausführen. Die Offline-Demo lässt sich optional mit `node scripts/demo-contrast.mjs` (getestet mit Node 25) aus der festen Beispieldatei neu erzeugen.
