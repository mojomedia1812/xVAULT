# Signature nur bei erkennbarer Startauswahl

Ausgangsstand: Nightly 2026.11.30.2 / acfa098; sauberer Arbeitsstand.
Die bisherige 500-ms-Navigationserkennung löschte die Besuchsmarkierung auch
bei Favoriten, leeren Containern und Wechseln der Kodi-Fenster. Ein erneuter
Root-Aufruf wurde dadurch fälschlich als neuer Add-on-Start behandelt.

Die Navigationserkennung samt Dienst-Thread entfällt. default.py erfasst vor
den Startup-Aufgaben und vor endOfDirectory den erkennbaren Startursprung.
Nur ein fokussierter xVAULT-Haupteintrag in Kodis Home-/Add-on-Browser erhält
einen einmaligen Requesttoken. Normale Kodi-Launcher mit content_type=video
werden unterstützt. Plugin-Untermenüs, Favoritenfenster, unbekannte Ursprünge
und ein Root-Rebuild erzeugen keine Freigabe. Der Token wird vor Verwendung
verbraucht; Einstellungen und vorhandene Wiedergaben werden weiter beachtet.
Eine neue erkennbare Startauswahl ermöglicht einen neuen Clip. Ist der Ursprung
nicht eindeutig erkennbar, wird konservativ kein Clip abgespielt; es gibt kein
allgemeines Kodi-Python-Ereignis, das jeden Root-Aufruf als Nutzerklick ausweist.

30 gezielte Tests bestanden: Signature-Start/Einmaligkeit, neue bewusste
Startauswahl, Favoriten, Untermenüs, leere Container, Kodi-Launcherparameter,
fehlende Freigabe, Einstellung, vorhandene Wiedergabe, Fehlerbereinigung sowie
Wiedergabe-Wiederaufnahme und Sitzungszuordnung.

Live im lokalen Windows-Kodi: Komponentenprüfung mit echtem Kodi-Fokus und
anschließend vollständiger Plugin-Start im signierten privaten Build
2026.12.01.2. Bewusst ausgewählter xVAULT-Launcher startet signature.mp4;
Favoriten ohne Freigabe und nach Clipende bleiben stumm. Nach Rückkehr aus
Favoriten zum bestehenden plugin://plugin.video.xvault/-Hauptmenü keine
Wiedergabe. Erzwungener Root-Neuaufbau startet ebenfalls keinen Clip.
Die einfache Back-Aktion aus Favoriten führte zunächst zum Kodi-Home; dies
wurde separat dokumentiert und zusätzlich der Rückweg ins echte xVAULT-Menü
geprüft, nicht als identischer Test ausgegeben.

Signatur und alle 186 Paketdateihashes vor lokaler Installation geprüft.
Vorheriges Add-on unter private/2026-12-01/signature/installed-before gesichert;
Benutzerprofil und Einstellungen nicht ersetzt. Isoliertes QA-Skript deaktiviert
und archiviert. Privater Testbuild bleibt lokal installiert. Kein Fire-TV-Test,
keine Veröffentlichung; öffentliche Version, Feeds, Page und DEB unverändert.
Private Belege: tools/diagnostics/private/2026-12-01/signature/.

## Veröffentlichungsfreigabe

Als Nightly 2026.12.01.3 inklusive Page und DEB freigegeben. Funktionaler Code
entspricht dem lokal live geprüften privaten Build 2026.12.01.2; 54 gezielte
Tests einschließlich Paket-/Updateprüfungen bestanden. Stabiler Release bleibt
2026.11.18.1. Private Veröffentlichungsnachweise unter
`tools/diagnostics/private/2026-12-01/nightly-signature/`.
