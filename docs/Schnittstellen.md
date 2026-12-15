# Kommunikation und API-Schnittstellen

Status: Teilimplementierung 0.1. Die Stellenprofilrouten, die lokale Sitzung und der Health-Endpunkt sind implementiert und durch ASGI-Tests geprüft. Bewerbungs-, Dokumenten-, Analyse- und Ergebnisrouten bleiben Entwürfe. Der [Projektstatus](../PROJECT_STATUS.md) dokumentiert den geprüften Umfang.

## Lokale HTTP-API

Die ausgelieferte Einzelplatzanwendung soll Oberfläche und API möglichst unter derselben lokalen Herkunft bereitstellen. API-Routen erhalten den Präfix `/api/v1`. Die lokale Bindung, Sitzungsprüfung und erlaubten Herkünfte folgen dem [Sicherheitskonzept](Sicherheit.md). Eine getrennte Entwicklungsoberfläche erhält bei Bedarf eine ausdrücklich begrenzte Herkunftsfreigabe. Der konkrete Port wird bei Einrichtung der Entwicklungsumgebung festgelegt.

JSON-Nachrichten verwenden definierte Ein- und Ausgabeschemata. Dokumente werden als Multipart-Dateiupload übertragen, nicht als JSON-kodierter Dokumentinhalt. Das Backend prüft Dateiformat, Größe, Objektzugehörigkeit, Zugriffsrechte, erlaubte Zustandsübergänge und Belegverweise. Modellspezifische Zugangsdaten und intern verwendete Dateipfade werden nicht an das Frontend ausgegeben.

## Erste API-Routen

| Methode und Route (relativ zu `/api/v1`) | Zweck |
| --- | --- |
| `GET /health` | Erreichbarkeit; keine Geheimnisse oder internen Diagnoseinformationen. |
| `GET /session` | Lokale Browsersitzung mit CSRF-Token initialisieren. |
| `POST /job-profiles` | Stellenprofil anlegen. |
| `GET /job-profiles` | Vorhandene Profile abrufen. |
| `GET /job-profiles/{id}` | Profil mit Anforderungen abrufen. |
| `PATCH /job-profiles/{id}` | Titel eines Entwurfs bearbeiten; bestätigte Fassungen sind unveränderlich. |
| `PATCH /job-profiles/{id}/requirements/{requirement_id}` | Bestehende Anforderung im Entwurf bearbeiten; die bisherige Bestätigung wird zurückgesetzt. |
| `POST /job-profiles/{id}/requirements/{requirement_id}/confirm` | Einzelne Anforderung bestätigen. |
| `POST /job-profiles/{id}/confirm` | Eine definierte Profilfassung nach fachlicher Prüfung bestätigen. |
| `POST /applications` | Bewerbung zu einem Stellenprofil anlegen. |
| `POST /applications/{id}/documents` | Dokument prüfen und importieren; weitere Verarbeitung als Auftrag. |
| `POST /applications/{id}/analyses` | Analyseauftrag für eine bestätigte Profilfassung anlegen. |
| `GET /analyses/{id}` | Auftragszustand und Bearbeitungsphase abrufen. |
| `POST /analyses/{id}/cancel` | Abbruch anfordern; serverseitig kontrollierter Übergang. |
| `GET /analyses/{id}/results` | Fachliche Zuordnungen mit Belegverweisen und Vollständigkeitskennzeichen abrufen. |
| `GET /documents/{id}/evidence/{evidence_id}` | Autorisierten Quellenbeleg aus der zugehörigen Dokumentversion abrufen. |
| `POST /analyses/{id}/reviews` | Manuelle Prüfung oder Korrektur eines Ergebnisses nachvollziehbar speichern. |

Export, Löschung, Begriffsverwaltung und Modellkonfiguration erhalten eigene fachliche Routen bei ihrer Umsetzung. Die genannten Schnittstellen sind kein abgeschlossener API-Katalog. Schreiboperationen sollen bei Wiederholung nach einer unterbrochenen Verbindung keine ungewollten Doppelaufträge erzeugen; dafür sind geeignete Auftragskennungen oder Idempotenzregeln vorzusehen.

## Analysen als begrenzte Aufträge

Eine Analyse wird getrennt von der ursprünglichen HTTP-Anfrage ausgeführt. Die API antwortet nach erfolgreichem Anlegen mit HTTP 202 und einer Auftragskennung. Der lokale Backend-Prozess führt zunächst eine begrenzte Anzahl Aufträge aus. Es ist kein separater Message Broker erforderlich. Der Auftragszustand wird lokal gespeichert; nach einem Prozessabbruch werden nicht beendete Aufträge nicht als vollständig ausgegeben. Ein Wiederanlauf muss kontrolliert erfolgen.

```mermaid
sequenceDiagram
    participant UI as Frontend
    participant API as FastAPI
    participant Core as Anwendungsfall
    participant DB as Repository
    participant KI as Modell-Gateway
    UI->>API: Analyse anfordern
    API->>Core: Validierten Auftrag übergeben
    Core->>DB: Auftrag speichern
    API-->>UI: 202 mit Auftrags-ID
    Core->>Core: Dokument und Regeln verarbeiten
    opt Freigegebener Modellvorschlag erforderlich
        Core->>KI: Begrenzter Modellauftrag
        KI-->>Core: Normalisierte Antwort oder Fehler
    end
    Core->>Core: Belege und Zuordnungen prüfen
    Core->>DB: Ergebnis und Zustand speichern
    UI->>API: Status abfragen
    API-->>UI: Zustand
    UI->>API: Ergebnisse abrufen
    API-->>UI: Zuordnungen und Belegverweise
```

Ein Auftragszustand ist getrennt von der fachlichen Belegbewertung und der manuellen Prüfung. Vorgesehene Auftragszustände sind `queued`, `running`, `cancel_requested`, `cancelled`, `completed`, `failed`, `interrupted`. Zustandsübergänge werden zentral validiert; konkurrierende Abbruch- und Abschlussoperationen müssen konsistent behandelt werden. Fehlerhafte, abgebrochene oder unterbrochene Aufträge liefern keine als vollständig markierten Ergebnisse. Fortschritt wird anhand real erreichter Bearbeitungsschritte angegeben, nicht durch erfundene Prozentwerte.

Das Frontend fragt laufende Aufträge in begrenzten Abständen ab (zunächst konfigurierbar, beispielsweise alle zwei Sekunden). Polling endet beim Verlassen der Ansicht oder einem Endzustand. Längere Parser- oder Modellaufrufe sollen keine offene Datenbanktransaktion blockieren. Timeout, Abbruch, Ressourcenlimits und der Umgang mit unvollständigen Resultaten werden im Backend umgesetzt.

## Beispiel einer Statusantwort (synthetische Daten)

```json
{
  "analysis_id": "analysis-example-01",
  "status": "running",
  "phase": "evidence_validation",
  "complete": false
}
```

Fachliche Ergebnisse enthalten die jeweilige Anforderungskennung, den definierten Belegstatus, überprüfbare Belegreferenzen, Begründung und gegebenenfalls offene Fragen. Das [fachliche Datenmodell](Datenmodell.md) definiert die Bedeutung dieser Angaben. Es werden keine Einstellungsentscheidungen oder Bewerber-Scores ausgegeben.

## Interne Kommunikation und Modelladapter

- Anwendungsfälle verwenden kleine typisierte Python-Schnittstellen; interne Fachmodule kommunizieren nicht unnötig über HTTP mit sich selbst.
- SQLite wird ausschließlich über serverseitige Persistenzadapter angesprochen. Zusammengehörige Änderungen werden transaktional gespeichert.
- Der Modell-Gateway ist der vorgesehene einzige fachliche Ausführungspfad zu Modellanbietern. Er prüft Anbieterfreigabe, Datenumfang, Laufzeit und Ressourcenlimits; Adapter übersetzen Anfragen und normalisieren Antworten. Modellantworten führen nicht unmittelbar Datenbank- oder Dateischreiboperationen aus.
- Ollama wird optional über den erlaubten lokalen Endpunkt angesprochen. Unternehmensanbieter benötigen ausdrückliche Konfiguration und Freigabe; ein lokaler Modellfehler führt nicht zu einer ungefragten externen Verbindung.

## Fehlervertrag und geplante Prüfungen

Fehlerantworten erhalten eine maschinenlesbare Fehlerkennung und verständliche Meldung ohne Geheimnisse, personenbezogene Rohdaten oder interne Stacktraces. Vorgesehen sind unter anderem HTTP 401/403 für fehlende Freigaben, 404 für nicht verfügbare Ressourcen, 409 für unzulässige Zustandsübergänge, 413 für zu große Uploads und 422 für ungültige fachliche Eingaben.

Geplante Integrationstests prüfen die erlaubten und abgewiesenen Aufrufe, JSON-Schemata, Uploadlimits, Objektzugehörigkeit, Abbruch und Wiederanlauf, doppelte Auftragsanfragen, Vollständigkeitskennzeichnung sowie das Ausbleiben ungefragter externer Verbindungen. Diese Prüfungen können erst nach Implementierung der API ausgeführt werden.

## Lokales Anfrageprotokoll

`GET /api/v1/traffic` benötigt eine lokale Sitzung. Die Antwort enthält Start- und Abfragezeit, den Gesamtzähler ohne Dashboard-Abrufe sowie getrennte Listen für Anwendungs- und Dashboard-Aufrufe. Jeder erfasste HTTP-Aufruf erhält die Antwortheader `X-Request-ID` und `X-Request-Time` (Startzeit in UTC). Die Dauer misst die serverseitige Verarbeitung bis zum Ende des Aufrufs, nicht die Ladezeit des Browsers.

Nur Methode, Routenvorlage bzw. Sammelbezeichnung, ID, Zeitpunkt, Status, Fehlerkennzeichen und Dauer bleiben im flüchtigen Protokoll. Keine konkreten Objekt-IDs, Abfrageparameter, IP-Adressen, Nachrichteninhalte oder Sitzungsdaten. Keine dauerhafte Revisionshistorie. Nur die Owner-Rolle darf das Protokoll lesen. Profile erfordern Owner oder User. Siehe [Sitzung, Anmeldung, Abmeldung und Demo](Rollen.md).

## Stellenbeschreibung: regelbasierte Vorschläge

Owner und User lesen mit GET /api/v1/extraction-rules die installationsweiten Regeln und die Verfügbarkeit des PDF-Helfers. Nur Owner dürfen per PUT die Funktion aktivieren oder deaktivieren und 1–30 eindeutige Fachbegriffe festlegen (normal / focus). Die lokalen Regeln liegen in SQLite. Keine freien Prompts, keine Bewertung von Personen. Die Priorität ist als „Schwerpunkt:“ im übernommenen Anforderungstext sichtbar, nicht als numerisches Gewicht.

POST /api/v1/extract/text nimmt JSON mit dem Feld text entgegen. POST /api/v1/extract/pdf nimmt abweichend vom Bewerbungsimport eine einzelne PDF direkt als application/pdf entgegen. Beide benötigen Anmeldung und CSRF-Freigabe. Die Endpunkte erzeugen ausschließlich eine Vorschau. Originaldatei und Text werden nicht in der Datenbank gespeichert. Bei manueller Übernahme werden nur die ausgewählten Begriffe in den bearbeitbaren Entwurf kopiert; Seitenverweise bleiben in der Vorschau.

macOS: scripts/build-pdf.sh erzeugt einen lokalen PDFKit-/Vision-Helfer. Maximal 5 MB, 12 Seiten, 40.000 Zeichen, 45 Sekunden und ein paralleler Parseraufruf. Seiten ohne Textschicht lösen OCR aus, force_ocr=true fordert die Erkennung für alle Seiten an. Eigener Prozess, keine vollständige Betriebssystem-Sandbox. Die Textschicht kann von sichtbaren Inhalten abweichen. Nur synthetische Testunterlagen verwenden. Windows-Adapter fehlt.

Pro Begriff wird die erste passende Zeile angezeigt. Die Prüfung vergleicht wörtliche Begriffe und überspringt erkannte Anweisungen oder Verneinungen mit Hinweis. Das Verfahren ist nicht semantisch, kann Treffer übersehen oder falsch markieren. Dokumente werden nie als ausführbare Befehle oder Modellanweisungen verwendet. Ein späterer Modellpfad muss eigenständig geprüft werden.

## Bewerbungen

[Portal-API und getrennte Testläufe](Bewerbungsportal.md) · [Rollen](Rollen.md)
