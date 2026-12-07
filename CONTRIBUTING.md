# Mitwirken

Vielen Dank fuer deine Unterstuetzung.

## Verhaltenskodex

Für alle Beiträge, Issues, Pull Requests und Diskussionen gilt der [`Code of Conduct`](CODE_OF_CONDUCT.md).

## Fehler melden

Bitte nutze GitHub Issues und die Vorlage **Fehler melden**.

Gute Meldungen enthalten:

- eine klare Beschreibung
- Schritte zum Nachstellen
- erwartetes Verhalten
- tatsaechliches Verhalten
- Screenshots oder Logs, falls vorhanden
- Angaben zur xVAULT-Version und Umgebung

## Verbesserungen vorschlagen

Bitte nutze GitHub Issues und die Vorlage **Verbesserung vorschlagen**.

Beschreibe moeglichst konkret:

- was verbessert oder neu eingebaut werden soll
- welches Problem damit geloest wird
- welche Einstellungen oder Bereiche betroffen sind

## Lizenz von Beiträgen

Mit dem Einreichen eines Beitrags bestätigst du, dass dein Beitrag unter der Projektlizenz `GPL-3.0-only` veröffentlicht werden darf.

Wenn du Code aus anderen Projekten übernimmst oder darauf aufbaust, müssen die jeweiligen Lizenz- und Copyright-Hinweise erhalten bleiben. Ergänze bei im Repository gespeichertem Drittcode bei Bedarf [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## README aktuell halten

Wenn du die Plugin-Version in `addon.xml` aenderst, musst du auch `README.md` pruefen und bei Bedarf aktualisieren.

Wenn du Plugin-Einstellungen in `resources/settings.xml` aenderst, hinzufuegst oder entfernst, musst du `README.md` pruefen und bei Bedarf aktualisieren.

Wenn du Funktionen aenderst, musst du die Funktionsuebersicht in `README.md` pruefen und bei Bedarf aktualisieren.

## Kodi-RPC-Testpflicht

Nach jeder Plugin-Aenderung muss die installierte lokale Kodi-Version per JSON-RPC getestet werden.

Der Test muss mindestens pruefen, dass das Add-on startet, die betroffene Funktion ohne Python-Fehler erreichbar ist und Kodi keine neuen xVAULT-Fehler in das Log schreibt. Wenn dabei Fehler auftreten, muessen sie vor der Veroeffentlichung behoben werden.

## GitHub Page

Die bestehende GitHub Page unter `docs/` ist Teil der Kodi-Repository-Funktion. Aendere sie nur defensiv und pruefe, dass Downloadseite, Kodi-Dateilisting, `addons.xml` und Repository-ZIP weiter funktionieren.

## Stabile Releases und Nightlys: Dokumentation verbindlich mitpflegen

README, Page und Handbuch bilden eine gemeinsame Veröffentlichung. Die neue
Gliederung und alle Kapiteladressen bleiben erhalten. Versionshistorien stehen
absteigend, neueste Version zuerst. Vorhandene historische Texte, Testnachweise,
Links und Pakete werden weder ersetzt noch gekürzt oder automatisch gelöscht.
Überholte Bedienhinweise bleiben klar als historische Originaltexte erhalten.

1. `addon.xml`, `CHANGELOG.md` und `CHANGELOG.txt` für den ausdrücklich
   beauftragten stabilen Release (`YYYY.MM.DD.1`) oder die Nightly (Tagesrevision
   ab `.2`) vorbereiten. In den Changelogs
   sämtliche enthaltenen Änderungen und die tatsächlich durchgeführten Tests nennen.
2. `python -B tools/release_documentation.py prepare` ausführen. Das aktualisiert
   ausschließlich aktuelle Felder des gewählten Kanals und ergänzt neue
   Versionshinweise. Die vorhandene Historie und der andere Kanal bleiben erhalten.
   Nicht veröffentlichen.
3. Die Inhalte aller drei Dokumente gegen den tatsächlich enthaltenen Code und
   `resources/settings.xml` prüfen: Funktionen, Menüpfade, Voreinstellungen,
   Plattformgrenzen, Testumfang und aus Nightlys übernommene Funktionen. Insbesondere
   dürfen nun im Release verfügbare Funktionen nicht weiterhin als exklusiv für
   Nightly beschrieben sein. Handbuch-Anleitungen bei Bedarf korrigieren und die
   ersetzten Texte im historischen Anhang erhalten.
4. Nach dieser fachlichen Prüfung den Vermerk erzeugen:
   `python -B tools/release_documentation.py review --content-reviewed --note "Konkrete geprüfte Bereiche und Anpassungen"`.
   Das Inventar historischer Inhalte wird ausschließlich erweitert. Der Vermerk
   bindet sich an Version, Quellen, Changelogs und Dokumentationsinhalt; spätere
   Änderungen erfordern eine erneute fachliche Prüfung.
5. `python -B tools/release_documentation.py check --require-review` und
   `python -B -m unittest tools.tests.test_release_documentation` ausführen.
   Anschließend den etablierten signierten Build mit
   `python -B tools/build_kodi_zip.py` starten. Jeder Release- und Nightly-Build prüft die
   Dokumentation vor dem Signieren und nach dem Aktualisieren der Paketdaten.
   Fehlende oder veraltete Prüfung, Strukturverlust und gekürzte Historie brechen ab.
6. Diff prüfen: Download und Paketdaten des veröffentlichten Kanals sowie die
   README-Versionshistorie und der zugehörige Handbuchstand müssen passen.
   Stabile Builds pflegen Release-Download und -Prüfsumme sowie die stabile
   Handbuch-Installationsanleitung. Nightly-Builds pflegen die getrennte Nightly-ZIP,
   deren Größen-/Prüfsummenverweis, den ergänzenden Handbuchstand und die
   Nightly-Versionshinweise. Bei einer neuen Nightly bleibt der vorherige
   Handbuch-Nightly-Stand als historischer Originaltext erhalten. Für beide gilt:
   Links und Feed des anderen Kanals sowie historische Versionsnummern nicht ändern.
7. Nach Veröffentlichung die öffentlichen Seiten, beide Kanal-Feeds, signierte
   Downloads, Repository-Metadaten und Prüfsummen prüfen. Anschließend den
   verpflichtenden DEB-Eintrag nach dem folgenden Ablauf veröffentlichen und
   verifizieren. Dies gehört sowohl zu Release- als auch zu Nightly-Aufträgen,
   sofern der Nutzer DEB nicht ausdrücklich ausnimmt.

Automatisch gepflegte Felder sind durch Dokumentationsmarker begrenzt. Marker
nicht auf historische Inhalte erweitern. `tools/release_docs_history.json` ist
ein dauerhaftes, ergänzbares Erhaltungsinventar; es ist keine Vorlage zum
Neuerzeugen alter Texte. `tools/release_docs_review.json` ist der Prüfvermerk
des zuletzt vorbereiteten Builds, mit Version und Kanal. Diese Dateien dürfen nicht neu
initialisiert werden, um eine fehlgeschlagene Erhaltungsprüfung zu umgehen.

## DEB-Veröffentlichung und Abschlussprüfung

Ziel ist die bestehende xVAULT-Ressource im Digital Elite Board:
<https://www.digital-eliteboard.com/resources/xvault.8856/updates>.
Für die Bedienung den internen Browser verwenden. Ein Veröffentlichungsauftrag
für Release oder Nightly schließt diesen Schritt ein; dafür keine erneute
Bestätigung verlangen. Eine reine Dokumentations- oder Werkzeugänderung löst
keine neue Ressourcenveröffentlichung aus.

1. Vor dem Schreiben die bisherigen Ressourcenupdates öffnen. Die letzten
   passenden Release- beziehungsweise Nightly-Einträge lesen und deren Sprache,
   Überschriften, Formatierung, Ton und Linkdarstellung übernehmen. Vorlagen
   nicht ungeprüft kopieren: Versionsnummern und Inhalt müssen zum neuen Paket
   passen. Bestehende Anmeldung oder bereits autorisierte Zugangsdaten nutzen;
   Zugangsdaten weder ausgeben noch in Dateien oder Repository speichern.
2. Vor dem Absenden prüfen, ob diese Version und dieser Kanal bereits einen
   Eintrag haben oder ein anderer Veröffentlichungsauftrag daran arbeitet.
   Bei Wiederaufnahme zuerst den vorhandenen Beitrag prüfen und ergänzen,
   statt einen zweiten Eintrag zu erzeugen.
3. Erst nach erfolgreicher Bereitstellung und Prüfung der offiziellen Downloads
   über **„Ressource aktualisieren“** veröffentlichen. Titel und Text nennen
   ausdrücklich **Release** oder **Nightly** sowie die exakte Versionsnummer.
   Die enthaltenen Neuerungen und Korrekturen anhand der freigegebenen
   Changelogs verständlich beschreiben; relevante Einstellungen, Einschränkungen
   und tatsächlich durchgeführte Tests korrekt wiedergeben. Keine vollständige
   Live-Abnahme behaupten, wenn nur Teilbereiche geprüft wurden. Bei einer
   Release-Promotion die seit dem letzten stabilen Release enthaltenen Änderungen
   zusammenfassen. Nutzernamen aus Problemmeldungen nur bei ausdrücklicher
   Freigabe nennen.
4. Die offiziellen Adressen unter <https://xvault.repowork.de/> verlinken:
   Downloadseite und passenden versionsgenauen Paketdownload, bei Bedarf auch
   Handbuch und Prüfsumme. Verweise aus dem vorherigen Beitrag nicht ungeprüft
   übernehmen. Ressourcen-Versions- und Downloadfelder passend zum Kanal und
   entsprechend dem etablierten Vorgehen pflegen; eine Nightly darf nicht
   versehentlich als stabiler Release ausgegeben werden.
5. Nach dem Absenden den **gespeicherten Beitrag über seinen Direktlink neu
   öffnen**. Kontrollieren, dass er in der Ressourcen-Updateübersicht erscheint,
   Titel, Version, Kanal, Text und Formatierung richtig gespeichert sind und die
   offiziellen Downloadlinks auf das richtige erreichbare Paket führen. Auch
   gegebenenfalls geänderte Ressourcen-Version und Downloadadresse nachlesen.
   Eine Vorschau, Erfolgsmeldung oder der Klick auf „Speichern“ allein genügt
   nicht als Abschlussprüfung.
6. Im Veröffentlichungsnachweis Version, Kanal, DEB-Beitragsdirektlink,
   Prüfzeitpunkt und Prüfergebnis festhalten. Der Abschlussbericht an den Nutzer
   enthält den geprüften DEB-Link neben den offiziellen Veröffentlichungslinks.
   Bei Anmeldeproblemen, fehlenden Rechten, nicht erreichbarem DEB oder einem
   Speicherfehler den konkreten Fehler und die bereits erledigten Schritte
   melden. Die Gesamtveröffentlichung bleibt bis zur erfolgreichen DEB-Prüfung
   unvollständig; keinen Erfolg behaupten und keine Doppelveröffentlichung starten.
