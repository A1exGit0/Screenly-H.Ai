# Screenly-H.Ai – Projektstatus

## Lokales Bewerbungsportal

Der [Testablauf](docs/Bewerbungsportal.md) ergänzt die interne Profilverwaltung um drei Stellen, PDF-Bewerbung und Owner-Posteingang. Portalstellen haben eigene Versionen. Interne bestätigte Stellenprofile bleiben unverändert.

29 Python-Tests, der C-Test zur Schärfung und der Frontend-Build waren erfolgreich. [Lokale Kontrastprüfung mit drei PDFs](docs/Dokumentpruefung.md) und getrennte Testläufe sind implementiert. Scans, Windows-Import und Browserablauf bleiben offen. Der Serverstart wurde in der Prüfumgebung beim Binden an 127.0.0.1 abgewiesen. Keine Freigabe für echte Bewerbungsdaten.

## Historischer Stand vor dem Bewerbungsportal

## Entwicklungsstand 0.1: Stellenprofilverwaltung

| Bereich | Zustand |
| --- | --- |
| FastAPI-Grundlage | Implementiert; API-Tests mit synthetischen Daten ausgeführt. |
| SQLite | Lokale Tabellen für Stellenprofile und Anforderungen; transaktionale Zustandsänderungen geprüft. |
| Fachlogik | Profile anlegen, abrufen und umbenennen; bestehende Anforderungen bearbeiten, einzeln bestätigen und das gesamte Profil bestätigen. Bestätigte Fassungen sind unveränderlich. |
| Sitzung | Begrenzter, temporärer lokaler Browser-Sitzungsmechanismus mit Herkunfts-, Host- und CSRF-Prüfungen; lokale Anmeldung mit Owner, User und Tester, Gastmodus für [Testbeispiele](docs/Rollen.md). Kein produktiver Mehrbenutzerbetrieb. |
| React / TypeScript | TypeScript-Prüfung und Vite-Build erfolgreich. Browserprüfung offen. |
| Stellenbeschreibung | Text, macOS-Text-PDF, Listenmodus, Begriffsregeln und Vorschau; kein Bewerbungsupload oder KI-Modell. |
| Lizenzierung, Datenschutzexport und Löschung | Noch nicht implementiert. Keine produktive Nutzung mit echten Bewerberdaten. |

Die Versionierung enthält zunächst eine einzelne Fassung je Profil. Das Anlegen einer Folgerevision sowie das spätere Ergänzen oder Entfernen bereits gespeicherter Anforderungen fehlen noch. Der Name des vorhandenen Projektordners bleibt unverändert.

## Ausgeführte Prüfungen

19 Tests mit `.venv/bin/python -m unittest discover -s tests -v` bestanden, darunter Rollen, Abmeldung, Demo, getrennte Health-Aufrufe, Sitzungsprüfung und Datensparsamkeit im Anfrageprotokoll. Die Tests verwenden die ASGI-Schnittstelle direkt. Der Frontend-Build mit `npm run build` ist erfolgreich. Das Live-Dashboard wurde noch nicht im Browser gegen einen neu gestarteten Server geprüft.

## Nächster Schritt

Anfrageprotokoll und Stellenprofilverwaltung im Browser prüfen. OCR auf dem Mac prüfen. Für die spätere Verarbeitung eingehender Bewerbungen fehlen Upload, dauerhafte Quellenbezüge und der Abgleich mit eigenen Profilen.

## Stellenbeschreibungen

Regelbasierte Vorschläge mit Owner-Konfiguration und temporären Belegstellen, lokaler macOS-PDF-Helfer und Druckansicht für gespeicherte Stellenprofile. Kein Bewerbungsimport, keine freie KI-Auswertung. Der erzwungene OCR-Test lieferte in dieser Umgebung keinen Text; OCR, Druckdialog und Browserablauf auf dem Zielgerät noch prüfen. Windows-PDF-Import offen.
Zusatzprüfung: Text-PDF über die lokale ASGI-Schnittstelle mit vier erwarteten Begriffen erfolgreich. TypeScript und Vite-Build erfolgreich.

Geprüft mit temporärer Kontendatenbank: zwei Owner bleiben nach Erweiterung um ein Testkonto anmeldbar. Der separate C-Test prüft Kanten, flache Bildbereiche und Wertebegrenzung. Kein Nachweis einer verbesserten OCR-Qualität. Offene Betriebsfragen siehe [Rollen](docs/Rollen.md), Auswertungsgrenzen siehe [Abgleich](docs/Abgleich.md).
