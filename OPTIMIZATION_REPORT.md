# xVAULT-Audit und Optimierung

Stand 12. Dezember 2026. Ausgangspunkt ist das offizielle Repository mit Nightly `2026.12.10.2` auf Commit `a307292de8aea5618f7e556312cbab8d29b8b3d2`. Der geprüfte Arbeitsstand liegt auf `codex/xvault-current-audit`. Die Kandidatenversion dient der lokalen Prüfung. Die Änderungen an `api/sync_v2.php` wirken erst nach einer gesonderten Bereitstellung des Sync-Backends.

## Ausgangsstand und Prüfumfang

Vor der Bearbeitung war der offizielle Git-Arbeitsbaum sauber. Das Git-Archiv `xvault-official-a307292-backup.zip` sichert alle 555 versionierten Dateien einschließlich der Repository- und Paketdateien. ZIP-Integrität und SHA-256 wurden geprüft. Die Prüfsumme lautet `cf9cbfa46e3d2599ac85b49ac01fcadc9b7523c004cb7511241e581c939b6496`. Lokale Benutzerprofile, Schlüssel, Logs und andere ignorierte Betriebsdaten gehören nicht in die Quellsicherung.

| Bereich | Geprüfte Struktur und Schnittstellen |
|---|---|
| Kodi und Bedienung | `addon.xml`, `default.py`, `service.py`, Einstellungen, dynamische Routen, Modulinstallation, Player- und Monitor-Callbacks, JSON-RPC, Window Properties und Menüeinträge |
| Medien und Quellen | TMDb und Indexer, Provider und Scraper, Timeouts und Resolver, Quellen- und HTTP-Cache, Abbrüche, Sprache, Quellenidentität, Wiederaufnahme und externe Download-Handler |
| Benutzerprofil und Dienste | SQLite, lokale Profile und Verlauf, Favoriten-XML, Sync-Outbox und Konflikte, PHP-API, Support und Statistik, Datenbankmigrationen und Integrationsgrenzen |
| LiveTV und Radio | Kataloge, EPG, Logoauflösung, Favoriten, Senderansichten, Einstellungen und Visuals, getrennte native Pakete für Windows und Android |
| Distribution | Paketfilter, signiertes Manifest, Repository-Index, bestehende Paketdateien, getrennte Kanal-Feeds, GitHub Pages, Versionshinweise und Veröffentlichungsprüfungen |

## Befunde und Änderungen

| Bereich | Befund und Korrektur |
|---|---|
| Quellensuche und Player | Hintergrundabfragen konnten nach Ablauf oder Abbruch noch Ergebnisse verändern. Die Suchliste übernimmt abgeschlossene Ergebnisse direkt aus den Futures. Suchabbruch und abgelaufene Anbieter sind getrennt. Die Auswahl übernimmt die Ziel-URL aus einem akzeptierten Resolver-Ergebnis. KinoX prüft seine Domain erst bei einer eigenen Suche und verwendet bei einer erfolgreichen Neuprüfung die aktualisierte Adresse. |
| Direkte Downloads | Teilantworten konnten fälschlich als vollständig gelten oder bei ignoriertem Range-Header an vorhandene Daten angehängt werden. Downloads schreiben in einen separaten Zielentwurf, prüfen Bytebereich, Repräsentation und volle Länge und ersetzen erst die geprüfte Zieldatei. Antworten und Dateien werden geschlossen. |
| HTTP und Download-Manager | Anfragen verwendeten einen globalen Socket-Timeout und konnten einen veralteten Cookie-Speicher weiterverwenden. Timeouts gehören jetzt zur Anfrage. Cookie- und Cache-Dateien werden atomar eingesetzt, HTTP-Antworten geschlossen. pyLoad verarbeitet die korrekten Python-3-Datentypen. JDownloader-Aufrufe haben eigene Timeouts. |
| Sync | Ein lokal vorbereiteter erster Abgleich konnte nach einem HTTP-Fehler als abgeschlossen gelten. Die erste Übernahme wird erst mit dem gespeicherten Server-Snapshot abgeschlossen. Verbindungsfehler in „Mein xVAULT“ lassen die Quelle mit lokalem Fortschritt öffnen. Eine SQL-Abfrage genügt für den Status aller Geräte. |
| Wiedergabestand und Datenintegrität | SQL-Parameter erhalten die Zuordnung für Titel mit Anführungszeichen. Gleichnamige Medien mit widersprüchlichen IMDb-/TMDb-IDs behalten getrennte Wiedergabestände. Eindeutige Altbestände ohne IDs behalten ihren Schlüssel und gewinnen die passenden IDs. Atomare JSON- und Favoriten-Schreibvorgänge erhalten die vorige Datei bei einem Fehler. |
| Listen und Serien-Radar | Der Fortschrittsindex wird einmal pro unverändertem Profilstand gelesen. „Mein xVAULT“ lädt Verlauf und Sichtbarkeitsdaten für ganze Listen und vermeidet doppelte Cache-Schreibvorgänge. Eine zwischenzeitlich entfernte Vormerkung wird durch einen laufenden Check nicht wieder eingetragen. |
| Kodi-Dienst und LiveTV | Der Dienst prüft bis zu sechs Provider gleichzeitig und liest unveränderte Prüfeinstellungen aus demselben XML-Bestand. Kurzzeitige HTTP-Fehler führen nicht zu einer Sperre. LiveTV liest EPG komprimiert und schrittweise, prüft Favoriten jeweils einmal pro Liste und bündelt die Logoauflösung. Genre-Ausschlüsse gelten pro Eintrag. |
| Metadaten | Der Such-Fallback ohne Jahr konnte den bereits gewählten Treffer verwerfen. Er liefert den Treffer jetzt unter Beibehaltung von Detailmodus, Seite und Genre. Titelvarianten und Mitwirkende werden als Daten ausgewertet. Fehlende optionale Länderdaten führen nicht zum Verlust des Eintrags. |
| Update und Paketierung | Ein Fehler vor der Vorbereitung konnte die prozessinterne Update-Sperre stehen lassen. Jede Fehlerstrecke gibt sie frei. Der Installer entpackt und hasht in demselben Durchlauf und behält die Prüfung der signierten Referenz und der Zieldateien bei. Fehlerhafte lokale Statusdaten werden neu aufgebaut. Der Paketfilter überspringt fremde Unterordner frühzeitig und schließt diesen Auditbericht aus. |

Entfernt wurden die inaktive `script.module.pydevd`-Deklaration und deren Installationsausnahme, die doppelte `_addon_enabled`-Definition in LiveTV, `sources.getTitle`, private ungenutzte Hilfen und Felder sowie auskommentierter Metadaten- und Debugcode. Es wurden keine vorhandenen Dateien oder aktiven Laufzeitabhängigkeiten gelöscht. Dynamisch verwendete Provider, öffentliche Parameter, Kodi-Routen, Datenbankschemata, Add-on-IDs, Updatekanäle und frühere Pakete wurden bei der Bereinigung berücksichtigt. Vulture-Treffer bei Callback- und Kompatibilitätsparametern wurden nicht als Nachweis für eine Entfernung gewertet.

## Gemessener Vergleich

Getestet wurde mit Windows und Python 3.14. Reproduzierbare lokale Fixtures und getrennte Tracemalloc-Läufe begrenzen die Aussage auf den jeweiligen Pfad. Tracemalloc misst Python-Allokationen und keinen vollständigen Prozessspeicher. Die Messdaten und Skripte liegen im Audit-Ordner neben der Arbeitskopie.

| Szenario | Vorher | Nachher |
|---|---:|---:|
| EPG, 72.000 gzip-Programme, Median aus fünf Läufen | 4.868 ms | 1.065 ms |
| EPG, mediane CPU-Zeit | 3.047 ms | 672 ms |
| EPG, Python-Spitzenspeicher | 26,45 MiB | 5,65 MiB |
| Einstellungsdatei bei 100 identischen Zugriffen geparst | 100-mal | 1-mal |
| Synthetische Suche, 25 Antworten bei je 20 ms, Median aus fünf Läufen | 1.003 ms | 82 ms |
| Simulierter 24-MiB-Download, Python-Spitzenspeicher | 6.292.079 B | 1.049.944 B |
| Wiedergabestände, 50 Listeneinträge und 2.000 Verlaufszeilen, Median aus sieben Läufen | 1.352 ms | 47 ms |
| Derselbe Listenpfad, Prozess-CPU und Dateiöffnungen | 1.156 ms / 50 | 47 ms / 1 |
| Derselbe Listenpfad, Python-Spitzenspeicher | 6.555.053 B | 7.477.719 B |
| Signiertes Nightly-Paket lokal vorbereiten, Python-Spitzenspeicher | 11,90 MiB | 1,48 MiB |
| SQL-Anweisungen zum Status von fünf Geräten, aus dem Abfragepfad ermittelt | 6 | 1 |
| Laufzeitquellen, Python-Zeilen und Bytes mit LF | 41.385 / 1.613.206 B | 41.317 / 1.608.874 B |

Die Wiedergabepositionen und EPG-Ergebnisse stimmten in den Vergleichen überein. Für die schnellere Listenansicht bleibt nach dem Zeichnen ein Index von rund 3,42 MB in diesem Python-Interpreter. Der Update-Zeitvergleich und die Zeiten kurzer Kodi-Menüaufrufe schwankten während der übrigen Tests. Für Kaltstart, Produktivnetz, Dauerlast und den Gesamtverbrauch auf Fire TV wird daraus kein prozentualer Gewinn abgeleitet.

## Validierung

Im finalen Lauf bestanden 441 von 442 automatisierten Tests. Der einzige übersprungene Test benötigt MariaDB/MySQL für echte Zeilensperren. Die vier Testprotokolle `final-tests-0.txt` bis `final-tests-3.txt` liegen im Audit-Ordner neben der Arbeitskopie. Der erste Vergleich am kanonischen Ausgangsordner konnte vier Paketprüfungen wegen verweigertem Lesezugriff auf dortige ZIP-Dateien nicht ausführen. In der isolierten Arbeitskopie bestanden diese Prüfungen. Der lokale Testtreiber lässt temporäre Testverzeichnisse die Rechte des Arbeitsordners erben, damit die Sandbox mit Python 3.14 darauf zugreifen kann.

Das portable Windows-Kodi 22.0-RC1 öffnete 14 Verzeichnisrouten mit lokalen Sender- und Programmdaten. Je zwei Favoritenaktionen für LiveTV und LiveTV lite liefen erfolgreich. Eine lokale MP4-Datei startete über xVAULTs regulären `playItem`-Pfad und spielte messbar weiter. Aus diesen Läufen stammen `kodi-candidate.json` und `kodi-candidate-functional.json`. Die geprüften Routen und der erfolgreiche Wiedergabetest erzeugten keine Python-Ausnahmen. Die native C++-Visualisierung wurde aus den unveränderten Quellen für Windows x86-64, Android ARMv7 und Android AArch64 neu gebaut. Paket- und Manifestprüfungen bestanden. Der Audiotest für sieben Presets und 18 Tonfälle lief unter Windows und direkt auf Fire TV ARMv7.

Alle 211 Python-Dateien erfüllen die Grammatik von Python 3.8 und wurden unter Python 3.14 kompiliert. 21 XML- und 43 JSON-Dateien sowie vier PHP-Dateien bestanden die jeweilige Syntaxprüfung. Der isolierte Paketaufbau mit einem temporären Testschlüssel prüfte 193 ZIP-Einträge auf CRC, signierte Dateiliste und SHA-256. Der Build verwendet denselben Paketcode und eine für diesen Test flüchtige Vertrauensreferenz. Die öffentliche Paketkette und ihr Schlüssel gehören nicht zu diesem Kandidaten.

## Grenzen und verbleibende Punkte

- Produktive Hoster, Online-EPG und aktuelle Lieferbarkeit der Kodi-Abhängigkeiten hängen von externen Diensten ab. Der isolierte Kodi-Lauf verwendet lokale Testdaten. Reale Transfers mit SMB und den Download-Konten sowie Live-Sync gegen MariaDB und Statistik gegen Supabase benötigen einen eigenen Diensttest.
- CoreELEC, LibreELEC, Android ARM64, andere Kodi-Versionen und alternative Skins wurden in diesem Audit nicht als laufende Kodi-Systeme geprüft. Der Fire-TV-Test deckt die native Audioanalyse ab. Die vollständige Wiedergabe- und Oberflächenabnahme auf diesem Gerät steht noch aus.
- Altdaten ohne stabile IDs können bei gleichnamigen Serien in titelbasierten Staffelabfragen mehrdeutig bleiben. Die vorhandenen Dateiformate und Schlüssel bleiben lesbar. Einige gemeinsame Cache-Metadaten können bei gleichzeitigen Kodi-Interpretern noch von einem späteren Writer ersetzt werden. Die atomaren Schreibpfade schützen vor beschädigten oder halb geschriebenen Dateien.
- Die Legacy-TLS- und DNS-Kompatibilität von Providern wurde beibehalten. Die Zugangskonfiguration optionaler Drittanbieter und die Kompatibilität der Transportschichten sollten vor einer Härtung mit den jeweiligen Diensten separat geprüft werden.

## Änderungspakete

- Kodi-Dienst und LiveTV: `service.py`, `resources/lib/linear_tv*.py`, `resources/lib/indexers/listings.py` und zugehörige Tests.
- Quelle und Transport: `resources/lib/sources.py`, `radar_probe.py`, `requestHandler.py`, `downloader.py`, vier externe Handler, `sites/kinox.py` und ihre Regressionstests.
- Daten, Profil und Sync: `api/sync_v2.php`, `resources/lib/personal.py`, `playback_state.py`, `playcountDB.py`, vier Module unter `resources/lib/sync/` sowie Sync-, Profil- und Wiedergabetests.
- Distribution und Metadaten: `addon.xml`, `DEPENDENCIES.md`, `resources/lib/dependencies.py`, `log_utils.py`, `distribution.py`, `updater.py`, `tmdb.py`, `tools/build_kodi_zip.py` und die zugehörigen Tests.
