# Architektur und Betriebsmodelle

## Grundentscheidung

Die erste Version wird als lokal installierbare Einzelplatzanwendung entwickelt. Eine Trennung in Frontend, Backend und Modellschnittstelle ist auch dann sinnvoll, wenn alle Komponenten auf demselben Rechner laufen. Sie ermöglicht getrennte Tests und einen späteren Wechsel des Modellanbieters, ohne die Oberfläche oder die Fachlogik neu zu entwickeln.

Geplant sind React und TypeScript für die Oberfläche, FastAPI und Python für das Backend sowie SQLite für lokale Daten. Ollama dient als erster lokaler Modellanbieter. Die Auswahl der konkreten Bibliotheksversionen erfolgt beim Aufbau der Entwicklungsumgebung.

## Architekturstil

Für die erste Version ist ein modularer Monolith mit einer nach innen gerichteten Abhängigkeitsstruktur vorgesehen. Das Backend bleibt eine gemeinsam startbare Anwendung mit fachlich getrennten Modulen. Adapter isolieren veränderliche technische Schnittstellen wie Datenhaltung, Dokumentenparser und Modellanbieter. Die Fachlogik bleibt unabhängig von FastAPI, SQLite und Ollama. Nicht jedes Modul benötigt dafür dieselbe Anzahl technischer Schichten.

Die vorgeschlagenen Entwurfsmuster, Modulgrenzen und Abhängigkeitsregeln sind in [Entwurfsmuster und Modulstruktur](Entwurfsmuster.md) beschrieben. Sie sind ein Implementierungsentwurf, keine bereits geprüfte Architektur.

## Visuelle Zielarchitektur

![Lokaler AI Workspace mit Frontend, Backend, Fachmodulen, technischen Adaptern und optionalem externen Modell](diagramme/Zielarchitektur.svg)

Die dargestellten Pfeile zeigen die Kommunikationswege zur Laufzeit. Die Fachlogik hängt im Quellcode nicht von den konkreten Adaptern ab; die entsprechenden Abhängigkeitsregeln sind in den Entwurfsmustern beschrieben. Externe Modellverbindungen sind nur über das Modell-Gateway und nach ausdrücklicher Freigabe vorgesehen. Die spätere Lizenzierung stellt keinen Online-Zwang dar.

## Kommunikation und Schnittstellen

| Verbindung | Vorgesehene Kommunikation |
| --- | --- |
| React ↔ FastAPI | Lokale REST-basierte HTTP-API mit JSON; Multipart für Dokumentimport. |
| API ↔ Anwendungsfälle ↔ Fachmodule | Direkte, typisierte Python-Schnittstellen im selben Backend-Prozess. |
| Datenzugriff ↔ SQLite | Repository-Adapter, parametrisierte SQL-Anweisungen und Transaktionen. |
| Dokumentenverarbeitung ↔ lokale Ablage | Kontrollierter Dateizugriff und Parseradapter. |
| Modell-Gateway ↔ Ollama | Lokale HTTP-/JSON-Schnittstelle über einen freigegebenen Modelladapter. |
| Modell-Gateway ↔ externe Anbieter | Nur explizit freigegebene HTTPS-Schnittstellen mit geprüfter Konfiguration. |
| Frontend ↔ laufender Analyseauftrag | Regelmäßige, begrenzte HTTP-Statusabfragen (Polling). |

Die geplanten API-Routen, Nachrichtenformate, Auftragszustände und Prüfungen sind in [Kommunikation und API-Schnittstellen](Schnittstellen.md) beschrieben. Es werden zunächst weder Message Broker noch gRPC, WebSockets oder zusätzliche Netzwerkdienste benötigt.

## Fachlicher Analyseablauf

![Dokumentenverarbeitung vom Import über optionalen KI-Vorschlag und Belegprüfung zur manuellen Überprüfung](diagramme/Analyseablauf.svg)

Die KI ist optional. Auch ein rein regelbasierter Analysepfad durchläuft die Belegprüfung. Bei einem Verarbeitungsfehler werden Ursache und unvollständiger Zustand kenntlich gemacht; ein lokaler Modellfehler führt nicht zu einer ungefragten externen Verbindung. Ergebnisse enthalten keine automatische Einstellungsentscheidung oder Bewerberrangfolge.

## Komponenten

| Komponente | Zuständigkeit |
| --- | --- |
| Oberfläche | Darstellung, Eingaben, Bedienung und Statusanzeigen. Keine Speicherung von Modellzugangsdaten. |
| Lokale API | Validierung, Sitzungsprüfung und fachliche Schnittstellen. |
| Dokumentenverarbeitung | Prüfung, Textextraktion und Zuordnung der Quellstellen. |
| Fachlogik | Vokabular, Anforderungen, Zuordnungen und Prüfung. |
| Modell-Gateway | Einheitliche Ausführung erlaubter Modellaufträge. |
| Modell-Router | Auswahl einer geeigneten freigegebenen Modellkonfiguration. |
| Datenzugriff | Speicherung, Wiederauffinden, Export und Löschung. |
| Datenschutzmodul | Verarbeitungsvorgaben, Datenübersicht und Löschregeln. |
| Lizenzierung (später) | Prüfung der vorgesehenen Nutzungslizenz, ohne Online-Zwang und getrennt von fachlichen Zugriffs- und Datenschutzregeln. |

Die Fachlogik soll nicht von einem konkreten Anbieterschema abhängig sein. Ein Adapter übersetzt die interne Anfrage in das jeweilige Modellformat und liefert eine normalisierte Antwort zurück. Fehler und Zeitüberschreitungen müssen an die aufrufende Komponente zurückgegeben werden.

## Betriebsmodelle

**Einzelplatz:** Alle benötigten Dienste verbleiben auf dem Gerät. Externe Modellaufrufe gehören nicht zum Standardbetrieb. Es ist kein öffentlich erreichbarer Server erforderlich; die laufenden Dienstkosten sollen null Euro betragen. Strom und bereits vorhandene Hardware fallen davon nicht unter diese Rechnung.

**Team:** Ein Unternehmen kann später eine zentrale Installation betreiben. In diesem Fall müssen Identitätsverwaltung, Rollen, Zugriffsprüfung, Datenisolierung und gemeinsame Ressourcenlimits ergänzt werden. SQLite wird nicht als Grundlage für eine unbeschränkt horizontal verteilte Mehrbenutzerinstallation vorausgesetzt.

**Gehosteter Betrieb:** Mehrere API-Instanzen, gesonderte Worker und zentral verwaltete Datenhaltung sind eine spätere Option. Für einen solchen Betrieb ist eine gesonderte Kosten-, Datenschutz- und Betriebskalkulation erforderlich.

## Container und Orchestrierung

Docker Compose ist eine mögliche reproduzierbare Entwicklungs- oder Serverumgebung. Die Einzelplatzversion soll für Endanwender nicht zwingend davon abhängen. Kubernetes ist erst bei einem konkreten Bedarf nach verteilter Orchestrierung, Ausfallsicherheit oder unternehmensseitigen Anforderungen zu bewerten. Eine Migration darf fachliche Prüfungen und Sicherheitsgrenzen nicht verändern.
