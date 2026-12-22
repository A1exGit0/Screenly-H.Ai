# Screenly-H.Ai

Screenly-H.Ai ist als lokal installierbare Anwendung zur Verarbeitung von Dokumenten und zur Unterstützung fachlicher Arbeitsabläufe vorgesehen. Der erste Anwendungsfall des AI Workspace Core ist die Bewerbungsbearbeitung: Stellenanforderungen erfassen, Lebensläufe strukturiert auswerten, Angaben belegen und offene Fragen für die weitere Bearbeitung festhalten.

Die Anwendung soll auch ohne externen KI-Dienst nutzbar sein. Unternehmen können bei Bedarf ein vorhandenes Modell anbinden. Die Entscheidung darüber, wo Daten verarbeitet werden, bleibt beim Anwender beziehungsweise beim Betreiber der Anwendung.

## Entwicklungsstand

Das [lokale Bewerbungsportal](docs/Bewerbungsportal.md) ergänzt die Stellenprofilverwaltung. Nur fiktive Daten verwenden. Für PDF-Import ist der macOS-Helfer erforderlich. [Projektstatus](PROJECT_STATUS.md)

## Installation und lokales Setup

Für einen neuen Rechner: [SETUP.md – Schritt-für-Schritt-Anleitung](SETUP.md) mit Voraussetzungen, Installation, lokalem Owner-Konto, Start und Tests.

## In zwei Minuten ausprobieren

1. Nach einem Update auf macOS mit `bash scripts/build-pdf.sh` den Helfer neu bauen. Im Ordner frontend `npm run build` ausführen und den Server aus dem Projektordner mit `bash scripts/start-local.sh` neu starten.
2. Über „HR-Anmeldung“ als Owner anmelden und „Testumgebung“ wählen. „Backend Developer“ öffnen und „Kontrastbeispiel prüfen“ anklicken. [Ablauf und Grenzen](docs/Dokumentpruefung.md) · [Offline-Demo](docs/Kontrastdemo.html)
3. In der Testumgebung können Owner und Testkonto auch eigene fiktive PDFs direkt prüfen. Die Berichte bleiben vom Posteingang getrennt.
4. Für den Gastablauf abmelden, eine Stelle wählen und ein fiktives PDF einreichen. Als Owner im Posteingang öffnen und die Fundstellen prüfen.

**Eigene Stelle** – Im Bewerbungsportal als Owner eine neue Stelle erstellen oder ein vorhandenes Profil als Vorlage kopieren. Über „Stellenprofile“ können Owner und User weiterhin interne Entwürfe anlegen und Anforderungen bestätigen. Ein Beispiel für den Listenmodus:

```text
Muss:
- Firmenkunden im B2B-Vertrieb gewinnen
- Angebote eigenständig erstellen
Kann:
- Kontakte im CRM pflegen
```

„Kriterien direkt aus der Stellenbeschreibung“ aktivieren, Vorschläge prüfen, auswählen und in den Entwurf übernehmen. Alternativ sucht der Standardmodus nach den lokal konfigurierten Begriffen. Die fertigen Kriterien werden pro Profil gespeichert und einzeln bestätigt. Der Schwerpunkt ist ein Hinweis für die Prüfung und kein Ausschlussgrund.

Für Testbewerbungen ist kein Konto erforderlich. Die endgültige Prüfung bleibt bei HR.

[Konten und Rechte](docs/Rollen.md) · [Abgleich, Kategorien und Grenzen](docs/Abgleich.md) · [Design anpassen](docs/Benutzeroberflaeche.md)

## Anfragen live verfolgen

Nach dem Build den laufenden Server mit Strg+C beenden und mit `bash scripts/start-local.sh` neu starten. Unter http://127.0.0.1:8000 als Owner anmelden und oben „Anfrageprotokoll“ wählen. In einem zweiten Tab http://127.0.0.1:8000/api/v1/health zweimal laden und nach „health“ filtern. Die zwei Einträge erhalten verschiedene IDs. Die Ansicht aktualisiert sich alle drei Sekunden und lässt sich pausieren.

Das Protokoll erfasst beim Backend angekommene HTTP-Aufrufe, keine reinen Browseraktionen oder Verbindungsfehler vor Erreichen der App. Pro Prozess bleiben die letzten 2.000 App-Aufrufe und separat 100 Dashboard-Abrufe im Arbeitsspeicher. Ein Neustart löscht sie. Der Zeitfilter ist auf diesen Bestand begrenzt. Es gibt keine Übermittlung an einen Analysedienst.

## Aufbau des Projekts

| Verzeichnis | Inhalt |
| --- | --- |
| `frontend/` | Benutzeroberfläche und Kommunikation mit der lokalen API |
| `backend/` | Fachlogik, Dokumentenverarbeitung, Modellanbindung und Datenzugriff |
| `config/` | Auslieferbare Voreinstellungen ohne Zugangsdaten |
| `scripts/` | Einrichtung, Start, Prüfungen und später die Paketierung |
| `tests/` | Automatisierte Fach-, Integrations- und Sicherheitsprüfungen |
| `docs/` | Anforderungen, technische Entscheidungen und Betriebshinweise |

## Dokumentation

- [Produktanforderungen und Abgrenzung](docs/Anforderungen.md)
- [Architektur und Betriebsmodelle](docs/Architektur.md)
- [Entwurfsmuster und Modulstruktur (Entwurf)](docs/Entwurfsmuster.md)
- [Kommunikation und API-Schnittstellen (Entwurf)](docs/Schnittstellen.md)
- [KI-Anbindung und Modellsteuerung](docs/KI-Integration.md)
- [Fachbegriffe und Kategorisierung](docs/Fachbegriffe.md)
- [Fachliches Datenmodell und Belegführung (Entwurf)](docs/Datenmodell.md)
- [Lizenzierung und Bereitstellung (Entwurf)](docs/Lizenzierung.md)
- [Sicherheit](docs/Sicherheit.md)
- [Datenschutz und Datenhaltung](docs/Datenschutz.md)
- [Bedienung und Anpassbarkeit](docs/Benutzeroberflaeche.md)
- [Entwicklung, Prüfung und Betrieb](docs/Entwicklung.md)

## Entwicklung

Die Quelltexte werden gemeinsam in einem lokalen Projektverzeichnis gepflegt. Es kann mit VS Code, PyCharm oder einem anderen Editor geöffnet werden. Für die spätere Installation soll der Anwender weder eine Entwicklungsumgebung noch Kenntnisse über Python oder Node.js benötigen.

Die Test-PDFs werden unter macOS beim Einrichten aus den fiktiven Daten in `scripts/build-samples.swift` erzeugt. Die PDF-Funktionen benötigen die Apple Command Line Tools.

### Lokaler Entwicklungsstart

Im geklonten Projektordner mit Python 3.11 oder neuer und Node.js 22 oder neuer ausführen.

```bash
bash scripts/setup-local.sh
bash scripts/start-local.sh
```

Anschließend `http://127.0.0.1:8000` im Browser öffnen. Die API bindet standardmäßig ausschließlich an diesen lokalen Host. Ohne gebautes Frontend zeigt sie dort einen klaren Hinweissatz statt der React-Oberfläche. Führen Sie die installationsbezogenen Befehle in einer Umgebung mit erlaubtem Zugriff auf die Paketregistries aus. Bereits vorhandene Entwicklungsabhängigkeiten genügen für die Backend-Tests ohne zusätzliche Installationen.

Backend-Tests (aus dem Projektordner):

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Bei einer vorhandenen Python-Umgebung mit FastAPI, Pydantic und Uvicorn kann die virtuelle Umgebung für eine lokale Vorabprüfung durch `python3` ersetzt werden. Die reguläre Auslieferung benötigt später eine festgelegte, gepflegte Abhängigkeitsauflösung und eine geprüfte Installationsroutine. Dieses Repository enthält derzeit keine produktionsreife Installation.

## Stellenbeschreibung und PDF

Nach Anmeldung: Neues Stellenprofil → Aus Stellenbeschreibung übernehmen. Als Owner unter „Extraktion konfigurieren“ pro Zeile einen Begriff angeben und speichern. Testtext: „Erfahrung im B2B-Vertrieb und mit CRM.“ Vorschläge auswählen, in den Entwurf übernehmen und einzeln prüfen. Im gespeicherten Profil „Profil drucken / als PDF sichern“ wählen und im Druckdialog PDF auswählen.

Der lokale PDF-Helfer wird auf macOS mit den Apple-Entwicklerwerkzeugen über `bash scripts/build-pdf.sh` gebaut. Bei OCR-Fehlern Text manuell einfügen. Details und Grenzen: [Schnittstellen](docs/Schnittstellen.md).
