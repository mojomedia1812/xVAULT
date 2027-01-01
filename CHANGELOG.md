# Changelog

## [2027.01.01.2] - 2027-01-01 (Nightly)

- „Stream auswählen · xVAULT“ öffnet die vorhandene manuelle Quellenauswahl direkt im Kontextmenü von Filmen und einzelnen Folgen in TMDb-Helper-Widgets auf der Kodi-Startseite.
- Der normale Klick verwendet weiterhin den eingestellten TMDb-Helper-Player mit der gewählten xVAULT-Standard-Aktion. Der neue Eintrag ist sichtbar, wenn der Skin für das Widget Kodis reguläres Kontextmenü öffnet.
- Im isolierten lokalen Windows-Kodi 22 RC1 mit TMDb Helper 6.22.7 live mit Film und Serien-Special S00E02 geprüft. Über das Kontextmenü lief jeweils der ausgewählte englische 1080p-Testclip. Beim normalen Klick startete der deutsche 720p-Testclip per Autoplay ohne Quellendialog.

## [2027.01.01.1] - 2027-01-01 (Release)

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

## [2026.12.31.2] - 2026-12-31 (Nightly)

- „Stream auswählen“ öffnet für Filme und Folgen die Treffer aus dem Quellen-Cache und bietet Filter für Sprache und Auflösung. „Weitere Quellen suchen“ fragt zusätzliche Varianten ab. Die normale Wiedergabe verwendet weiterhin die gespeicherte Standard-Aktion. Ist die gewählte Quelle nicht erreichbar, erscheint wieder die Auswahlliste.
- Wenn der OHA-Katalog vorübergehend nicht erreichbar ist, lädt LiveTV die deutsche Senderliste von Huhu und verwendet die passenden Stream-Adressen. Fünf Nachrichtensender wurden bei simuliertem OHA-Ausfall in Windows-Kodi live abgespielt.
- xVAULT beendet laufende Update-Arbeiten beim Schließen von Kodi und kann die Hintergrundarbeit nach zurückgenommenem Installationswunsch fortsetzen. Beim Stoppen oder schnellen Wechsel eines Videos wird die Position der richtigen Wiedergabe zugeordnet.
- Die Radio-Visualisierung unterscheidet Radiosender von anderen Audio- und Videostarts. Trakt behandelt einen nachweislich bereits erfassten Abschluss als Erfolg und zeigt sonstige Konflikte weiterhin an.
- Temporäre Fehler bei OHA, MoFlix, FilmFans und SerienFans werden gezielter behandelt. Der Serien-Radar behält bestätigte Ergebnisse bei fehlgeschlagenen Prüfungen und versucht es später erneut.
- 569 automatisierte Tests bestanden, einer wurde übersprungen. In Windows-Kodi 22 RC1 und auf dem Fire TV mit Kodi 21.3 wurde eine Folge von Deutsch in 720p auf Englisch in 1080p gewechselt und bei rund 3:18 Minuten fortgesetzt. Die nächste Folge startete wieder per Autoplay auf Deutsch. Der 1080p-Testfilm lief in abschließenden Fire-TV-Tests direkt in Kodi und über „Stream auswählen“ durch.

## [2026.12.30.2] - 2026-12-30 (Nightly)

- Das Add-on-Paket deklariert Deutsch und Englisch als Inhaltssprachen. Im lokalen RepoWork-Paketscan entfällt damit die Warnung über das fehlende Sprachfeld.
- Windows-Kodi 22 RC1 erkannte das Add-on mit dem ergänzten Sprachfeld. Das Hauptmenü und „Werkzeuge → Updates und Version“ ließen sich per JSON-RPC öffnen.

## [2026.12.29.2] - 2026-12-29 (Nightly)

- KellerKino ergänzt die Quellensuche für Filme und Serien. Die Quelle ist standardmäßig aktiv und lässt sich unter „Quellen verwalten → Filme & Serien“ umschalten.
- xVAULT gleicht Katalogtreffer anhand von Titel, Erscheinungsjahr und verfügbaren IMDb-Angaben ab. Bei Serien wird genau die angefragte Staffel und Folge übernommen. Fehlende Auflösungsangaben erscheinen als „Auflösung unbekannt“.
- Im lokalen Windows-Kodi 22 RC1 wurden die KellerKino-Einträge für Inception, Forrest Gump, Fight Club und Yellowjackets S02E01 mit öffentlichen Katalog- und Player-Metadaten geprüft. Nach der Quellenwahl startete Kodi jeweils einen stummen lokalen Testclip.

## [2026.12.26.3] - 2026-12-26 (Nightly)

- Unter „Suche & Quellen → Qualität & Trefferliste → Auflösungen gezielt auswählen“ lassen sich 4K, 1440p, 1080p, 720p, SD und unbekannte Auflösungen einzeln zulassen. Der Filter gilt für Filme und Folgen im Dialog, im Verzeichnis und bei Autoplay. Ohne Mehrfachauswahl gilt die gespeicherte Obergrenze „Höchste Qualität“.
- Wenn die Auflösungsauswahl alle sonst verfügbaren Treffer ausblendet, öffnet „Alle Qualitäten für diese Suche anzeigen“ einmalig die manuelle Quellenwahl aus denselben Suchtreffern. Die Sprach- und Hosterfilter bleiben dabei aktiv.
- Die Auswahl nutzt vorhandene Qualitätsangaben vor dem Trefferlimit. Allgemeines „HD“ zählt in der Mehrfachauswahl als unbekannt. Geänderte Häkchen werden auf die bereits zwischengespeicherten Suchtreffer angewendet.
- Im isolierten Windows-Kodi 22 RC1 wurden die Quellenliste, die Cache-Wiederverwendung, die manuelle Freigabe und der Wiedergabestart bei Autoplay mit kontrollierten lokalen Quellen geprüft.

## [2026.12.26.2] - 2026-12-26 (Nightly)

- Der automatisierte Test zur Auswahl der nativen Radio-Visualisierung gibt Betriebssystem, Prozessorarchitektur, Zeigergröße und Kodi-Version explizit vor. Damit kann er auch auf ARM64 zuverlässig ausgeführt werden.
- Die Änderung aus Pull Request #12 betrifft die Entwicklungs- und Testumgebung. Die Bedienung in Kodi entspricht Nightly 2026.12.24.2.
- Die relevanten Tests bestanden unter Windows sowie mit simulierter Linux-x86-64- und ARM64-Plattform.

## [2026.12.24.2] - 2026-12-24 (Nightly)

- „Serien fortsetzen“ und der Serien-Radar bleiben während der regelmäßigen Hintergrundprüfung bedienbar. Die Prüfung speichert ihre Ergebnisse im Cache. Beim nächsten Öffnen zeigt die Liste den neuen Stand.
- Nach dem Folgenende wird die gerade gesehene Serie vorrangig geprüft. Die nächste ausgestrahlte, ungesehene Folge erscheint automatisch in derselben Liste. Einmal „Zurück“ führt zu „Mein xVAULT“. Eine manuell gestartete Prüfung auf deutsche Quellen meldet ihr Ergebnis per kurzer Benachrichtigung.
- Die Nightly enthält dieselbe Korrektur wie Release 2026.12.24.1. Die Hintergrundprüfung und der Rücksprung nach dem natürlichen Ende eines Testvideos wurden mit kontrollierten Folgenmetadaten in Windows-Kodi 22 RC1 und auf Fire TV mit Kodi 21.3 geprüft.

## [2026.12.24.1] - 2026-12-24 (Release)

- „Serien fortsetzen“ bleibt während der Hintergrundprüfung bedienbar. Regelmäßige Prüfungen speichern ihre Ergebnisse im Cache, ohne die offene Liste neu zu laden. Beim nächsten Öffnen ist der neue Stand sichtbar.
- Nach dem Folgenende wird die gerade gesehene Serie vorrangig geprüft. Die nächste ausgestrahlte, ungesehene Folge erscheint in derselben Liste unter „Serien fortsetzen“ oder im „Serien-Radar“. Einmal „Zurück“ führt zu „Mein xVAULT“. Eine manuell gestartete Prüfung auf deutsche Quellen meldet ihr Ergebnis per kurzer Benachrichtigung.
- „Mein xVAULT“ trennt angefangene Filme von Serien. Unterbrochene Folgen behalten ihre Position. Ein indizierter Verlauf überspringt gesehene Folgen, blendet aufgeholte Serien aus und beschleunigt den Listenaufbau. Vorhandene Poster werden aus dem Cache geladen.
- „Deutsch zuerst (MULTI und Englisch anzeigen)“ sortiert Treffer nach DE, MULTI, EN und optional unbekannter Sprache. Das Trefferlimit berücksichtigt je einen verfügbaren MULTI- und EN-Treffer. Autoplay verwendet dabei DE und MULTI, englische Treffer sind manuell auswählbar. AniWorld behält GER-SUB und ENG-SUB getrennt für Quellenliste und gezieltes Autoplay.
- Wiedergabe und Quellenwahl: xVAULT liest das überarbeitete VOE-Playerformat und prüft MP4- oder HLS-Streams. Dialog und Verzeichnis bleiben bei der manuell gewählten Quelle. Kodi 22 zeigt Quellen auch bei unbekannter Audio-Kanalzahl an.
- Der Release übernimmt die weiteren Verbesserungen aus Nightly 2026.12.16.2 seit Release 2026.12.07.1. Dazu gehören die schnellere Quellensuche, begrenzte Anbieterprüfungen, schrittweiser LiveTV-EPG, robusterer Geräteabgleich, Download-Prüfungen und Korrekturen an der Updatevorbereitung. Der unabhängige Nightly-Kanal bleibt bei 2026.12.16.2.
- Die Korrektur für die Serienliste wurde mit isolierten Folgenmetadaten und einem lokalen Testvideo in Windows-Kodi 22 RC1 und auf Fire TV mit Kodi 21.3 geprüft. Die Hintergrundprüfung blieb ohne Ladebildschirm. Die nächste Folge und der Rücksprung zu „Mein xVAULT“ wurden nach natürlichem Wiedergabeende bestätigt.

## [2026.12.16.2] - 2026-12-16 (Nightly)

- Nach Ende einer Folge aus „Serien-Radar“ oder „Serien fortsetzen“ kehrt xVAULT zur selben Liste zurück. Dort erscheint die nächste ausgestrahlte, ungesehene Folge. Einmal „Zurück“ führt zu „Mein xVAULT“.
- Die gerade gesehene Serie wird im Hintergrund zuerst geprüft. Eine als gesehen gespeicherte Folge verschwindet aus den Vorschlägen. Während einer ausstehenden oder fehlgeschlagenen Prüfung bleibt die Statusmeldung in der Serienliste sichtbar. Die Radar-Prüfung auf deutsche Quellen folgt separat.
- Kodi 22 kann Quellen auch bei unbekannter Audio-Kanalzahl in der Quellenliste anzeigen.
- Beide Menüwege mit kontrollierten Folgenmetadaten und einem lokalen Testvideo bis zum natürlichen Wiedergabeende geprüft. Nach Ende von S01E01 erschien S01E02 in der offenen Liste nach rund 3 Sekunden in Windows-Kodi 22 RC1 und nach rund 6 Sekunden auf Fire TV mit Kodi 21.3. Einmal „Zurück“ führte in allen vier Durchläufen zu „Mein xVAULT“.

## [2026.12.14.3] - 2026-12-14 (Nightly)

- Neue Option „Deutsch zuerst (MULTI und Englisch anzeigen)“ unter Suche & Quellen. Verfügbare Treffer erscheinen in der Reihenfolge DE, MULTI, EN und optional unbekannte Sprache.
- Das vorhandene Trefferlimit sichert nach den Qualitäts-, Hoster- und Identitätsprüfungen je einen Platz für den bestplatzierten verfügbaren MULTI- und EN-Treffer. Bei 20 Plätzen und genügend deutschen Treffern ergibt das 18 DE, 1 MULTI und 1 EN. Fehlende Alternativen geben ihren Platz für andere zulässige Treffer frei.
- Autoplay verwendet deutsche und mehrsprachige Treffer. Englische Treffer lassen sich manuell wählen. Bei Anbietern mit getrennten Sprachabrufen bleibt der bisherige deutsche Anfrageumfang erhalten.
- Mit kontrollierten Quellen in Windows-Kodi 22 RC1 und auf Fire TV mit Kodi 21.3 geprüft: 20 Ergebnisse in der gewünschten Verteilung mit leerem, RAM- und Datei-Cache. Der echte SerienStream-Abruf von Scrubs S02E01 lieferte auf beiden Geräten je eine DE- und EN-Quelle. Auf Fire TV dauerte dieser Abruf im Test 3,59 s mit leerem Ergebnis-Cache und 0,03 s aus dem Datei-Cache.

## [2026.12.14.2] - 2026-12-14 (Nightly)

- VOE-Quellen wieder auflösen, wenn zwischen den eingebetteten Player-Daten und dem Loader zusätzliche Skripte stehen. xVAULT prüft den gelieferten HLS- oder MP4-Medienstream vor dem Start.
- Bei manueller Auswahl in Dialog und Verzeichnis bleibt xVAULT bei der gewählten Quelle. Bei einem Fehler nennt die Meldung Hoster und Anbieter. Autoplay kann weiterhin automatisch weitere Quellen versuchen.
- Im lokalen Windows-Kodi 22 RC1 wurde der zuvor fehlgeschlagene VOE-Stream aus dem Supportpaket über die manuelle xVAULT-Auswahl abgespielt. Wiedergabe und Fortschritt wurden bestätigt. InputStream Helper blieb unverändert.

## [2026.12.12.7] - 2026-12-12 (Nightly)

- „Serien fortsetzen“ nutzt den indizierten Wiedergabeverlauf, statt ihn für jeden Eintrag erneut einzulesen und zu durchsuchen. Das verkürzt besonders auf dem Fire TV den Listenaufbau.
- Serien mit bestätigtem Stand ohne weitere ausgestrahlte ungesehene Folge werden ausgeblendet. Wenn die Hintergrundprüfung eine neue Folge findet, erscheint die Serie wieder. Begonnene Folgen bleiben an der gespeicherten Position verfügbar.
- Serienbilder aus dem Cache verwenden, auch wenn der gespeicherte Vorschlag für die nächste Folge veraltet ist. Fehlende TMDb-IDs und Poster älterer Verlaufseinträge im Hintergrund ergänzen, sofern sich die Serie eindeutig zuordnen lässt.
- FilmFans und SerienFans begrenzen ihre Anfragezeit und lesen jeden benötigten Indexbuchstaben einmal. Bei einer verweigerten Suchanfrage werden die Anbieter vorübergehend zurückgestellt. Bereits gefundene Quellen bleiben auch bei einem späteren Abruffehler erhalten. Beide Dienste verlangten beim Live-Test auf dem Fire TV weiterhin eine Cloudflare-Browserprüfung und lieferten dort keine Treffer.
- Die Anbieterprüfung unterscheidet vorübergehende Serverantworten und DNS-Verbindungsprobleme. Veraltete StreamCloud-Standardadressen werden migriert.
- Startmenü und persönlicher Bereich übergeben ihre Metadaten über Kodis aktuelle Videoschnittstelle. Kodi übernimmt die gespeicherte Episodenansicht. Die Positionswiederherstellung fokussiert nur sichtbare Steuerelemente. Deutsche Benachrichtigungen verwenden korrekte Umlaute.
- 249 gezielte automatisierte Tests bestanden. Im isolierten Windows-Kodi 22 RC1 wurden die Einträge beim Ausblenden und Wiedererscheinen, Serienbilder, gespeicherte Wiedergabepositionen und Anbieterfehler live geprüft. Für erfolgreiche FilmFans- und SerienFans-Treffer wurden kontrollierte Testantworten verwendet. Auf dem Fire TV mit Kodi 21.3 wurden Listenaufbau, Cachebilder, TMDb-Hintergrundabruf und Zugriffsfehler beider Anbieter mit echten Antworten geprüft. Die beobachteten Fehler im Android-Videodecoder sind unabhängig von dieser Nightly weiterhin reproduzierbar.

## [2026.12.12.2] - 2026-12-12 (Nightly)

- „Serien fortsetzen“ und die Startseiten-Vorschau überspringen alle bereits gesehenen Folgen derselben Serie. Ein alter Cachevorschlag erscheint auch bei einem fehlgeschlagenen Hintergrundabruf nicht erneut. Eine begonnene Folge bleibt an der gespeicherten Position fortsetzbar.
- Quellensuche und Wiedergabe: Ergebnisse abgeschlossener Suchaufgaben direkt übernehmen und verspätete Ergebnisse bei Abbruch oder Zeitlimit zurückhalten. Die Wiedergabe verwendet die URL des gewählten Auflösungsversuchs. KinoX prüft seine Domain erst bei einer eigenen Suche und nutzt nach einer Neuprüfung die aktualisierte Adresse.
- LiveTV und LiveTV lite: EPG schrittweise einlesen, Logos und Favoriten pro Liste zusammen erfassen und gespeicherte Senderdaten atomar schreiben. Gleichzeitige Anbieterprüfungen im Kodi-Dienst begrenzen und vorübergehende HTTP-Fehler ohne Suchsperre behandeln. Genre-Filter gelten jeweils für den passenden Eintrag.
- Mein xVAULT und Geräteabgleich: Wiedergabeverlauf und Sichtbarkeit für ganze Listen lesen. Ersten Abgleich nach einem Verbindungsfehler zuverlässig wiederholen und lokale Wiedergabestände beim Öffnen weiterhin nutzen. Gesehen-Status gleichnamiger Medien anhand ihrer IDs unterscheiden, Titel mit Anführungszeichen zuverlässig speichern und Favoriten und Profildateien gegen unvollständige Schreibvorgänge absichern.
- Downloads und Netzwerk: Teilantworten und vollständige Zieldateien prüfen, laufende Antworten zuverlässig schließen und Wartezeiten pro Verbindung begrenzen. pyLoad verarbeitet Anfragen und Antworten unter Python 3 korrekt. JDownloader-Aufrufe haben eigene Zeitlimits. Cookie- und HTML-Dateien werden atomar gespeichert.
- Metadaten und Updates: Suchtreffer beim TMDb-Rückfall ohne Jahr erhalten. Signierte Updatepakete beim Entpacken mit weniger Spitzenspeicher prüfen und die lokale Installationssperre auch bei fehlgeschlagenen Vorbereitungen freigeben. Inaktiven Remote-Debug-Eintrag entfernen.
- Das Repository enthält auch die optimierte PHP-Geräteabfrage. Änderungen am laufenden Sync-Dienst benötigen eine gesonderte Serverbereitstellung.
- 437 automatisierte Tests am zusammengeführten Stand bestanden. Ein Test für echte Datenbank-Zeilensperren erfordert MariaDB/MySQL.
- Live im lokalen Windows-Kodi 22 RC1 mit isoliertem Profil geprüft: 14 Menürouten, Favoriten in LiveTV und LiveTV lite, lokale MP4-Wiedergabe und der aus dem Fire-TV-Verlauf nachgestellte Fall einer bereits gesehenen Simpsons-Folge. Der alte Vorschlag verschwindet und eine ungesehene Testfolge wird korrekt angeboten. Im Audit bestanden zusätzlich native Audio- und Presetprüfungen auf Windows und Fire TV ARMv7. Vollständige Wiedergabetests externer Hoster sowie Tests produktiver Sync- und Download-Konten stehen aus.

## [2026.12.10.2] - 2026-12-10 (Nightly)

- Mein xVAULT nach Medienart gliedern: Filme fortsetzen zeigt nur angefangene Filme; Serien fortsetzen bündelt je Serie die unterbrochene oder nächste ausgestrahlte ungesehene Folge. Der bisherige gemischte Sammelpunkt entfällt.
- Eine unterbrochene Serienfolge sofort aus dem lokalen Verlauf anbieten und ihre genaue Staffel, Folge und gespeicherte Position erhalten. Nach Abschluss folgt die nächste Folge. Veraltete Vorschläge werden bei geändertem Verlauf zurückgehalten; auch Specials und Serien ohne TMDb-ID bleiben lokal fortsetzbar.
- Fünf eigene transparente Listen-Icons im schlichten Estuary-Stil: Filme fortsetzen, Serien fortsetzen, Serien-Radar, Meine Radiofavoriten und Zuletzt gehörte Sender. Die großen Vorschaubilder und Senderlogos bleiben unabhängig davon.
- Startseiten-Vorschau, einzeln schaltbare Anzeigeoptionen und Ausblenden-Kontextaktion an die getrennten Bereiche anpassen. Bestehende Einstellungswerte und Fortschrittsdaten bleiben erhalten. README, Downloadseite und Handbuch entsprechend aktualisieren; historische Hinweise bleiben erhalten.
- 96 gezielte automatische Tests vor dem Build bestanden; Regressionstests für Film-/Serientrennung, Specials, lokale Wiederaufnahme ohne Cache, veraltete Folgevorschläge, genau einen Eintrag je Serie, fehlende TMDb-ID, ausgeblendete Titel und Positionsreset ergänzt.
- Live in den installierten Kodi-Versionen auf Windows-PC, Android-Smartphone per USB-ADB und Fire TV per Netzwerk-ADB mit isolierten Testdaten geprüft: fünf native Listen-Icons, getrennte Film-/Serienlisten, tatsächliche lokale Testvideo-Wiederaufnahme bei 10:00 und anschließender Vorschlag S02E04 nach Abschluss von S02E03. Kein neuer vollständiger Wiedergabetest externer Hoster; die gemeldeten Serien-Streamabbrüche sind separat zu untersuchen.

## [2026.12.07.2] - 2026-12-07 (Nightly)

- GER-SUB und ENG-SUB gleichzeitig erhalten: Die Dublettenprüfung berücksichtigt die genaue Link- und Sprach-ID der Episodenreferenz sowie die Untertitelsprache. Verschiedene Varianten oder Uploads desselben Hosters werden nicht mehr versehentlich zusammengefasst.
- Die bestehende Sprachauswahl um Deutsch untertitelt (GER-SUB) und Englisch untertitelt (ENG-SUB) ergänzen. Die bisherigen Werte für Alle, Deutsch, Englisch und Mehrsprachig bleiben unverändert. Tonspur und Untertitelsprache werden getrennt geführt.
- Nur passende Sprache anzeigen filtert auf die bestätigte gewählte Untertitelvariante; Sprache bevorzugen sortiert sie vor. Autoplay verwendet bei GER-SUB/ENG-SUB unabhängig vom Listenmodus ausschließlich bestätigte passende Untertitelquellen.
- Bei fehlenden passenden Untertitelquellen keine andere Variante automatisch starten, sondern eine verständliche Meldung anzeigen. Die Option für unbekannte Sprachen hebt eine gewählte GER-SUB-/ENG-SUB-Vorgabe nicht auf.
- Cache- und AniWorld-Anbieterrevision anheben: Alte zusammengefasste Listen werden einmal neu gesucht. GER-SUB und ENG-SUB bleiben anschließend im RAM- und Dateicache getrennt; die gewählte Variante gehört zum Cache-Schlüssel.
- Quellenlabels bereinigen und Handbuch ergänzen. Bestehende Audio-Sprachfilter, Hoster-Sperren, genaue Quellenauflösung und der stabile Release 2026.12.07.1 bleiben erhalten.

## [2026.12.07.1] - 2026-12-07 (Release)

- Stabiler Release mit dem freigegebenen Funktionsstand der Nightly 2026.12.06.2. Der funktionale Programmcode bleibt unverändert; alle folgenden Korrekturen seit Release 2026.12.02.1 sind enthalten.
- Mein xVAULT: Folgen und Specials mit demselben Serienkontext wie die reguläre Suche fortsetzen. Persönliche Einträge für Quellenlisten nicht vorzeitig als sofort abspielbare Videos markieren; gespeicherte Positionen und Quellenwahl bleiben erhalten.
- Signature einmal pro Kodi-Sitzung beim ersten sichtbaren xVAULT-Start abspielen. Erneutes Öffnen oder Menü-Neuaufbauten starten den Clip nicht nochmals; erst ein vollständiger Kodi-Neustart gibt ihn wieder frei.
- Falschen Abbruch nach dem Zurückspulen beheben: Rückwärtssprünge setzen den Bezugspunkt der Stillstandsüberwachung neu. Auch unterhalb der zuvor erreichten Position gilt weiterlaufende Wiedergabe als Fortschritt; echte Stillstände bleiben erkennbar.
- AniWorld: Unterschiedliche deutsche und englische Folgentitel über bestätigte TMDb-Übersetzungen derselben Folge abgleichen. Staffel und Folgennummer bleiben geprüft; zusätzliche Abfragen erfolgen nur bei Titelwidersprüchen, mit Anfragebudget und Cache.
- Quellen-Cache: Bei vollständig ausgefilterten gespeicherten Treffern eine neue Suche starten. Änderungen an der Hoster-Sperrliste beim Cache-Schlüssel berücksichtigen; bewusst gesetzte Sperren bleiben wirksam.
- Anbieterprüfung und Hintergrunddienst: Leere Ja/Nein-Werte reparieren, vorübergehend unbekannte Erreichbarkeit ohne dauerhafte Suchsperre behandeln und auf Kodis Add-on-Registrierung warten. Bei Abbruch oder Update-Wartung keine weiteren Providerimporte, Anfragen oder Einstellungsänderungen starten.
- Update und Rollback: Den alten Wartungsauftrag vor dem Neustart des neuen beziehungsweise wiederhergestellten Dienstes löschen. Der unabhängige Nightly-Kanal bleibt bei 2026.12.06.2.

## [2026.12.06.2] - 2026-12-06 (Nightly)

- AniWorld: Unterschiedliche deutsche und englische Folgentitel über bestätigte TMDb-Übersetzungen derselben Folge abgleichen. Staffel und Folgennummer bleiben geprüft; die zusätzliche Metadatenabfrage erfolgt nur bei Titelwidersprüchen, mit begrenztem Anfragebudget und Cache.
- Quellen-Cache: Wenn sämtliche gespeicherten Treffer gesperrt oder als falsch markiert sind, erneut nach Quellen suchen statt eine leere Cacheliste zurückzugeben. Nutzbare Cachetreffer bleiben ohne neue Suche verfügbar.
- Änderungen an der Hoster-Sperrliste beim Cache-Schlüssel berücksichtigen. Bewusst gesperrte Hoster bleiben ausgeschlossen; gelöschte Dateien beim Hoster werden nicht als repariert ausgegeben.
- Providerprüfungen: Leere Ja/Nein-Werte automatisch und gezielt reparieren. Vorübergehend unbekannte Erreichbarkeit als gültigen booleschen Wert speichern, ohne den Anbieter allein deshalb von der Suche auszuschließen.
- Hintergrunddienst: Vor der Initialisierung auf Kodis Add-on-Registrierung warten. Bei Abbruch oder Update-Wartung keine weiteren Providerimporte, Netzwerkanfragen oder Einstellungen mehr starten; Domainprüfungen und Ausweichanfragen begrenzen.
- Update und Rollback: Den alten Wartungsauftrag vor dem Start des neuen beziehungsweise wiederhergestellten Dienstes löschen, damit dieser nicht sofort erneut beendet wird.

## [2026.12.04.4] - 2026-12-04 (Nightly)

- Stillstandsüberwachung nach Zurückspulen korrigiert: Rückwärtssprünge setzen den Bezugspunkt neu. Auch unterhalb der zuvor erreichten Position gilt weiterlaufende Wiedergabe als Fortschritt und löst keinen falschen 90-Sekunden-Abbruch aus.
- Die Korrektur gilt für Filme und Folgen unabhängig vom Hoster. Echte Stillstände werden weiterhin nach dem bestehenden Zeitlimit erkannt; Quellenwahl, Wiederaufnahmeposition und Retry-Budget bleiben unverändert.

## [2026.12.04.3] - 2026-12-04 (Nightly)

- Signature einmal pro Kodi-Sitzung: Beim ersten sichtbaren Öffnen von xVAULT abspielen. Erneutes Öffnen und Menü-Neuaufbauten bleiben ohne Wiederholung; erst nach vollständigem Kodi-Neustart wieder einmalig starten.
- Skinabhängige Launcher-Erkennung durch Prüfung des sichtbaren xVAULT-Hauptmenüs ersetzen. Die Signature-Einstellung bleibt erhalten; laufende Videos und Radiosender werden nicht ersetzt.
- Mein xVAULT: Einträge für Weiterschauen, nächste Folge und Serien-Radar nicht als sofort abspielbare Videos markieren. So erwartet Kodi beim Öffnen einer Quellenliste keinen bereits aufgelösten Stream und zeigt keinen vorzeitigen Wiedergabefehler.
- Quellenauswahl, Standardaktion, Folgenmetadaten und gespeicherte Wiedergabeposition bleiben erhalten. Tatsächliche Quellen bleiben abspielbar.

## [2026.12.03.2] - 2026-12-03 (Nightly)

- Mein xVAULT: Folgen und Specials mit demselben internen Serientyp wie die reguläre Suche an die Anbieter übergeben. SerienStream überspringt Staffel 00 beim Fortsetzen nicht mehr.
- Originale Folgenmetadaten, Staffel/Folge, Identitätsdaten und gespeicherte Wiedergabeposition beibehalten; Filme bleiben im Film-Suchpfad. Auch Seriencache und Anbieterpriorisierung erhalten den passenden Kontext.

## [2026.12.02.1] - 2026-12-02 (Release)

- Stabiler Release mit dem freigegebenen Funktionsstand der Nightly 2026.12.01.4 aus Commit 6d96cae. Enthält alle folgenden Korrekturen seit Release 2026.11.18.1; der Nightly-Kanal bleibt unabhängig.
- JDownloader 2: Paketnamen aus Filmtitel und bekanntem Jahr oder Serientitel mit SxxExx bilden, ergänzt um bekannte Quellenqualität. Metadaten über den Quellenkontext erhalten; fehlende Werte nicht erfinden.
- Optionaler JD2-Zielordner gilt auf dem JD2-Rechner, nicht zwingend auf dem Kodi-/LibreELEC-Gerät. Leer bleiben dessen Vorgaben erhalten. Paketnamen gruppieren Links; keine pauschale Dateiumbenennung. Eine optionale gezielte Paketverwalter-Regel für kryptische Namen ist im Handbuch beschrieben.
- JD2 erhält bei SerienStream und AniWorld nur den ausgewählten externen Hosterlink mit der gewählten Sprachzuordnung statt einer ganzen Episodenseite. Die genaue Referenz wird frisch aufgelöst; bei Fehlern wird kein breiter Ersatzlink gesendet. Paketname und Zielordner bleiben erhalten.
- Signature nur nach erkennbarer Auswahl des xVAULT-Haupteintrags auf Kodis Startseite oder im Add-on-Browser starten. Eine einmalige Freigabe ersetzt die pauschale Verlassen-Erkennung samt Hintergrund-Thread. Favoriten-Rückkehr und Menü-Neuaufbauten starten den Clip nicht erneut; unklarer Ursprung bleibt ohne Clip.
- AniWorld V2: neue Such-API, /anime/-Serienpfade, Hoster-Schaltflächen und /r-Weiterleitungen unterstützen. Übersetzten und Originaltitel berücksichtigen sowie Staffel/Folge prüfen. Deutsche Synchronfassung, deutsche Untertitel und englische Untertitel getrennt behandeln; generische Anbieter-Platzhalter auslassen.
- AniWorld speichert stabile Episode-/Link-ID-/Hoster-/Sprachreferenzen und lädt die Auswahl beim Auflösen frisch. Anbieterrevision verwirft veraltete Ergebnislisten, flüchtige Links werden einzeln aus dem Cache entfernt. Alternative Episodenprüfungen sind auf acht Sekunden und 24 Episodenseiten begrenzt; ohne eindeutige Titelzuordnung keine falsche Folge ausgeben.

## [2026.12.01.4] - 2026-12-01 (Nightly)

- AniWorld V2: neue Such-API und /anime/-Pfade, Hoster-Schaltflächen, Titel/Originaltitel und /r-Weiterleitungen unterstützen. Stabile Episode-/Hoster-/Sprachreferenzen beim Abspielen frisch auflösen, Untertitel von Synchronfassungen unterscheiden, generische Anbieter auslassen und alte Quellen-Caches invalidieren. Alternative Episodenprüfungen zeitlich und nach Anzahl begrenzen; bei unklarer Zuordnung keine falsche Folge ausgeben. JD2 erhält auch bei AniWorld nur den ausgewählten Hosterlink.

## [2026.12.01.3] - 2026-12-01 (Nightly)

- Signature nur nach erkannter Auswahl des xVAULT-Haupteintrags auf der Kodi-Startseite oder im Add-on-Browser starten. Eine einmalige Freigabe wird vor dem Menüaufbau erfasst und danach verbraucht. Favoriten-Rücksprünge, leere Container und bloße Menü-Neuaufbauten geben Signature nicht mehr frei; die bisherige pauschale Verlassen-Erkennung entfällt. Unklare Aufrufursprünge bleiben ohne Startvideo.

## [2026.11.30.2] - 2026-11-30 (Nightly)

- Lokaler JDownloader 2: SerienStream-Episodenreferenzen vor der Übergabe auf genau den gewählten Hoster und die gewählte Sprache auflösen. Bei fehlender oder nicht auflösbarer Referenz nichts senden, statt JD2 die gesamte Episodenseite durchsuchen zu lassen. Paketname und optionaler Zielordner bleiben erhalten.

## [2026.11.23.2] - 2026-11-23 (Nightly)

- Lokaler JDownloader 2: Film-/Episodenmetadaten über den Quellenkontext erhalten und Titel mit bekanntem Jahr beziehungsweise SxxExx sowie bekannter Quellenqualität als Paketnamen übergeben. Optionaler Zielordner gilt auf dem JD2-Rechner; leer bewahrt dessen Vorgaben. Keine pauschale Dateiumbenennung und keine Änderung anderer Download-Manager.

## [2026.11.18.1] - 2026-11-18 (Release)

- Stabiler Release des vollständig geprüften Funktionsstands von Nightly 2026.11.17.5. Enthält alle Korrekturen seit Release 2026.11.17.1; der Nightly-Kanal bleibt unabhängig.
- Mein xVAULT ist abschaltbar oder optional als Vorschau im Hauptmenü sichtbar. Weiterschauen, nächste Folgen, Serien-Radar und Radio lassen sich einzeln einstellen; doppelte Vorschauen entfallen.
- Einheitliche Kontextaktionen für gesehen/ungesehen, Ausblenden aus Weiterschauen bei erhaltener Position und Zurücksetzen des Fortschritts in persönlichen Listen, Suche, Staffeln, Folgen, Collections und Quellen.
- Wiedergabedaten unter Werkzeuge > Hilfe und Problembehebung verwalten: ausgeblendete Titel wiederanzeigen, Positionen oder Gesehen-Status zurücksetzen und lokalen Radioverlauf löschen. Bestätigung und lokale Sicherung schützen umfangreiche Änderungen; Favoriten und Anmeldungen bleiben erhalten.
- Robuste Geräte-Synchronisation von Zurücksetzungen: veraltete Geräte-Updates dürfen gelöschten Fortschritt nicht wiederherstellen; Änderungen werden auch offline vorgemerkt. Manuelle Änderungen während laufender Videos sind gesperrt.
- Kodi-Bibliotheksabgleich über eindeutige IMDb-/TMDb-IDs und bei Folgen Staffel/Folge. Bibliotheksänderungen werden übernommen; direkte Löschzugriffe auf Kodis Videodatenbank entfallen. Für reine Plugin-Einträge stehen die xVAULT-Kontextaktionen bereit.
- Megakino prüft die Staffel anhand von Treffer und Detailseite. SerienStream speichert genaue Episoden-/Hosterreferenzen und löst kurzlebige Links erst bei Auswahl frisch auf. Quellenlisten bleiben im RAM- und Datenträger-Cache wiederverwendbar.
- OHA migriert alte www.oha.to-Adressen auf oha.to; alte 404-Markierungen blockieren den Anbieter nicht mehr. Bewusst deaktivierte Anbieter bleiben deaktiviert.
- SerienStream behandelt einzelne Such-Zeitüberschreitungen nicht als globalen Anbieterausfall. Alternative Episodenprüfungen sind zeitlich und in ihrer Anzahl begrenzt; unvollständige Prüfungen bestätigen keine falschen Folgen.
- Unvollständige Quellenlisten werden nach vorübergehenden Fehlern gezielt erneut geprüft; vollständige Listen behalten ihren normalen Cache. Alte pauschale SerienStream-Timeouts werden ignoriert.
- Movie2K gleicht Serienidentitäten ab und verwirft widersprüchliche IDs beziehungsweise unpassende Serienjahre. So erscheinen keine Treffer von Scrubs (2001) bei Scrubs (2026).

## [2026.11.17.5] - 2026-11-17 (Nightly)

- OHA: veraltete Domain www.oha.to auf oha.to migrieren; die alte 404-Markierung verhindert die Suche nicht mehr. Bewusst deaktivierte Anbieter bleiben deaktiviert.
- SerienStream: Zeitlimits einer einzelnen Episodensuche sperren nicht mehr den gesamten Anbieter. Alte globale Timeout-Sperren ignorieren; alternative Episodensuche zeitlich und nach Seitenzahl begrenzen und bei unvollständiger Prüfung keine andere Folge zuordnen.
- Quellen-Cache: bei ausgelassenen oder fehlgeschlagenen Anbietern den unvollständigen Stand kennzeichnen. Nach Ende einer echten Anbietersperre neu suchen, reine Suchzeitlimits nach einer Minute erneut prüfen; vollständige Listen behalten ihre normale Laufzeit.
- Movie2K: Serien anhand angeforderter IMDb-ID und belegbarer Anbieter-/Stream-Identität prüfen. Ohne ID ist ein passendes explizites Serienjahr erforderlich; Titel und Staffel allein reichen nicht. Verhindert die Verwechslung von Scrubs (2026) mit Scrubs (2001).

## [2026.11.17.3] - 2026-11-17 (Nightly)

- Persönlicher Startbereich: Aus / nur Mein xVAULT (Standard) / zusätzliche Hauptseiten-Vorschau. Einzelne Bereiche schaltbar, doppelte Vorschau aus dem persönlichen Menü entfernt.
- Einheitliche Gesehen-/Ungesehen-, Ausblenden- und Fortschrittsaktionen in allen Medienansichten; Positionen und Status konsistent in Kodi-ListItems anzeigen.
- Wiedergabedaten gezielt verwalten: ausgeblendete Titel wieder anzeigen, Positionen bzw. Gesehen-Status mit Bestätigung und Sicherung zurücksetzen, lokalen Radioverlauf leeren. Favoriten und Konten erhalten.
- Zurücksetzungen als dauerhafte Sync-Änderung mit neuer Sitzung vormerken; verspätete alte Wiedergaben dürfen den gelöschten Fortschritt nicht wiederherstellen. Erneutes Fortschrittstracking nach Ungesehen-Markierung korrigiert.
- Direkte Löschzugriffe auf Kodis Videodatenbank entfernt. Bibliotheksstatus und Positionen über JSON-RPC und eindeutige Inhalts-IDs mit xVAULT verbinden, Änderungen per Kodi-Benachrichtigung übernehmen.
- Megakino: bei Serien die angeforderte Staffel mit Titel und Seitenadresse abgleichen. Treffer anderer Staffeln auslassen und widersprüchliche Detailseiten nicht als gewünschte Folge anbieten.
- SerienStream: stabile Verweise auf Episodenseite, Hoster, Link-ID und Sprache zwischenspeichern. Den kurzlebigen Weiterleitungslink erst bei Auswahl frisch laden und Episodennummer sowie Hoster/Sprache erneut prüfen.
- Quellen-Cache: einzelne alte kurzlebige Redirects entfernen, statt eine gesamte Liste mit weiteren stabilen Quellen zu verwerfen. Quellenlisten bleiben im RAM und auf Datenträger nutzbar; getrennte Staffeln haben getrennte Cache-Schlüssel.

## [2026.11.17.1] - 2026-11-17 (Release)

- Stabiler Release mit dem vollständigen geprüften Funktionsstand der Nightly 2026.11.16.5. Alle Erweiterungen seit Release 2026.11.01.1 enthalten; Nightly-Kanal bleibt getrennt.
- Mein xVAULT: persönlicher Startbereich mit Weiterschauen, nächster Serienfolge, zuletzt gehörten Sendern, Radiofavoriten und Serien-Radar direkt beim Einstieg.
- Gerätewechsel mit Wiedergabeposition: Fortschritt über stabile Inhalts-IDs und den vorhandenen Geräte-Sync übertragen, lokale Zwischenstände regelmäßig sichern und konkurrierende Wiedergaben getrennt behandeln.
- Serien-Radar: vorgemerkte Serien auf neue Folgen prüfen, Ergebnisse zwischenspeichern und zeitlich begrenzt nach gemeldeten deutschen Quellen suchen. Anbieterangaben bestätigen nicht die tatsächliche Tonspur.
- Radio-Hörbereich: Einschlaftimer über Kodi, direkter Start der Lieblingssender und bevorzugter Modus aus den sieben xVAULT-Visuals je Sender. Bestehende Visuals-Pakete für Windows, Android und Fire OS bleiben verfügbar.
- Systemcheck: Updatezustand, Originalstatus, Geräte-Sync, Erreichbarkeit und Abhängigkeiten zentral mit passenden Hilfs- und Reparaturaktionen anzeigen.
- Movie2k2 ausschließlich bei Filmen nutzen, auch bei alten Quellenkontexten und direkten Aufrufen. Technische Qualitätszusätze verhindern keine korrekte Filmzuordnung mehr.
- Collections: bei Standardaktion Verzeichnis die Quellenliste ohne vorzeitigen Kodi-Wiedergabeversuch öffnen.
- Defekte Quellen einzeln zwischenspeichern statt ganze Hoster zu sperren. Gelöschte Uploads und vorübergehende Netzwerkfehler unterschiedlich behandeln; gespeicherte Quellen und Ersatzversuche berücksichtigen die Sperre.
- Unterbrochene Film-/Serienstreams mit derselben frisch aufgelösten Quelle an der letzten Position fortsetzen. Maximal zwei Versuche, begrenzte Wartezeiten und abbrechbarer Dialog; unter Wiedergabe abschaltbar.
- Signature: achtsekündiges xVAULT-Startvideo, unter Schnellstart abschaltbar. Keine Unterbrechung laufender Medien und kein erneuter Start bei Zurück-Navigation; automatische Untertitelsuche für diesen Clip unterdrücken.
- Einschalten: vollständige Titel-, Jahres- und Detailseiten-Metadaten zur Filmidentität auswerten, korrekte Quellen bestätigen und widersprüchliche Treffer weiterhin ausschließen.
- Direkten Wechsel zwischen laufenden Filmen und Folgen absichern: alte Player dürfen das neue Video weder verschieben oder stoppen noch alte Quellen neu starten. Den UUID-Startfehler der Nightly 2026.11.16.3 beheben; VOE und Byse mit Resident Evil, Matchbox und The Fix lokal geprüft.

## [2026.11.16.5] - 2026-11-16 (Nightly)

- Wiedergabestart nach dem Sitzungswechsel-Fix reparieren: Einen späteren lokalen `uuid`-Import entfernen, der den bereits davor benötigten Modulnamen verdeckte. Dadurch scheiterte der vollständige Film-/Serienstart in Nightly 2026.11.16.3 trotz korrekt aufgelöster Quellen mit `UnboundLocalError`. Den vollständigen Startpfad mit und ohne Geräte-Sync zusätzlich absichern.

## [2026.11.16.3] - 2026-11-16 (Nightly)

- Wiedergabewechsel absichern: Beim direkten Start eines anderen Films oder einer anderen Folge wird der bisherige Player abgelöst. Alte Kodi-Callbacks dürfen weder die neue Wiedergabe verschieben oder stoppen noch eine alte Quelle wiederaufnehmen oder die Navigation zurücksetzen. Fortschritt des bisherigen Titels getrennt speichern; den asynchronen Übergang zwischen beiden Videos berücksichtigen.

## [2026.11.16.2] - 2026-11-16 (Nightly)

- Einschalten: vollständigen Filmtitel und Jahr der Anbieter-Suchergebnisse sowie Metadaten der Detailseite an die zentrale Identitätsprüfung übergeben. Passende Filme dadurch bestätigt; Titelpräfixe allein reichen nicht mehr. Widersprüchliche Jahre oder IMDb-IDs ausschließen, bei einer falschen Detailseite weitere passende Kandidaten prüfen. Suchbegriffe korrekt URL-kodieren.
- Signature: bereitgestelltes achtsekündiges xVAULT-Video beim Einstieg abspielen. Unter Werkzeuge > Einstellungen > xVAULT-Einstellungen > Schnellstart als „Signature“ abschaltbar. Kein erneuter Start beim Zurückgehen innerhalb des Add-ons und keine Unterbrechung laufender Medien. Automatische Untertitelsuche nur für dieses Video über die begleitende noautosubs-Datei unterdrücken.
- Automatische Wiederaufnahme unterbrochener Film-/Serienstreams: dieselbe gewählte Quelle frisch auflösen und mit Kodis StartOffset an der letzten Position fortsetzen. Höchstens zwei Versuche je Sitzung, abbrechbarer Dialog und begrenzte Auflösung. Bewusstes Stoppen, andere neu gestartete Videos, reguläre Enden und Live-Streams werden ausgenommen. Unter Wiedergabe abschaltbar.

## [2026.11.15.2] - 2026-11-15 (Nightly)

- Fehlerhafte Quellen einzeln statt eines ganzen Hosters sperren. Eindeutige Löschmeldungen 24 Stunden, HTTP 404/410 30 Minuten und vorübergehende Netzwerk-, TLS- oder Serverfehler fünf Minuten merken. Erkannte Fehler nicht erneut mit denselben Resolvern versuchen; gespeicherte Quellen und automatische Ersatzquellen beachten die Sperre. Zertifikatsprüfung bleibt aktiv.
- Collections: Film-Einträge starten die Quellenauswahl ohne vorzeitige Kennzeichnung als abspielbarer Stream. Dadurch meldet Kodi bei „Standardaktion Verzeichnis“ keinen Wiedergabefehler mehr, bevor eine Quelle gewählt wurde. Dialog und Autoplay bleiben verfügbar.

## [2026.11.07.2] - 2026-11-07 (Nightly)

- Movie2k2 ausschließlich für Filme verwenden. Bei Serien, Episoden und Specials den Anbieter vor dem Start der Quellensuche auslassen; auch gespeicherte Quellen und alte Serien-Wiedergabeeinträge können die Einschränkung nicht umgehen. Direkte Aufrufe und der Legacy-Scraper beachten dieselbe Regel.
- Anbieter in den Einstellungen als „Movie2k2 (nur Filme)“ kennzeichnen. Die Filmsuche und andere Serienanbieter bleiben verfügbar.
- Movie2k2: den technischen Zusatz „Qualität:“ aus dem erkannten Filmkopf entfernen, damit passende Filmquellen nicht irrtümlich an der Titelprüfung scheitern. Widersprüchliche IDs und Jahre weiterhin ausschließen.

## [2026.11.01.1] - 2026-11-01 (Release)

- Stabiler Release auf Basis der geprüften Nightly 2026.10.30.2; spätere Nightly-Erweiterungen bleiben im Nightly-Kanal.
- xVAULT-Visuals für Kodi 21 / Android ARM32 und ARM64 sowie Kodi 22 / Windows 64 Bit: sieben Modi mit dem xVAULT-Neon-Radio-Schriftzug, automatische Auswahl passender Plattformpakete und verlässliches Nachladen bei der Erstinstallation.
- Synchronisation: Anmeldung dauerhaft speichern, Status und letzten Abgleich korrekt anzeigen; offene Löschkonflikte blockieren den Geräteabgleich nicht mehr.
- Quellensuche: eingestelltes Zeitlimit tatsächlich einhalten. Filmidentität über Anbieter-IDs und Jahr prüfen, widersprüchliche Treffer verwerfen und unbestätigte Quellen nur zur bewussten manuellen Auswahl anbieten.
- OHA-Anfragen mit HTTPS-Prüfung, begrenzter Antwortgröße und Zeitbudget; Radio kann vollständig deaktiviert werden. Gespeicherte Einstellungen und Favoriten bleiben erhalten.
- Enthält weiterhin Radio Browser mit deutschen Sendern, Senderfamilien, Genres, Votes und Dublettenerkennung sowie die übersichtliche Werkzeuge-Neugliederung.

## [2026.10.31.2] - 2026-10-31 (Nightly)

- „Mein xVAULT“ mit Weiterschauen, nächsten Serienfolgen, zuletzt gehörten Sendern und direktem Zugang zu Radiofavoriten. Persönliche Vorschauen direkt im Hauptmenü, ohne Netzwerkanfragen beim Aufbau.
- Wiedergabestand auch ohne Sync-Konto alle 30 Sekunden speichern; beim Gerätewechsel den vorhandenen konfliktgesicherten Abgleich verwenden und ID-basierte Positionen unabhängig vom lokalen Wiedergabetitel übernehmen.
- Serien-Radar über das Serien-Kontextmenü: ausgestrahlte Folgen, Staffelwechsel, sechs Stunden Cache und begrenzte Hintergrundprüfungen. Deutsche Quellen als Anbieterbeobachtung kennzeichnen; keine behauptete Tonspurbestätigung.
- Radio-Einschlaftimer über Kodis Alarmfunktion; Senderfavoriten direkt erreichbar und einer der sieben Visualisierungsmodi pro Sender speicherbar. Andere Wiedergaben und bewusst geänderte globale Vorgaben schützen.
- Zentraler Systemcheck für Updates, Originalstatus, Sync, Abhängigkeiten und explizite Diensteprüfung mit passenden Hilfs-/Reparaturaktionen.

## [2026.10.30.2] - 2026-10-30 (Nightly)

- Visuals-Einstellung um Android / Fire OS ergänzt. Eigenes Android-ARM64-Paket für Kodi 21; die Prozessarchitektur entscheidet auch bei 32-Bit-Kodi auf einem 64-Bit-Kernel.
- Alle sieben Modi mit dem Neon-Radio-Schriftzug im ARM64-Build; automatische optionale Installation aus dem passenden Plattformindex.
- Nach der Erstinstallation werden die von Kodi deklarierten Python-Modulpfade einschließlich transitiver Abhängigkeiten auch im laufenden Dienst verfügbar gemacht. Das verhindert dessen Abbruch durch fehlende Importe unmittelbar nach dem automatischen Nachladen.

## [2026.10.29.3] - 2026-10-29 (Nightly)

- Freigegebener xVAULT-Schriftzug mit diagonalem Neon-Radio in allen sieben Visuals, einschließlich Pastelllinien.
- Native Visualisierung für Kodi 21 / Android ARM32 (Fire OS), optimiert für volle Bildschirmauflösung; zusätzlich aktualisierter Windows-64-Bit-Build für Kodi 22.
- Automatische Auswahl und Installation kompatibler Visuals-Pakete. Bestehende Pakete werden im Leerlauf anhand signierter Paketverweise und SHA-256 mit Sicherung und Rücksetzung aktualisiert.
- Suchzeitlimit anhand tatsächlich verstrichener Zeit korrigiert.
- Sync-Anmeldung dauerhaft speichern, Kodi-Einstellungen unmittelbar aktualisieren und letzten Sync-Zeitpunkt wiederherstellen. Offene Löschkonflikte mit leerem PHP-Patch blockieren Abgleich, Verlauf und Konfliktauswahl nicht mehr.

## [2026.10.29.2] - 2026-10-29 (Nightly)

- Zentrale Filmidentitätsprüfung: widersprüchliche Anbieter-IDs oder Erscheinungsjahre verwerfen; unbestätigte Treffer kennzeichnen und nur manuell mit Bestätigung abspielen. Autoplay und automatische Ersatzversuche verwenden bestätigte Filmquellen. Bei ausschließlich unbestätigten Treffern einmalig zur manuellen Auswahl wechseln, ohne die Standard-Aktion zu überschreiben.
- Movie2k2 und Megakino prüfen mehrere gleichnamige Kandidaten. Filmpalast, Filmo, MoFlix, Movie2k sowie die ID-basierten OHA-/VIXSTREAM-Abfragen geben Identitätsnachweise an die gemeinsame Prüfung weiter. Neue Add-on-Version invalidiert alte Quellenlisten.
- Einzelne falsch belegte Filmquellen können über das Quellen-Kontextmenü für 24 Stunden lokal ausgeblendet werden. Die Sperrdatei enthält nur Hashes und Ablaufzeiten.
- OHA (ehemals Huhu) klar benannt und auch für alte Quellenkontexte abschaltbar. API-Abrufe ohne Antwortcache, mit expliziten Verbindungs-/Lesegrenzen, Antwortgrößenlimit, Zeitbudget für den Antwortkörper, Abbruchprüfung und HTTPS-Verifikation. Fehlergruppen DNS, HTTP, TLS, Timeout und Antwortformat getrennt protokollieren; bei API-Fehlern weitere OHA-Versuche vorübergehend aussetzen.
- Neuer Schalter „Radio aktivieren“: Menü und direkte Radioaufrufe abschalten, Hintergrund-Netzwerkprüfungen aussetzen sowie automatische Visualisierung und deren automatische Installation unterbinden. Favoriten und lokale Vorgaben erhalten; Aktivierung ohne Änderung globaler Kodi-Einstellungen.

## [2026.10.28.2] - 2026-10-28 (Nightly)

- Radio-Senderlisten funktionieren auch bei leerer Kodi-Favoritenverwaltung. JSON `null` wird als leere Liste behandelt; vorhandene Radiofavoriten bleiben unverändert erhalten.
- Unerwartete Radiofehler protokollieren die Aufrufstellen statt nur den Fehlertyp, ohne möglicherweise sensible Fehlerwerte auszugeben.
- Nightly-Downloadlink auf der Repository-Seite auf das richtige Nightly-Paket korrigiert; Release-Kanal bleibt bei 2026.10.28.1.

## [2026.10.27.3] - 2026-10-27 (Nightly)

- Radio-Menüs beschleunigt: vorbereiteten Sender-, Familien- und Genreindex wiederverwenden und gezielt bei geänderten oder abgelaufenen Daten erneuern. Netzwerkbibliothek erst bei tatsächlichen Abrufen laden.
- Kodis Offscreen-ListItems und Verzeichnis-Cache für Übersichten nutzen. Große Senderlisten zeigen 250 Sender pro Seite; Sortierung und Filter bleiben beim Blättern erhalten. Favoriten und Verlauf bleiben dynamisch.
- Bei API-Ausfällen kurze Wartezeit vor dem nächsten Versuch statt neuer Netzabfragen bei jedem Menüwechsel. Erreichbarkeitsprüfung vor Wiedergabe und maximale Offline-Datenlaufzeit bleiben erhalten.
- Lokal gemessen: Senderfamilien etwa 1,6 statt 5,9 Sekunden; Gesamtliste etwa 3,1 Sekunden je Seite statt 33 Sekunden für alle Einträge. Rücksprung und Audiowiedergabe live geprüft; 98 Tests erfolgreich.

## [2026.10.27.2] - 2026-10-27 (Nightly)

- Neuer Radio-Bereich mit Radio Browser: deutsche Sender nach Genre und Senderfamilie, kombinierbare Suche sowie Sortierung nach Votes, Name oder Bitrate. Kein Verified-Filter; letzter Streamcheck muss positiv sein.
- Kodis Audioplayer, Musik-Metadaten, Bildcache, Dialoge, Einstellungen und zentrale Favoriten; gerätelokaler Hörverlauf und MP3-/AAC-Vorgabe. Öffentliche Votes nur nach Bestätigung, ohne automatischen Wiederholungsversuch.
- Mehrstufige Dublettenerkennung für identische URLs, bestätigte Weiterleitungsziele und Qualitätsvarianten. Bekannte Spartensender bleiben getrennt; alte Favoriten-IDs bleiben nutzbar und Votes werden nicht addiert.
- Begrenzte Hintergrundprüfung mit Zielcache; Senderlisten warten nicht auf Streamprüfungen. Lokaler Kodi-Livetest einschließlich „80s80s“ / „80s80s Radio“, Favoriten und Wiedergabe erfolgreich. 88 Regressionstests bestanden.

## [2026.10.26.1] - 2026-10-26 (Release)

- Die Korrekturen aus Nightly 2026.10.26.3 sind jetzt im Release enthalten: VIXSTREAM-HLS-Schluesselheader, automatische Vorwaertsupdates bei Kanalwechseln und erneuter Cacheabgleich nach einer Installation.
- Der zusaetzliche Attestierungshinweis im Statusdialog wurde entfernt.
- Die bereits kurzzeitig verwendete Versionsnummer 2026.10.26.1 wird auf ausdruecklichen Wunsch erneut verwendet. Fruehere Installationen derselben Nummer benoetigen bei abweichendem Paketstand eine bestaetigte Reparatur.

## [2026.10.26.3] - 2026-10-26 (Nightly)

- Automatische Updates behandeln eine hoehere Version im ausgewaehlten Kanal als Vorwaertsupdate, auch beim Wechsel zwischen Release und Nightly. Echte Rueckwechsel und Reparaturen bleiben bestaetigungspflichtig. Nach einer Installation wird eine fuer die vorherige Version gespeicherte Updateentscheidung neu geprueft. Lokale Kodi-Pruefung: `tools/diagnostics/AUTO_UPDATE_CHANNEL_2026-10-26.md`.

- Der zusaetzliche Attestierungshinweis wurde aus dem Original-/Supportstatus entfernt.

## [2026.10.26.2] - 2026-10-26 (Nightly)

- VIXSTREAM: Wiedergabe-Header werden versionsgerecht auch beim separaten HLS-Schlüsselabruf übergeben. Das behebt den mit Kodi 21.3 / InputStream Adaptive 21.5.25 reproduzierten HTTP-403-Abbruch bei „Die Monkees“.

## [2026.10.24.1] - 2026-10-24

- Neue Domain `https://xvault.repowork.de/`, signierte Release-/Nightly-Kanaele, SHA-256-Originalpruefung und KodiBox-/Supportstatus. Updatechecks im Hintergrund, sichere Paketvorbereitung und gesicherte Kanal-Rueckwechsel.
- MoFlix ersetzt fehlende Titel nicht mehr durch gleichnamige Filme mit abweichender IMDb-ID bzw. deutlich anderem Jahr. Das verhindert bei „Colony (2026)“ unter anderem Quellen zu „The Colony (2013)“. Die Anbieterrevision invalidiert alte Quellenlisten; acht neue Regressionstests sichern den Abgleich ab. Diagnose: `tools/diagnostics/COLONY_2026-10-24.md`.
- VIXSTREAM kennzeichnet HLS ohne Sprachkennung nicht mehr fälschlich als Deutsch/Englisch. Auch untergeordnete Playlists werden geprüft; defekte Listen werden verworfen und die Qualität wird aus dem Manifest gelesen. Alte VIXSTREAM-Quellenlisten werden durch eine Anbieterrevision im Cache ungültig.
- VIXSTREAM erhält die Wiedergabe-Header beim ersten Kodi-Zugriff auch auf `vixsrc.to` und Ersatzdomains. Diagnose und lokale Wiedergabeprüfung: `tools/diagnostics/VIXSTREAM_MONKEES_2026-10-24.md`.

## [2026.10.23.1] - 2026-10-23

- Bereits vom Anbieter aufgelöste, endungslose Direktstreams werden nicht erneut als Hoster-Link aufgelöst und verworfen. Das repariert unter anderem Einschalten/vide0.net bei „The Adam Project“.
- Die Stream-Prüfung verwendet einen kleinen GET-Abruf mit Inhaltsprüfung. Fehlende HEAD-Unterstützung verhindert keine gültigen Streams; HTML-/Werbeweiterleitungen hinter vermeintlichen Video-/HLS-Adressen werden abgewiesen, damit die vorhandene Ersatzquellen-Suche fortfahren kann.
- Zusätzliche Regressionstests für Direktstreams, echte HLS-Inhalte, HTML-Zwischenseiten, gelöschte Dateien, Range-Ablehnung und erhaltene Wiedergabe-Header. Diagnose und Kodi-Prüfung in `tools/diagnostics/ADAM_PROJECT_2026-10-23.md`.

- Hauptmenü und Rückkehr aus der Film-/Seriensuche warten nicht mehr auf den Geräteabgleich. Ein kontogebundener Auftrag an den Hintergrunddienst erhält die aktive Gerätenutzung; auch Aufwachen blockiert nicht mehr den Monitor-Callback.
- Bereits angewendete Wiedergabe-/Gesehen-Stände werden übersprungen. Neue oder geänderte Einträge verwenden eine gemeinsame Playcount-Transaktion und einen gemeinsamen Bookmark-Schreibvorgang. Lokale Änderungen, konkurrierende Wiedergaben und während laufender Videos zurückgestellte Updates bleiben geschützt.
- Status- und Fortsetzen-Abfragen lesen die Sync-Datenbank ohne Schreibsperre; unveränderte Zustandsdaten werden nicht erneut gespeichert.
- Auf einem echten Fire-TV-Stick geprüft: Zurück aus der Filmsuche rund 2,2 statt 26–29 Sekunden, aus der Seriensuche rund 2,3 statt 15 Sekunden. Details in `tools/diagnostics/FIRETV_SYNC_PERFORMANCE_2026-10-23.md`.
- Repository-Page, Handbuch, Kodi-Index und Download-Pakete aktualisiert.

## [2026.10.22.1] - 2026-10-22

- LiveTV an die neue OHA-API angepasst: GET-Katalog und -Auflösung unter `/live/`, neuer Sendertyp, Deutschlandfilter, EPG-Kennungen und Domain-Fallback auch bei HTTP 404. Alte Caches werden gesichert und durch kompatible Senderlisten ersetzt; der alte Signatur-Ping entfällt.
- Lokal im installierten Kodi geprüft: ZDF HD und Pro7 MAXX spielen wieder; M3U/XMLTV wurden neu erstellt und ZDF HD funktioniert auch über die Kodi-TV-Integration. Details in `tools/diagnostics/LIVETV_OHA_2026-10-22.md`.
- Geräteabgleich mit getrennten Anmeldungen, Geräteübersicht, Änderungsprotokoll, dauerhafter Offline-Warteschlange und serverseitiger Konfliktprüfung für Favoriten, Gesehen-Status und Wiedergabestände.
- Gerätewechsel übernehmen den bestätigten Kontostand. Konkurrierende Wiedergaben behalten ihre Alternativen; eine bewusste Auswahl schützt vor verspäteten Zwischenständen alter Sitzungen.
- Wiedergabe und manuelle Gesehen-/Ungesehen-Markierungen verwenden dieselben normalisierten Inhaltsschlüssel. Bestehende Serverstände werden beim ersten Geräteabgleich übernommen.
- Sync-API und Plugin gemeinsam aktualisiert. Alle beteiligten Geräte benötigen die neue Plugin-Version. 47 automatisierte Tests einschließlich echter MariaDB-Konkurrenzprüfung bestanden; lokale Kodi-Prüfungen sind in `tools/diagnostics/DEVICE_SYNC_2026-10-20.md` dokumentiert.
- Repository-Page, Handbuch, Kodi-Index und Download-Pakete aktualisiert.

## [2026.10.20.1] - 2026-10-20

- SerienStream uebernimmt generische "Provider"-Eintraege nicht mehr als abspielbare Hoster.
- SerienStream verwendet Upload-Daten nicht mehr zur Episodenzuordnung. Titelabgleiche muessen eindeutig sein; nur englisch verfuegbare Folgen werden nicht mehr durch fruehere deutsche Folgen ersetzt.
- Der Providercheck im Hintergrunddienst beachtet dieselbe DNS-over-HTTPS-Einstellung wie die Quellensuche. Voruebergehende Netzwerkfehler sperren Anbieter nicht mehr dauerhaft.
- Live im lokalen Kodi 22 RC1 geprueft: Slow Horses S5E1-6 und FBI S8E18-22 liefern die richtigen Quellen; Slow Horses S5E1 und FBI S8E18 starten ueber VOE.
- Repository-Seite, Kodi-Index, Add-on-ZIP und Download-Archiv auf 2026.10.20.1 aktualisiert.

## [2026.10.11.1] - 2026-10-11

- Favoriten-Sync repariert die sichtbare "Letzte Synchronisation"-Anzeige aus dem echten lokalen Sync-Status, wenn der eigentliche Favoritenabgleich bereits erfolgreich war.
- Manuelle Favoriten-Synchronisation meldet API-Anmeldefehler nicht mehr als Erfolg und entfernt abgelehnte Zugangsdaten sauber.
- LiveTV/LiveTV lite erzwingen bei FFmpeg Direct keinen Timeshift-Modus mehr, damit Fire-TV-Installationen nicht an einem nicht beschreibbaren Timeshift-Pufferpfad abbrechen.
- Live am installierten Fire-TV-Kodi geprueft: Favoriten-Sync aktualisiert den Zeitstempel, und `LiveTV lite > Deutsche TV > Pro7` startet und bleibt aktiv.
- Repository-Seite, Kodi-Index, Add-on-ZIP und Download-Archiv wurden auf 2026.10.11.1 aktualisiert.

## [2026.10.10.1] - 2026-10-10

- SerienStream-/VOE-Quellen mit kurzlebigen `serienstream.to/r`-Weiterleitungen werden nicht mehr aus dem Quellen-Cache wiederverwendet oder erneut gespeichert.
- Der Resolver bricht sauber ab, wenn SerienStream keinen Redirect mehr liefert, statt VOE mit einer ungueltigen `None`-URL aufzurufen.
- Live am installierten Fire-TV-Kodi geprueft: Die Logs fuer Phineas und Ferb zeigen den alten Cache-/Redirect-Fehler; der Fix wurde in Kodi eingespielt und die temporaeren SerienStream-Hoster-Sperren wurden entfernt.
- Repository-Seite, Kodi-Index, Add-on-ZIP und Download-Archiv wurden auf 2026.10.10.1 aktualisiert.

## [2026.10.01.1] - 2026-10-01

- Trakt-Watchlists nutzen bei temporaeren 5xx-Fehlern des Trakt-Sync-Endpunkts automatisch den funktionierenden Benutzer-Watchlist-Endpunkt als Fallback.
- Trakt-Collections werden jetzt wie von der aktuellen Trakt-API erwartet mit `page` und `limit` paginiert geladen.
- Live in Kodi bestaetigt: Trakt-Watchlist und Trakt-Collection unter Filme und Serien lassen sich ohne `Trakt Fehler` oeffnen.
- Repository-Seite, Kodi-Index, Add-on-ZIP und Download-Archiv wurden auf 2026.10.01.1 aktualisiert.

## [2026.09.30.2] - 2026-09-30

- MoFlix wird nicht mehr wegen eines fehlgeschlagenen Start-Healthchecks uebersprungen; xVAULT prueft die funktionierende HTML-Suchseite und laedt MoFlix auch dann, wenn eine alte `provider.moflix.check=false`-Einstellung im Kodi-Profil steht.
- Erfolgreiche MoFlix-Quellensuchen setzen den Provider-Status wieder auf verfuegbar, damit Nutzer nach dem Update nicht manuell in den Einstellungen aufraeumen muessen.
- Live in Kodi bestaetigt: `Terminator` liefert wieder vier MoFlix-Quellen, und `MoFlix / Veev / Mirror 2` startet die Wiedergabe.
- Repository-Seite, Kodi-Index, Add-on-ZIP und Download-Archiv wurden auf 2026.09.30.2 aktualisiert.

## [2026.09.30.1] - 2026-09-30

- MoFlix faellt bei Cloudflare-/HTTP-403-Antworten der JSON-API auf die Browser-Daten aus den HTML-Seiten zurueck, findet dadurch wieder die aktuellen Mirror-Links und loest FileLions/Mirror-2-HLS-Links robuster auf.
- Repository-Seite, Kodi-Index, Add-on-ZIP und Download-Archiv wurden auf 2026.09.30.1 aktualisiert.

## [2026.09.23.3] - 2026-09-23

- ResolveURL-Mehrfachqualitaeten werden bei Streamauswahl und Autoplay automatisch aufgeloest, damit VOE-Quellen nicht an einem versteckten Qualitaetsdialog haengen bleiben.
- Dood-Hosterlinks mit `/w/`-Pfad werden vor dem Resolver auf die von ResolveURL erwartete `/d/`-Form normalisiert.
- VixSrc nutzt die aktuellen `vixsrc.to`-Embed- und Playlist-URLs inklusive vorhandener Playlist-Parameter; der Kodi-Livetest bestaetigt den OHA/VOE-Resolverpfad lokal.
- Die Standarddomains fuer KinoGer und Streamcloud wurden auf `kinoger.fun` bzw. `streamcloud.date` aktualisiert.
- Repository-Seite, Kodi-Index, Add-on-ZIP und Download-Archiv wurden auf 2026.09.23.3 aktualisiert.

## [2026.09.23.2] - 2026-09-23

- Film- und Serienquellen nutzen jetzt die OHA-VOD-Schnittstelle ueber `oha.to`, nachdem die bisherige `huhu.to`-VOD-Quelle nicht mehr erreichbar ist.
- Die OHA-Quelle liefert Filme und Serien direkt ueber IMDb-IDs und erkennt die aktuellen OHA-Hoster wie VOE, Filemoon, Dood, Mixdrop, Supervideo und Vidsonic.
- Die sichtbare Provider-Beschriftung wurde von Huhu auf OHA aktualisiert; interne Einstellungs-IDs bleiben fuer vorhandene Installationen kompatibel.
- Repository-Seite, Kodi-Index, Add-on-ZIP und Download-Archiv wurden auf 2026.09.23.2 aktualisiert.

## [2026.09.23.1] - 2026-09-23

- LiveTV laedt die Senderliste jetzt ueber `oha.to` mit den aktuellen OHA-Ausweichdomains, nachdem `huhu.to` fuer die Live-TV-Liste nicht mehr erreichbar ist.
- Alte LiveTV-Caches und Favoriten mit `huhu.to`-Abspielseiten werden automatisch auf `oha.to` normalisiert, damit vorhandene Eintraege wieder aufloesbar bleiben.
- Der LiveTV-Resolve-Schritt nutzt OHA robuster und kann gueltige HLS-Streams auch dann starten, wenn der externe Signatur-Ping kein Token liefert.
- Repository-Seite, Kodi-Index, Add-on-ZIP und Download-Archiv wurden auf 2026.09.23.1 aktualisiert.

## [2026.09.13.1] - 2026-09-13

- LiveTV-Senderlogos werden fuer die verfuegbaren DE/AT/CH-Sender ueber iptv-org-Sender-, Feed- und Alternativnamen robuster zugeordnet.
- LiveTV lite reichert 2ix2- und Nydus-Senderlisten jetzt ebenfalls mit passenden Senderlogos an.
- Repository-Seite, Kodi-Index, Add-on-ZIP und Download-Archiv wurden auf 2026.09.13.1 aktualisiert.

## [2026.09.05.1] - 2026-09-05

- LiveTV-Streamsegmentprüfung toleranter gemacht: xVAULT blockiert auf Fire TV, Android und vergleichbaren Systemen lauffähige HLS-Streams nicht mehr nur wegen unklarer Segment-Probe, sondern lässt Kodi bei nicht fatalen Prüfantworten entscheiden.
- Die manuelle LiveTV-Senderprüfung blendet Sender bei unklarer Segmentprüfung nicht mehr fälschlich temporär aus; eindeutige HTTP-, DNS- und Verbindungsfehler bleiben weiter geschützt.
- Listenpositions-Wiederherstellung beruhigt: xVAULT setzt den Fokus nach Staffelaufruf, Container-Refresh und Wiedergabeende nicht mehr mehrfach aggressiv, wenn Kodi die Zielposition bereits erreicht hat.

## [2026.09.04.2] - 2026-09-04

- Filme und TV-Serien können in den TMDb-Rubriken zusätzlich nach Streaming-Anbietern im deutschen Markt gefiltert werden; die Wiedergabe nutzt danach weiterhin die normale xVAULT-Quellen- und Resolverlogik.
- Die Kodi-Add-on-Information wurde um eine klare Beschreibung mit offizieller Repository-Adresse ergänzt.

## [2026.09.04.1] - 2026-09-04

- MoFlix als neue Film- und Serienquelle ergänzt; xVAULT nutzt die JSON-Titelsuche, prüft Treffer über Titel, Jahr und IMDb-ID und sortiert unterstützte Spiegel stabil für ResolveURL.
- Problematische direkte MoFlix-HLS-Links werden vor der Anzeige geprüft und verworfen, wenn Unter-Playlists nicht erreichbar sind, damit Kodi nicht an scheinbar gültigen Premium-Links hängen bleibt.

## [2026.09.03.1] - 2026-09-03

- Quelltext optimierung

## [2026.08.30.1] - 2026-08-30

- Kodi-Abstürze beim Öffnen von Serien-, Staffel- oder Episodenlisten auf macOS/tvOS behoben, indem xVAULT keine direkten Kodi-ControlList-Bindings mehr zur Positionswiederherstellung verwendet.
- Die Listenposition wird nur noch defensiv über Kodis eigene Fokusfunktion gesetzt und übersprungen, wenn Kodi gerade Container, Busy-Dialoge oder Vollbildwiedergabe aktualisiert.
- Die Rückkehr aus der Wiedergabe nutzt dieselbe abgesicherte Positionslogik, damit Kodi nach Stop oder regulärem Ende geöffnet bleibt.

## [2026.08.29.5] - 2026-08-29

- Kodi-Wrapper für Add-on, Fenster, Dialoge, Player, Playlists und Fortschrittsdialoge werden kontrolliert erzeugt und beim Add-on-Ende freigegeben, damit Kodi nach xVAULT-Aufrufen keine unnötigen CPythonInvoker-Cleanup-Warnungen protokolliert.
- Die Serienqueue übergibt weiterhin eine echte Kodi-Playlist an den Player, während die übrigen Laufzeitobjekte nicht mehr dauerhaft als Modul-Globals gehalten werden.
- Scraper erhalten die ResolveURL-Hosterliste aus den installierten ResolveURL-Plugin-Dateien; die eigentliche ResolveURL-Auflösung wird erst beim Start einer Quelle geladen und danach wieder aus dem xVAULT-Invoker gelöst.
- Settings-Lesezugriffe nutzen Profil- und Default-XML mit Cache, damit aktuelle Kodi-Einstellungen sofort greifen und keine unnötigen Add-on-Wrapper entstehen.
- Sync-Zustandsdateien werden bei kurz gesperrten Profil-Dateien mit Retry und Fallback geschrieben, damit Wiedergabeende und Synchronisation keine unnötigen Datei-Zugriffsfehler erzeugen.

## [2026.08.29.4] - 2026-08-29

- Filmpalast-Suche robuster gemacht: xVAULT wertet mehrere Suchseiten aus, erkennt Treffer über Titel, Attribute, Bildtexte und URL-Slugs und prüft erkannte Jahresangaben toleranter.
- Filmo-Quellenauflösung stabilisiert: CSRF-Token, Session-Cookies, direkte Mint-Ziele sowie HTTP-/HTML-Redirects werden innerhalb der xVAULT-Requestlogik verarbeitet.
- SerienStream und AniWorld gleichen Serien- und Episodentreffer genauer ab; Untertitelvarianten werden nicht mehr als deutsche oder englische Tonspur behandelt und in der Quellenliste nicht mehr als DE/EN gekennzeichnet.
- Abweichende Serien-Staffelungen werden zuverlässiger abgefangen, indem Episodentitel zusätzlich über Kapitelnummern, deutsche/englische Titelvarianten und robuste Wortvergleiche geprüft werden.
- Quellenlisten behalten ihre Scraper-Reihenfolge, entfernen Dubletten stabiler und wenden Hoster-Ausschlüsse erst nach Sprach- und Qualitätslogik an.
- Resolver-Timeouts und fehlerhafte Hoster-Auflösungen sperren nur die betroffene Provider-/Hoster-Kombination kurzzeitig, damit erneute Quellenwechsel nicht wieder an derselben hängenden Quelle starten.
- AnimeToast wurde als eigener Serien-Scraper ergänzt; xVAULT nutzt nur konkrete Episoden- oder Playerdaten und übernimmt keine unsicheren Staffelbereich-Container als Einzelfolge.
- Internet Archive wurde als optionale Filmquelle ergänzt und streng auf passende Titel-/Jahr-Treffer mit echten Videodateien begrenzt.

## [2026.08.29.3] - 2026-08-29

- Filmpalast-Suche robuster gemacht: xVAULT wertet mehrere Suchseiten aus, erkennt Treffer über Titel, Attribute, Bildtexte und URL-Slugs und prüft erkannte Jahresangaben toleranter.
- Filmo-Quellenauflösung stabilisiert: CSRF-Token, Session-Cookies, direkte Mint-Ziele sowie HTTP-/HTML-Redirects werden innerhalb der xVAULT-Requestlogik verarbeitet.
- SerienStream und AniWorld gleichen Serien- und Episodentreffer genauer ab; Untertitelvarianten werden nicht mehr als deutsche oder englische Tonspur behandelt und in der Quellenliste nicht mehr als DE/EN gekennzeichnet.
- Abweichende Serien-Staffelungen werden zuverlässiger abgefangen, indem Episodentitel zusätzlich über Kapitelnummern, deutsche/englische Titelvarianten und robuste Wortvergleiche geprüft werden.
- Quellenlisten behalten ihre Scraper-Reihenfolge, entfernen Dubletten stabiler und wenden Hoster-Ausschlüsse erst nach Sprach- und Qualitätslogik an.

## [2026.08.29.2] - 2026-08-29

- Filmpalast-Suche robuster gemacht: xVAULT wertet mehrere Suchseiten aus, erkennt Treffer über Titel, Attribute, Bildtexte und URL-Slugs und prüft erkannte Jahresangaben toleranter.
- Filmo-Quellenauflösung stabilisiert: CSRF-Token, Session-Cookies, direkte Mint-Ziele sowie HTTP-/HTML-Redirects werden innerhalb der xVAULT-Requestlogik verarbeitet.
- SerienStream und AniWorld gleichen Serien- und Episodentreffer genauer ab; Untertitelvarianten werden nicht mehr als deutsche oder englische Tonspur behandelt.
- Abweichende Serien-Staffelungen werden zuverlässiger abgefangen, indem Episodentitel zusätzlich über Kapitelnummern, deutsche/englische Titelvarianten und robuste Wortvergleiche geprüft werden.
- Quellenlisten behalten ihre Scraper-Reihenfolge, entfernen Dubletten stabiler und wenden Hoster-Ausschlüsse erst nach Sprach- und Qualitätslogik an.

## [2026.08.29.1] - 2026-08-29

- BS.to wird im Indexseiten-Menü ausgeblendet und vom Scraper-Lader nicht mehr aktiviert.
- SerienStream.to arbeitet ohne Zugangsdatenpflicht; fehlende Login-Daten brechen die Quellensuche nicht mehr ab.
- Die SerienStream.to-Zugangsdateneingabe wurde aus den Anbieter-Logins ausgeblendet.

## [2026.08.20.2] - 2026-08-20

- TV-Seriensuche robuster gemacht: direkte TMDB-Suchergebnisse werden nicht mehr verworfen, nur weil die deutsche Inhaltsbeschreibung leer ist.
- TMDB-Beschreibungen nutzen nun eine sinnvolle Fallback-Reihenfolge: deutsche Beschreibung, englische Beschreibung, originale TMDB-Übersicht.

## [2026.08.20.1] - 2026-08-20

- ResolveURL-Kompatibilität erweitert: xVAULT erkennt zusätzliche VOE-, Streamix-, Playmate- und FireStream-Ausweichdomains und kann sie lokal über vorhandene Resolver-Mechaniken vorbereiten, wenn die installierte ResolveURL-Version diese Domains noch nicht kennt.
- FireStream-Quellen mit Bindestrich in der Medien-ID werden nicht mehr vorzeitig verworfen.
- KinoGer-Spezialhosts werden gezielt dem passenden Resolver zugeordnet; `kinoger.be` wird als FileLions behandelt und bevorzugt echte HLS-Varianten vor problematischen Werbe-Playlists.
- Der KinoGer-Scraper reicht betroffene Spezialhosts als normale Resolver-Quellen weiter, damit Dialog, Verzeichnis und Autoplay denselben robusteren Auflösungsweg nutzen.
- Das Kodi-Busy-Overlay wird beim Wechsel von der Quellensuche in die Quellenliste gezielt geschlossen, damit die fertige Quellenliste nicht hinter einer weiterdrehenden Ladeanzeige verborgen bleibt.
- Neue Hoster-Ausweichdomains werden in der Quellenanzeige mit stabilen, lesbaren Hoster-Namen dargestellt.

## [2026.08.18.1] - 2026-08-18

- Streamstart robuster gemacht: xVAULT prüft ausgewählte Streams vor dem Playerstart genauer und wechselt bei nicht startenden Quellen automatisch zu passenden Alternativen aus der Quellenliste.
- Playback-Wartebildschirme werden bei Startfehlern oder hängender Wiedergabe sauber geschlossen, damit Kodi nicht dauerhaft im Ladezustand bleibt.
- Rückkehr nach Serien- und Filmwiedergabe auf Android/Fire TV weiter stabilisiert, indem Container-Updates erst nach einem idle Zustand ausgeführt werden.
- SerienStream-/s.to-Anbieterbilder werden nicht mehr als Kodi-Menügrafiken verwendet; xVAULT nutzt stattdessen TMDB-Bilder oder lokale xVAULT-Grafiken.

## [2026.08.17.5] - 2026-08-17

- Playback-Stabilität nach Wiedergabeende verbessert: xVAULT beendet nicht mehr benötigte Quellen- und Resolver-Worker vor dem Playerstart, damit Kodi nach Film- oder Episodenende nicht auf alte Hintergrundthreads warten muss.

## [2026.08.17.4] - 2026-08-17

- Wiedergabeende stabilisiert: xVAULT führt die Rückkehr zur vorherigen Ansicht nicht mehr direkt im Kodi-Player-Callback aus, sondern zeitlich entkoppelt nach dem Player-Abschluss.
- Quellenlisten speichern den Wiedergabe-Kontext nun zusätzlich über einen kurzlebigen Quellen-Kontext, damit manuell ausgewählte Quellen mit den korrekten Film- oder Episodendaten gestartet werden.
- Container-Aktualisierungen nach Serienwiedergabe laufen nur noch über geprüfte xVAULT-Pfade, damit ungültige oder fremde Containerpfade Kodi nicht verlassen lassen.

## [2026.08.17.3] - 2026-08-17

- Nach Stream-Ende oder manuellem Stop wird keine unsichere ParentDir-Navigation mehr ausgeführt. xVAULT kehrt stattdessen über den gespeicherten Containerpfad zur vorherigen Film- oder Folgenliste zurück, damit Kodi plattformübergreifend geöffnet bleibt.

## [2026.08.17.2] - 2026-08-17

- Sync-Registrierung prüft E-Mail-Adressen lokal auf plausibles Format und serverseitig auf eine erreichbare Domain mit DNS-/Mail-Einträgen.
- Kodi-Settings werden nur noch geschrieben, wenn sich der Zielwert wirklich geändert hat; unnötige identische Schreibvorgänge werden übersprungen.
- Auf iOS/tvOS wird nach Stream-Ende keine zusätzliche ParentDir-Navigation mehr ausgeführt, damit Kodi nach Stop oder regulärem Ende nicht versehentlich verlassen wird.

## [2026.08.17.1] - 2026-08-17

- Download-Einstellungen klarer getrennt: interne Downloads und externe Download-Manager werden getrennt bezeichnet, der fehlende Download-Hilfetext wurde ergänzt und Settings-Werte werden frischer aus Kodi gelesen.
- Settings-Aktionen wie Download-Hilfe und Add-on-Einstellungen schließen Direktaufrufe sauber ab, damit Kodi keine unnötigen Pluginfehler protokolliert.
- Favoriten-Synchronisation überträgt Änderungen revisionsbasiert als einzelne neue, geänderte oder gelöschte Favoriten statt bei jedem Abgleich den kompletten Bestand.
- Code of Conduct für Issues, Pull Requests, Diskussionen und Projektkommunikation ergänzt.
- Projektlizenz als GPL-3.0-only ergänzt und Drittanbieter-Hinweise dokumentiert.

## [2026.08.11.2] - 2026-08-11

- Quelltextoptimierung.

## [2026.08.11.1] - 2026-08-11

- Anbieter-Logins werden über xVAULT-eigene Eingabedialoge gespeichert, damit Benutzername und Passwort zuverlässig persistiert werden.
- Anbieter-Zugangsdaten können pro Anbieter direkt gelöscht werden; Reset/Reparatur bewahrt gespeicherte Kontodaten.
- Favoriten-Sync überschreibt lokale Kodi-Favoriten nicht mehr automatisch; abweichende Online-/Lokalstände werden einmalig per Hinweis gemeldet.
- Sync-API speichert Favoriten pro Benutzer nur noch als aktuellen Serverstand statt als unbegrenzte Vollsnapshot-Historie.
- ResolveURL-Folgeabhängigkeit pyqrcode wird beim Start mitgeprüft und bei Bedarf nachinstalliert.
- Ungültige Stream- und Redirect-URLs ohne echte Domain werden vor ResolveURL verworfen.
- Sync-Dateien werden mit eindeutigen temporären Dateinamen geschrieben, damit parallele Sync-Läufe sich nicht gegenseitig stören.
- Sync-API-Endpunkte mit Verbindungsfehlern werden vorübergehend gebremst, damit Hintergrund-Sync nicht dieselben Serverfehler wiederholt.
- VIXSTREAM bereitet bei verschlüsselten HLS-Streams eine lokale Playlist mit lokal abgelegtem AES-Key vor, wenn der Key mit den Stream-Headern erreichbar ist.

## [2026.08.08.7] - 2026-08-08

- Filmo als aktivierbare Filmquelle in die normale Quellensuche eingebunden.
- Filmo-Suche, Filmseiten und Providerchips werden ausgewertet; Deutsch-/Englisch-Hoster werden über den Filmo-Mint-Endpunkt in echte Hoster-Weiterleitungen überführt.

## [2026.08.08.6] - 2026-08-08

- Neuer Hauptmenüpunkt Collections zeigt Filmreihen aus Filmo an, speichert die Übersichten 24 Stunden im Cache und sortiert enthaltene Filme chronologisch.
- Collections werden mit TMDb-Filmreihen abgeglichen, damit Fremdtreffer wie falsche Batman- oder Alien-Zuordnungen aus der Detailansicht herausgefiltert werden.
- Die Collections-Übersicht zeigt nur noch den Reihennamen ohne rohe Anbieter-Filmzahl.
- AniWorld.to als optionaler Serienanbieter mit eigener Aktivierung und optionalen Zugangsdaten vorbereitet.

## [2026.08.05.1] - 2026-08-05

- Abhängigkeitsprüfung für webOS- und Android-Kodi gehärtet: optionale InputStream-Komponenten werden beim Pluginstart nicht mehr automatisch nachinstalliert.
- Kodi-TV-/IPTV-Simple-Integration setzt nicht mehr FFmpeg Direct, InputStream Adaptive oder RTMP voraus und nutzt bei fehlenden Modulen Kodis interne HLS-Wiedergabe.
- Film- und Serienstreams verweisen nur noch dann auf InputStream Adaptive, wenn das Modul auf der Kodi-Plattform wirklich aktiviert ist.
- Supportinformationen zeigen zusätzlich den Status der optionalen InputStream- und PVR-Komponenten.

## [2026.08.04.1] - 2026-08-04

- Neuer TV-Serien-Menuepunkt zeigt Serien, deren Serienstart in Deutschland innerhalb der letzten 30 Tage liegt.
- Trakt-Watchlist und Trakt-Collection fuer Serien werden nur angezeigt, wenn Trakt verbunden ist.
- Serienlisten reagieren robuster auf leere oder unvollstaendige TMDB-Antworten.
- SerienStream-Redirects werden sauberer aufgeloest; unspielbare interne Bridge-URLs werden verworfen.
- Doodstream wird als geschuetzter Hoster markiert und nachrangig behandelt, damit Autoplay auf funktionierende Alternativen ausweichen kann.

## [2026.08.02.2] - 2026-08-02

- Beschädigte xVAULT-settings.xml wird beim Pluginstart erkannt; der Nutzer kann die Datei sichern und zurücksetzen lassen.
- Neuer Reparaturpunkt unter Werkzeuge und Wartung & Support prüft die gespeicherten xVAULT-Einstellungen manuell.

## [2026.08.02.1] - 2026-08-02

- IPTV Simple wird beim xVAULT-Start und nach Updates nicht mehr automatisch installiert oder aktiviert.
- Die Kodi-TV-Integration fragt vor Installation oder Aktivierung von IPTV Simple nach und respektiert bewusst deaktivierte PVR-Clients.
- LiveTV schreibt M3U- und XMLTV-Dateien nur noch neu, wenn sich der Inhalt geändert hat, damit PVR-Clients nicht unnötig neu einlesen.

## [2026.08.01.2] - 2026-08-01

- Erststart robuster gemacht: Fehler in Bootstrap-Nebentasks blockieren den Aufbau des xVAULT-Root-Menues nicht mehr.
- TMDbHelper-Integration repariert die xVAULT-Player-Datei jetzt selbst, legt fehlende Player-Ordner an und prueft den Zielstatus.
- Die stabile TMDbHelper-Player-Datei nutzt einen eigenen Dateinamen, damit parallel installierte Alpha-/Testversionen sie nicht ueberschreiben.
- Supportpakete enthalten nun den TMDbHelper-Status, xVAULT-Player-Dateistatus und relevante TMDbHelper-/xStream-Logzeilen.

## [2026.08.01.1] - 2026-08-01

- LiveTV bietet zusätzlich eine reine M3U/XMLTV-Erstellung an, ohne IPTV Simple automatisch zu installieren, zu aktivieren oder neu zu konfigurieren.

## [2026.07.31.2] - 2026-07-31

- Nutzungsstatistik ist standardmaessig aktiv und bleibt aktiv, solange der Nutzer sie nicht deaktiviert.
- Eine bewusste Deaktivierung in den Einstellungen wird weiterhin respektiert.

## [2026.07.31.1] - 2026-07-31

- Einstellungsmenue neu strukturiert: Allgemein, Wiedergabe, Suche & Metadaten, Quellen & Scraper, Konten & Synchronisation, LiveTV, Downloads & Untertitel, Datenschutz & Statistik, Wartung & Support sowie Erweitert / Entwickler sind klarer getrennt.
- Bestehende Setting-IDs bleiben erhalten, damit vorhandene Nutzerkonfigurationen weiterverwendet werden.

## [2026.07.27.2] - 2026-07-27

- VIXSTREAM prüft HLS-Audiospuren vor der Quellenanzeige und blendet falsch als Deutsch erkannte Vixcloud-Treffer aus, wenn Deutsch nur als Untertitel vorhanden ist.
- Alte zwischengespeicherte Quellenlisten werden für diese Sprachprüfung automatisch ignoriert.

## [2026.07.27.1] - 2026-07-27

- Handbuch als GitHub-Pages-Wissensdatenbank erweitert: Menüs, Suche, Quellen, Wiedergabe, Sync, Trakt, LiveTV, Downloads, Werkzeuge, Einstellungen und Fehlerhilfe ausführlicher beschrieben.
- Sichtbare GitHub-Pages-Texte und deutsch benannte Link-Events mit korrekten Umlauten vereinheitlicht.
- Abhängigkeitsprüfung für direkte ZIP-Installationen stabilisiert: xVAULT installiert und aktiviert benötigte Laufzeitmodule nach dem ersten Start selbst.
- Kodi-TV-Integration für LiveTV ergänzt: xVAULT erzeugt M3U- und XMLTV-Dateien und konfiguriert IPTV Simple automatisch, wenn das PVR-Modul verfügbar ist.
- Handbuch um eine ausführliche Erststart-Anleitung für IPTV Simple erweitert.

## [2026.07.26.1] - 2026-07-26

- Weitere Quelltextoptimierung.

## [2026.07.25.3] - 2026-07-25

- LiveTV und LiveTV lite trennen TV-Favoriten klar von Kodis eigenen Favoriten; LiveTV lite besitzt jetzt einen eigenen Favoritenordner.

## [2026.07.25.2] - 2026-07-25

- Filme und Episoden gelten erst als gesehen, wenn höchstens noch zehn Minuten Restlaufzeit übrig sind oder die Wiedergabe regulär endet.
- Angefangene Filme und Episoden bleiben ungesehen, zeigen in Listen ein Uhrsymbol und die Fortsetzen-Position hinter dem Titel.
- Fortsetzen-Lesezeichen werden bei fertig gesehenen Titeln entfernt und bei laufenden Titeln beibehalten.

## [2026.07.25.1] - 2026-07-25

- Quellensuche für Filme und Serien beschleunigt: Quellenlisten werden persistent im Kodi-Profil zwischengespeichert, erfolgreiche Serienanbieter werden bevorzugt und temporär fehlerhafte Indexseiten kurzzeitig übersprungen.
- Autoplay bereitet mehrere Quellen parallel vor, behält aber die bestehende Qualitäts-, Sprach- und Providerreihenfolge bei.
- Die parallele Scraper-Ausführung passt sich besser an Windows, Linux und Android an.

## [2026.07.23.3] - 2026-07-23

- Quelltextoptimierung.

## [2026.07.23.2] - 2026-07-23

- Quelltextoptimierung.

## [2026.07.23.1] - 2026-07-23

- Quelltextoptimierung.

## [2026.07.19.1] - 2026-07-19

- Vixstream-Quellen über Vixcloud behalten die benötigten Manifest-Header jetzt auch im Kodi-Abspielpfad, damit Kodi die HLS-Playlist nicht mehr mit HTTP 403 ablehnt.

## [2026.07.18.3] - 2026-07-18

- weitere Quelltextverbesserung.

## [2026.07.18.2] - 2026-07-18

- weitere Quelltextverbesserung.

## [2026.07.17.9] - 2026-07-17

- Die Standard-Aktion nutzt in den Kodi-Einstellungen kein Kodi-Enum/Labelenum-Dropdown mehr, sondern einen xVAULT-eigenen Auswahl-Dialog und speichert den Wert in einer eigenen Profildatei.
- Vorhandene Werte aus `hosts.mode.v3`, `hosts.mode.v2`, `hosts.mode` und `default.action` werden weiterhin einmalig übernommen, danach können alte Kodi-Defaultwerte den Wechsel nicht mehr zurückschreiben.
- Die Kodi-Settings-Action ruft den xVAULT-Auswahldialog mit gequoteter Plugin-URL auf, damit der Wechsel auch aus Kodis Einstellungsdialog zuverlässig ausgeführt wird.
- Der Fire-TV/Kodi-Test prüft jetzt die xVAULT-Profildatei, den v2/v3-Updatepfad und den Wechsel zurück auf `Autoplay` nach gesetztem Migrationsmarker.

## [2026.07.17.8] - 2026-07-17

- Die Standard-Aktion nutzt in laufendem Kodi wieder den Live-Wert aus der Add-on-API, damit ein Wechsel zwischen `Dialog`, `Verzeichnis` und `Autoplay` sofort uebernommen wird.
- Die Einstellung nutzt eine neue Kodi-Label-Enum-ID mit `Dialog`/`Verzeichnis`/`Autoplay`; alte numerische `hosts.mode`/`default.action`-Werte bleiben als Legacy-Quelle erhalten und werden beim Start migriert.
- Der Fire-TV/Kodi-Test prueft den Standard-Aktionswechsel jetzt explizit gegen stale/default-markierte Profil-Dateien und alte `default.action`-Werte.

## [2026.07.17.7] - 2026-07-17

- Die Standard-Aktion `Dialog`/`Verzeichnis`/`Autoplay` liest wieder den tatsaechlich gespeicherten Profilwert und faellt nicht mehr durch den Kodi-Default auf `Autoplay` zurueck.
- Vorhandene alte Standard-Aktionswerte werden nach `hosts.mode` migriert; die Erstinstallation ueberschreibt vorhandene Profilwerte nicht mehr mit `Autoplay`.
- Provider-Checks auf Fire TV/Android speichern bei aktivem DNS over HTTPS fehlgeschlagene direkte Service-Checks nicht mehr als harte Deaktivierung, damit DoH-faehige Indexseiten aktiv bleiben.

## [2026.07.17.6] - 2026-07-17

- Add-on-Laufzeitcode auf den finalen Stand `2026.07.17.2` zurueckgesetzt und als neue Version veroeffentlicht.
- Diese Version ersetzt die spaeteren Aenderungen aus `2026.07.17.3` bis `2026.07.17.5`, um den stabileren Stand fuer Fire-TV-Tests wieder bereitzustellen.

## [2026.07.17.5] - 2026-07-17

- Staffellisten grosser Serien wie Murdoch Mysteries werden auf Fire TV/Android schlanker aufgebaut, damit Kodi beim Scrollen nicht durch schwere TV-Show-InfoTags, Cast-Bilder oder leere Streamdetails belastet wird.
- Staffel-Metadaten werden nur noch begrenzt parallel geladen und nach der Gesehen-Status-Pruefung ohne Episodenlisten im Staffelcache gehalten; die Staffelliste nutzt einen allgemeinen Videocontent statt `tvshows`.

## [2026.07.17.3] - 2026-07-17

- Kodi-Wrapper-Objekte wie Dialoge, Fenster, Player, Playlists und Addon-Handles werden nicht mehr als langlebige Modul-Globals gehalten, damit CPythonInvoker-Cleanup-Warnungen nach xVAULT-Aufrufen vermieden werden.
- Progress-Dialoge werden verwaltet freigegeben und beim Add-on-Ende bereinigt; Serienqueue nutzt lokale Player-/Playlist-Objekte fuer die Kodi-Uebergabe.
- Der Kodi-Service ist von `control.py`/`xbmcaddon` entkoppelt und liest Provider-Konstanten direkt aus den Dateien, damit Service-Starts ohne CPythonInvoker-Addon-Klassenreste enden.

## [2026.07.17.2] - 2026-07-17

- Supportfunktion fuer redigierte Diagnosepakete hinzugefuegt: Kodi-/Addon-Kontext, relevante Abhaengigkeiten, redigierte Einstellungen, xVAULT-bezogene Logzeilen sowie Dateilisten werden automatisch gesammelt und als UUID-ZIP gepackt.
- Supportpakete werden erst nach Nutzerbestaetigung zu `filebin.net` hochgeladen, erhalten eine kurze Service-ID ueber `da.gd` und das lokale ZIP wird nach dem Upload geloescht.
- Sync-API um Telemetry-Tabellen und einen unauthentifizierten, datensparsam gefilterten Telemetry-Endpunkt erweitert; Installations- und Sitzungs-IDs werden serverseitig gehasht.

## [2026.07.17.1] - 2026-07-17

- Scraper erhalten die aktuelle ResolveURL-Hosterliste, damit Quellen von FHDFilme, HDfilme, Megakino, StreamCloud, TopStreamFilm und aehnlichen Anbietern nicht mehr vorzeitig ausgefiltert werden.
- Die Standard-Aktion `Verzeichnis` liefert Quellenlisten auch bei RPC-, Favoriten- und externen Aufrufen wieder als Kodi-Verzeichnis statt in den Dialog zurueckzufallen.
- VIXSTREAM-Playlist-Streams ohne `.m3u8`-Endung werden als HLS erkannt und mit gemeinsamen InputStream-Adaptive-Headern abgespielt, damit Manifest, Segmente und AES-Schluessel erreichbar bleiben.

## [2026.07.14.3] - 2026-07-14

- xVAULT-Synchronisation nutzt den neuen API-Host `xvault-sql.ddnss.de` und den neuen Datenbankspace fuer Favoriten und Binge-/Wiedergabestaende.
- Sync-API auf dem neuen Space bereitgestellt; Status, Registrierung, Favoriten-/Binge-Sync und Pull wurden gegen die neue Datenbank getestet.
- Sync-Client verwendet fuer den neuen Host zuerst den erreichbaren HTTP-Endpunkt, damit fehlendes HTTPS nicht vor jedem Sync zu Wartezeiten fuehrt.

## [2026.07.14.2] - 2026-07-14

- Lokale Pickle-Speicher schreiben Daten jetzt per atomischem Dateiersatz mit kurzem Retry bei Windows-Dateisperren, damit abgebrochene Schreibvorgaenge bei vollem Speicher oder OneDrive-Locks die bestehende Datei nicht beschaedigen.
- Autoplay und Streamauswahl brechen haengende Resolver- oder Player-Starts jetzt mit Timeout ab, versuchen bei Autoplay weitere Quellen und beenden den Wiedergabe-Waechter auch dann, wenn Kodi keinen Stop-Callback liefert.
- Zuletzt gefundene Quellenlisten fuer Filme und Serien werden kurz zwischengespeichert, damit ein Quellenwechsel nicht erneut alle Indexseiten abfragen muss.
- DNS over HTTPS nutzt eine neue Einstellungs-ID und ist dadurch auch bei bestehenden Profilen standardmaessig aktiv, bleibt danach aber ueber die allgemeinen Einstellungen abschaltbar.
- Die Standard-Aktion wird beim Start von Filmen und Folgen frisch aus Kodis aktuellem Add-on-Setting gelesen und nutzt die Profil-Datei nur als Rueckfall, damit Aenderungen aus dem Kodi-Settingsdialog sofort fuer die naechste Wiedergabe gelten.
- Die Standard-Aktion nutzt wieder Kodis native Enum-Speicherung und migriert alte Textwerte bei jedem Plugin-Aufruf, damit Aenderungen aus Add-on-Settings in aktiven Favoriten- und Folgenlisten wirklich gespeichert werden.

## [2026.07.14.1] - 2026-07-14

- Trakt-Anmeldung nutzt jetzt Device-Code-OAuth: xVAULT zeigt einen Geraetecode an, der unter trakt.tv/activate freigegeben wird.
- Trakt-Zugangsdaten werden robust im xVAULT-Profil gespeichert; Token-Refresh bleibt auch dann stabil, wenn Kodi Settings leere Werte zurueckliefern.
- Trakt-Status, Watchlist, Collection, Gesehen-Import, Alias-Suche, Token-Refresh sowie die Schreib-Payloads fuer History, Scrobbling und Bewertungen wurden lokal und in Kodi geprueft.

## [2026.07.06.1] - 2026-07-06

- Filmpalast-Suchpfade werden nicht mehr doppelt kodiert, damit Titel mit Leerzeichen und Umlauten wieder Treffer liefern.
- Filmpalast nutzt die bestehende RequestHandler-Logik mit unveraendert kodierten URLs und wertet VOE-HD-Links aus der aktuellen Streamstruktur wieder aus.

## [2026.07.05.5] - 2026-07-05

- LiveTV lite bleibt auch bei temporaer nicht erreichbarer 2ix2-API nutzbar und liest dann Nydus als Ersatzquelle.
- Nydus-Sender werden nach Deutsche TV, Österreichische TV und Schweizer TV einsortiert; echte HLS-Streams werden beim Start aus dem Nydus-Player dynamisch aufgeloest.
- Browser-only- oder Cloudflare-Embed-Ziele aus Nydus werden nicht als defekter Kodi-Stream gestartet, sondern mit Hinweis abgefangen.

## [2026.07.05.4] - 2026-07-05

- Zuletzt gefundene Quellenlisten fuer Filme und Serien werden fuer die aktuelle Kodi-Sitzung kurz zwischengespeichert, damit ein erneuter Quellenwechsel nicht sofort wieder alle Indexseiten abfragt.
- Der Quellen-Cache ist auf wenige Eintraege und 15 Minuten begrenzt und beruecksichtigt Titel, Folge, Sprache, Qualitaet, Sortierung, Limit und aktivierte Provider.
- Hoster-Links werden weiterhin frisch aufgeloest und getestet; der Cache speichert nur die bereits gesammelte Quellenliste.
- Der Wiedergabe-Waechter prueft den Fortschritt erst, wenn Kodi eine gueltige Gesamtlaufzeit meldet.
- Das GitHub-Pages-Downloadarchiv wird auf die aktuelle Version plus zwei Vorversionen begrenzt, damit Deployments stabil kleiner bleiben.

## [2026.07.05.3] - 2026-07-05

- Serienwiedergaben brechen nicht mehr vor dem Kodi-Player-Start ab, wenn die Metadaten nur `imdb_id` statt `imdbnumber` enthalten.
- Player-InfoLabels werden robuster aus vorhandenen Metadaten aufgebaut, damit Favoriten, alte Listen und Android/Kodi-Varianten keine fehlenden Pflichtfelder erzwingen.
- Startfehler im Player werden jetzt im Kodi-Log als Playback-Startfehler protokolliert, statt still verschluckt zu werden.
- VOE-Quellen werden bei Bedarf direkt in xVAULT auf einen abspielbaren MP4/HLS-Link aufgeloest, auch wenn ResolveURL die aktuelle VOE-Ausweichdomain noch nicht kennt.
- Hoster-Seiten, die ResolveURL nicht zu einem echten Direktstream aufloesen kann, werden nicht mehr an Kodi als Video uebergeben.
- Lokale Cookie-Laufzeitdaten werden beim Release-Build nicht mehr in das Add-on-ZIP aufgenommen.
- Das GitHub-Pages-Downloadarchiv wird auf die aktuelle Version plus die letzten 10 Vorversionen begrenzt, damit die Repo-Page zuverlässig deployed.

## [2026.07.05.2] - 2026-07-05

- SerienStream nutzt als feste Domain `serienstream.to`.
- Alte lokal gespeicherte SerienStream-Domainwerte werden beim Providercheck und beim Scraperstart automatisch auf `serienstream.to` migriert.
- Der SerienStream-DoH-Fallback wurde auf die neue Domain und die passende aktuelle Fallback-IP umgestellt.
- Bei Serien mit gleichem Veröffentlichungsdatum mehrerer Folgen hat der Episodentitel jetzt Vorrang; Datums-Fallbacks werden nur noch genutzt, wenn sie eindeutig sind.

## [2026.07.05.1] - 2026-07-05

- SerienStream prueft bei Serienfolgen mit abweichender Anbieter-Staffelzaehlung den Episodentitel und die Erstausstrahlung, statt nur die direkte SxxExx-Nummer blind zu uebernehmen.
- Folgen wie `Chilling Adventures of Sabrina` S1E12 werden dadurch auf die passende Anbieter-Staffel und Anbieter-Folge gemappt, wenn TMDB/xVAULT und Anbieter die Staffeln unterschiedlich schneiden.
- Direkt gefundene Anbieterfolgen werden bei vorhandenem Episodentitel validiert, damit Quellen nicht auf eine falsche Folge zeigen.

## [2026.07.04.7] - 2026-07-04

- `Jetzt synchronisieren` bricht nicht mehr mit PluginError ab, wenn lokale Bookmark-Daten doppelte oder beschädigte Fortsetzen-Einträge enthalten.
- Der Bookmark-Speicher bereinigt doppelte Einträge beim Speichern und Entfernen und findet Fortsetzen-Einträge auch dann wieder, wenn sie nicht an erster Stelle stehen.
- Die manuelle Synchronisation gleicht den Login-Zustand vor dem Start ab und meldet unerwartete lokale Sync-Fehler sauber statt mit Python-Traceback.

## [2026.07.04.6] - 2026-07-04

- Die Einstellung `Standard-Aktion` verwendet im Kodi-Settingsdialog stabile Textwerte statt anfaelliger numerischer Enum-Werte.
- Alte Profile mit `0`, `1` oder `2` werden weiter verstanden und beim Start auf `Dialog`, `Verzeichnis` oder `Autoplay` migriert.
- `Dialog` bleibt dadurch auch dann gespeichert, wenn die Add-on-Einstellungen aus einer aktiven Folgen- oder Quellenliste heraus geoeffnet werden.

## [2026.07.04.5] - 2026-07-04

- Film- und Serienstarts verwenden die aktuelle Einstellung `Standard-Aktion` wieder als fuehrende Auswahl.
- Alte Favoriten oder externe Wiedergabe-Links mit gespeichertem Autoplay-Wert koennen `Dialog` oder `Verzeichnis` nicht mehr ueberstimmen.
- Neue externe Wiedergabe-Links speichern die Standard-Aktion nicht mehr fest in den Medien-Metadaten.

## [2026.07.04.4] - 2026-07-04

- Die xVAULT-Synchronisation verwendet die lokale Auth-Datei jetzt als fuehrende Login-Quelle, wenn Kodi-Settings und Auth-Datei auseinanderlaufen.
- Veraltete Sync-API-Keys in den Kodi-Settings werden automatisch mit der Auth-Datei abgeglichen.
- Server-Backups von Favoriten koennen dadurch wiederhergestellt werden, ohne faelschlich mit `Nicht angemeldet` abgewiesen zu werden.
- Der Sync-API-Client versucht bei `UNAUTHORIZED` einen weiteren gespeicherten Key, falls Kodi noch einen abweichenden Key in den Settings haelt.

## [2026.07.04.3] - 2026-07-04

- Neuer Einstellungsbereich `Indexseiten 3 (DE)` fuer CINE.TO, FILMFANS, NOX, SERIENFANS und STREAMCLOUD.FORUM.
- Neue lokale Scraper fuer CINE.TO, FILMFANS, NOX, SERIENFANS und STREAMCLOUD.FORUM wurden eingebunden.
- STREAMCLOUD.FORUM kann Filme und Serien ueber die Such- und Playerstruktur auswerten und blendet interne Hilfslinks ohne abspielbaren Medienbezug aus.
- Der bisherige Einstellungsbereich `Indexseiten (DE)` heisst nun `Indexseiten 1 (DE)`.
- Movie4k wurde auf die aktuelle API-Struktur ueber `movie4k.sx` umgestellt; alte gespeicherte Movie4k-Domains werden beim Providercheck automatisch migriert.
- Die DoH-Logik wurde fuer die aktiven Indexseiten vereinheitlicht, sodass Seitenabrufe bei aktivierter Option ueber den xVAULT-RequestHandler mit Cloudflare-DoH laufen.
- BS.to und SerienStream nutzen direkte Session-Requests nur noch als Rueckfall, wenn DNS over HTTPS deaktiviert ist.

## [2026.07.04.2] - 2026-07-04

- DNS over HTTPS kann in den allgemeinen Einstellungen aktiviert oder deaktiviert werden.
- xVAULT nutzt bei aktivierter Option Cloudflare DNS over HTTPS fuer HTTP-Anfragen, ohne die urspruengliche Domain im Request zu ersetzen.
- SerienStream/serienstream.to nutzt ebenfalls den neuen DoH-Weg; die bekannte feste SerienStream-IP wird nur noch als Rueckfall verwendet, wenn Cloudflare-DoH keine nutzbare Verbindung liefert.
- Der Provider-Domaincheck beim Kodi-Start prueft bei aktivem DoH blockierte oder fehlgeschlagene Domains ein zweites Mal ueber den xVAULT-RequestHandler, damit Quellen nicht vorzeitig deaktiviert werden.

## [2026.07.04.1] - 2026-07-04

- Serien pruefen nun auch TMDB-Staffel 0 und zeigen vorhandene Specials oder Pilotfilme als eigenen Eintrag in der Staffelliste an.
- Specials werden in der Episodenliste als `Special 01` statt als `0x01` dargestellt.
- Staffel-0-Folgen bleiben beim Abspielen echte Serienfolgen und werden nicht mehr als Filme an die Scraper uebergeben.
- SerienStream, BS.to und Vixstream koennen Staffel-0-Folgen jetzt gezielt als Serien-Specials behandeln.
- Fehlende Ausstrahlungsdaten bei Staffeln oder Folgen blenden Eintraege nicht mehr versehentlich aus.

## [2026.07.03.4] - 2026-07-03

- SerienStream findet Sonderfolgen nun ueber Staffel 0, wenn die normale Serienfolge auf serienstream.to nicht vorhanden ist und der Episodentitel zur Special-Folge passt.
- Episodentitel und Episoden-Erstausstrahlung werden an die Quellen-Scraper weitergereicht, damit Anbieter-Sonderfaelle gezielter erkannt werden koennen.
- Vixstream speichert keine kurzlebigen Embed-Links mehr in der Quellenliste, sondern loest sie frisch beim Abspielen auf.
- Filmpalast akzeptiert bei Serien nur noch Treffer mit passender SxxEyy-Kennung und nimmt S01E10 nicht mehr als Ersatz fuer S01E11.

## [2026.07.03.3] - 2026-07-03

- Nach Film- oder Episodenende konkurrieren automatischer Listenrefresh, Serien-Positionslogik und Positionswiederherstellung nicht mehr miteinander.
- Serienlisten mit aktivierter Option `Status - Bei Serien die erste ungesehene Folge auswählen` setzen die Auswahl nun selbst; der Player stellt in diesem Fall nicht zusaetzlich die alte Episode wieder her.
- Der doppelte Listenreload bei Serien wurde entfernt, damit Kodi nach Playback-Ende nicht zweimal hintereinander die Folgenliste neu aufbaut.
- Handbuch um BS.to-Hinweise, Erstinstallationsvorgaben, Filmpalast-Verhalten sowie Konto-, Kennwort- und Synchronisationsaktionen ergaenzt.

## [2026.07.03.2] - 2026-07-03

- LiveTV-Senderlisten bieten eine Funktion, mit der alle aktuell sichtbaren Sender auf erreichbare Streams geprueft werden koennen.
- Vor Start der LiveTV-Senderpruefung warnt xVAULT vor einer moeglichen Laufzeit von bis zu 30 Minuten und weist darauf hin, dass der Vorgang fuer schwache Systeme nicht empfohlen wird.
- Nach Abschluss der LiveTV-Senderpruefung zeigt xVAULT in einem Ergebnisdialog an, wie viele Sender geprueft wurden, wie viele funktionieren und wie viele temporaer gesperrt wurden.
- Nicht erreichbare LiveTV-Sender werden nach der Pruefung temporaer bis zum naechsten xVAULT-Hauptstart ausgeblendet.
- Die LiveTV-Senderpruefung zeigt waehrend des Laufs Status und Fortschritt an und kann ueber den Kodi-Fortschrittsdialog abgebrochen werden.
- GitHub-Pages-Unterseite `handbuch/` als umfassende xVAULT-Wissensdatenbank ergaenzt.
- Startseite der GitHub Page verlinkt das neue Handbuch mit Umami-Event.
- README-Hinweise zu Handbuch und Umami-Einbindung aktualisiert.

## [2026.07.03.1] - 2026-07-03

- Vorbereitete LiveTV-Senderlisten-Pruefung mit Fortschrittsdialog, Warnhinweis und temporaerer Ausblendung nicht erreichbarer Sender.

## [2026.07.02.4] - 2026-07-02

- Neuer Hauptmenuepunkt `LiveTV lite` direkt nach `LiveTV` ergaenzt.
- LiveTV lite liest Deutsche TV, Österreichische TV und Schweizer TV aus der 2ix2-WordPress-API, extrahiert die JWPlayer-HLS-Streams und spielt sie mit der bestehenden xVAULT-HLS-Konfiguration ab.
- Nicht erreichbare 2ix2-HLS-Manifeste werden vor dem Kodi-Start abgefangen, damit tote Quellen keinen Playback-Fehler ausloesen.

## [2026.07.02.3] - 2026-07-02

- LiveTV bestaetigt HLS-Kandidaten vor der Kodi-Uebergabe in zwei weiteren kurzen Pruefrunden, damit flappende Sender mit wechselnden HTTP-500-Segmenten nicht in einem haengenden Player landen.
- Leere oder nicht auswertbare HLS-Manifeste werden jetzt explizit blockiert, statt als scheinbar brauchbarer Stream durchzurutschen.

## [2026.07.02.2] - 2026-07-02

- LiveTV startet HLS-Sender nur noch, wenn das neueste Segment erreichbar ist; defekte Live-Rand-Segmente fuehren nun zum Ersatzstream statt zum Kodi-Playback-Fehler.
- Signierte HLS-Manifest-URLs werden ohne Kodi-MIME-Query gestartet, damit Anbieter die URL nicht wegen zusaetzlicher Parameter ablehnen.

## [2026.07.02.1] - 2026-07-02

- LiveTV prueft vor dem Start mehrere aktuelle HLS-Segmente statt nur das letzte Segment der Playlist.
- Fehlerhafte Range-Requests werden mit einem normalen Segmentabruf gegengeprueft, damit brauchbare Streams nicht faelschlich blockiert werden.
- Bei instabilen Sendern nutzt xVAULT automatisch eng passende Ersatzstreams wie HD+ oder Backup-Varianten, ohne auf fremde Sender zu wechseln.

## [2026.06.30.9] - 2026-06-30

- Filmpalast erkennt die aktuelle Suchergebnis- und Streamlink-Struktur wieder.
- Filmpalast nutzt fuer Such- und Detailseiten eine eigene HTTPS-Anfrage, damit `%20`-Suchpfade in Kodi nicht doppelt kodiert werden.
- Filmpalast-Quellen werden nicht mehr vorzeitig durch ResolveURL gefiltert, damit gueltige Hoster in der Quellenliste sichtbar bleiben.
- Parser- und Kodi-RPC-Test gegen Over Your Dead Body (2026), The Greatest Showman und Shrek 2 - Der tollkuehne Held kehrt zurueck erfolgreich durchgefuehrt.

## [2026.06.30.8] - 2026-06-30

- Frische Erstinstallationen setzen einmalig die Streamsprache auf Deutsch und die Standard-Aktion auf Autoplay.
- Bestehende Profile und spaetere Updates behalten ihre gewaehlten Wiedergabe-Einstellungen; die Erstinstallationsvorgabe wird dort nicht erneut erzwungen.

## [2026.06.30.7] - 2026-06-30

- LiveTV ordnet FC-Bayern-Sender jetzt der Kategorie Sport statt Regional zu.
- LiveTV berechnet Kategorien auch beim Laden eines vorhandenen Senderlisten-Caches neu, damit Korrekturen ohne manuellen Refresh greifen.

## [2026.06.30.6] - 2026-06-30

- BS.to zeigt nur noch Quellen an, die ohne reCAPTCHA-Anforderung erkannt werden.
- CAPTCHA-geschuetzte BS.to-Quellen werden vor der Quellenliste ausgefiltert und nicht automatisiert umgangen.
- Der optionale BS.to-Login bleibt freiwillig; ohne Zugangsdaten wird weiterhin nach frei verfuegbaren Quellen gesucht.

## [2026.06.30.5] - 2026-06-30

- Optionaler Serien-Scraper fuer BS.to im xVAULT-Provider-System ergaenzt.
- Serienliste, Staffel-/Episodenlinks, Deutsch/Englisch/Deutsch-Sub-Sprachen und Hoster werden aus der aktuellen BS.to-Seitenstruktur gelesen.
- Optionaler BS.to-Login in den Konten-Einstellungen ergaenzt; CAPTCHA-geschuetzte Hoster werden markiert und nicht automatisiert umgangen.

## [2026.06.30.4] - 2026-06-30

- Kinox erkennt die neue Suchseiten-Struktur und uebernimmt Deutsch, Englisch sowie Deutsch/Englisch als echte Stream-Sprachen.
- Kinokiste, KKiste und Movie2k verwenden browsernahe API-Header, robuste Watch-URL-Fallbacks und uebernehmen die Sprache aus der Watch-Antwort.
- VixStream reicht die bevorzugte Sprache bis in Embed- und Playlist-URL weiter; Huhu ist als mehrsprachiger Scraper markiert.
- Movie2k2 verhindert breite Fallback-Falschtreffer wie Resident Alien zu Resident Evil.
- Ignorierte RequestHandler-Fehler erzeugen keine Kodi-Error-Logs mehr; SerienStream wertet Fehler-Sentinel beim Login nicht mehr als erfolgreichen Login.
- Die neue Projektregel verlangt nach Plugin-Aenderungen einen Kodi-Test per JSON-RPC.

## [2026.06.30.3] - 2026-06-30

- SerienStream liest jetzt alle Sprachvarianten einer Episode ein, statt nur deutsche Links zu uebernehmen.
- Bei Resident Alien S01E01 werden bei Sprache `Alle` nun deutsche, englische und Ger-Sub-Quellen angezeigt.
- Die zentrale Sprachzuordnung priorisiert explizite Scraper-Sprachangaben vor Zusatzinfos, damit `Ger-Sub` nicht faelschlich als `MULTI` markiert wird.
- Fix lokal in Kodi 21.3 per JSON-RPC gegen Resident Alien S01E01 getestet.

## [2026.06.30.2] - 2026-06-30

- Autoplay wird fuer Filme und Serien automatisch verhindert, wenn die bevorzugte Stream-Sprache auf `Alle` steht.
- Bei Sprache `Alle` fragt xVAULT einmal nach `Dialog` oder `Verzeichnis` und speichert diese Auswahl als neue Standard-Aktion.
- Autoplay bleibt fuer `Deutsch`, `Englisch` und `Mehrsprachig` weiterhin nutzbar.

## [2026.06.30.1] - 2026-06-30

- Film- und Serienquellen koennen jetzt nach bevorzugter Stream-Sprache sortiert oder strikt gefiltert werden.
- Wiedergabe-Einstellungen um bevorzugte Stream-Sprache, Sprachfilter-Modus, unbekannte Sprache und Mehrsprachig-erlauben Optionen ergaenzt.
- Streamlisten zeigen die erkannte Sprache mit `DE`, `EN`, `MULTI` oder `?` direkt in der Quellenzeile an; LiveTV bleibt unveraendert deutsch.

## [2026.06.29.8] - 2026-06-29

- LiveTV-HLS startet jetzt plattformneutral ueber eine neue Wiedergabe-Engine-Auswahl: automatisch, Kodi intern, FFmpeg Direct oder InputStream Adaptive.
- Der automatische Modus bevorzugt FFmpeg Direct, wenn es auf der Kodi-Plattform installiert und aktiviert ist, und faellt sonst auf Kodis interne HLS-Wiedergabe zurueck.
- xVAULT prueft vor dem Start eines HLS-LiveTV-Streams Manifest und aktuelles Segment und loest defekte oder nicht erreichbare Streams einmal neu auf, damit Kodi nicht in einen nativen Crashpfad laeuft.

## [2026.06.29.7] - 2026-06-29

- LiveTV-Einstellungen um eine Puffergroesse in MB ergaenzt; 0 MB laesst den Kodi-Standard unveraendert.
- Beim Start eines LiveTV-Streams setzt xVAULT die Kodi-Dateicachegroesse auf den gewaehlten Wert und aktiviert Netzwerkstream-Pufferung.

## [2026.06.29.6] - 2026-06-29

- LiveTV-Senderlisten zeigen im Infofeld des markierten Senders jetzt `Aktuell` und `Gleich` aus dem EPG.
- Senderlogos werden als Poster/Thumb/Icon gesetzt, damit im Infofenster links oben das passende Senderlogo erscheint.
- Fehlende Senderlogos werden ueber lokale Alias-Zuordnung und einen gecachten Logo-Fallback ergaenzt.

## [2026.06.29.5] - 2026-06-29

- LiveTV zeigt vor dem Streamstart die aktuell laufende Sendung aus einem lokalen XMLTV-EPG-Cache an.
- EPG-Daten werden mit deutschem Kanal-Mapping lokal zwischengespeichert und auf LiveTV-Sendernamen wie RTL 2, 3sat, 13th Street oder Das Erste abgeglichen.
- LiveTV-Einstellungen um EPG an/aus, EPG-Dialog und EPG-Cachezeit ergaenzt.

## [2026.06.29.4] - 2026-06-29

- LiveTV-Refresh beendet den Kodi-Directory-Aufruf jetzt sauber, damit beim Aktualisieren der Senderliste kein `GetDirectory`-Fehler im Kodi-Log entsteht.
- Live-Test in Kodi 21.3 mit lokaler Installation durchgefuehrt: Senderliste geladen und ein HLS-Sender erfolgreich gestartet.

## [2026.06.29.3] - 2026-06-29

- LiveTV als eigenstaendiges xVAULT-Modul neu integriert.
- Deutsche Sender werden ueber `huhu.to` geladen, lokal gecacht, kategorisiert und erst beim Abspielen aufgeloest.
- LiveTV-Menue mit Kategorien, Suche, Favoriten, Refresh-Aktion und eigenen Einstellungen ergaenzt.
- Historische Texte und GitHub-Page-Hinweise neutralisiert, damit keine alten Quellnamen mehr in den veroeffentlichten Dateien auftauchen.

## [2026.06.29.2] - 2026-06-29

- Einstellung `Automatische Updates aktivieren` im Bereich Allgemein ergaenzt; Standard ist aktiviert.
- Interner Update-Check und automatisches Repository-Bootstrap respektieren die neue Einstellung.
- README, Changelog, Add-on-Metadaten und GitHub Page auf Version `2026.06.29.2` aktualisiert.

## [2026.06.29.1] - 2026-06-29

- Alter LiveTV-/Livestream-Bereich vollstaendig aus Menue, Routing, Einstellungen, Daten und Repository-Playlisten entfernt.
- Eingebettete Altmodule und zugehoerige Senderdaten entfernt.
- README, DEPENDENCIES.md, Add-on-Metadaten und GitHub Page auf Filme/Serien abgeglichen.
- Umami Analytics auf allen GitHub-Pages-HTML-Seiten mit Do-Not-Track, ausgeschlossenen URL-Suchparametern und Link-Events ergaenzt.
- GitHub-Page-Bereich `Neu in` wird beim Build automatisch aus `CHANGELOG.txt` aktualisiert.

## [2026.06.28.10] - 2026-06-28

- Umami-Tracking-Script im Head der GitHub Page ergaenzt.
- Umami-Pixel auf der GitHub Page ergaenzt.
- Episodenstatus wird nach natuerlichem Playback-Ende oder Stop ab 90 Prozent sofort als gesehen gespeichert.
- Folgenlisten werden nach dem Playback ueber den gespeicherten Staffel-Container gezielt neu geladen.

## [2026.06.28.9] - 2026-06-28

- Einstellungsuebersicht aus README.md entfernt; README-Versioncheck entsprechend angepasst.
- Staffel-/Serien-Gesehenstatus wird nach Episoden-Playback sofort aktualisiert und Repository-ZIPs wurden neu gebaut.

## [2026.06.28.8] - 2026-06-28

- GitHub Issue Forms fuer Fehler und Verbesserungsvorschlaege ergaenzt.
- README-Dokumentation auf die aktuelle Plugin-Version `2026.06.28.8` und die Einstellungen aus `resources/settings.xml` abgeglichen.
- Schutzmassnahmen ergaenzt, damit README bei Versions- und Einstellungsaenderungen aktualisiert wird.
- CONTRIBUTING-Hinweise fuer Issues, README-Pflege und GitHub-Page-Schutz ergaenzt.
