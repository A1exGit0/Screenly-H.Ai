# Entwurfsmuster und Modulstruktur

Status: Architekturentwurf mit erster Teilimplementierung 0.1. Die Stellenprofil-Fachlogik, der Repository-Adapter und die lokale API sind implementiert; die übrigen Modulgrenzen und Architekturprüfungen bleiben geplant. Siehe [Projektstatus](../PROJECT_STATUS.md).

## Architekturstil: Modularer Monolith mit Ports und Adaptern

Das Backend bildet eine gemeinsam gestartete und ausgelieferte Anwendung. Fachlich getrennte Module kommunizieren über definierte Schnittstellen, nicht über die Interna anderer Module. Die hexagonale Architektur (Ports und Adapter) wird gezielt dort angewendet, wo technische Abhängigkeiten ausgetauscht werden sollen. Einzelne einfache Funktionen benötigen keine zusätzlichen Abstraktionsschichten.

```mermaid
flowchart TD
    UI[React-Oberfläche] --> API[Lokale FastAPI-Schnittstelle]
    API --> UC[Anwendungsfälle]
    UC --> DOM[Fachlogik]
    UC --> PORT[Definierte Ports]
    ADAPTER[Technische Adapter] --> PORT
    ADAPTER --> DB[SQLite und Dateiablage]
    ADAPTER --> MODEL[Lokales Modell]
    ADAPTER --> PARSER[Dokumentenparser]
```

Die Pfeile innerhalb des Backends beschreiben insbesondere Quellcode-Abhängigkeiten; die Anwendungsfälle verwenden zur Laufzeit die beim Start eingesetzten Adapter. FastAPI, SQLite und Modellschnittstellen werden nicht in die Fachlogik importiert. Die Zusammensetzung konkreter Komponenten erfolgt an einer zentralen Stelle beim Anwendungsstart (Composition Root). Der Diagrammzweig zum lokalen Modell steht für eine optionale Anbindung, nicht für eine erforderliche Internetverbindung.

## Vorgesehene fachliche Grenzen

| Modul | Verantwortlichkeit |
| --- | --- |
| `core` | Startkonfiguration, minimale gemeinsame technische Grundlagen; keine beliebige Sammelstelle für Fachlogik. |
| `documents` | Dokumentimport, Extraktion, Quellpositionen, Dokumentversionen. |
| `models` | Modell-Gateway, Anbieteradapter, zugelassene Modellstrategien und Ressourcenlimits. |
| `modules/recruiting` | Stellenprofile, Begriffsverzeichnis, fachliche Zuordnungen, offene Fragen und manuelle Prüfungen. |
| `privacy` | Verarbeitungsvorgaben und Koordination von Datenübersicht, Export und Löschung über die beteiligten Module. |
| `licensing` | Spätere Lizenzprüfung; keine kryptografischen Signaturschlüssel in der Auslieferung, kein Zugriff auf Bewerbungsinhalte. |

Fachlich gemeinsam benötigte Datentypen erhalten erst dann einen gemeinsamen Platz, wenn tatsächlich mehrere Module sie verwenden. Die jeweiligen Module bleiben für ihre Daten und Regeln verantwortlich. Die API greift nicht direkt auf Tabellen zu; Modelle erhalten keine Datenbank- oder allgemeinen Schreibrechte. Modulgrenzen allein ersetzen keine serverseitigen Sicherheitsprüfungen.

## Entwurfsmuster und konkrete Nutzung

| Muster | Einsatz | Zeitpunkt und Grenze |
| --- | --- | --- |
| Ports und Adapter (Hexagonal) | Modellanbieter, Parser und Persistenz über schmale Schnittstellen | Ab MVP; keine abstrakte Schnittstelle für jede Klasse. |
| Dependency Injection | Konkrete Adapter und Konfiguration beim Start einsetzen | Ab MVP; zunächst über Konstruktoren/Funktionsparameter, ohne zusätzliches DI-Framework. |
| Use Case / Application Service | Dokument importieren, Anforderungen bestätigen, Analyse anstoßen, Ergebnisse korrigieren | Ab MVP; API behandelt Transport, Use Cases orchestrieren, Fachlogik entscheidet. |
| Repository | Persistenz fachlicher Objekte hinter schmaler Schnittstelle verbergen | Mit erster lokaler Persistenz; keine universellen CRUD-Repositories oder Datenbankabstraktion ohne Bedarf. |
| Unit of Work / Transaktion | Zusammengehörige fachliche Speicheränderungen atomar ausführen | Bei mehreren zusammenhängenden Schreiboperationen; SQLite-Transaktionen reichen zunächst aus. |
| Pipeline | Import, Extraktion, regelbasierte Verarbeitung, optionaler Modellvorschlag, Belegprüfung, Speicherung | Ab MVP; klare Fehler- und Abbruchzustände, kein allgemeiner Workflow-Editor. |
| Strategy | Schnelle, automatische und vertiefte Verarbeitung unter denselben Vorgaben | Sobald mehrere Pfade tatsächlich vorliegen. Die Strategie darf keine Datenfreigabe erteilen. |
| Explizite Zustandsmaschine | Bearbeitung und Analyse mit erlaubten Zustandsübergängen | Ab MVP; einfache definierte Übergänge, keine separate Workflow-Engine. |
| DTO / Mapper | Strukturierte API- und Modellantworten von fachlichen Objekten trennen | Ab MVP; Inhalte und Belege validieren; eigenständige Modelle nur an tatsächlichen Grenzen. |

Die gemeinsame Modellfreigabe gilt vor jeder Anbieterausführung, unabhängig von der gewählten Strategie. Ein fehlgeschlagenes lokales Modell löst keinen ungefragten externen Modellaufruf aus. Lizenzprüfungen werden später an relevanten Anwendungsfällen vorgenommen und bleiben unabhängig von Berechtigungs- und Datenschutzregeln.

## Zielstruktur im lokalen Projekt

```text
backend/
  app/
    main.py                 # Anwendungsstart und Composition Root
    api/                    # HTTP-Schnittstellen und Transportmodelle
    core/                   # Minimale gemeinsame Grundlagen
    documents/              # Dokumentenbezogene Fach- und Anwendungslogik
    models/                 # Modell-Gateway und Anbieterports
    modules/
      recruiting/           # Recruiting-Fachlogik und Anwendungsfälle
    privacy/                # Datenverarbeitungsvorgaben
    licensing/              # Später, bei konkreter Umsetzung
    infrastructure/         # Konkrete Datenbank-, Parser- und Modelladapter
frontend/
  src/
    app/                    # Navigation und Anwendungsrahmen
    features/               # Stellenprofile, Dokumente, Ergebnisse, Einstellungen
    shared/                 # Tatsächlich gemeinsam genutzte UI und API-Client
tests/
  unit/                     # Unabhängige Fachlogik und Zustände
  integration/              # Datenbank, Parser, API und Modelladapter
  e2e/                      # Fachliche Hauptabläufe über die Oberfläche
```

Dies ist eine Zielrichtung, keine Vorgabe, sämtliche leeren Verzeichnisse sofort anzulegen. Die ersten Anwendungsfälle bestimmen die benötigten Dateien und Schnittstellen. Bei einem wachsenden Modul können Fachlogik, Anwendungsfälle und Ports innerhalb des Moduls weiter strukturiert werden.

## Architekturprüfungen (geplant)

- Fachliche Belegregeln funktionieren ohne Datenbank, HTTP-Server oder KI.
- Austauschbare Adapter erfüllen gemeinsame Schnittstellen- und Fehlerprüfungen; Tests verwenden synthetische Dokumente und bei Bedarf lokale Testadapter.
- Analysen werden bei fehlerhafter oder unvollständiger Verarbeitung nicht als abgeschlossen ausgegeben. Unzulässige Zustandsübergänge und ungültige Belege werden abgewiesen.
- Modellausfälle dürfen keine unerlaubten externen Verbindungen auslösen.
- Konsistenz bei zusammengehörigen Schreiboperationen, Korrekturen und Löschvorgängen wird geprüft.
- Abhängigkeiten in der Fachlogik bleiben frei von konkreten HTTP-, Datenbank- und KI-Anbieterbibliotheken; eine automatisierte Importregel kann ergänzt werden, sobald die Struktur besteht.

## Bewusst zurückgestellt

Microservices, Event-Sourcing, CQRS mit getrennten Datenspeichern, Message Broker, Kubernetes, ein generisches Plugin-Framework und eine universelle Workflow-Engine werden nicht für das MVP vorausgesetzt. Ein Wechsel des Architekturstils folgt erst aus konkreten Betriebsanforderungen, nicht allein aus möglichem zukünftigen Wachstum.
