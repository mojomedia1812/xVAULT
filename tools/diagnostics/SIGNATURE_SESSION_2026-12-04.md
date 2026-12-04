# Signature einmal pro Kodi-Sitzung

## Ursache

Die bisherige Logik erwartete vor dem Hauptmenü-Aufbau den exakten xVAULT-
Launcherpfad im fokussierten ListItem. Je nach Skin/Aufruf liefert Kodi diesen
zu diesem Zeitpunkt nicht. Dann entsteht keine Startfreigabe. Die Einstellung
Signature war im lokalen Profil aktiviert. Zusätzlich wurde die vorhandene
SESSION-Markierung zwar geschrieben, aber nicht als Wiederholungssperre gelesen.

## Korrektur

Root-Aufrufe reservieren eine kurzlebige Freigabe unabhängig von Launcherlabels.
Nach dem Menüaufbau dürfen nur die sichtbare xVAULT-Root in Videos/Musik und ein
freier Player das lokale Video starten. Einmalige SESSION-Markierung in Kodis
Window(10000)-Speicher wird vor der Wiedergabe geprüft und gesetzt; sie wird
weder beim Add-on-Schließen noch bei Menü-Neuaufbauten zurückgesetzt. Erst das
vollständige Ende des Kodi-Prozesses entfernt sie. Startfehler geben sie wieder
frei. Deaktivierte Signature, fehlende Datei, Hintergrundabfragen und laufende
Medien verbrauchen die Freigabe nicht. Keine neue dauerhafte Einstellungsdatei,
kein Exit-Monitor oder Hintergrunddienst.

## Tests

- 57 Tests bestanden: Signature-Lebenszyklus, parallele Startfreigaben,
  Hintergrundabfragen, Einstellung, laufende Medien, Player-Besitz,
  Wiederaufnahme und Updates.
- Signierter privater Testbuild 2026.12.04.2 vorübergehend im installierten
  Windows-Kodi getestet, mit echtem Default-Einstieg und lokalem signature.mp4.
- Per JSON-RPC und EventServer: erster sichtbarer Root-Aufruf spielt Signature;
  Rückkehr zum Kodi-Hauptmenü und erneutes Öffnen spielt sie nicht erneut.
  SESSION-Marker bleibt gleich.
- Kodi per Application.Quit vollständig beendet, Prozessende abgewartet und
  neu gestartet: SESSION ist leer und erster Root-Aufruf spielt Signature erneut.
- Anschließend Kodi geschlossen und ursprüngliche Add-on-Dateien aus der
  vorher erstellten Sicherung wiederhergestellt und byteweise geprüft.
  Keine Veröffentlichung; kein Fire-TV-Test.

Private Nachweise: `private/2026-12-04/signature/`.
