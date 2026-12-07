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
   Downloads, Repository-Metadaten und Prüfsummen prüfen. Den gegebenenfalls
   beauftragten DEB-Eintrag wie bisher veröffentlichen und verifizieren.

Automatisch gepflegte Felder sind durch Dokumentationsmarker begrenzt. Marker
nicht auf historische Inhalte erweitern. `tools/release_docs_history.json` ist
ein dauerhaftes, ergänzbares Erhaltungsinventar; es ist keine Vorlage zum
Neuerzeugen alter Texte. `tools/release_docs_review.json` ist der Prüfvermerk
des zuletzt vorbereiteten Builds, mit Version und Kanal. Diese Dateien dürfen nicht neu
initialisiert werden, um eine fehlgeschlagene Erhaltungsprüfung zu umgehen.
