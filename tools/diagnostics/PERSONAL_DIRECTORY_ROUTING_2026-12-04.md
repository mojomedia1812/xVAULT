# Falscher Wiedergabefehler beim Öffnen der Quellenliste

## Supportpaket

Untersucht: `8a107560-45c8-42c3-b176-b1316f0d3f20_20261204_183504.zip`.
Windows/Kodi 21.3, originales xVAULT Nightly 2026.12.03.2.
Das Paket wurde ausschließlich als Diagnosedaten gelesen.

16 Playlist-Fehler betreffen `action=personalPlay`:

- Stargate Universe S01E05: zehn Einträge.
- The Big Bang Theory S00E01: fünf Einträge.
- The Handmaid's Tale S05E10: ein Eintrag.

Zum Beispiel sind um 16:11:47 bereits 14 Quellen gespeichert, um 16:11:48
meldet Kodi den personalPlay-Eintrag als nicht abspielbar. Wiederholungen um
16:12 verwenden dieselben 14 Quellen aus dem Cache. Um 16:41 und 16:42 ist
auch der Big-Bang-Eintrag mit einer gespeicherten Quelle betroffen. Ein späterer
`playItem`-Aufruf startet die ausgewählte Quelle. Das belegt einen Fehler beim
Übergang zur Quellenliste, unabhängig von zusätzlich protokollierten einzelnen
Hosterfehlern (unter anderem HTTP 522, gelöschter Doodstream-Link).

## Ursache und Änderung

`personal.add` markierte `personalPlay` als `IsPlayable=true`. Kodi startet
damit einen Auflösungsvorgang für ein Video. Die Standardaktion kann aber
zunächst eine Quellenliste per Container.Update öffnen, ohne einen Videostream
an diesen Auflösungsvorgang zurückzugeben. Kodi meldet deshalb
`Playlist Player: skipping unplayable item`, während die Liste trotzdem erscheint.

Wie bei normalen Suchtreffern und Collections wird `personalPlay` nicht mehr
als sofort abspielbar markiert. Tatsächliche Quellen bleiben abspielbar. Der
gemeinsame Helfer deckt Weiterschauen, nächste Folge und Serien-Radar ab.
Quellenauflösung, Position, Folgenmetadaten und Standardaktion bleiben erhalten.

## Prüfung

28 Tests bestanden (persönlicher Bereich, Quellenkontext, Episoden-Cache und
Wiedergabedaten). Neue Regression prüft die Kennzeichnung aller drei
persönlichen Einstiegspunkte sowie die erhaltene direkte Wiedergabe-Markierung.
Die vorher vorbereitete Signature-Korrektur ist unabhängig und bleibt erhalten.

Im installierten lokalen Kodi zusätzlich mit isoliertem QA-Add-on und
kontrollierter Quellenliste geprüft, echter `personal.add`-/`personal.play`-/
`sources.play`-/`sources.addItem`-Pfad, Standardaktion Verzeichnis:

- Alte Kennzeichnung: Quellenliste sichtbar, OK-Fehlerdialog und ein
  `skipping unplayable item`-Eintrag.
- Neue Kennzeichnung: dieselbe Quellenliste sichtbar, Videos-Fenster ohne
  Fehlerdialog, null solche Playlist-Fehler und kein vorzeitig gestarteter Player.

Keine echte Film-/Folgenwiedergabe in diesem Listentest. Quellen waren
Testdaten; Logs und Nutzerdaten aus dem Supportpaket wurden nicht hochgeladen.
QA-Add-on nach der Prüfung deaktiviert und aus dem Kodi-Add-on-Verzeichnis
entfernt. Keine Veröffentlichung und kein Austausch des regulären Add-ons.
