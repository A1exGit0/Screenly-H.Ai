# Benutzeroberfläche und Anpassbarkeit

## Lokales Portal

Die Gastansicht zeigt einen einmaligen Sonnenaufgang hinter deckenden Bergen. Bei reduzierter Bewegung bleibt die Szene statisch. Owner starten im Posteingang, Testkonten in der [Testumgebung](Dokumentpruefung.md). Farben und Logo sind in frontend/src/brand.ts konfiguriert.

## Startseite und Markenauftritt (implementiert)

Die Wortmarke mit Person vor der aufgehenden Sonne öffnet die Stellenübersicht. Berge und Sonnenaufgang greifen das Motiv auf. Weiß bildet die Grundfläche, Petrol die Schrift und die daraus abgeleiteten hellen Flächen. Sonnengelb kennzeichnet ausgewählte Stellen, Belege und Hinweise. Status bleibt zusätzlich lesbar.

Firmenname, Produktname und lokaler Logopfad: `frontend/src/brand.ts`. Die Bilddatei `frontend/public/morgen.svg` dient zugleich als Tab-Symbol. Die Grundfarben stehen in `frontend/src/workspace.css` unter :root. Beim Wechsel die Logo-Farben mit anpassen und im frontend-Verzeichnis `npm run build` ausführen. Kein Branding-Editor in der Oberfläche. Die Darstellung ändert keine Berechtigungen.

## Bedienkonzept

Der typische Ablauf soll ohne technische Vorkenntnisse möglich sein: Stelle anlegen, Anforderungen bestätigen, Dokumente einfügen, Analyse starten und Ergebnisse überprüfen. Technische Einstellungen gehören in einen gesonderten Bereich. Der automatische Analysemodus ist als Voreinstellung vorgesehen.

Für jeden Schritt zeigt die Oberfläche den aktuellen Zustand, verfügbare Aktionen und relevante Fehler an. Eine laufende Analyse kann abgebrochen werden, soweit die Verarbeitung dies unterstützt. Beim Abbruch dürfen unvollständige Ergebnisse nicht als abgeschlossene Auswertung dargestellt werden.

## Vorgesehene Ansichten

- Arbeitsplatz mit Zugriff auf Stellenprofile und Unterlagen.
- Stellenprofil mit bearbeitbaren, bestätigten Anforderungen.
- Dokumentenübersicht mit Verarbeitungsstatus und Quelldarstellung.
- Ergebnisansicht mit fachlicher Zuordnung, Beleg und offenen Fragen.
- Einstellungen für Analysetiefe, Modelle, Fachbegriffe und Kategorien.
- Datenschutzbereich für Datenübersicht, Export, Löschung und Verarbeitungsvorgaben.

## Bedienung der Modelle

Der Anwender wählt zwischen schneller, automatischer und vertiefter Analyse. Technische Modellparameter können im erweiterten Bereich verändert werden. Vor Aktivierung eines externen Anbieters muss deutlich angegeben sein, wohin Daten übertragen werden können. Ein Verbindungstest verarbeitet keine echten Bewerbungsdaten. Fehlt ein größeres lokales Modell, erscheint eine nachvollziehbare Information; es wird nicht ungefragt ein kostenpflichtiger Anbieter ausgewählt.

## Konfiguration

Anwendungsname, Logo, zentrale Farben und fachliche Bezeichnungen werden getrennt von der Programmlogik gespeichert. Konfigurationsdateien enthalten keine Geheimnisse. Fehlerhafte Einstellungen dürfen die Anwendung nicht unbenutzbar machen; Änderungen werden geprüft, und ein Rücksetzen auf eine funktionsfähige Konfiguration ist vorzusehen.

Die Oberfläche soll per Tastatur bedienbar sein, einen klaren Fokuszustand, ausreichende Kontraste und verständliche Beschriftungen bieten. Wichtige Informationen werden nicht ausschließlich durch Farbe vermittelt. Mehrsprachigkeit wird bei der Strukturierung von Texten berücksichtigt.

Ein visueller Workflow-Editor ist ein späteres Modul. In der ersten Version sind klar begrenzte, wiederverwendbare Abläufe vorzuziehen.
