# Fachliches Datenmodell und Belegführung

Status: Teilimplementierung 0.1. Stellenprofile und Anforderungen werden bereits lokal in SQLite gespeichert; die übrigen Datenobjekte und die Belegführung sind noch Entwürfe. Siehe [Projektstatus](../PROJECT_STATUS.md).

## Grundsätze

- Ein Dokumentbeleg ist von der daraus abgeleiteten fachlichen Interpretation zu unterscheiden.
- Jede Analyse bezieht sich auf eine bestätigte Fassung des Stellenprofils. Änderungen an Anforderungen oder Regeln überschreiben frühere Ergebnisse nicht unbemerkt.
- Eine fehlende Information gilt nicht als Gegenbeleg. Keine automatische Rangfolge, Punktzahl oder Einstellungsentscheidung.
- Nur erforderliche personenbezogene Daten speichern. Keine echten Bewerberunterlagen als Entwicklungs- oder Testdaten verwenden.

## Datenobjekte

| Objekt | Vorgesehene Felder und Beziehungen |
| --- | --- |
| Stellenprofil | ID, Bezeichnung, Version, Bearbeitungszustand |
| Stellenanforderung | ID, Profilversion, fachlicher Begriff, Beschreibung, überprüfbare Ausprägung, Bestätigungszustand |
| Bewerbung | ID, Bezug zum Stellenprofil, erforderliche Bearbeitungsdaten |
| Dokument | ID, Bewerbungsbezug, zulässiger Dateityp, lokaler Speicherverweis, Dokumentversion, Verarbeitungszustand |
| Quellenbeleg | ID, Dokumentversion, Seite (falls vorhanden), Textposition im extrahierten Text, kurzer Originalauszug |
| Extrahierte Angabe | ID, Bewerbung, fachlicher Begriff, Originalbezeichnung, Kontext, gegebenenfalls Zeitraum oder Ausprägung, Belegverweise |
| Analyseauftrag | ID, Bewerbungs- und Profilversion, Regelwerksversion, Verarbeitungsmodus, Anbieter/Modell falls verwendet, Ergebniszustand |
| Fachliche Zuordnung | ID, Analyseauftrag, Anforderung, Angaben und Belegverweise, Belegstatus, Begründung, offene Frage falls erforderlich |
| Manuelle Prüfung | ID, Zuordnung, Prüfzeitpunkt, zugehörige Bearbeiterkennung soweit erforderlich, alter und neuer Zustand, Korrekturgrund |

Technische Felder und Beziehungen werden bei der Umsetzung präzisiert. Fehlende Angaben werden nicht durch erfundene Werte ersetzt. Stabile interne Kennungen trennen fachliche Objekte von anpassbaren Anzeigenamen.

## Belegstatus pro Anforderung

| Status | Bedingung |
| --- | --- |
| Belegt | Eine überprüfbare Quelle stützt die konkrete Anforderung. |
| Teilweise belegt | Eine überprüfbare Quelle stützt einen Teil, nicht aber alle definierten Aspekte der Anforderung. |
| Nicht nachgewiesen | In den erfolgreich verarbeiteten Unterlagen wurde kein ausreichender Beleg gefunden. |
| Unklar | Eine mehrdeutige Angabe oder eingeschränkte Dokumentenverarbeitung lässt keine verlässliche Einordnung zu. |
| Widersprüchlich | Eine nachvollziehbare Quelle enthält einen ausdrücklichen Gegenbeleg oder relevante Quellen widersprechen sich. |

Der Belegstatus ist getrennt vom Bearbeitungszustand (z. B. ungeprüft, bestätigt, korrigiert). Nicht verarbeitete oder abgebrochene Dokumente werden als unvollständig gekennzeichnet und führen nicht zu einer abschließenden Aussage über fehlende Nachweise. Eine Zuordnung darf ohne Beleg keine positive oder negative Tatsachenbehauptung enthalten.

## Beispiel mit synthetischen Angaben

Anforderung: SQL-Kenntnisse einschließlich komplexer Abfragen. Dokumentauszug: „Entwicklung einer PostgreSQL-Datenbank für ein internes Inventarsystem; einfache SQL-Abfragen erstellt“. Die Angabe wird mit einem Quellenbeleg gespeichert. Die ausdrücklich genannten einfachen SQL-Abfragen stützen eine teilweise belegte Zuordnung, nicht die Behauptung, komplexe Abfragen seien nachgewiesen. Eine offene Frage betrifft die konkrete Abfrageerfahrung. Die Nennung von PostgreSQL allein wäre dafür kein ausreichender Nachweis.

## Validierung, Korrektur und Datenhaltung

- Belegverweise müssen zur Bewerbung und Dokumentversion gehören. Originalauszüge und Positionen werden gegen den extrahierten Dokumenttext geprüft; OCR- oder Parserunsicherheiten werden kenntlich gemacht.
- Modellantworten liefern Vorschläge, keine unmittelbar autorisierten Datenbankoperationen. Das Backend prüft die erlaubten Felder und den fachlichen Zustand.
- Manuelle Korrekturen bleiben von Modellvorschlägen unterscheidbar. Sie erzeugen keine ungeprüften allgemeinen Begriffsregeln.
- Quellen, Zwischenergebnisse, Korrekturen und Export gehören zum Dateninventar. Die Löschung eines Bewerbungsvorgangs berücksichtigt die zugehörigen Objekte und die vorgesehenen Aufbewahrungsregeln einschließlich Sicherungskopien.
- Für die erste Einzelplatzversion genügt SQLite mit Fremdschlüsseln, Integritätsbedingungen und Transaktionen. Dokumente liegen außerhalb öffentlich erreichbarer Ablagen. Ein aufwendiger Versionsdienst wird zunächst nicht benötigt.

## Abnahmetests (geplant)

- Eindeutige, teilweise belegte, fehlende, verneinte und mehrdeutige Angaben werden unterschieden.
- Ungültige Belegpositionen, fremde Dokumentverweise und erfundene Zitate werden abgelehnt.
- Abbruch oder Extraktionsfehler erzeugt keine als vollständig gekennzeichnete Analyse.
- Korrekturen und unterschiedliche Profilversionen bleiben nachvollziehbar.
- Export und Löschung erfassen den vorgesehenen Umfang, ohne Bewerberdaten in Diagnoseprotokollen zu hinterlassen.
