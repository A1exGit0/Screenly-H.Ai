# Lokales Bewerbungsportal

## Bedienung und Rollen

Die Startseite enthält drei Stellen einschließlich IT-Werkstudent. Nur Gäste reichen Bewerbungen ein. Der Browser überträgt Stellen-ID, Version und ein bis drei PDFs ohne Dateinamen an die lokale API. Der Server vergibt intern eine zufällige Bewerbungs-ID. HR sieht die ersten zwölf Zeichen. Namen im PDF bleiben im ausgelesenen Text sichtbar. Nur der Owner öffnet das Gastpostfach. Er sieht die extrahierten Seiten, die Suchergebnisse und gegebenenfalls einen Bildausschnitt. Originaldateien werden nicht gespeichert.

Testkonten und Owner können in der Testumgebung die drei synthetischen PDFs aus backend/samples abrufen und eigene Testläufe durchführen. Der Bericht wird direkt zurückgegeben und weder ins Gastpostfach noch in SQLite geschrieben. Beim Verlassen der Ansicht entfällt er. [Kontrastvergleich und Vorführung](Dokumentpruefung.md)

Unter „Stellen & Kriterien“ kann der Owner eine neue Teststelle anlegen oder ein internes Profil kopieren. Dabei werden alle Anforderungen in die Beschreibung übernommen und kurze Anforderungen bis 120 Zeichen zusätzlich als Suchbegriffe vorgeschlagen. Vor dem Speichern auf vertrauliche Inhalte prüfen. Gespeicherte Testbeschreibungen sind sofort für lokale Gäste sichtbar. Die Kopie bleibt vom Ursprungsprofil unabhängig.

„Aus Beschreibung ableiten“ ergänzt Treffer aus dem globalen Begriffskatalog. Schwerpunkte werden als Muss vorgeschlagen. Der Owner kann unter „Stellenprofile“ beim Anlegen eines Profils die Extraktion konfigurieren. Im Portal lassen sich bis zu 30 Kriterien mit jeweils fünf Synonymen pflegen. Die Deaktivierung eines Begriffs schließt ihn aus dem nächsten Suchlauf aus. Die Priorität entscheidet weder über eine Rangfolge noch über eine Absage.

## Abgleich und Korrektur

Die Suche normalisiert Unicode, ignoriert Großschreibung und sucht ganze Begriffe in einzelnen Textzeilen aller Dokumente. Je Begriff zeigt sie die erste Fundstelle und gegebenenfalls die erste Zeile mit einer Verneinung separat. Der Ausschnitt stammt aus dem normalisierten Text. Die Quellenangabe bezieht sich auf die Zeilen der Extraktion. Bei mehrspaltigen PDFs kann die Reihenfolge abweichen. Eine Verneinung kann sich auf ein anderes Wort derselben Zeile beziehen. Formulierungen über Zeilengrenzen können fehlen. Verdächtige Anweisungszeilen werden nach einem begrenzten Muster übersprungen. Es wird kein Sprachmodell aufgerufen.

Ein Ergebnis enthält die beim Prüfen verwendete Stellenfassung. „Erneut screenen“ und das Speichern einer Seitenkorrektur ersetzen das Ergebnis anhand der aktuellen Kriterien. Der ursprünglich extrahierte Text bleibt zum Vergleich erhalten. Frühere Prüfergebnisse und Korrekturschritte werden nicht archiviert.

## Daten und API

Alle Pfade beziehen sich auf /api/v1/portal. Die bestehende Sitzungsprüfung gilt auch für Gäste. Schreibzugriffe erfordern die lokale Herkunft und das CSRF-Token.

| Aufruf | Wirkung |
| --- | --- |
| GET auf dem Basispfad | Aktuelle Ausschreibungen, Kriterien nur für Owner |
| PUT auf dem Basispfad | Owner speichert eine neue Version. Veraltete Fassungen ergeben HTTP 409. |
| POST /apply | JSON mit Stellen-ID, Version und Base64-PDFs ohne Namensfeld, nur für Gäste |
| POST /trial | Testlauf mit zusätzlichem Feld `name` für die Testbezeichnung für Testkonto oder Owner, direkte Antwort |
| GET /samples/{sample} | Geschützte Beispiele technik, vertrieb und kontrast |
| PUT /ocr | Owner stellt mode auf auto, off oder ocr für neue Gastbewerbungen und Testläufe |
| GET /inbox und GET /inbox/{id} | Übersicht und einzelne Prüfung für Owner |
| POST /inbox/{id} | JSON null für neue Prüfung oder index, text und revision für eine Korrektur |
| DELETE /inbox/{id} und POST /clear-inbox | Einzelne oder alle Gastbewerbungen entfernen |

Die SQLite-Dateien unter .app-data sind von Git ausgeschlossen. accounts.sqlite3 enthält Konten, screenly.sqlite3 interne Profile und Extraktionsregeln, portal.sqlite3 die Fassungen der Teststellen. Ein Reset verändert diese Dateien nicht. Die Anwendung legt eingereichte PDFs nicht als Dateien ab. Bewerbungs-ID, extrahierte Texte, Kontrastausschnitte und Ergebnisse von maximal 30 Bewerbungen bleiben pro Serverprozess im RAM. Nach 24 Stunden werden abgelaufene Einträge beim nächsten Postfachzugriff oder Einreichen entfernt. Beim Serverstopp entfällt der gesamte Posteingang. Bereits geöffnete Ansichten und vom Nutzer heruntergeladene Dateien werden dadurch nicht entfernt.

## Grenzen und Betrieb

Nur lokal mit einem Serverprozess und fiktiven, vertrauenswürdigen Testdokumenten verwenden. Der macOS-Helfer verarbeitet maximal 12 Seiten und 40.000 Zeichen je PDF, insgesamt sind 5 MB Upload zulässig. Formatmarker und PDFKit prüfen den Inhalt. Verschlüsselte oder unlesbare Dokumente führen zum Abbruch der gesamten Bewerbung. Ein separater Prozess liest über Standardeingabe, mit CPU-Limit und 45 Sekunden Zeitlimit je Datei. Es gibt keine vollständige Betriebssystem-Sandbox und keinen Malware-Scanner.

Für Seiten ohne Textschicht versucht der Helfer Apple Vision nach Skalierung und Schärfung. OCR und sehr kurze Texte werden zur Sichtprüfung markiert. Es gibt keine gemessene Erkennungsqualität. Der erzwungene Scan-Test schlug in der Prüfumgebung fehl. Für reproduzierbare Tests die verlinkten Text-PDFs nutzen.

Firma, lokales Logo und Grundfarben werden zentral in frontend/src/brand.ts vor dem Frontend-Build eingestellt. Eine produktive Bewerberablage, Verschlüsselung, Windows-PDF-Verarbeitung und Betrieb als öffentliches Portal sind nicht eingerichtet.
