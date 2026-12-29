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
   `python -B -m unittest tools.tests.test_release_documentation tools.tests.test_release_updates tools.tests.test_native_delivery` sowie die zur Änderung passenden Funktionstests ausführen.
   Anschließend den etablierten signierten Build mit
   `python -B tools/build_kodi_zip.py` starten. Jeder Release- und Nightly-Build prüft die
   Dokumentation vor dem Signieren und nach dem Aktualisieren der Paketdaten.
   Fehlende oder veraltete Prüfung, Strukturverlust und gekürzte Historie brechen ab.
   Nach dem Build zusätzlich `python -B -m unittest tools.tests.test_publication_check`
   ausführen: Diese Prüfungen benötigen den fertig gebauten, lokal konsistenten
   Dokumentations-/Feed-/Paketstand. Ein halb vorbereiteter Kandidat mit noch
   altem Feed ist kein abgeschlossener Build und wird zu Recht zurückgewiesen.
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
8. Das signierte Paket gemäß „RepoWork-Veröffentlichung und Abschlussprüfung“
   auch im Repo „Standard“ veröffentlichen und die Prüfung festhalten. Das
   gilt für beide Kanäle, sofern der Nutzer RepoWork nicht ausdrücklich
   ausnimmt.
9. Den technischen Abschlussnachweis mit `tools/check_publication.py` erzeugen
   und zusammen mit dem RepoWork-Prüfergebnis auswerten. Bei einer
   Wiederaufnahme bereits erledigte Schritte anhand der versionsgenauen
   Nachweise und der öffentlichen Ziele erneut prüfen.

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
   passen. Die bisherige Grundstruktur verwendet „Änderungen im Überblick“,
   „Prüfung“ und „Download und Update“, bei Releases bei Bedarf zusätzlich
   „Release und Nightly“. An den tatsächlich zuletzt verwendeten Einträgen
   ausrichten. Bestehende Anmeldung oder bereits autorisierte Zugangsdaten nutzen;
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
   übernehmen. Bei einem Release die Ressourcen-Version und den regulären
   Ressourcendownload auf den neuen stabilen Release setzen. Bei einer Nightly
   nur den eigenen Updatebeitrag mit Nightly-Download veröffentlichen;
   Ressourcen-Version und regulärer Ressourcendownload bleiben beim stabilen
   Release. Eine Nightly darf nicht als stabiler Release ausgegeben werden.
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

## RepoWork-Veröffentlichung und Abschlussprüfung

Ziel ist das [Repo „Standard“ von m0j01812](https://m0j01812.repowork.de/standard/).
Ein Veröffentlichungsauftrag für Release oder Nightly umfasst diesen Schritt.
Eine lokale Paketprüfung erfolgt mit dem lokalen RepoWork-Scanner.

1. Nach erfolgreichen Prüfungen des offiziellen Downloads das Dashboard mit
   dem Konto des Repo-Inhabers öffnen und „Standard“ auswählen. Prüfen, ob
   `plugin.video.xvault` in der Zielversion bereits veröffentlicht ist. Ist
   das der Fall, Eintrag und Download direkt nach Schritt 4 prüfen. Bei
   fehlendem Zugang den konkreten Blocker melden.
2. Unter „Addon hochladen“ die für diesen Auftrag signierte
   `plugin.video.xvault-<Version>.zip` auswählen und „ZIP prüfen“ anklicken.
   Add-on-ID, Version und Scanstatus kontrollieren. Für die Sprachangabe
   enthält `addon.xml` in `xbmc.addon.metadata` das Feld
   `<language>de en</language>`. Prüfen, dass die Warnung über die fehlende
   Sprache ausbleibt. Bei `scan_warning` die Ursache prüfen und festhalten.
   Fehler oder ungeklärte Warnungen vor der Freigabe klären.
3. Den geprüften xVAULT-Eintrag im Repo „Standard“ veröffentlichen und
   kontrollieren, dass die Zielversion den Status `published` hat.
4. Das öffentliche Repo und dessen [Kodi-Index](https://m0j01812.repowork.de/standard/addons.xml)
   erneut öffnen. Beide müssen xVAULT in der Zielversion anzeigen. Die ZIP
   aus diesem Repo herunterladen und ihren SHA-256 mit dem des signierten
   Originalpakets vergleichen. Bei abweichendem Hash den konkreten Fehler
   melden. Ein bereits veröffentlichtes Paket unter derselben Versionsnummer
   bleibt erhalten.
5. Version, Kanal, Scanstatus, gegebenenfalls Warnungen, öffentliche
   Repo- und Download-Links, SHA-256 und Prüfzeitpunkt festhalten. Den
   Abschlussbericht mit den Links und dem konkreten RepoWork-Prüfergebnis
   ergänzen. Solange eine beauftragte Prüfung offen ist, bleibt die
   Gesamtveröffentlichung unvollständig.

## Technischer Abschlussnachweis für beide Kanäle

Vor Build und Veröffentlichung prüfen, dass kein paralleler oder geplanter
Auftrag dieselbe Version veröffentlicht und noch kein anderes Paket unter
dieser Versionsnummer existiert. Vorhandene veröffentlichte Paketbytes niemals
ersetzen. Ein bereits vorhandener DEB-Beitrag wird erneut geprüft, statt ihn
nochmals anzulegen.

Nach Build und Diff-Prüfung sämtliche freigegebenen Änderungen einschließlich
Dokumentationsprüfvermerk und Historieninventar unter dem Projektkonto committen
und über den etablierten Veröffentlichungsweg bereitstellen. Auf den erfolgreichen
GitHub-Pages-Deploy des richtigen Main-Commits warten; ein erfolgreicher Push oder
Build allein reicht nicht. Anschließend die öffentlichen Seiten auch im Browser
auf lesbare Darstellung, Navigation und nutzbare Downloads prüfen. Danach den
DEB- und RepoWork-Schritt abschließen. Für die offiziellen Dateien und den
DEB-Beitrag den technischen Nachweis erzeugen:

```powershell
python -B tools/check_publication.py --deb-url "GESPEICHERTER_DEB_DIREKTLINK" --deb-reviewed --deb-note "Konkrete Prüfung des erneut geöffneten Beitrags, der Übersicht, Version, Kanal, Formatierung und offiziellen Downloadlinks"
```

`--deb-reviewed` bestätigt eine tatsächlich ausgeführte Prüfung im internen
Browser. Das Werkzeug meldet sich nicht bei DEB an und kann die fachliche
Beitragsprüfung nicht selbst ersetzen. Der Direktlink muss zum gespeicherten
xVAULT-Ressourcenupdate gehören, etwa `.../updates#resource-update-123456`.
Die Updateübersicht allein genügt nicht.

Das Werkzeug prüft lesend den veröffentlichten Main-Commit und den erfolgreichen
GitHub-Pages-Deploy genau dieses Commits sowie dessen README,
Page und Handbuch gegen den lokalen geprüften Stand. Für beide Kanäle prüft es
Feed-Signaturen, Versionen, Downloadadressen, ZIP-Bytes und -Größe, SHA-256,
signierte Integritätskataloge, Paketdateimenge und alle Dateihashes. Außerdem
prüft es die Page-Prüfsumme, Root- und Kanal-Repository-XML samt MD5 sowie das
Repository-ZIP. Veraltete Deployments, falsche Kanalversionen oder ein fehlender
Dokumentations-/DEB-Prüfvermerk verhindern den vollständigen Abschlussnachweis.
Nur Text-Zeilenenden werden beim Vergleich normalisiert; Paketbytes und die
Hashwerte selbst müssen exakt stimmen.

Für eine Release-Promotion im geprüften Release-Worktree arbeiten. Dieser darf
von Main abweichen, weil Main weiterhin die unabhängige Nightly-Quellversion
enthält. Den überprüften, tatsächlich veröffentlichten Main-Commit explizit
angeben; die öffentlichen Dokumente und Artefakte müssen trotzdem dem geprüften
Worktree entsprechen:

```powershell
python -B tools/check_publication.py --root "PFAD_ZUM_GEPRUEFTEN_RELEASE_WORKTREE" --published-commit "VEROEFFENTLICHTER_MAIN_COMMIT_SHA" --deb-url "GESPEICHERTER_DEB_DIREKTLINK" --deb-reviewed --deb-note "Konkrete DEB-Abschlussprüfung"
```

Für eine reine Diagnose bestehender öffentlicher Dateien ohne erneute
Veröffentlichung:

```powershell
python -B tools/check_publication.py --public-only --version YYYY.MM.DD.N
```

Dieser Diagnoselauf meldet immer `complete: false`; er ersetzt weder die
fachliche Dokumentationsprüfung noch den DEB-Abschluss. Bei ausdrücklich vom
Nutzer ausgenommenem DEB-Schritt den Diagnosenachweis zusammen mit dieser
Ausnahme dokumentieren und den ausgelassenen Schritt im Abschlussbericht nennen.

Erfolgreiche Prüfungen schreiben einen versionsgenauen JSON-Nachweis unter
`tools/diagnostics/private/YYYY-MM-DD/`, mit geprüftem Veröffentlichungs- und
Worktree-Commit, Kanal, Zeitpunkt, öffentlichen Adressen und Hashes sowie dem
gesondert gekennzeichneten DEB-Browserprüfvermerk. Bei Fehlern gibt es keinen
neuen erfolgreichen Abschlussnachweis; vorhandene ältere Nachweise gelten
nur für ihren aufgezeichneten Commit und Prüfzeitpunkt. Geheimnisse gehören
weder in den Vermerk noch in die Ausgaben. Ein reiner Workflow- oder
Dokumentationsauftrag erzeugt weiterhin keine neue Add-on-Version und keinen
DEB-Beitrag.
