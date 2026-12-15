# Entwicklung, Tests und Betrieb

## Reihenfolge der Umsetzung

1. Projektgrundlage: Abhängigkeiten, lokale Startumgebung, Basisschnittstelle und einfache Oberfläche.
2. Dokumentenverarbeitung: Import, sichere Prüfung, Texte und nachvollziehbare Quellenbelege.
3. Fachlogik: Stellenanforderungen, Begriffsverwaltung und regelbasierte Verarbeitung.
4. Lokale Modellanbindung: Anbieter-Schnittstelle, Ollama-Adapter, Ergebnisprüfung und Fehlerbehandlung.
5. Modellsteuerung: Analysemodi, Ressourcenlimits und kontrolliertes Upscaling, Downscaling und Rerouting.
6. Datenschutz- und Konfigurationsfunktionen: Speicherung, Export, Löschung und Anpassung.
7. Zweiter Anbieter: geprüfte Unternehmensanbindung, geschützte Zugangsdaten und Datenflussregeln.
8. Installierbare Ausgabe und Gebrauchstauglichkeitsprüfung.

Diese Reihenfolge ist ein Arbeitsplan. Ein Schritt gilt nicht allein durch seine Aufnahme in die Dokumentation als abgeschlossen.

## Prüfungen

| Prüfbereich | Erwartung |
| --- | --- |
| Fachlogik | Eindeutige, mehrdeutige, verneinte und fehlende Angaben werden nachvollziehbar unterschieden. |
| API | Ungültige Eingaben und unzulässige Operationen werden kontrolliert abgewiesen. |
| Dokumente | Fehlerhafte oder nicht unterstützte Dateien verursachen weder ungeprüfte Verarbeitung noch unkontrollierten Ressourcenverbrauch. |
| Modelle | Ungültige Ausgaben, Zeitüberschreitungen und nicht verfügbare Modelle werden definiert behandelt. |
| Routing | Modellauswahl folgt der Konfiguration; ein lokaler Fehler führt nicht zu ungefragter externer Verarbeitung. |
| Datenschutz | Export und Löschung betreffen den vorgesehenen Datenumfang; Protokolle enthalten keine unnötigen Rohdaten. |
| Oberfläche | Hauptablauf, Tastaturbedienung, Zustände und Fehlermeldungen sind nachvollziehbar. |
| Sicherheitsgrenzen | Ungültige Berechtigungen bleiben auch bei UI- oder Modellfehlern unwirksam. |

Modelltests verwenden synthetische oder ausdrücklich freigegebene Dokumente. Testfälle, Resultate und bekannte Einschränkungen werden getrennt von Produktversprechen dokumentiert. Vor einer produktiven Veröffentlichung sind offene kritische Sicherheitsprobleme zu beheben.

## Versionsverwaltung und Betrieb

Quelltexte und auslieferbare Konfigurationsvorlagen werden versioniert. Lokale Daten, Zugangsdaten und generierte Dateien bleiben außerhalb des Repositorys. Ein externes Repository wird nicht automatisch angelegt oder veröffentlicht. Die spätere lokale Installation erhält Anleitungen für Einrichtung, Updates, Sicherung und Wiederherstellung.

Die erste Version verlangt weder einen öffentlichen Server noch ein kostenpflichtiges KI-Abonnement. Zusätzliche Infrastruktur wird erst nach einem nachgewiesenen Bedarf eingeplant.
