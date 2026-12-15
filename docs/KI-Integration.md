# KI-Anbindung und Modellsteuerung

## Anbieter

Die Anwendung benötigt eine einheitliche interne Schnittstelle für unterschiedliche Modelle. Sie soll mit regelbasierter Verarbeitung auch dann nutzbar bleiben, wenn keine KI eingerichtet ist. Der erste KI-Adapter ist für ein lokal ausgeführtes Modell vorgesehen. Weitere Adapter können die freigegebene API eines Unternehmens anbinden, soweit deren Funktionen und Authentifizierung unterstützt werden.

Die Anbieter-Konfiguration besteht mindestens aus Verarbeitungsort, Modellkennung, freigegebenem Endpunkt, unterstützten Fähigkeiten und Verweis auf die geschützte Zugangsdatenablage. Ein Verbindungstest verwendet ausschließlich synthetische Daten. Nicht jeder Anbieter kann seine Fähigkeiten vollständig selbst ausweisen; nicht bestätigte Eigenschaften werden als unbekannt behandelt.

## Analyseverfahren

1. Das Dokument wird in einen überprüfbaren Text mit Quellstellen überführt.
2. Regelbasierte Verfahren erkennen eindeutige Angaben beziehungsweise liefern Hinweise auf mögliche Fachbegriffe.
3. Ein Modell kann fehlende strukturierte Angaben oder semantische Zusammenhänge ermitteln.
4. Die Antwort wird auf erlaubte Felder, Datentypen, Quellenbelege und fachliche Konsistenz geprüft.
5. Ergebnisse werden dem Anwender zusammen mit offenen Fragen und Unsicherheiten vorgelegt.

## Adaptive Modellsteuerung

Der Router entscheidet anhand der Aufgabenart, Dokumentgröße, Modellfähigkeiten, verfügbaren Ressourcen und überprüfbaren Qualität bisheriger Ergebnisse. Ein Modellwechsel darf niemals von einer vermeintlichen Qualität oder Eignung des Bewerbers abhängen.

| Modus | Verhalten |
| --- | --- |
| Schnell | Regelbasierte oder kleine verfügbare Modellkonfiguration. |
| Automatisch | Auswahl anhand des Auftrags; bei unzureichendem Ergebnis maximal kontrollierte Eskalation auf ein geeignetes, freigegebenes Modell. |
| Vertieft | Stärkeres verfügbares Modell und anschließende zusätzliche Prüfung, sofern Ressourcen und Datenverarbeitungsregeln dies zulassen. |

Ein Wechsel zu einem weniger ressourcenintensiven Modell bezeichnet Downscaling. Ein Wechsel zu einem leistungsfähigeren Modell bezeichnet Upscaling. Rerouting bezeichnet einen Wechsel auf einen anderen zulässigen Ausführungspfad, beispielsweise nach einem Verbindungsfehler. In jedem Fall bleiben die Sicherheits- und Datenschutzvorgaben bestehen. Die Anwendung begrenzt Wiederholungen, Laufzeiten und Ressourcenverbrauch und kennzeichnet Abbrüche oder unvollständige Ergebnisse.

Kein Modell und kein Analysemodus darf wegen eines Fehlers ungefragt einen externen Anbieter aufrufen. Bei widersprüchlichen oder unbelegten Angaben ist das Ergebnis zur manuellen Prüfung vorzulegen.

## Protokollierung und Prüfung

Für einen Analyseauftrag sollen Verarbeitungsmodus, tatsächlicher Anbieter, Modellkennung, Wechselgrund, Ergebnisstatus und Version des Regelwerks nachvollziehbar sein. Rohtexte und Zugangsdaten gehören nicht in das allgemeine Diagnoseprotokoll. Die Eignung eines Modells wird anhand definierter Testfälle überprüft, nicht allein aus Selbstauskünften des Modells abgeleitet.
