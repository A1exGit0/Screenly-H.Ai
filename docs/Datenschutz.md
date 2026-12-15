# Datenschutz und Datenhaltung

## Lokales Portal

Die [Testläufe](Bewerbungsportal.md) erzeugen keinen Postfacheintrag. Der Gastposteingang enthält auch abgeleitete Bildausschnitte im Arbeitsspeicher. Nur fiktive Daten verwenden.

## Verarbeitung und Speicherorte

Die lokale Version soll Bewerbungsdokumente, extrahierte Angaben, Zuordnungen und erforderliche Bearbeitungsdaten auf dem Gerät verarbeiten. Welche Daten dauerhaft gespeichert werden, muss in der Anwendung erkennbar sein. Eine externe Verarbeitung ist nur über eine ausdrücklich konfigurierte und freigegebene Anbieteranbindung vorgesehen.

Für die lokale Speicherung wird SQLite geplant. Zugangsdaten werden getrennt von der fachlichen Datenbank gehalten. Dateizugriffe sind auf erforderliche Benutzerrechte zu beschränken; Verschlüsselung des Geräts und eine geeignete Sicherungsstrategie sind Bestandteil des Betriebskonzepts. SQLite allein liefert keine Verschlüsselung der gespeicherten Daten.

## Datenschutzmodul

Das Modul soll die folgenden Informationen verwalten beziehungsweise Funktionen anbieten:

| Inhalt | Zweck |
| --- | --- |
| Dateninventar | Übersicht über Datenarten, Speicherorte und Verarbeitungsvorgänge. |
| Verarbeitungsvorgaben | Versionierte Regeln, Zweck, zulässige Anbieter und verantwortliche Freigaben. |
| Aufbewahrung | Konfigurierbare Regeln sowie Hinweise auf anstehende Löschungen. |
| Auskunft und Export | Verständlicher Export der durch die Anwendung verwalteten personenbezogenen Daten. |
| Löschung | Kontrollierte Entfernung der betreffenden Daten aus aktiven Speicherorten, einschließlich zugehöriger Dokumente und Zwischenergebnisse, soweit vorhanden. |
| Nachvollziehbarkeit | Sparsame Protokollierung wichtiger Verarbeitungsschritte und Änderungen ohne unnötige personenbezogene Rohdaten. |

Aufbewahrungsfristen und organisatorische Vorgaben sind nicht pauschal vorgegeben. Der jeweilige Betreiber muss sie für seinen Anwendungsfall festlegen. Sicherungskopien und Wiederherstellung sind beim Löschkonzept ausdrücklich zu berücksichtigen.

## Datenminimierung bei KI-Aufrufen

Ein Modell erhält nur die für den konkreten Bearbeitungsschritt benötigten Angaben. Personenbezogene und insbesondere fachlich nicht erforderliche Angaben sind nach Möglichkeit vor dem Modellaufruf zu entfernen. Die Anwendung darf eine Bereinigung nicht als garantierte vollständige Anonymisierung darstellen. Bei freigegebenen externen Anbietern muss der tatsächliche Verarbeitungsort und die erlaubte Datenweitergabe berücksichtigt werden.

Die Software stellt technische Hilfsmittel bereit. Rechtliche Zulässigkeit, erforderliche Vereinbarungen mit Dienstleistern sowie betriebliche Vorgaben sind separat zu prüfen. Die Implementierung dieses Moduls begründet für sich allein keine nachgewiesene Datenschutzkonformität.
