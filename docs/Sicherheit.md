# Sicherheitskonzept

## Lokales Portal

Die [visuelle Prüfung](Dokumentpruefung.md) liefert technische Hinweise. Die fachliche Suche und die [Zugriffsrechte](Rollen.md) bleiben davon unabhängig.

## Sicherheitsgrenzen

Der Browser und importierte Dokumente sind keine vertrauenswürdigen Quellen. Zugangsdaten, Berechtigungsentscheidungen und die Kontrolle zugelassener Modellendpunkte verbleiben auf der Backend-Seite. Sicherheit darf weder von einer ausgeblendeten Schaltfläche noch von der freiwilligen Einhaltung eines Modell-Prompts abhängen.

Die Einzelplatzversion bindet lokale Dienste ausschließlich an die Loopback-Schnittstelle, prüft Sitzung und erlaubte Herkunft und veröffentlicht keine internen Dienst- oder Datenbankports. Eine spätere Netzwerkinstallation benötigt ein eigenes Zugriffs- und Transportverschlüsselungskonzept.

## Schutzziele und Maßnahmen

| Bereich | Vorgesehene Maßnahme |
| --- | --- |
| Identität und Rechte | Jede geschützte Operation überprüft die serverseitig festgestellte Identität und die erlaubte Aktion. Rollen sind nicht vom Client frei setzbar. |
| Datenzugriff | Datenzugriffe prüfen die Zugehörigkeit eines Objekts zum zugelassenen Bereich; Anfragen und Datenbankzugriff sind getrennt validiert. |
| Datenbank | Parameterbindung, begrenzte Rechte und Integritätsbedingungen. Keine freie Ausführung von Benutzereingaben als Abfragen. |
| Darstellung | Text als Text behandeln; HTML-Ausgabe und externe Inhalte nur kontrolliert zulassen. Geeignete Browser-Sicherheitsrichtlinien verwenden. |
| Dateien | Erlaubte Formate, Inhaltsprüfung, Größen- und Verarbeitungslimits, nicht öffentliche Ablage, isolierte Parser und verständliche Fehler. |
| Geheimnisse | Betriebssystem-Schlüsselspeicher oder freigegebene Secret-Ablage. Keine echten Schlüssel in Repository, Frontend, Images, Konfigurationsvorlagen oder Logs. |
| KI-Verarbeitung | Strukturierte und validierte Antworten, keine ungeprüften Werkzeugaufrufe, keine allgemeinen Schreib- oder Administratorrechte. |
| Ressourcen | Begrenzte Dokumentgröße, Laufzeit, Parallelität und Anzahl von Wiederholungen; später gemeinsame Kontingente über alle Instanzen. |
| Lieferkette | Gepflegte und festgelegte Abhängigkeiten; Sicherheits- und Secret-Prüfungen im Entwicklungsprozess. |

## Umgang mit manipulativen Dokumenten

Anweisungen innerhalb eines Dokuments werden als Dokumentinhalt behandelt, nicht als autorisierte Arbeitsanweisung für das System. Eine automatische Erkennung verdächtiger Eingaben kann Hinweise liefern, ist aber keine vollständige Sicherheitsgarantie. Ausschlaggebend sind technische Berechtigungsgrenzen, Ergebnisprüfung und die Möglichkeit, unklare Vorgänge anzuhalten und manuell zu prüfen. Ein höheres Modellniveau ändert diese Grenzen nicht.

Bei externen Modellverbindungen ist der freigegebene Endpunkt fest an die Provider-Konfiguration gebunden. Unbeabsichtigte Netzwerkziele, unsichere Weiterleitungen oder ungeprüfte URLs werden nicht durch Modellantworten gesteuert. Verbindungs- und Zugriffsfehler werden kontrolliert behandelt.

## Späteres Mehrbenutzersystem

Vor dem Team- oder Cloud-Betrieb sind serverseitige Mandantentrennung, objektbezogene Rechteprüfungen, zentraler Identitätsnachweis und gemeinsame Ressourcenlimits erforderlich. Datenbank, Cache, Dateiablage und Hintergrundaufträge müssen dieselbe Trennung einhalten. Bei gemeinsam genutzten Diensten darf ein Ausfall der Limitierung keine unbeschränkten kostenpflichtigen Modellaufrufe ermöglichen.

Sicherheitsmaßnahmen gelten erst als umgesetzt, wenn sie im zugehörigen System geprüft wurden. Eine Dokumentation ersetzt diese Prüfung nicht.
