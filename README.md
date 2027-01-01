# xVAULT

xVAULT ist ein Kodi-Video-Add-on zum Durchsuchen und Wiedergeben von Filmen, TV-Serien und LiveTV.

## Inhalt

- [Aktuelle Versionen](#aktuelle-versionen)
- [Installation](#installation)
- [Kompatibilität](#kompatibilität)
- [Nutzung](#nutzung)
- [Funktionen](#funktionen)
- [Originalstatus und Updatekanäle](#originalstatus-und-updatekanäle)
- [Versionshistorie](#versionshistorie)
- [Fehler und Vorschläge melden](#fehler-und-vorschläge-melden)
- [Datenschutz und Statistik](#datenschutz-und-statistik)
- [Mitwirken](#mitwirken)
- [Sicherheit](#sicherheit)
- [Verhaltenskodex](#verhaltenskodex)
- [Lizenz](#lizenz)
- [Changelog](#changelog)

## Aktuelle Versionen

<!-- stable-current:start -->
Aktueller Release-Stand: `2027.01.01.1` (`plugin.video.xvault-2027.01.01.1.zip`)
<!-- stable-current:end -->

<!-- nightly-current:start -->
Aktueller Nightly-Stand: `2027.01.01.2` (`plugin.video.xvault-2027.01.01.2.zip`). Endnummer `.1` gehört zum Release-Kanal; alle anderen Endnummern gehören zum Nightly-Kanal. Der VIXSTREAM-Schlüsselheader-Fix und die Korrektur automatischer Vorwaertsupdates beim Kanalwechsel sind auch im Release 2026.10.28.1 enthalten.
<!-- nightly-current:end -->

[Release herunterladen](https://xvault.repowork.de/downloads/plugin.video.xvault-2027.01.01.1.zip) · [Nightly herunterladen](https://xvault.repowork.de/downloads/plugin.video.xvault-2027.01.01.2.zip) · [Offizielle Downloadseite](https://xvault.repowork.de/)

Die führende Versionsquelle ist [`addon.xml`](addon.xml). Wenn die Version in `addon.xml` geändert wird, muss diese README geprüft und bei Bedarf aktualisiert werden.

## Installation

Die folgende Schrittfolge nennt die ZIP von Release 2026.10.28.1 als historisches Beispiel. Für die aktuelle Installation die ZIP des gewünschten Kanals aus „Aktuelle Versionen“ verwenden.

1. Die aktuelle Add-on-ZIP von [xvault.repowork.de](https://xvault.repowork.de/) herunterladen.
2. In Kodi **Add-ons > Aus ZIP-Datei installieren** öffnen.
3. Die Datei `plugin.video.xvault-2026.10.28.1.zip` auswählen.
4. xVAULT starten.

Alternativ kann das Repository-ZIP von [https://xvault.repowork.de/repository.xvault.zip](https://xvault.repowork.de/repository.xvault.zip) installiert werden. Danach findet Kodi neue xVAULT-Versionen über das Repository.

Repository 1.0.4 wechselt von mojomedia1812.github.io/repo/ zu xvault.repowork.de. Falls Kodi das Update nicht automatisch übernimmt, installiere das aktuelle Repository-ZIP und aktualisiere danach das Video-Add-on. Ältere xVAULT-Versionen können beim Start die alte Repository-Konfiguration wiederherstellen.

Kodi installiert die offiziellen Abhängigkeiten aus den konfigurierten Repositorys. Damit eine direkte ZIP-Installation nicht an noch fehlenden Modulen scheitert, installiert und aktiviert xVAULT seine benötigten Laufzeitmodule beim ersten Start zusätzlich selbst. Nicht im offiziellen Kodi-Repo verfügbare Module wie ResolveURL werden dabei aus ihren offiziellen Quellen nachinstalliert. Optionale binäre InputStream-Komponenten werden nicht beim Pluginstart erzwungen, weil sie je nach Kodi-Plattform nicht immer verfügbar sind.

Weitere Hinweise zu Abhängigkeiten stehen in [`DEPENDENCIES.md`](DEPENDENCIES.md).

## Kompatibilität

xVAULT ist ein Kodi-Python-3-Add-on und deklariert in [`addon.xml`](addon.xml) `xbmc.python` ab Version `3.0.0`. Die Python-Laufzeitmodule und ResolveURL werden beim Start geprüft und bei Bedarf über Kodi beziehungsweise die hinterlegten offiziellen Quellen installiert und aktiviert. Optionale binäre InputStream-Komponenten werden beim Start nicht erzwungen, weil sie plattformabhängig sind und auf einzelnen Kodi-Ports fehlen können. Der IPTV Simple Client wird nicht mehr beim xVAULT-Start oder nach Updates automatisch installiert oder aktiviert; xVAULT fragt nur bei der ausdrücklich ausgewählten Kodi-TV-Integration nach. LiveTV-HLS funktioniert plattformneutral: xVAULT nutzt automatisch FFmpeg Direct, wenn es auf der Plattform installiert und aktiviert ist, und fällt sonst auf Kodis interne HLS-Wiedergabe zurück. InputStream Adaptive bleibt als manuell auswählbare Alternative erhalten.

Für Android-basierte Fire-TV-Stick-Tests gibt es einen Profil-Simulator unter [`docs/firetv-stick-simulator.md`](docs/firetv-stick-simulator.md). Er ersetzt keinen echten FireOS-ROM-Emulator, hilft aber beim Prüfen von Fire OS, Android-API-Level, RAM, Codec-Klasse und Kodi-Risiken und kann Android-TV-AVD-Testprofile nach dem Amazon-AVD-Vorgehen skizzieren.

Für Kodi mit installiertem xVAULT gibt es zusätzlich `tools/kodi_firetv_test.py`. Der Standardlauf zielt auf `aftmm`, also Fire TV Stick 4K - 1st Gen, und prüft neben Kodi-Smoke-Tests auch lokale Datenbankkonsistenz bei simuliertem Speicher- und Schreibfehlerdruck.

## Nutzung

- Das ausführliche Handbuch steht als GitHub-Pages-Unterseite unter [xvault.repowork.de/handbuch/](https://xvault.repowork.de/handbuch/) bereit.
- Filme und Serien über die xVAULT-Menüs suchen.
- LiveTV und LiveTV lite über Senderkategorien oder eigene TV-Favoriten starten.
- Eine Quelle auswählen oder Autoplay verwenden.
- Favoriten und Wiedergabestände optional über den Kontenbereich synchronisieren.
- Gesehene Folgen, Staffeln und Serien werden aus den aktuellen Wiedergabeständen abgeleitet.

## Funktionen

### Suche, Filmreihen und Serien

- Suche und Wiedergabe von Filmen, TV-Serien und LiveTV.
- Film- und Serienlisten können über TMDb-Watch-Provider nach Streaming-Anbietern im deutschen Markt gefiltert werden; danach nutzt xVAULT weiterhin die normale Quellen- und Resolverlogik.
- xVAULT kann als Player für TMDbHelper genutzt werden, ohne die eigene Quellenlogik, Resolver-Auswahl und Wiedergabeüberwachung zu verlieren.
- Ab **Nightly 2027.01.01.2** führt **Stream auswählen · xVAULT** in TMDb-Helper-Widgets auf der Kodi-Startseite direkt zur manuellen Quellenauswahl für den markierten Film oder die Folge. Der Eintrag setzt Kodis reguläres Kontextmenü für das Widget voraus. Ein normaler Klick verwendet die eingestellte Wiedergabeaktion.
- Der Hauptmenüpunkt `Collections` zeigt Filmreihen aus Filmo, speichert die Übersichten 24 Stunden im Cache, sortiert enthaltene Filme chronologisch und filtert die Detailansicht über TMDb-Filmreihen gegen offensichtliche Fremdtreffer.
- Serien zeigen vorhandene Specials aus TMDB-Staffel 0 als eigenen Staffel-Eintrag an; Sonderfolgen bleiben beim Abspielen echte Serienfolgen.
- Trakt-Watchlists fallen bei temporaeren Trakt-Serverfehlern des Sync-Endpunkts automatisch auf den Benutzer-Watchlist-Endpunkt zurueck; Trakt-Collections werden paginiert geladen.

### Anbieter und Episodenidentität

- SerienStream verwendet `serienstream.to`; alte gespeicherte Domainwerte werden automatisch auf diese Domain migriert.
- SerienStream.to arbeitet ohne Zugangsdatenpflicht; die Quellensuche läuft auch ohne hinterlegte Login-Daten.
- SerienStream und AniWorld gleichen Serien- und Episodentreffer über Titel, Slugs, Jahr, Kapitelnummern und deutsche/englische Episodentitel robuster ab; Untertitelvarianten werden nicht mehr als Tonspur-Sprache gewertet.
- SerienStream gleicht abweichende Anbieter-Staffelzählungen über eindeutige Episodentitel und Kapitelnummern ab. Upload-Daten der Webseite werden nicht als Erstausstrahlung gewertet; Folgen ohne deutsche Fassung behalten ihre englischen Quellen. Generische Einträge mit dem Hosternamen `Provider` werden ausgelassen.
- Filmpalast liest die aktuelle Such- und Quellenstruktur, schützt bereits korrekt kodierte Suchpfade vor Doppel-Kodierung, durchsucht mehrere Trefferseiten und übernimmt erkannte Hoster erst ohne vorzeitige ResolveURL-Filterung in die Quellenliste.
- Filmo ist als aktivierbare Filmquelle in die normale Quellensuche eingebunden; xVAULT liest Filmo-Suche und Filmseiten, löst Providerchips mit CSRF-Token, Session-Cookies und Redirect-Auswertung über den Filmo-Mint-Endpunkt auf und übernimmt Deutsch-/Englisch-Hoster in die Quellenliste.
- **Seit Release 2027.01.01.1** gehört KellerKino auch zum stabilen Kanal. KellerKino ist unter **Quellen verwalten → Filme & Serien** standardmäßig aktiv. xVAULT gleicht die öffentlichen Katalogtreffer mit Titel, Erscheinungsjahr und IMDb-ID ab. Bei Serien übernimmt es nur die angefragte Staffel und Folge. Die angegebene Sprache und Auflösung stammen aus den Player-Metadaten. Fehlt die Auflösung, erscheint sie als unbekannt.
- MoFlix ist als optionale Film- und Serienquelle eingebunden; xVAULT prueft Treffer ueber Titel, Jahr und IMDb-ID, faellt bei blockierter JSON-API auf Browser-HTML-Daten zurueck und repariert veraltete Healthcheck-Sperren automatisch.
- Bei MoFlix werden Treffer mit einer widersprüchlichen IMDb-ID verworfen. Ohne passende IMDb-ID darf auch ein deutlich anderes Erscheinungsjahr keinen gleichnamigen Film ersetzen; veraltete Quellenlisten werden nach einer Anbieterrevision neu ermittelt.
- AnimeToast ist als eigener Serien-Scraper eingebunden. xVAULT nutzt dort nur konkrete Episoden aus der Ajax-Playerlogik oder eindeutige Einzel-Episodenlinks; reine Staffelbereichs-Container werden nicht als einzelne Folge übernommen.
- Internet Archive ist als optionale Filmquelle vorhanden. Die Suche ist bewusst streng auf passende Titel-/Jahr-Treffer und echte Videodateien begrenzt, damit Archiv-, Bonus- oder Trailer-Treffer die normale Quellenliste nicht verfälschen.
- Movie4k nutzt die aktuelle API-Struktur über `movie4k.sx`; alte Movie4k-Domainwerte werden beim Providercheck automatisch auf die funktionierende Domain migriert.
- Neuer Einstellungsbereich `Indexseiten 3 (DE)` für CINE.TO, FILMFANS, NOX, SERIENFANS und STREAMCLOUD.FORUM; der bisherige Bereich `Indexseiten (DE)` heißt jetzt `Indexseiten 1 (DE)`.
- AniWorld.to ist als optionaler Serienanbieter eingebunden und kann in den Indexseiten aktiviert oder deaktiviert werden; Zugangsdaten sind optional im Kontenbereich hinterlegbar.

### Quellen, Resolver und Sprachfilter

- VOE-Quellen können direkt in xVAULT aufgelöst werden, wenn die installierte ResolveURL-Version die aktuelle VOE-Ausweichdomain noch nicht kennt. Ab Nightly 2026.12.14.2 liest xVAULT auch das überarbeitete VOE-Playerformat und prüft den gelieferten Medienstream.
- xVAULT kennt zusätzliche VOE-, Streamix-, Playmate- und FireStream-Ausweichdomains, damit Quellen auch dann nutzbar bleiben, wenn die installierte ResolveURL-Version diese Domains noch nicht selbst enthält.
- KinoGer-Spezialhosts werden gezielt dem passenden Resolver zugeordnet; bei `kinoger.be` bevorzugt xVAULT echte HLS-Varianten statt problematischer Werbe-Playlists.
- Der KinoGer-Scraper gibt erkannte Spezialhosts als Resolver-Quellen weiter, damit Dialog, Verzeichnis und Autoplay denselben geprüften Auflösungsweg verwenden.
- Nicht aufgelöste Hoster-Seiten werden nicht mehr als Video an Kodi übergeben; xVAULT versucht stattdessen weitere Quellen oder meldet, dass keine nutzbare Quelle verfügbar ist.
- Bereits vom Anbieter aufgelöste Direktstreams werden anhand ihrer Mediendaten erkannt, auch ohne Video-Dateiendung, und nicht erneut als Hoster-Seite aufgelöst. Die Stream-Prüfung verwendet einen kleinen GET-Abruf statt einer vorausgesetzten HEAD-Unterstützung; HTML-/Werbeweiterleitungen werden auch hinter `.m3u8`-Adressen verworfen und die vorhandene Ersatzquellen-Suche kann fortfahren.
- Streamquellen für Filme und Serien können nach bevorzugter Sprache sortiert oder gefiltert werden; mehrere Scraper liefern Deutsch/Englisch-Varianten sauber an die Quellenliste, und Autoplay wird bei Sprache `Alle` automatisch in Dialog oder Verzeichnis umgestellt.
- Seit **Release 2027.01.01.1** öffnet **Stream auswählen** auch im stabilen Kanal im Kontextmenü eines Films oder einer Folge eine einmalige Quellenliste mit Filtern für Sprache und Auflösung. Die Liste verwendet vorhandene Treffer aus dem Cache. **Weitere Quellen suchen** fragt zusätzliche Varianten für denselben Titel ab. Die Standard-Aktion und die bevorzugten Filter gelten beim nächsten regulären Start wieder.
- Ab Nightly 2026.12.14.3 ordnet **Deutsch zuerst (MULTI und Englisch anzeigen)** die Quellen nach DE, MULTI, EN und optional unbekannter Sprache. Innerhalb des Trefferlimits bleibt je ein Platz für einen nutzbaren MULTI- und EN-Treffer. Englische Treffer lassen sich manuell wählen.
- Seit Release 2026.12.24.1 stehen **Deutsch zuerst (MULTI und Englisch anzeigen)** und die getrennten Untertitelfilter **Deutsch untertitelt (GER-SUB)** und **Englisch untertitelt (ENG-SUB)** auch im stabilen Kanal zur Verfügung.
- Quellenlisten behalten die vom Scraper gelieferte Reihenfolge, werden nach Qualitäts-/Sprachlogik stabil dedupliziert und berücksichtigen manuelle Hoster-Ausschlüsse erst danach.
- Scraper erhalten die ResolveURL-Hosterliste aus den installierten ResolveURL-Plugin-Dateien, damit Quellen von FHDFilme, HDfilme, Megakino, StreamCloud, TopStreamFilm und ähnlichen Anbietern nicht mehr vorzeitig ausgefiltert werden; die eigentliche ResolveURL-Auflösung wird erst beim Start einer Quelle geladen und danach wieder aus dem xVAULT-Invoker gelöst.
- VIXSTREAM-Playlist-Streams ohne `.m3u8`-Endung werden als HLS erkannt und behalten die benötigten Vixcloud-Header beim Kodi-Start im Abspielpfad, damit Manifest, Segmente und AES-Schlüssel erreichbar bleiben.
- VIXSTREAM prüft auch nachgelagerte HLS-Listen und zeigt eine Quelle nur bei einem Sprachnachweis als Deutsch oder Englisch an. Fehlende Sprachkennungen bleiben „Sprache unbekannt“; der angeforderte `lang`-Parameter und Untertitel zählen nicht als Nachweis. Der Sprachfilter entscheidet wie bei anderen Anbietern über unbekannte Quellen. Die Qualitätsangabe stammt aus dem Manifest statt aus einer pauschalen 1080p-Vorgabe.

#### VIXSTREAM: HLS-Schlüssel und Kodi-Versionen

VIXSTREAM übergibt die Wiedergabe-Header auch an den separaten HLS-Schlüsselabruf. Kodi bis Version 21 nutzt dafür `inputstream.adaptive.license_key`, Kodi ab Version 22 die AES-Konfiguration über `inputstream.adaptive.drm`. Details zur Vorher-/Nachher-Prüfung stehen in [`tools/diagnostics/VIXSTREAM_KEY_HEADERS_2026-10-26.md`](tools/diagnostics/VIXSTREAM_KEY_HEADERS_2026-10-26.md).

### Quellensuche, Cache und Geschwindigkeit

- Beim Wechsel von der Quellensuche in die Quellenliste schließt xVAULT Kodis Busy-Overlay gezielt, damit die fertige Liste nicht hinter einer weiterdrehenden Ladeanzeige liegen bleibt.
- Gefundene Quellenlisten für Filme und Serien werden im Kodi-Profil zwischengespeichert. Beim erneuten Quellenwechsel für denselben Titel kann xVAULT die Liste wiederverwenden, während Hoster-Links weiterhin frisch aufgelöst und getestet werden.
- Serien merken sich erfolgreiche Anbieter für spätere Folgen derselben Serie, damit passende Indexseiten schneller nach vorne rücken, ohne andere aktive Anbieter dauerhaft auszuschließen.
- Fehlerhafte oder hängende Indexseiten werden nur kurzzeitig übersprungen, damit ein einzelner Timeout die Suche nicht bei jedem Start erneut ausbremst.
- Fehlerhafte oder hängende Hoster-Auflösungen werden ebenfalls kurzzeitig pro Provider-/Hoster-Kombination übersprungen, damit ein erneuter Quellenwechsel nicht sofort wieder an derselben problematischen Quelle startet.
- Die parallele Quellensuche passt die Thread-Anzahl an die Plattform an und bereitet bei Autoplay mehrere aussichtsreiche Quellen parallel vor, behält aber die bisherige Sortier- und Auswahlreihenfolge bei.

### Wiedergabe, Autoplay und Navigation

- Ab Nightly 2026.12.14.2 bleibt bei Dialog und Verzeichnis die manuell ausgewählte Quelle maßgeblich. Bei einem Fehler nennt xVAULT Hoster und Anbieter. Autoplay kann automatisch weitere Quellen versuchen.
- Das Playback-Label zeigt beim laufenden Stream Hoster und Indexseite an, z.B. `VOE @ SerienStream`.
- Serienwiedergaben starten auch dann stabil, wenn Metadaten aus Favoriten, alten Listen oder Android/Kodi-Varianten nur `imdb_id` statt `imdbnumber` liefern; Startfehler werden im Kodi-Log klarer protokolliert.
- Autoplay und manuelle Streamauswahl begrenzen hängende Resolver- und Player-Starts per Timeout; bei Autoplay probiert xVAULT danach weitere gefundene Quellen und beendet die Wiedergabeüberwachung auch ohne Kodi-Stop-Callback sauber.
- Die Standard-Aktion `Dialog`, `Verzeichnis` oder `Autoplay` wird beim Start von Filmen und Folgen frisch aus Kodis aktuellem Add-on-Setting gelesen; die Profil-Datei dient als Rückfall. Alte Favoriten oder externe Aufrufe frieren die Auswahl nicht mehr auf einen früheren Wert ein.
- Seit **Release 2027.01.01.1** ist die Qualitätsauswahl auch im stabilen Kanal verfügbar. Unter **Suche & Quellen > Qualität & Trefferliste > Auflösungen gezielt auswählen** lassen sich 4K, 1440p, 1080p, 720p, SD und unbekannte Auflösungen einzeln zulassen. Das gilt für Filme und Folgen im Dialog, im Verzeichnis und bei Autoplay. Ohne Mehrfachauswahl gilt die bisherige Einstellung **Höchste Qualität**. Die Auswahl nutzt die vorhandenen Qualitätsangaben der Quellen und startet keine zusätzlichen Hosterabfragen. `HD` allein zählt in der Mehrfachauswahl als unbekannt. Blendet der Filter alle verfügbaren Quellen aus, öffnet **Alle Qualitäten für diese Suche anzeigen** einmalig die manuelle Auswahl aus denselben Suchtreffern. Sprach- und Hosterfilter bleiben dabei wirksam.
- Die Standard-Aktion wird über einen xVAULT-eigenen Auswahl-Dialog gespeichert und migriert alte `hosts.mode.v2`-/`hosts.mode`-/`default.action`-Werte automatisch, damit Kodi-Defaultwerte die Auswahl nicht mehr auf Autoplay zurücksetzen.
- Die Standard-Aktion `Verzeichnis` liefert Quellenlisten auch aus Favoriten, RPC- und externen Aufrufen wieder als Kodi-Verzeichnis, statt ungewollt in den Dialog zurückzufallen.
- Bei einer frischen Erstinstallation startet xVAULT mit Streamsprache Deutsch und Standard-Aktion Autoplay; bestehende Profile und Updates behalten ihre gewählten Einstellungen.
- Nach dem Stoppen oder Ende eines Streams nutzt xVAULT keine blinde Kodi-ParentDir-Navigation mehr, sondern kehrt über den gespeicherten xVAULT-Containerpfad zurück, damit Kodi auf verschiedenen Plattformen geöffnet bleibt.

### Fortsetzen und Gesehen-Status

- Fortsetzen von Wiedergaben und automatische Lesezeichen.
- Angefangene Filme und Folgen bleiben ungesehen, zeigen ein Uhrsymbol und nennen die Fortsetzen-Position direkt hinter dem Titel.
- Gesehen-Haken für Filme und Folgen erscheinen erst, wenn höchstens noch zehn Minuten Restlaufzeit übrig sind oder die Wiedergabe regulär endet.
- Gesehen/Ungesehen-Status für Filme, Folgen, Staffeln und Serien.
- Nach beendeter Wiedergabe wird der Gesehen-Status aktualisiert, ohne dass die Auswahl mehrfach zwischen alter Position und nächster ungesehener Folge springt.

### Konten, Geräte und Synchronisation

- xVAULT-Synchronisation für Favoriten und Wiedergabestände.
- Der Geräteabgleich unterstützt mindestens fünf gleichzeitig angemeldete Geräte mit eigenen Zugangsschlüsseln. Alle beteiligten Geräte müssen auf Version 2026.10.22.1 oder neuer aktualisiert werden. Eine bereits ungültige Anmeldung erfordert einmalig eine neue Anmeldung.
- Unter **Konten & Sync > Geräte & Sync-Verlauf** sind Gerätenamen, letzte Nutzung, Änderungen mit ihrem Ursprungsgerät und offene Konflikte einsehbar. Ein einzelnes Gerät lässt sich abmelden, ohne andere Geräte abzumelden.
- Beim Start von xVAULT, nach dem Aufwachen, vor der Wiedergabe und im Hintergrund etwa alle 30 Sekunden wird der Kontostand abgeglichen. Änderungen während einer Netzunterbrechung bleiben in einer lokalen SQLite-Warteschlange erhalten.
- Hauptmenü und Aufwachen beauftragen den Hintergrunddienst, ohne auf den Sync zu warten. Unveränderte Wiedergabe-/Gesehen-Stände werden nicht erneut lokal angewendet; Änderungen werden mit einer gemeinsamen Playcount-Transaktion und einem gemeinsamen Bookmark-Schreibvorgang übernommen. Statusabfragen benötigen keine Sync-Schreibsperre.
- Serverrevisionen schützen vor veralteten Updates und falschen Geräteuhren. Unabhängige Favoritenfelder werden zusammengeführt; widersprüchliche Änderungen bleiben zur Auswahl erhalten. Bei konkurrierenden Wiedergaben bietet xVAULT vor dem Fortsetzen die gespeicherten Positionen an.
- Die xVAULT-Synchronisation nutzt den API-Host `all-stats.de` für Favoriten- und Binge-/Wiedergabestände.
- Bei der Sync-Registrierung prüft xVAULT die E-Mail-Adresse auf plausibles Format und die API zusätzlich, ob die angegebene Domain per DNS erreichbar ist.
- Favoriten werden revisionsbasiert als einzelne Einträge mit Löschmarken synchronisiert; Geräte übertragen nur neue, geänderte oder gelöschte Favoriten, statt bei jedem Abgleich den kompletten Favoritenbestand zu senden.
- Die Anmeldung bleibt über einen lokal gespeicherten Zugangsschlüssel erhalten. Das Kontopasswort wird dafür nicht lokal gespeichert. Ein Kennwort-Reset widerruft alle Geräteanmeldungen.
- `Jetzt synchronisieren` bereinigt doppelte lokale Fortsetzen-Einträge und bricht dadurch nicht mehr mit einem PluginError ab, wenn alte Bookmark-Daten mehrfach vorhanden sind.
- Sync-Zustandsdateien werden bei kurz gesperrten Profil-Dateien mit Retry und Fallback geschrieben, damit Wiedergabeende und Synchronisation keine unnötigen Datei-Zugriffsfehler erzeugen.

### LiveTV und LiveTV lite

- LiveTV-Senderliste mit lokalem Cache, Kategorien, Suche, eigenen TV-Favoriten, Senderlogos, einstellbarer Stream-Puffergröße, plattformneutraler HLS-Wiedergabe-Engine, wahlweiser reiner M3U/XMLTV-Erstellung, nutzergesteuerter Kodi-TV/IPTV-Simple-Integration, wiederholter HLS-Stabilitätsprüfung, passendem Ersatzstream-Fallback, EPG-Vorschau für aktuell laufende und folgende Sendungen sowie einer Senderlisten-Prüfung, die vor dem Start warnt, am Ende per Ergebnisdialog geprüfte, funktionierende und temporär gesperrte Sender zählt und nicht erreichbare Sender temporär bis zum nächsten xVAULT-Hauptstart ausblendet.
- LiveTV lite liest Deutsche TV-, Österreichische TV- und Schweizer TV-Sender direkt aus der 2ix2-WordPress-API, besitzt einen eigenen TV-Favoritenordner und startet die dort hinterlegten HLS-Streams schlank ohne EPG-Schicht; wenn 2ix2 temporär nicht erreichbar ist, nutzt xVAULT Nydus als Ersatzquelle und löst dort echte HLS-Streams beim Start dynamisch auf.
- LiveTV verwendet die neue OHA-Schnittstelle unter `/live/`: Senderliste mit Deutschlandfilter und Cursor-Paginierung, Typ `live` und Stream-Auflösung per GET. Alte Kataloge werden gesichert und neu geladen; eindeutig gleichnamige Sender behalten alte Kennungen als Alias. Das frühere Signatur-Ping ist nicht mehr erforderlich.
- Seit **Release 2027.01.01.1** lädt LiveTV auch im stabilen Kanal bei einem vorübergehenden Ausfall des OHA-Katalogs die deutsche Senderliste von Huhu. Einzelne Sender werden über die Schnittstelle des gefundenen Katalogs aufgelöst.

### Downloads und Download-Manager

- Interne Downloads und externe Download-Manager sind getrennt: lokale Downloads benötigen Zielordner, My.JDownloader/JDownloader/PyLoad erscheinen unabhängig davon im Kontextmenü einzelner Quellen, wenn die Quellenansicht als Verzeichnis geöffnet wird.

### Einstellungen, Netzwerk und Laufzeit

- xVAULT schreibt Kodi-Settings nur, wenn sich der Zielwert wirklich geändert hat; identische Werte werden übersprungen, um die Profil-Settings zu schonen.
- Kodi-Wrapper für Add-on, Fenster, Dialoge, Player, Playlists und Fortschrittsdialoge werden kontrolliert erzeugt und beim Add-on-Ende freigegeben, damit Kodi nach xVAULT-Aufrufen keine unnötigen CPythonInvoker-Cleanup-Warnungen protokolliert.
- Settings-Lesezugriffe nutzen Profil- und Default-XML mit Cache, damit aktuelle Kodi-Einstellungen sofort greifen und keine unnötigen Add-on-Wrapper entstehen.
- Optionale InputStream-Komponenten werden beim Pluginstart, bei Film-/Serien-HLS und bei der Kodi-TV-/IPTV-Simple-Integration nicht mehr erzwungen; xVAULT nutzt vorhandene Engines oder fällt auf Kodis interne Wiedergabe zurück.
- DNS over HTTPS ist standardmäßig aktiv und kann in den allgemeinen Einstellungen deaktiviert werden. xVAULT nutzt Cloudflare für die DNS-Auflösung seiner HTTP-Anfragen; die aktivierten Indexseiten laufen über dieselbe RequestHandler-Logik, feste IPs bleiben nur Rückfall. Der Providercheck im Hintergrunddienst beachtet dieselbe Einstellung und sperrt Anbieter bei vorübergehenden Netzwerkfehlern nicht dauerhaft.

### Wartung, Diagnose und Updates

- Über **Werkzeuge > Hilfe und Problembehebung > Diagnosepaket erstellen und hochladen** kann ein redigiertes Diagnosepaket erstellt, nach Bestätigung hochgeladen und über eine kurze Service-ID weitergegeben werden; lokale ZIP-Dateien werden nach dem Upload gelöscht.
- Beschädigte gespeicherte xVAULT-Einstellungen werden beim Pluginstart erkannt; der Nutzer kann die defekte `settings.xml` sichern und zurücksetzen lassen. Dieselbe Prüfung ist unter **Werkzeuge > Hilfe und Problembehebung > Einstellungen auf Fehler prüfen** sowie in den Einstellungen unter **Wartung & Support** manuell erreichbar.
- Automatische Updateprüfung kann in den allgemeinen Einstellungen aktiviert oder deaktiviert werden.

### Mein xVAULT (Nightly 2026.10.31.2)

Der persönliche Startbereich zeigt begonnene Filme/Folgen, die nächste ausgestrahlte Serienfolge und zuletzt gehörte Sender standardmäßig unter „Mein xVAULT“; die Vorschau im Hauptmenü ist optional. Der vollständige Bereich enthält Radiofavoriten und Serien-Radar. Fortschritt wird auch ohne Cloud-Konto alle 30 Sekunden lokal gespeichert. Bei aktiviertem und angemeldetem Geräte-Sync wird vor dem Start der Kontostand abgeglichen; vorhandene Konflikte bleiben über die bestehende Geräteauswahl auflösbar. ID-basierte Wiedergabestände werden auf den lokalen Wiedergabetitel übertragen. Ein Netzwerkausfall erlaubt lokales Weiterschauen mit Hinweis.

**Nightly 2026.12.10.2:** „Filme fortsetzen“ enthält nur angefangene Filme. „Serien fortsetzen“ bündelt je Serie die unterbrochene Folge mit gespeicherter Position beziehungsweise die nächste ausgestrahlte ungesehene Folge. Eine unterbrochene Folge ist sofort aus dem lokalen Verlauf verfügbar; veraltete Vorschläge werden bei geändertem Verlauf nicht gestartet. Beide Bereiche bleiben einzeln schaltbar. Serien-Radar, Radiofavoriten und zuletzt gehörte Sender bleiben eigenständig. Die fünf Menüeinträge erhalten eigene transparente Listen-Icons im schlichten Estuary-Stil; große Vorschaubilder bleiben unabhängig davon.

**Nightly 2026.12.12.2:** „Serien fortsetzen“ berücksichtigt alle bekannten Gesehen-Markierungen derselben Serie. Wenn du eine frühere Folge erneut ansiehst, bleiben bereits gesehene spätere Folgen ausgeblendet. Alte Vorschläge werden bei der nächsten Hintergrundprüfung aktualisiert.

**Nightly 2026.12.12.7:** „Serien fortsetzen“ baut die Liste aus einem indizierten Verlauf auf. Serien ohne weitere ausgestrahlte ungesehene Folge erscheinen wieder, sobald die Hintergrundprüfung eine neue Folge findet. Serienbilder kommen aus dem Cache. Eindeutige TMDb-Zuordnungen und fehlende Bilder älterer Verlaufseinträge werden im Hintergrund ergänzt.

**Nightly 2026.12.16.2:** Nach Ende einer Folge aus „Serien-Radar“ oder „Serien fortsetzen“ erscheint die nächste ausgestrahlte, ungesehene Folge in derselben Liste, sobald ihre Metadaten vorliegen. Einmal „Zurück“ führt zu „Mein xVAULT“. Die gerade gesehene Serie wird im Hintergrund zuerst geprüft. Die Prüfung auf deutsche Quellen aktualisiert den Radar-Eintrag anschließend separat.

**Release 2026.12.24.1:** Die getrennten Listen „Filme fortsetzen“ und „Serien fortsetzen“ und die Rückkehr zur selben Serienliste nach Folgenende stehen im stabilen Kanal zur Verfügung. Regelmäßige Serienprüfungen speichern ihren Stand im Hintergrund. Die offene Liste bleibt bedienbar und übernimmt gewöhnliche Prüfergebnisse beim nächsten Öffnen. Nach Folgenende erscheint die nächste ausgestrahlte ungesehene Folge weiterhin automatisch.

**Nightly 2026.12.24.2:** Die Hintergrundprüfung und der automatische Folgevorschlag nach Wiedergabeende verhalten sich wie im stabilen Release 2026.12.24.1.

Serien lassen sich über ihr Kontextmenü im Radar vormerken. TMDb liefert ausgestrahlte reguläre Folgen; zukünftige Folgen und Specials werden nicht als nächste Folge angeboten. Ohne Verlauf zeigt das Radar die jüngste ausgestrahlte Folge der aktuellen Staffel. Metadaten und Quellenbeobachtungen werden sechs Stunden gespeichert. Der Dienst prüft höchstens eine Serie je Durchlauf, mit maximal zwei Staffeln und 25 Sekunden Metadatenbudget. Bei Fehlern folgt ein erneuter Versuch frühestens nach fünf Minuten. Die begrenzte Quellenprüfung nutzt nur aktivierte Serienanbieter SerienStream, AniWorld, OHA und VIXSTREAM, ohne Playback oder Hosterauflösung. Anbieterangaben zu Deutsch/Multi sind kein Nachweis der tatsächlichen Tonspur; fehlende Treffer bedeuten deshalb „keine deutschen Quellen bestätigt“. Manuelle Quellenprüfung läuft separat bis zu 20 Sekunden. Abonnements und Radio-Vorgaben bleiben gerätelokal.

Radio bietet einen Kodi-Alarm für 15–120 Minuten sowie Abschalten. Er beendet ausschließlich den beim Setzen laufenden xVAULT-Radiosender, niemals eine andere Audio- oder Videowiedergabe; beim Senderwechsel endet der Timer. Favoriten sind direkt über „Mein xVAULT“ erreichbar. Im Sender-Kontextmenü kann einer der sieben Visuals-Modi oder die globale Vorgabe gespeichert werden. Die vorhandene Ein/Aus-Einstellung und Plattformprüfung gelten weiterhin; bewusst während der Wiedergabe geänderte Modi werden beim Beenden nicht überschrieben.

Der Systemcheck unter „Mein xVAULT“ und „Werkzeuge / Hilfe und Problembehebung“ bündelt Updateangebot, Originalstatus, Sync mit ausstehenden Änderungen/Konflikten und erforderliche Abhängigkeiten. Eine explizit gestartete Hintergrundprüfung testet Update-Server, Sync-API, TMDb und Radio Browser mit kurzen Zeitlimits. Reparaturen führen zu den bestehenden bestätigten Aktionen; die Ansicht installiert selbst nichts.

### Radio (ab Nightly 2026.10.27.2)

**Radio** verwendet Kodis Audioplayer, MusicInfoTag, Bildcache, Dialoge, Einstellungen und zentrale Favoriten. Es wird kein zusätzlicher Player und keine eigene Favoritendatenbank verwendet. Der vorhandene xVAULT-Favoritenabgleich kann diese Kodi-Favoriten mit übernehmen. „Zuletzt gehört“ und die Audioformat-Vorgabe bleiben gerätelokal.

Die Senderquelle ist [Radio Browser](https://api.radio-browser.info/). Zugelassen sind ausschließlich `countrycode=DE` und `lastcheckok=1`. Dies ist keine Garantie für die aktuelle Erreichbarkeit; vor Wiedergabe werden API-Status und Stream erneut geprüft. Auch Suche und Favoriten umgehen diesen Filter nicht.

Genres werden aus API-Tags abgeleitet; bekannte Senderfamilien aus Namen und Homepage-Domains. Genre und Familie sind kombinierbar. Qualitätsvarianten desselben Programms werden zusammengefasst. Votes gehören zum führenden API-Eintrag und werden nicht über Varianten addiert. Sortierung: Votes, Name oder höchste Bitrate. Eine bestätigte Abstimmung wird genau einmal gesendet; ein Verbindungsfehler führt zu keiner automatischen Wiederholung. Radio Browser begrenzt Stimmen pro Sender/IP auf zehn Minuten. Wiedergaben werden als Aufruf gemeldet. Radio Browser und Streamserver sehen dabei wie bei einem normalen Radioabruf die öffentliche IP-Adresse.

Die Senderliste wird sechs Stunden zwischengespeichert. Bei API-Ausfall wird höchstens eine 48 Stunden alte Liste mit Hinweis verwendet. Die Wiedergabe verlangt weiterhin eine erfolgreiche aktuelle Senderprüfung. Eine Verified-Kennzeichnung oder zusätzliche Betreiber-Metadaten sind nicht erforderlich.

Dublettenerkennung: Identische Streamadressen und frisch bestätigte Weiterleitungsziele werden zusammengefasst. Qualitätsvarianten benötigen passende Namen und dieselbe Betreiber-Domain. Bekannte Spartensender mit unterschiedlichen Programmkennungen bleiben getrennt, auch wenn fehlerhafte API-Einträge dieselbe URL angeben. Alle Sender-UUIDs und Suchnamen bleiben erhalten; Favoriten und Hörverlauf können weiterhin über alte IDs aufgelöst werden. Doppelte Zielstreams werden bei der Variantenwahl nur einmal versucht.

Der Kodi-Hintergrunddienst prüft nach einem Radioaufruf nur plausible Namensvarianten, höchstens sechs URLs pro Durchlauf mit 15 Sekunden Pause zwischen Durchläufen. Bei Wiedergabe werden keine neuen Prüfungen gestartet. Die Liste selbst wartet nicht auf Streamprüfungen. Erfolgreiche Ziele gelten 24 Stunden, Fehler werden sechs Stunden zurückgestellt. Beim nächsten Öffnen einer Liste wird der aktuelle Abgleich berücksichtigt. Für eindeutig benannte Regiocast-Streamadressen werden ausschließlich bekannte Messparameter bei der Identitätsbildung ignoriert; die Wiedergabe-URL bleibt unverändert. Andere Query-, Programm- und Zugangswerte bleiben Bestandteil der Identität.

Lokale Regressionstests: `python -m unittest tools.tests.test_radio`. Öffentliche Teststimmen werden nicht abgegeben.

## Originalstatus und Updatekanäle

Die offizielle Repository- und Updateadresse ist `https://xvault.repowork.de/`. Ein Netzfehler gilt nicht als Nachweis einer veraenderten Installation.

Unter **Werkzeuge > Updates und Version > Version und Originalstatus anzeigen** zeigt xVAULT die neu berechneten SHA-256-Dateihashes, den signierten Referenzstand, KodiBox-Merkmale, die Versionsplausibilitaet und den letzten Updatecheck. Die Pruefung laeuft beim Hauptstart und Service-Start sowie an Wiedergabe-, Update- und Support-Einstiegspunkten. Bekannte KodiBox-Kopien werden von einem unveraenderten Originalpaket innerhalb einer KodiBox-Umgebung unterschieden. Das Diagnosepaket enthaelt den Herkunftsstatus direkt in `environment.json`.

**Release** verwendet `YYYY.MM.DD.1`, **Nightly** Revisionen ab `YYYY.MM.DD.2`. Die Auswahl gilt pro Geraet und wird nicht mit dem Konto synchronisiert. Releases werden alle sechs Stunden, Nightlys stuendlich im Hintergrund geprueft; die manuelle Pruefung ist jederzeit verfuegbar. Standard ist Benachrichtigung. Optional werden echte Vorwaertsupdates im Leerlauf installiert. Reparaturen und Rueckwechsel auf eine niedrigere Version verlangen eine ausdrueckliche Bestaetigung. Die eigenen Pruefungen verwenden nicht Kodis globale Update-Einstellung; Kodis xVAULT-Repository wird auf den gewaehlten Kanal ausgerichtet.

ZIP-SHA-256, signiertes Dateimanifest und tatsaechlich installierte Dateien werden getrennt geprueft. Die Installation wird vorbereitet, erneut validiert und durch einen separaten Helfer mit Sicherung und Ruecksetzung ausgefuehrt. Persoenliche Daten unter `addon_data` bleiben ausserhalb des Pakettauschs.

### Pakete bauen und signieren

Zum Bauen wird Python mit `cryptography` sowie der private Release-Schluessel aus `XVAULT_SIGNING_KEY` benoetigt. Lokal wird ersatzweise die ignorierte Datei `tools/diagnostics/private/release-signing-key.pem` verwendet. Dieser Schluessel darf niemals ins Repository oder Add-on gelangen und muss separat gesichert werden. Der oeffentliche Pruefschluessel ist in `resources/lib/release_security.py` hinterlegt. `python -B tools/build_kodi_zip.py` erzeugt reproduzierbare ZIPs, signierte Kanaldateien, versionsbezogene Dateimanifeste und getrennte Kodi-Kanalindizes. Fuer eine Nightly wird die Quellversion vor dem Build auf eine Tagesrevision ab 2 gesetzt; Nightlys ersetzen weder den Release-Kanal noch dessen Downloadseite. Bereits gebaute Versionen werden nicht mit anderen Bytes wiederveroeffentlicht. Nur fuer noch unveroeffentlichte lokale Entwuerfe erlaubt `XVAULT_ALLOW_DRAFT_REBUILD=1` einen erneuten Build derselben Versionsnummer.

## Versionshistorie

Die folgenden Einträge sind zeitlich absteigend geordnet: neueste Version zuerst. Aussagen über damalige Release- und Nightly-Stände sowie frühere Funktionsweisen beschreiben den jeweiligen historischen Stand. Die aktuell gültigen Versionen stehen unter [Aktuelle Versionen](#aktuelle-versionen).

### Januar 2027

#### Nightly 2027.01.01.2

- „Stream auswählen · xVAULT“ öffnet die vorhandene manuelle Quellenauswahl direkt im Kontextmenü von Filmen und einzelnen Folgen in TMDb-Helper-Widgets auf der Kodi-Startseite.

- Der normale Klick verwendet weiterhin den eingestellten TMDb-Helper-Player mit der gewählten xVAULT-Standard-Aktion. Der neue Eintrag ist sichtbar, wenn der Skin für das Widget Kodis reguläres Kontextmenü öffnet.

- Im isolierten lokalen Windows-Kodi 22 RC1 mit TMDb Helper 6.22.7 live mit Film und Serien-Special S00E02 geprüft. Über das Kontextmenü lief jeweils der ausgewählte englische 1080p-Testclip. Beim normalen Klick startete der deutsche 720p-Testclip per Autoplay ohne Quellendialog.

#### Release 2027.01.01.1

- Frohes neues Jahr! Ich wünsche euch für 2027 Gesundheit, Glück und viel Freude beim Schauen und Hören. Danke für eure Rückmeldungen und fürs Testen.

- Die Neujahrs-Release-Edition übernimmt den freigegebenen Funktionsstand der Nightly 2026.12.31.2 als stabilen Release.

- „Stream auswählen“ öffnet für Filme und Folgen die Treffer aus dem Quellen-Cache. Sprache und Auflösung lassen sich filtern. „Weitere Quellen suchen“ fragt zusätzliche Varianten ab. Scheitert eine gewählte Quelle, erscheint wieder die Auswahlliste. Beim nächsten regulären Start gilt die gespeicherte Standard-Aktion.

- Unter „Suche & Quellen → Qualität & Trefferliste → Auflösungen gezielt auswählen“ lassen sich 4K, 1440p, 1080p, 720p, SD und unbekannte Auflösungen einzeln zulassen. Blendet der Filter alle verfügbaren Treffer aus, öffnet „Alle Qualitäten für diese Suche anzeigen“ die manuelle Auswahl aus denselben Treffern mit den gewählten Sprach- und Hosterfiltern.

- KellerKino ergänzt standardmäßig die Suche nach Filmen und Serien. xVAULT vergleicht Titel, Erscheinungsjahr und verfügbare IMDb-Angaben. Bei Serien muss auch die Staffel- und Folgenummer passen. Fehlende Auflösungsangaben erscheinen als „Auflösung unbekannt“.

- Bei einem vorübergehenden OHA-Ausfall übernimmt Huhu die deutsche LiveTV-Senderliste und die zugehörige Streamauflösung.

- Beim Stoppen oder schnellen Wechsel eines Videos ordnet xVAULT die gespeicherte Position der richtigen Wiedergabe zu. Beim Schließen von Kodi beendet der Hintergrunddienst laufende Update-Arbeiten. Nach einem zurückgenommenen Installationswunsch kann er die Hintergrundarbeit fortsetzen.

- Die Radio-Visualisierung unterscheidet Radiosender von anderen Audio- und Videostarts. Trakt akzeptiert einen nachweislich bereits erfassten Abschluss. Der Serien-Radar behält bestätigte Ergebnisse bei fehlgeschlagenen Prüfungen und versucht es später erneut. Vorübergehende Fehler bei OHA, MoFlix, FilmFans und SerienFans werden gezielter behandelt.

- Das Paket deklariert Deutsch und Englisch als Inhaltssprachen. Das offizielle Repository 1.0.4 verwendet die Adresse xvault.repowork.de.

- Am freigegebenen Nightly-Stand bestanden 569 automatisierte Tests, einer wurde übersprungen. In Windows-Kodi 22 RC1 und auf Fire TV mit Kodi 21.3 wurde eine Folge von Deutsch in 720p auf Englisch in 1080p gewechselt und bei rund 3:18 Minuten fortgesetzt. Die nächste Folge startete per Autoplay wieder auf Deutsch. Fünf Huhu-Nachrichtensender wurden bei simuliertem OHA-Ausfall in Windows-Kodi live abgespielt.

### Dezember 2026

#### Nightly 2026.12.31.2

- „Stream auswählen“ öffnet für Filme und Folgen die Treffer aus dem Quellen-Cache und bietet Filter für Sprache und Auflösung. „Weitere Quellen suchen“ fragt zusätzliche Varianten ab. Die normale Wiedergabe verwendet weiterhin die gespeicherte Standard-Aktion. Ist die gewählte Quelle nicht erreichbar, erscheint wieder die Auswahlliste.

- Wenn der OHA-Katalog vorübergehend nicht erreichbar ist, lädt LiveTV die deutsche Senderliste von Huhu und verwendet die passenden Stream-Adressen. Fünf Nachrichtensender wurden bei simuliertem OHA-Ausfall in Windows-Kodi live abgespielt.

- xVAULT beendet laufende Update-Arbeiten beim Schließen von Kodi und kann die Hintergrundarbeit nach zurückgenommenem Installationswunsch fortsetzen. Beim Stoppen oder schnellen Wechsel eines Videos wird die Position der richtigen Wiedergabe zugeordnet.

- Die Radio-Visualisierung unterscheidet Radiosender von anderen Audio- und Videostarts. Trakt behandelt einen nachweislich bereits erfassten Abschluss als Erfolg und zeigt sonstige Konflikte weiterhin an.

- Temporäre Fehler bei OHA, MoFlix, FilmFans und SerienFans werden gezielter behandelt. Der Serien-Radar behält bestätigte Ergebnisse bei fehlgeschlagenen Prüfungen und versucht es später erneut.

- 569 automatisierte Tests bestanden, einer wurde übersprungen. In Windows-Kodi 22 RC1 und auf dem Fire TV mit Kodi 21.3 wurde eine Folge von Deutsch in 720p auf Englisch in 1080p gewechselt und bei rund 3:18 Minuten fortgesetzt. Die nächste Folge startete wieder per Autoplay auf Deutsch. Der 1080p-Testfilm lief in abschließenden Fire-TV-Tests direkt in Kodi und über „Stream auswählen“ durch.

#### Nightly 2026.12.30.2

- Das Add-on-Paket deklariert Deutsch und Englisch als Inhaltssprachen. Im lokalen RepoWork-Paketscan entfällt damit die Warnung über das fehlende Sprachfeld.

- Windows-Kodi 22 RC1 erkannte das Add-on mit dem ergänzten Sprachfeld. Das Hauptmenü und „Werkzeuge → Updates und Version“ ließen sich per JSON-RPC öffnen.

#### Nightly 2026.12.29.2

- KellerKino ergänzt die Quellensuche für Filme und Serien. Die Quelle ist standardmäßig aktiv und lässt sich unter „Quellen verwalten → Filme & Serien“ umschalten.

- xVAULT gleicht Katalogtreffer anhand von Titel, Erscheinungsjahr und verfügbaren IMDb-Angaben ab. Bei Serien wird genau die angefragte Staffel und Folge übernommen. Fehlende Auflösungsangaben erscheinen als „Auflösung unbekannt“.

- Im lokalen Windows-Kodi 22 RC1 wurden die KellerKino-Einträge für Inception, Forrest Gump, Fight Club und Yellowjackets S02E01 mit öffentlichen Katalog- und Player-Metadaten geprüft. Nach der Quellenwahl startete Kodi jeweils einen stummen lokalen Testclip.

#### Nightly 2026.12.26.3

- Unter „Suche & Quellen → Qualität & Trefferliste → Auflösungen gezielt auswählen“ lassen sich 4K, 1440p, 1080p, 720p, SD und unbekannte Auflösungen einzeln zulassen. Der Filter gilt für Filme und Folgen im Dialog, im Verzeichnis und bei Autoplay. Ohne Mehrfachauswahl gilt die gespeicherte Obergrenze „Höchste Qualität“.

- Wenn die Auflösungsauswahl alle sonst verfügbaren Treffer ausblendet, öffnet „Alle Qualitäten für diese Suche anzeigen“ einmalig die manuelle Quellenwahl aus denselben Suchtreffern. Die Sprach- und Hosterfilter bleiben dabei aktiv.

- Die Auswahl nutzt vorhandene Qualitätsangaben vor dem Trefferlimit. Allgemeines „HD“ zählt in der Mehrfachauswahl als unbekannt. Geänderte Häkchen werden auf die bereits zwischengespeicherten Suchtreffer angewendet.

- Im isolierten Windows-Kodi 22 RC1 wurden die Quellenliste, die Cache-Wiederverwendung, die manuelle Freigabe und der Wiedergabestart bei Autoplay mit kontrollierten lokalen Quellen geprüft.

#### Nightly 2026.12.26.2

- Der automatisierte Test zur Auswahl der nativen Radio-Visualisierung gibt Betriebssystem, Prozessorarchitektur, Zeigergröße und Kodi-Version explizit vor. Damit kann er auch auf ARM64 zuverlässig ausgeführt werden.

- Die Änderung aus Pull Request #12 betrifft die Entwicklungs- und Testumgebung. Die Bedienung in Kodi entspricht Nightly 2026.12.24.2.

- Die relevanten Tests bestanden unter Windows sowie mit simulierter Linux-x86-64- und ARM64-Plattform.

#### Nightly 2026.12.24.2

- „Serien fortsetzen“ und der Serien-Radar bleiben während der regelmäßigen Hintergrundprüfung bedienbar. Die Prüfung speichert ihre Ergebnisse im Cache. Beim nächsten Öffnen zeigt die Liste den neuen Stand.

- Nach dem Folgenende wird die gerade gesehene Serie vorrangig geprüft. Die nächste ausgestrahlte, ungesehene Folge erscheint automatisch in derselben Liste. Einmal „Zurück“ führt zu „Mein xVAULT“. Eine manuell gestartete Prüfung auf deutsche Quellen meldet ihr Ergebnis per kurzer Benachrichtigung.

- Die Nightly enthält dieselbe Korrektur wie Release 2026.12.24.1. Die Hintergrundprüfung und der Rücksprung nach dem natürlichen Ende eines Testvideos wurden mit kontrollierten Folgenmetadaten in Windows-Kodi 22 RC1 und auf Fire TV mit Kodi 21.3 geprüft.

#### Release 2026.12.24.1

- „Serien fortsetzen“ bleibt während der Hintergrundprüfung bedienbar. Regelmäßige Prüfungen speichern ihre Ergebnisse im Cache, ohne die offene Liste neu zu laden. Beim nächsten Öffnen ist der neue Stand sichtbar.

- Nach dem Folgenende wird die gerade gesehene Serie vorrangig geprüft. Die nächste ausgestrahlte, ungesehene Folge erscheint in derselben Liste unter „Serien fortsetzen“ oder im „Serien-Radar“. Einmal „Zurück“ führt zu „Mein xVAULT“. Eine manuell gestartete Prüfung auf deutsche Quellen meldet ihr Ergebnis per kurzer Benachrichtigung.

- „Mein xVAULT“ trennt angefangene Filme von Serien. Unterbrochene Folgen behalten ihre Position. Ein indizierter Verlauf überspringt gesehene Folgen, blendet aufgeholte Serien aus und beschleunigt den Listenaufbau. Vorhandene Poster werden aus dem Cache geladen.

- „Deutsch zuerst (MULTI und Englisch anzeigen)“ sortiert Treffer nach DE, MULTI, EN und optional unbekannter Sprache. Das Trefferlimit berücksichtigt je einen verfügbaren MULTI- und EN-Treffer. Autoplay verwendet dabei DE und MULTI, englische Treffer sind manuell auswählbar. AniWorld behält GER-SUB und ENG-SUB getrennt für Quellenliste und gezieltes Autoplay.

- Wiedergabe und Quellenwahl: xVAULT liest das überarbeitete VOE-Playerformat und prüft MP4- oder HLS-Streams. Dialog und Verzeichnis bleiben bei der manuell gewählten Quelle. Kodi 22 zeigt Quellen auch bei unbekannter Audio-Kanalzahl an.

- Der Release übernimmt die weiteren Verbesserungen aus Nightly 2026.12.16.2 seit Release 2026.12.07.1. Dazu gehören die schnellere Quellensuche, begrenzte Anbieterprüfungen, schrittweiser LiveTV-EPG, robusterer Geräteabgleich, Download-Prüfungen und Korrekturen an der Updatevorbereitung. Der unabhängige Nightly-Kanal bleibt bei 2026.12.16.2.

- Die Korrektur für die Serienliste wurde mit isolierten Folgenmetadaten und einem lokalen Testvideo in Windows-Kodi 22 RC1 und auf Fire TV mit Kodi 21.3 geprüft. Die Hintergrundprüfung blieb ohne Ladebildschirm. Die nächste Folge und der Rücksprung zu „Mein xVAULT“ wurden nach natürlichem Wiedergabeende bestätigt.

#### Nightly 2026.12.16.2

- Nach Ende einer Folge aus „Serien-Radar“ oder „Serien fortsetzen“ kehrt xVAULT zur selben Liste zurück. Dort erscheint die nächste ausgestrahlte, ungesehene Folge. Einmal „Zurück“ führt zu „Mein xVAULT“.

- Die gerade gesehene Serie wird im Hintergrund zuerst geprüft. Eine als gesehen gespeicherte Folge verschwindet aus den Vorschlägen. Während einer ausstehenden oder fehlgeschlagenen Prüfung bleibt die Statusmeldung in der Serienliste sichtbar. Die Radar-Prüfung auf deutsche Quellen folgt separat.

- Kodi 22 kann Quellen auch bei unbekannter Audio-Kanalzahl in der Quellenliste anzeigen.

- Beide Menüwege mit kontrollierten Folgenmetadaten und einem lokalen Testvideo bis zum natürlichen Wiedergabeende geprüft. Nach Ende von S01E01 erschien S01E02 in der offenen Liste nach rund 3 Sekunden in Windows-Kodi 22 RC1 und nach rund 6 Sekunden auf Fire TV mit Kodi 21.3. Einmal „Zurück“ führte in allen vier Durchläufen zu „Mein xVAULT“.

#### Nightly 2026.12.14.3

- Neue Option „Deutsch zuerst (MULTI und Englisch anzeigen)“ unter Suche & Quellen. Verfügbare Treffer erscheinen in der Reihenfolge DE, MULTI, EN und optional unbekannte Sprache.

- Das vorhandene Trefferlimit sichert nach den Qualitäts-, Hoster- und Identitätsprüfungen je einen Platz für den bestplatzierten verfügbaren MULTI- und EN-Treffer. Bei 20 Plätzen und genügend deutschen Treffern ergibt das 18 DE, 1 MULTI und 1 EN. Fehlende Alternativen geben ihren Platz für andere zulässige Treffer frei.

- Autoplay verwendet deutsche und mehrsprachige Treffer. Englische Treffer lassen sich manuell wählen. Bei Anbietern mit getrennten Sprachabrufen bleibt der bisherige deutsche Anfrageumfang erhalten.

- Mit kontrollierten Quellen in Windows-Kodi 22 RC1 und auf Fire TV mit Kodi 21.3 geprüft: 20 Ergebnisse in der gewünschten Verteilung mit leerem, RAM- und Datei-Cache. Der echte SerienStream-Abruf von Scrubs S02E01 lieferte auf beiden Geräten je eine DE- und EN-Quelle. Auf Fire TV dauerte dieser Abruf im Test 3,59 s mit leerem Ergebnis-Cache und 0,03 s aus dem Datei-Cache.

#### Nightly 2026.12.14.2

- VOE-Quellen wieder auflösen, wenn zwischen den eingebetteten Player-Daten und dem Loader zusätzliche Skripte stehen. xVAULT prüft den gelieferten HLS- oder MP4-Medienstream vor dem Start.

- Bei manueller Auswahl in Dialog und Verzeichnis bleibt xVAULT bei der gewählten Quelle. Bei einem Fehler nennt die Meldung Hoster und Anbieter. Autoplay kann weiterhin automatisch weitere Quellen versuchen.

- Im lokalen Windows-Kodi 22 RC1 wurde der zuvor fehlgeschlagene VOE-Stream aus dem Supportpaket über die manuelle xVAULT-Auswahl abgespielt. Wiedergabe und Fortschritt wurden bestätigt. InputStream Helper blieb unverändert.

#### Nightly 2026.12.12.7

- „Serien fortsetzen“ nutzt den indizierten Wiedergabeverlauf, statt ihn für jeden Eintrag erneut einzulesen und zu durchsuchen. Das verkürzt besonders auf dem Fire TV den Listenaufbau.

- Serien mit bestätigtem Stand ohne weitere ausgestrahlte ungesehene Folge werden ausgeblendet. Wenn die Hintergrundprüfung eine neue Folge findet, erscheint die Serie wieder. Begonnene Folgen bleiben an der gespeicherten Position verfügbar.

- Serienbilder aus dem Cache verwenden, auch wenn der gespeicherte Vorschlag für die nächste Folge veraltet ist. Fehlende TMDb-IDs und Poster älterer Verlaufseinträge im Hintergrund ergänzen, sofern sich die Serie eindeutig zuordnen lässt.

- FilmFans und SerienFans begrenzen ihre Anfragezeit und lesen jeden benötigten Indexbuchstaben einmal. Bei einer verweigerten Suchanfrage werden die Anbieter vorübergehend zurückgestellt. Bereits gefundene Quellen bleiben auch bei einem späteren Abruffehler erhalten. Beide Dienste verlangten beim Live-Test auf dem Fire TV weiterhin eine Cloudflare-Browserprüfung und lieferten dort keine Treffer.

- Die Anbieterprüfung unterscheidet vorübergehende Serverantworten und DNS-Verbindungsprobleme. Veraltete StreamCloud-Standardadressen werden migriert.

- Startmenü und persönlicher Bereich übergeben ihre Metadaten über Kodis aktuelle Videoschnittstelle. Kodi übernimmt die gespeicherte Episodenansicht. Die Positionswiederherstellung fokussiert nur sichtbare Steuerelemente. Deutsche Benachrichtigungen verwenden korrekte Umlaute.

- 249 gezielte automatisierte Tests bestanden. Im isolierten Windows-Kodi 22 RC1 wurden die Einträge beim Ausblenden und Wiedererscheinen, Serienbilder, gespeicherte Wiedergabepositionen und Anbieterfehler live geprüft. Für erfolgreiche FilmFans- und SerienFans-Treffer wurden kontrollierte Testantworten verwendet. Auf dem Fire TV mit Kodi 21.3 wurden Listenaufbau, Cachebilder, TMDb-Hintergrundabruf und Zugriffsfehler beider Anbieter mit echten Antworten geprüft. Die beobachteten Fehler im Android-Videodecoder sind unabhängig von dieser Nightly weiterhin reproduzierbar.

#### Nightly 2026.12.12.2

- „Serien fortsetzen“ und die Startseiten-Vorschau überspringen alle bereits gesehenen Folgen derselben Serie. Ein alter Cachevorschlag erscheint auch bei einem fehlgeschlagenen Hintergrundabruf nicht erneut. Eine begonnene Folge bleibt an der gespeicherten Position fortsetzbar.

- Quellensuche und Wiedergabe: Ergebnisse abgeschlossener Suchaufgaben direkt übernehmen und verspätete Ergebnisse bei Abbruch oder Zeitlimit zurückhalten. Die Wiedergabe verwendet die URL des gewählten Auflösungsversuchs. KinoX prüft seine Domain erst bei einer eigenen Suche und nutzt nach einer Neuprüfung die aktualisierte Adresse.

- LiveTV und LiveTV lite: EPG schrittweise einlesen, Logos und Favoriten pro Liste zusammen erfassen und gespeicherte Senderdaten atomar schreiben. Gleichzeitige Anbieterprüfungen im Kodi-Dienst begrenzen und vorübergehende HTTP-Fehler ohne Suchsperre behandeln. Genre-Filter gelten jeweils für den passenden Eintrag.

- Mein xVAULT und Geräteabgleich: Wiedergabeverlauf und Sichtbarkeit für ganze Listen lesen. Ersten Abgleich nach einem Verbindungsfehler zuverlässig wiederholen und lokale Wiedergabestände beim Öffnen weiterhin nutzen. Gesehen-Status gleichnamiger Medien anhand ihrer IDs unterscheiden, Titel mit Anführungszeichen zuverlässig speichern und Favoriten und Profildateien gegen unvollständige Schreibvorgänge absichern.

- Downloads und Netzwerk: Teilantworten und vollständige Zieldateien prüfen, laufende Antworten zuverlässig schließen und Wartezeiten pro Verbindung begrenzen. pyLoad verarbeitet Anfragen und Antworten unter Python 3 korrekt. JDownloader-Aufrufe haben eigene Zeitlimits. Cookie- und HTML-Dateien werden atomar gespeichert.

- Metadaten und Updates: Suchtreffer beim TMDb-Rückfall ohne Jahr erhalten. Signierte Updatepakete beim Entpacken mit weniger Spitzenspeicher prüfen und die lokale Installationssperre auch bei fehlgeschlagenen Vorbereitungen freigeben. Inaktiven Remote-Debug-Eintrag entfernen.

- Das Repository enthält auch die optimierte PHP-Geräteabfrage. Änderungen am laufenden Sync-Dienst benötigen eine gesonderte Serverbereitstellung.

- 437 automatisierte Tests am zusammengeführten Stand bestanden. Ein Test für echte Datenbank-Zeilensperren erfordert MariaDB/MySQL.

- Live im lokalen Windows-Kodi 22 RC1 mit isoliertem Profil geprüft: 14 Menürouten, Favoriten in LiveTV und LiveTV lite, lokale MP4-Wiedergabe und der aus dem Fire-TV-Verlauf nachgestellte Fall einer bereits gesehenen Simpsons-Folge. Der alte Vorschlag verschwindet und eine ungesehene Testfolge wird korrekt angeboten. Im Audit bestanden zusätzlich native Audio- und Presetprüfungen auf Windows und Fire TV ARMv7. Vollständige Wiedergabetests externer Hoster sowie Tests produktiver Sync- und Download-Konten stehen aus.

#### Nightly 2026.12.10.2

- Mein xVAULT nach Medienart gliedern: Filme fortsetzen zeigt nur angefangene Filme; Serien fortsetzen bündelt je Serie die unterbrochene oder nächste ausgestrahlte ungesehene Folge. Der bisherige gemischte Sammelpunkt entfällt.

- Eine unterbrochene Serienfolge sofort aus dem lokalen Verlauf anbieten und ihre genaue Staffel, Folge und gespeicherte Position erhalten. Nach Abschluss folgt die nächste Folge. Veraltete Vorschläge werden bei geändertem Verlauf zurückgehalten; auch Specials und Serien ohne TMDb-ID bleiben lokal fortsetzbar.

- Fünf eigene transparente Listen-Icons im schlichten Estuary-Stil: Filme fortsetzen, Serien fortsetzen, Serien-Radar, Meine Radiofavoriten und Zuletzt gehörte Sender. Die großen Vorschaubilder und Senderlogos bleiben unabhängig davon.

- Startseiten-Vorschau, einzeln schaltbare Anzeigeoptionen und Ausblenden-Kontextaktion an die getrennten Bereiche anpassen. Bestehende Einstellungswerte und Fortschrittsdaten bleiben erhalten. README, Downloadseite und Handbuch entsprechend aktualisieren; historische Hinweise bleiben erhalten.

- 96 gezielte automatische Tests vor dem Build bestanden; Regressionstests für Film-/Serientrennung, Specials, lokale Wiederaufnahme ohne Cache, veraltete Folgevorschläge, genau einen Eintrag je Serie, fehlende TMDb-ID, ausgeblendete Titel und Positionsreset ergänzt.

- Live in den installierten Kodi-Versionen auf Windows-PC, Android-Smartphone per USB-ADB und Fire TV per Netzwerk-ADB mit isolierten Testdaten geprüft: fünf native Listen-Icons, getrennte Film-/Serienlisten, tatsächliche lokale Testvideo-Wiederaufnahme bei 10:00 und anschließender Vorschlag S02E04 nach Abschluss von S02E03. Kein neuer vollständiger Wiedergabetest externer Hoster; die gemeldeten Serien-Streamabbrüche sind separat zu untersuchen.

#### Nightly 2026.12.07.2

Nightly `2026.12.07.2`: Die Sprachauswahl bietet zusätzlich **Deutsch untertitelt (GER-SUB)** und **Englisch untertitelt (ENG-SUB)**. Tonspur und Untertitelsprache werden getrennt geführt. Im Modus „Nur passende Sprache anzeigen“ bleiben ausschließlich bestätigte passende Untertitelvarianten sichtbar; „Sprache bevorzugen“ sortiert sie vor. Autoplay verwendet bei diesen beiden Optionen immer nur bestätigte passende Untertitelquellen und wechselt bei fehlenden Treffern nicht automatisch auf die andere Variante. „Unbekannte Sprache anzeigen“ hebt diese Untertitelvorgabe nicht auf. Die Dublettenprüfung erhält Link- und Sprach-ID; alte zusammengefasste Quellenlisten werden einmal neu gesucht.

#### Release 2026.12.07.1

Release `2026.12.07.1` übernimmt den freigegebenen Funktionsstand der Nightly `2026.12.06.2`: Fortsetzen aus Mein xVAULT, Signature einmal je Kodi-Sitzung, korrigierte Stillstandsüberwachung nach dem Zurückspulen, AniWorld-Folgentitel sowie Quellen-Cache, Anbieterprüfungen und Dienst-/Update-Neustart. Der funktionale Code bleibt unverändert; der Nightly-Kanal bleibt bei `2026.12.06.2`.

#### Nightly 2026.12.06.2

Nightly `2026.12.06.2`: AniWorld bestätigt übersetzte Folgentitel über TMDb bei identischer Staffel/Folge. Eine vollständig ausgefilterte Quellenliste löst eine neue Suche aus; Änderungen der Hoster-Sperrliste werden im Cache berücksichtigt. Ungültige Provider-Prüfwerte werden repariert; Hintergrunddienst und Update-Neustart beachten den Wartungszustand.

AniWorld kann abweichende deutsche und englische Folgentitel über die TMDb-Übersetzungen derselben Folge bestätigen. Staffel und Folgennummer müssen weiterhin stimmen; eine fehlgeschlagene Metadatenabfrage lockert die Identitätsprüfung nicht. Die zusätzliche Abfrage erfolgt nur bei einem Titelwiderspruch, mit begrenztem Anfragebudget und zwischengespeicherten Ergebnissen.

Sind sämtliche gespeicherten Quellen gesperrt oder als falsch markiert, startet xVAULT eine neue Suche. Änderungen an der Hoster-Sperrliste erzeugen einen neuen Cache-Schlüssel; die eingestellten Sperren bleiben wirksam.

#### Nightly 2026.12.04.4

Nightly `2026.12.04.4`: Die Stillstandsüberwachung setzt nach Rückwärtssprüngen einen neuen Bezugspunkt. Weiterlaufende Wiedergabe unterhalb der zuvor erreichten Position löst damit keinen falschen 90-Sekunden-Abbruch mehr aus; echte Stillstände werden weiterhin erkannt. Dies gilt unabhängig von Film, Folge oder Hoster.

#### Nightly 2026.12.04.3

Nightly `2026.12.04.3`: Signature einmal pro Kodi-Sitzung beim ersten sichtbaren xVAULT-Start, erneut erst nach vollständigem Kodi-Neustart. Die skinabhängige Launcher-Erkennung entfällt. Persönliche Einträge für Quellenlisten sind nicht mehr als sofort abspielbare Videos markiert; dies verhindert den vorzeitigen Kodi-Wiedergabefehler aus Mein xVAULT. Quellenauswahl und Wiedergabestand bleiben erhalten. Beide Korrekturen wurden im lokalen Kodi live geprüft.

#### Nightly 2026.12.03.2

Nightly `2026.12.03.2`: „Mein xVAULT“ übergibt Folgen und Specials mit demselben internen Serientyp wie die reguläre Suche. SerienStream überspringt Staffel 00 beim Fortsetzen nicht mehr. Folgenmetadaten und gespeicherte Wiedergabeposition bleiben erhalten.

#### Release 2026.12.02.1

Release `2026.12.02.1` übernimmt den freigegebenen Funktionsstand der Nightly `2026.12.01.4`: JD2-Paketnamen und optionaler Zielordner, genaue Hoster-/Sprachübergabe, Signature-Startkorrektur und AniWorld-V2-Unterstützung mit Episoden-/Sprach-/Cachekorrekturen. Der Nightly-Kanal bleibt unverändert bei `2026.12.01.4`.

#### Nightly 2026.12.01.4

Nightly `2026.12.01.4`: AniWorld V2 mit neuer Such-API, Serienpfaden, Hoster-Schaltflächen und Weiterleitungen unterstützen. Stabile genaue Quellenreferenzen, getrennte Sprach-/Untertitelangaben, Cache-Invalidierung und einzelne JD2-Übergabe. 65 gezielte Tests bestanden. Live im lokalen Kodi liefern One Piece, Naruto und Solo Leveling (je S01E01) je 11 Quellen; VOE/Deutsch jeweils bis zum Hoster aufgelöst. Keine vollständigen Wiedergabetests aller Hoster.

#### Nightly 2026.12.01.3

Nightly `2026.12.01.3`: Signature startet nur nach erkennbarer Auswahl des xVAULT-Haupteintrags. Favoriten-Rücksprünge und Menü-Neuaufbauten bleiben ohne Startvideo. Einmalige Startfreigabe statt pauschaler Verlassen-Erkennung. 54 gezielte Tests bestanden; lokal im Kodi als privater Testbuild `2026.12.01.2` live geprüft.

### November 2026

#### Nightly 2026.11.30.2

Nightly `2026.11.30.2`: JDownloader 2 erhält bei SerienStream nur den ausgewählten Hosterlink samt gewählter Sprache. Interne Episodenreferenzen werden vorher aufgelöst; bei Fehlern erfolgt kein Versand der gesamten Episodenseite. Paketnamen und Zielordner bleiben erhalten. 53 gezielte Tests bestanden; kein echter JD2-/LibreELEC-Livetest.

#### Nightly 2026.11.23.2

Nightly `2026.11.23.2`: Der lokale JDownloader 2 erhält Paketnamen aus Film-/Episodenmetadaten und bekannter Qualität sowie auf Wunsch einen Zielordner auf dem JD2-Rechner. Ohne Zielordner bleiben die JD2-Vorgaben erhalten. Keine pauschale Dateiumbenennung; optionale Paketverwalter-Regel im Handbuch. HTTP-Formular und andere Download-Manager mit isoliertem lokalen Endpunkt geprüft, kein erneuter JD2-/LibreELEC-Livetest.

#### Release 2026.11.18.1

Release `2026.11.18.1` übernimmt Nightly `2026.11.17.5`: konfigurierbarer persönlicher Bereich, einheitliche Wiedergabedaten-Verwaltung mit robustem Sync und Kodi-Bibliotheksabgleich sowie Staffel-, Cache-, OHA-, SerienStream- und Movie2K-Korrekturen. Der Nightly-Kanal bleibt unabhängig.

#### Nightly 2026.11.17.5

Nightly `2026.11.17.5`: OHA-Domain normalisieren, SerienStream-Timeouts einzelner Episoden von echten Anbieterausfällen trennen und unvollständige Quellenlisten nach Wiederverfügbarkeit erneut prüfen. Movie2K gleicht Serien-IDs ab und verhindert Treffer der alten Scrubs-Serie bei einer Suche nach Scrubs (2026). Lokal und auf dem Fire TV mit identischen 14 Quellen für Scrubs (2026) S02E01 geprüft; gleicher Programmcode wie im privaten Testbuild 2026.11.17.4.

#### Nightly 2026.11.17.3

Nightly `2026.11.17.3`: Der persönliche Startbereich ist unter **Mein xVAULT** abschaltbar oder um eine Hauptseiten-Vorschau erweiterbar; Standard ist nur der eigene Menüpunkt, ohne doppelte Vorschau im Untermenü. Weiterschauen, nächste Folgen, Radar und Radio sind einzeln schaltbar. Einheitliche Kontextaktionen sind in persönlichen Listen, Film-/Seriensuche, Staffeln, Folgen, Collections, Personensuche und Quellen vorhanden: gesehen/ungesehen, aus Weiterschauen ausblenden (Position behalten), Position zurücksetzen.

**Werkzeuge > Hilfe und Problembehebung > Wiedergabedaten verwalten** bietet das Wiederanzeigen ausgeblendeter Titel, Zurücksetzen aller Positionen, Zurücksetzen von Gesehen-Status und Positionen sowie das Löschen des lokalen Radioverlaufs. Umfassende Änderungen verlangen eine Bestätigung und sichern die betroffenen Wiedergabedateien lokal; Favoriten und Anmeldungen bleiben erhalten. Ausblenden betrifft nur dieses Gerät und Konto. Fortschritts-/Statusänderungen werden bei angemeldetem Geräte-Sync auch offline vorgemerkt; veraltete Geräte-Updates werden als Konflikte behandelt. Während Videos laufen, sind diese manuellen Änderungen gesperrt.

Kodi-Bibliothek: Der Player löscht keine Kodi-Datei-/Bookmark-Datensätze mehr. Mit der Option **Mit Kodis Bibliotheksstatus abgleichen** werden Filme/Folgen ausschließlich über eindeutige IMDb-/TMDb-IDs verbunden, bei Folgen zusätzlich über Staffel und Folge. Änderungen bekannter Bibliothekseinträge werden über Kodis Benachrichtigungen übernommen. Native Gesehen-Aktionen auf reinen Plugin-Einträgen ohne Bibliotheks-ID kann Kodi nicht zuverlässig an xVAULT melden; hierfür stehen überall die xVAULT-Kontextaktionen bereit. [Umsetzung und Testnachweise](tools/diagnostics/PLAYBACK_MANAGEMENT_2026-11-17.md).

Nightly `2026.11.17.3`: Megakino gleicht die angeforderte Serien-Staffel mit Suchtreffern und Detailseite ab. SerienStream speichert die genaue Episode-/Hoster-Referenz und erneuert den kurzlebigen Link erst bei Auswahl. Die Quellenliste kann dadurch ohne neue Anbietersuche aus dem RAM- oder Datenträger-Cache erscheinen. Der Quellen-Cache ist vom konfigurierbaren HTML-Webseitencache getrennt; nach einem Versions- oder Anbieterwechsel wird die Liste einmal neu aufgebaut. [Prüfung mit Daryl Dixon](tools/diagnostics/DARYL_EPISODES_CACHE_2026-11-17.md).

#### Release 2026.11.17.1

Release `2026.11.17.1` übernimmt den vollständigen geprüften Funktionsstand der Nightly `2026.11.16.5`: persönlicher Startbereich, Gerätewechsel mit Fortschritt, Serien-Radar, Radio-Hörbereich und Systemcheck sowie die nachfolgenden Quellen-, Collections-, Wiederaufnahme-, Signature- und Wiedergabekorrekturen. Der Nightly-Kanal bleibt unabhängig.

#### Nightly 2026.11.16.5

Nightly `2026.11.16.5` korrigiert den allgemeinen Film-/Serienstartfehler aus `2026.11.16.3`. Erfolgreich aufgelöste Quellen konnten wegen eines verdeckten `uuid`-Imports nicht starten. Der vollständige Startpfad ist mit und ohne Geräte-Sync abgesichert; Resident Evil, Matchbox und The Fix wurden lokal über VOE und Byse geprüft. Der Programmcode entspricht dem privaten Testbuild `2026.11.16.4`. Nutzer der betroffenen Nightly sollten auf `2026.11.16.5` aktualisieren.

#### Nightly 2026.11.16.3

Nightly `2026.11.16.3`: Sitzungszuordnung für Film-/Serienwiedergaben beim direkten Wechsel zwischen laufenden Videos. Ein abgelöster Player darf die neue Wiedergabe nicht steuern. Untersuchung und lokale Testnachweise: [Wiedergabewechsel](tools/diagnostics/PLAYBACK_OWNERSHIP_2026-11-16.md).

#### Nightly 2026.11.16.2

**Einschalten:** Die Filmerkennung übergibt den vollständigen Titel und das Jahr der gefundenen Anbieterkarte sowie Metadaten der verlinkten Detailseite an die zentrale Identitätsprüfung. Ein gemeinsamer Titelanfang vor einem Bindestrich reicht nicht mehr. Jahr-/IMDb-Widersprüche bleiben ausgeschlossen. Ist die Detailseite vorübergehend nicht erreichbar, werden ausschließlich die bereits beobachteten Werte der Anbieterkarte verwendet, keine Daten aus der Suchanfrage erfunden. Im lokalen Kodi mit „Alien – Das unheimliche Wesen aus einer fremden Welt“ (1979) live geprüft.

**Signature:** Das mitgelieferte achtsekündige 1080p-Video wird beim Einstieg in xVAULT mit Kodis Player abgespielt. Unter Werkzeuge > Einstellungen > xVAULT-Einstellungen > Schnellstart > Signature lässt sich die standardmäßig aktivierte Funktion abschalten. Signature benötigt eine vor dem Menüaufbau erkannte Startauswahl des xVAULT-Haupteintrags auf Kodis Startseite oder im Add-on-Browser. Rücksprünge aus Favoriten, Untermenüs, leere Container und erneute Menüaufbauten lösen das Video nicht aus. Bei unklarem Aufrufursprung bleibt es aus; die einmalige Startfreigabe wird nach Verwendung verbraucht. Bereits laufende Medien werden nicht ersetzt. Die Videodatei bleibt unverändert und liegt lokal im Add-on; keine externe Videoverbindung ist erforderlich. Eine begleitende `signature.noautosubs` verhindert bei unterstützenden Untertitel-Diensten die automatische Suche für diesen kurzen Clip.

Die automatische Stream-Wiederaufnahme löst bei einem erkannten Fehler, vorzeitigem Ende oder 90 Sekunden Stillstand dieselbe zuvor gewählte Film-/Serienquelle frisch auf. Kodis native StartOffset-Eigenschaft übernimmt die letzte Position ohne neue Fortsetzen-Abfrage. Maximal zwei Versuche pro Sitzung; die Auflösung ist auf 20 Sekunden je Versuch begrenzt, der Start auf 45 Sekunden. Der Dialog ist abbrechbar. Live-Streams und Quellen ohne bekannte Dauer werden nicht neu gestartet. In den letzten zehn Sekunden beziehungsweise letzten zwei Prozent erfolgt kein automatischer Neustart. Stoppen oder der Start eines anderen Videos beendet die Wiederherstellung. Nach erfolgter Wiedergabe wird nicht unbemerkt auf eine andere Quelle gewechselt. Unter Einstellungen > Wiedergabe > Streamabbrüche automatisch wiederaufnehmen kann die Funktion abgeschaltet werden. Lokal auf Kodi 22 RC1 und Fire TV / Kodi 21.3 mit kontrollierten Verbindungsabbrüchen geprüft.

#### Nightly 2026.11.15.2

Nightly `2026.11.15.2` behebt den vorzeitigen Kodi-Wiedergabeversuch beim Öffnen eines Collection-Films mit Standardaktion Verzeichnis. Fehlerhafte Quellen werden einzeln statt hosterweit gesperrt: Löschmeldungen 24 Stunden, HTTP 404/410 30 Minuten, vorübergehende Netzwerk-/TLS-/Serverfehler fünf Minuten. Bekannte Fehler werden bei erneuten Aufrufen und Ersatzquellen übersprungen; andere Uploads desselben Hosters bleiben verfügbar. Die TLS-Prüfung bleibt aktiv. Dies repariert keine gelöschten Dateien und enthält keine automatische Wiederaufnahme laufender Streams nach Empfangsabbrüchen. Der stabile Release bleibt `2026.11.01.1`.

#### Nightly 2026.11.07.2

Nightly `2026.11.07.2` beschränkt Movie2k2 auf Filme. Serien, Folgen und Specials werden bereits vor dem Anbieteraufruf ausgeschlossen. Gespeicherte Quellen, direkte Scraper-Aufrufe und alte Serien-Wiedergabekontexte beachten dieselbe Einschränkung. Movie2k2s technischer Zusatz „Qualität:“ im Filmkopf wird nicht mehr als Bestandteil des Filmtitels gewertet; die bestehende ID-/Jahresprüfung bleibt erhalten. Der stabile Release bleibt `2026.11.01.1`.

#### Release 2026.11.01.1

Stabile Freigabe des Funktionsstands von Nightly 2026.10.30.2 (Commit 91284d4). Das Release-Paket enthält keine späteren Erweiterungen aus Nightly 2026.10.31.2. Der Hauptbranch und der Nightly-Kanal bleiben auf dem neueren Funktionsstand.

### Oktober 2026

#### Nightly 2026.10.31.2

Die ausführliche Beschreibung dieses Funktionsstands steht unter [Mein xVAULT](#mein-xvault-nightly-202610312).

#### Nightly 2026.10.30.2

Nightly `2026.10.30.2` ergänzt Kodi 21 / Android ARM64 mit automatischer Paketauswahl passend zur Kodi-Prozessarchitektur. Alle sieben Visuals, Radiostart, Ein/Aus und gespeicherter Modus sind auf dem Galaxy Note20 5G mit Android 13 / Kodi 21.3 live geprüft. Frisch installierte Python-Abhängigkeiten stehen jetzt auch dem laufenden Dienst zur Verfügung, damit die Radio-Visualisierung nach der Erstinstallation ohne zusätzlichen Neustart startet.

#### Nightly 2026.10.29.3

Nightly `2026.10.29.3` ergänzt den freigegebenen xVAULT-Radio-Schriftzug in allen sieben Visuals und einen optimierten OpenGL-ES-Build für Fire OS / Android ARM32 mit Kodi 21. Passende native Pakete werden für Kodi 22 / Windows x86_64 (`22.0.2`) und Kodi 21 / Android ARM32 (`21.0.2`) über plattformbezogene Kodi-Repositorys automatisch nachgeladen. Andere Kombinationen werden übersprungen. Außerdem sind das korrigierte Suchzeitlimit und robustere Sync-Anmeldung/-Statusspeicherung enthalten. Der stabile Release bleibt `2026.10.28.1`.

#### Nightly 2026.10.29.2

Nightly `2026.10.29.2` prüft die Filmidentität zentral anhand der vom Anbieter gelieferten Daten. Widersprüchliche IDs oder Jahre werden ausgeschlossen; unbestätigte Filmquellen bleiben markiert zur manuellen Auswahl, jedoch nicht für Autoplay oder automatische Ersatzversuche. Wenn nur unbestätigte Treffer vorliegen, öffnet sich einmalig die manuelle Auswahl, ohne die gespeicherte Standard-Aktion zu ändern. Movie2k2, Filmpalast, Megakino, Filmo, MoFlix, Movie2k und ID-basierte OHA-/VIXSTREAM-Abfragen liefern zusätzliche Identitätsnachweise. Andere Scraper ohne solche Nachweise bleiben manuell nutzbar. Korrekte Anbietermetadaten garantieren nicht den Inhalt einer falsch belegten Videodatei; dafür blendet „Falscher Film: Quelle 24 Stunden ausblenden“ einen einzelnen Link nur für diesen Film und dieses Gerät aus. OHA (ehemals Huhu) verwendet ungecachte, begrenzte API-Abrufe mit getrennten Fehlergruppen und vorübergehender Pause nach Fehlern. Unter Einstellungen > Radio lässt sich Radio vollständig deaktivieren; gespeicherte Favoriten und Einstellungen bleiben erhalten. Der Release bleibt `2026.10.28.1`.

#### Nightly 2026.10.28.2

Nightly `2026.10.28.2` behebt den Abbruch von Radio-Senderlisten bei leerer Kodi-Favoritenverwaltung. Kodi kann dafür JSON `null` zurückgeben; xVAULT behandelt dies als leere Liste. Unerwartete Radiofehler protokollieren zusätzlich die Aufrufstellen, ohne Fehlerwerte mit möglichen Stream-Tokens auszugeben. Der Release bleibt bei `2026.10.28.1`.

#### Release 2026.10.28.1

Release `2026.10.28.1` ordnet die Werkzeuge in **Einstellungen**, **Updates und Version** und **Hilfe und Problembehebung**. Der Hauptmenüeintrag „Stream-URL abspielen“ entfällt. Der Release enthält auch Radio, die beschleunigten Radio-Menüs und xVAULT-Visuals aus den Nightlys vom 27.10.2026.

#### Nightly 2026.10.27.4

Nightly `2026.10.27.4` ergänzt das eigenständige xVAULT-Visuals. Der native Windows-Build `22.0.1` enthält sieben über Kodis Presetliste umschaltbare Modi; Details unter [`native/visualization.xvault/README.md`](native/visualization.xvault/README.md). Der stabile Release bleibt auf `2026.10.28.1`.

#### Nightly 2026.10.27.3

Nightly `2026.10.27.3` beschleunigt den Radio-Bereich mit vorbereitetem Senderindex und schnellen Senderfamilien-Menüs. Familien/Genres verwenden fertige Zähler, Übersichten Kodis Verzeichnis-Cache und ListItems den Offscreen-Modus. Große Senderlisten zeigen 250 Einträge pro Seite; bei API-Ausfällen wird höchstens alle fünf Minuten erneut versucht. Der stabile Release bleibt auf `2026.10.28.1`.

#### Nightly 2026.10.27.2

Nightly `2026.10.27.2` ergänzt den lokal geprüften Radio-Bereich mit Radio Browser. Der stabile Release-Kanal bleibt auf `2026.10.28.1`.

## Fehler und Vorschläge melden

Fehler und Verbesserungsvorschläge bitte über [GitHub Issues](https://github.com/mojomedia1812/xVAULT/issues) melden. Dort gibt es Vorlagen für Fehlermeldungen und Feature-Wünsche.

Gute Fehlermeldungen enthalten:

- verwendete xVAULT-Version
- Kodi-Version und System
- genaue Schritte zum Nachstellen
- erwartetes und tatsächliches Verhalten
- Screenshots oder Logs, falls vorhanden

## Datenschutz und Statistik

### Umami Analytics

Umami wird zur datenschutzfreundlichen Besuchsstatistik der GitHub Page genutzt. Die Website-ID kommt aus Umami und ist im Tracking-Code der HTML-Seiten unter `docs/` eingetragen.

Der Tracking-Code befindet sich in der bestehenden GitHub-Page-Hauptdatei `docs/index.html`, in der Handbuch-Unterseite `docs/handbuch/index.html` und wird für die generierten Repository-Listings über `tools/build_kodi_zip.py` ausgegeben. Umami ist damit auf allen relevanten GitHub-Pages-Seiten eingebunden.

Do Not Track wird respektiert, URL-Suchparameter werden nicht gesammelt und Linkklicks auf Downloads, Repository-Dateien, GitHub-Links und wichtige interne Links werden als Umami-Events erfasst. Event-Namen enthalten keine privaten Nutzerdaten.

Es werden keine Zugangsdaten, Secrets, geheimen API-Schlüssel oder personenbezogenen Inhalte ins Repository geschrieben. Falls eine Datenschutzerklärung für die öffentliche Nutzung gepflegt wird, sollte dort die Nutzung von Umami für Seitenstatistik und Linkklicks sachlich ergänzt werden.

### Add-on-Nutzungsstatistik

Die optionale xVAULT-Nutzungsstatistik nutzt die xVAULT-API als Backend und kann im eigenen Add-on-Einstellungsbereich **Statistik** aktiviert oder deaktiviert werden. Neue Profile starten mit aktivierter Statistik.

Erfasst werden nur technische Lebenszyklusdaten: Installation erstellt, Add-on gestartet, Add-on beendet, Heartbeat alle 30 Minuten, Kodi-Version, xVAULT-Version, OS-Klasse, Geräteklasse, Online-Status und zuletzt gesehen. Das Plugin sendet keine Titel, Suchbegriffe, Stream-URLs, Favoriten, Zugangsdaten, geheimen API-Schlüssel, privaten Pfade oder persönlichen Eingaben.

Die lokale Installation-ID ist eine zufällig erzeugte UUID. Auf dem API-Server wird sie vor der Speicherung gehasht. Heartbeats aktualisieren nur den aktuellen Geräte-/Sitzungszustand; technische Ereignisse werden serverseitig verdichtet, damit die Datenmenge klein bleibt.

## Mitwirken

Hinweise für Beiträge stehen in [`CONTRIBUTING.md`](CONTRIBUTING.md).

Bei Änderungen an Version, Einstellungen oder Funktionen muss diese README geprüft und bei Bedarf aktualisiert werden.

## Sicherheit

Sicherheitslücken bitte nicht öffentlich in Issues, Diskussionen oder Foren melden. Die Meldewege, unterstützten Versionen und der Umfang sicherheitsrelevanter Meldungen stehen in [`SECURITY.md`](SECURITY.md).

## Verhaltenskodex

Für Issues, Pull Requests, Diskussionen und Projektkommunikation gilt der [`Code of Conduct`](CODE_OF_CONDUCT.md).

## Lizenz

xVAULT wird unter der GNU General Public License Version 3 only (`GPL-3.0-only`) veröffentlicht. Der vollständige Lizenztext steht in [`LICENSE`](LICENSE).

Im Repository enthaltene Drittkomponenten behalten ihre jeweiligen Lizenz- und Copyright-Hinweise. Eine kurze Übersicht steht in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## Changelog

- Repository- und Dokumentationsänderungen: [`CHANGELOG.md`](CHANGELOG.md)
- Plugin-Versionshistorie: [`CHANGELOG.txt`](CHANGELOG.txt)
