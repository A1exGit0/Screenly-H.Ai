# Lokale Rollen und Testumgebung

## Implementierter Umfang

Eine Installation läuft pro lokalem Arbeitsbereich auf dem eigenen Rechner. Es gibt keinen gemeinsamen Cloud-Host, keinen Herstellerzugriff und keine Synchronisierung. Owner bezeichnet vorläufig den lokalen Betreiber, nicht den Softwareanbieter. „Kunde“ und „User“ sind vorerst dieselbe Rolle.

| Funktion | Gast (test) | Testkonto (tester) | User | Owner |
| --- | --- | --- | --- | --- |
| Gastbewerbung einreichen | ja | nein | nein | nein |
| Testlauf und Beispieldateien | nein | ja | nein | ja |
| Interne Profile pflegen | nein | nein | ja | ja |
| Portalstellen, OCR und Gastpostfach verwalten | nein | nein | nein | ja |
| Anfrageprotokoll | nein | nein | nein | ja |

Der Owner öffnet die Testumgebung über einen eigenen Reiter. Nur Gastbewerbungen erreichen den HR-Posteingang. Testläufe geben den Bericht direkt zurück. Die älteren Demo-Endpunkte sind nur für Testkonten und Owner verfügbar. Siehe [Bewerbungsportal](Bewerbungsportal.md).

Mehrere gleichberechtigte Owner sind möglich. Eine separate Admin-Rolle existiert nicht. Nur Owner ändern die globalen Extraktionsregeln. Owner und User können manuelle Kriterien und Vorschläge für einzelne Stellen bearbeiten. Die App vergibt keine Rollen aus Dokumenttext oder über den Browser.

## Lokale Einrichtung

Im Projektordner nach der Einrichtung auf dem Mac:

```bash
.venv/bin/python backend/app/accounts.py owner admin
.venv/bin/python backend/app/accounts.py owner zweite_admin
.venv/bin/python backend/app/accounts.py user team
.venv/bin/python backend/app/accounts.py tester probe
```

Nur benötigte Konten anlegen. Beim ersten Anlegen eines Testkontos in einer älteren Installation wird die Rollenbeschränkung der Kontentabelle in einer Transaktion erweitert. Server vorher stoppen und die lokale Kontendatei geschützt sichern. Passwort zweimal verdeckt eingeben (15–128 Zeichen). Keine Standardpasswörter. Die Namen sind Beispiele. Bestehende Konten werden nicht überschrieben. Die CLI ist dem vertrauenswürdigen Betriebssystembenutzer vorbehalten: Wer Projektdateien und Datenbank kontrolliert, kann auch Konten anlegen. Keine Trennung gegenüber Personen mit demselben Betriebssystemzugriff. Kein produktiver Mehrbenutzerbetrieb. Das Passwort wird mit individuellem Salt und scrypt abgeleitet. Kontodaten liegen separat in der lokalen .app-data/accounts.sqlite3. Das ist keine Datenbankverschlüsselung.

Nach Neustart unter http://127.0.0.1:8000/ anmelden. GET /api/v1/session gibt Rolle und CSRF-Token aus. POST /api/v1/login prüft Name und Passwort und wechselt die Sitzung, POST /api/v1/logout beendet sie. GET /api/v1/demo liefert ausschließlich die Beispiele. Das Backend prüft die Rolle für Profile und Protokoll. Browser-Tabs teilen die Sitzung; vor einem Benutzerwechsel alle anderen Tabs schließen. Bei acht fehlgeschlagenen Anmeldungen innerhalb einer Minute pausiert die Anmeldung installationsweit bis ältere Fehlversuche aus dem Zeitfenster fallen.

## Offene Entscheidungen und geplante Funktionen

- Vollständige Owner-Funktionen für Testuser allenfalls in einem getrennten Testbestand; keine Freigabe auf echte Daten. Umfang und Abgrenzung von Betreiber und Softwareanbieter noch zu bestätigen.
- Benutzerverwaltung in der Oberfläche, Kontosperren, Passwortwechsel und getrennte Datenbereiche je Nutzer fehlen. Eigene Installationen haben keine gemeinsame Rechteverwaltung.
- Zielplattformen Windows und macOS. Installation, signierte Updates mit lokaler Benachrichtigung und ausdrücklicher Freigabe externer Updateabfragen stehen aus. Kein Linux-Auslieferungsziel.
- Verschlüsselung der Datenbank, Dokumente und Backups sowie Wiederherstellung sind Anforderungen, nicht umgesetzt. Keine Wiedererkennung früherer Bewerber über Verfahren hinweg. Vorschlag: nur Einstellungen und bereinigte Vorlagen sichern, keine Bewerbungsinhalte oder Personenkennungen. Umfang und Löschkonzept vor Umsetzung klären.
- Quellcodezugriff und Lizenzierung bleiben getrennt. GitHub-Leserechte sind kein Kopierschutz. Keine Veröffentlichung ohne Freigabe.
- Vor echten Dokumenten: Import, isolierte Verarbeitung, belegbasierter Abgleich, Modellgrenzen und Überprüfung mit synthetischen Testfällen. Keine externen Zugriffe oder echten Bewerbungsdaten im Prototyp.
