# Lokales Setup

Screenly-H.Ai ist ein Entwicklungsprototyp für die lokale Bewerbungsbearbeitung. Diese Anleitung richtet sich an Entwickler und Personen, die den aktuellen Stand mit fiktiven Daten ausprobieren möchten.

## 1. Voraussetzungen

- Git und Bash
- Python ab 3.11
- Node.js ab 22 einschließlich npm
- macOS mit Apple Command Line Tools für PDF-Import und OCR (`xcode-select --install`, falls noch nicht installiert)
- Internetzugang für den einmaligen Download der Python- und npm-Abhängigkeiten

Der vollständige PDF-Demoablauf ist derzeit für macOS vorgesehen. Eine Windows-Installation und der PDF-Import unter Windows sind noch nicht fertiggestellt. Linux ist kein geprüftes Auslieferungsziel.

## 2. Repository klonen und einrichten

```bash
git clone https://github.com/A1exGit0/Screenly-H.Ai.git
cd Screenly-H.Ai
bash scripts/setup-local.sh
```

Bei einem privaten Repository ist ein berechtigter GitHub-Zugang erforderlich. Das vorhandene Setup-Skript erstellt eine virtuelle Python-Umgebung, installiert die Backend-Abhängigkeiten, installiert die Frontend-Abhängigkeiten aus der Lockdatei und erstellt den Frontend-Build. Unter macOS wird zusätzlich der native PDF-Helfer gebaut und werden fiktive Test-PDFs erzeugt.

## 3. Lokales Owner-Konto anlegen

Einmalig im Projektordner:

```bash
.venv/bin/python backend/app/accounts.py owner demo-owner
```

Das Passwort (15–128 Zeichen) wird zweimal verdeckt abgefragt. Es gibt keine Standardzugangsdaten. Das Konto wird nur in der lokalen Kontendatenbank gespeichert. Bereits angelegte Konten müssen nicht erneut erstellt werden.

## 4. Anwendung starten

```bash
bash scripts/start-local.sh
```

Die Anwendung im Browser unter [http://127.0.0.1:8000](http://127.0.0.1:8000) öffnen. Über „HR-Anmeldung“ mit dem selbst angelegten Owner-Konto anmelden. Den Server mit Strg+C im Terminal beenden.

## 5. Funktionsumfang ausprobieren

- Ein Stellenprofil mit Anforderungen anlegen, bearbeiten und bestätigen.
- Als Owner die Testumgebung öffnen und die mitgelieferten fiktiven PDF-Beispiele prüfen (macOS).
- Abmelden, eine Portalstelle auswählen und eine fiktive Testbewerbung einreichen.
- Erneut als Owner anmelden und den Eintrag im Posteingang prüfen.

Weitere Informationen: [Bewerbungsportal](docs/Bewerbungsportal.md), [Rollen](docs/Rollen.md) und [Architektur](docs/Architektur.md).

## 6. Tests ausführen

Im Projektordner:

```bash
.venv/bin/python -m unittest discover -s tests -v
cd frontend
npm run build
```

## Hinweise zur Sicherheit und zum Betrieb

- Start und Datenhaltung erfolgen lokal; die Standardkonfiguration bindet den Server ausschließlich an die Loopback-Schnittstelle.
- Lokale Konten, Datenbanken, generierte PDFs und Abhängigkeiten bleiben außerhalb der Versionsverwaltung.
- Nur fiktive Bewerbungsdaten verwenden. Die Anwendung ist nicht für einen produktiven Mehrbenutzerbetrieb freigegeben.
- Bei Setup-Fehlern die oben genannten Laufzeitversionen, den Zugriff auf die Paketregistries und unter macOS die Apple Command Line Tools prüfen.
- KI-Modellanbindung und produktive Installation sind noch nicht vollständig implementiert.

Für den aktuellen Stand und bekannte Einschränkungen siehe [PROJECT_STATUS.md](PROJECT_STATUS.md).
