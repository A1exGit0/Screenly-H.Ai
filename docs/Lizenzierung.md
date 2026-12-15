# Lizenzierung und Bereitstellung

Status: Architekturvorschlag, noch nicht implementiert oder rechtlich geprüft. Das Dokument führt keine Lizenzbedingungen ein.

## Ziel und Grenzen

Die Software soll lokal und ohne kostenpflichtigen Lizenzserver nutzbar bleiben. Der Anbieter soll spätere Nutzungs- und Integrationsrechte durch Lizenzen festlegen können. Der Zugang zur installierbaren Anwendung ist vom Zugang zum Entwicklungsrepository zu trennen.

Ein Lizenzmechanismus verhindert keine unabhängige Nachentwicklung einer Idee und garantiert keinen Schutz gegen Manipulation lokaler Programmkomponenten. Bei ausgeliefertem Quellcode kann eine Lizenzprüfung grundsätzlich verändert werden. Auch paketierte oder kompilierte Programme sind analysierbar.

## Bereitstellungsmodell

- Entwicklungsquellcode zunächst nicht öffentlich bereitstellen. Repository-Zugriff nur separat und ausdrücklich freigeben.
- Kunden erhalten eine installierbare Programmausgabe, nicht automatisch die Entwicklungsumgebung oder das Repository. Lizenz- und Hinweispflichten verwendeter Drittkomponenten sind zu berücksichtigen.
- Konfigurationsmöglichkeiten für Name, Logo, Begriffe und Modellanbindung werden als dokumentierte Schnittstellen angeboten. Sie setzen keinen Zugriff auf den eigentlichen Quellcode voraus.
- Eine Unternehmensintegration oder Weiterverteilung ist später separat zu vereinbaren. Der genaue Lizenzumfang bleibt offen.

## Technischer Entwurf einer Offline-Lizenz

Ein eigenständiges Backend-Modul `licensing` prüft digital signierte Lizenzdateien, beispielsweise mit Ed25519 über eine gepflegte Kryptografiebibliothek. Der private Signaturschlüssel bleibt außerhalb von Repository, Auslieferung, Browser-Bundle, Protokollen und Kundensystemen. Der öffentliche Prüfschlüssel darf ausgeliefert werden.

Die Lizenz kann später eine Lizenzkennung, Version des Lizenzformats, erlaubte Produktfunktionen und gegebenenfalls Laufzeit sowie Lizenznehmer enthalten. Geschäftsmodell, Gerätebindung und Laufzeit sind noch nicht beschlossen. Eine Nutzungsfreigabe benötigt keine Bewerbungsdaten und keine ungefragte Netzwerkverbindung.

Prüfungen erfolgen serverseitig an den relevanten fachlichen Schnittstellen. Lizenzberechtigungen ersetzen weder Zugriffsrechte noch Datenschutz- oder Sicherheitskontrollen. Nicht gültige oder abgelaufene Lizenzen werden verständlich angezeigt; bestehende Daten bleiben für zulässige Auskunft, Export und Löschung zugänglich. Ein dauerhaft offline arbeitendes Verfahren erlaubt keine sofortige zentrale Sperrung bereits ausgestellter Lizenzen.

## Umsetzungsumfang

In der ersten Entwicklungsphase wird nur die spätere Modulgrenze berücksichtigt. Schlüsselmaterial, externe Dienste, Telemetrie, Hardware-Fingerprints und zahlungspflichtige Komponenten werden nicht eingerichtet. Ein produktiver Lizenzmechanismus wird erst nach Entscheidung über das Geschäftsmodell und Prüfung der Nutzungsrechte umgesetzt.

Geplante Prüfungen: gültige und ungültige Signatur, veränderte Lizenzdaten, unbekanntes Format, fehlende oder abgelaufene Lizenz, Offlinebetrieb und sicherer Zugriff auf gespeicherte Daten bei Lizenzproblemen.
