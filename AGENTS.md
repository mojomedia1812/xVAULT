# Projekt- und Veröffentlichungsregeln

- Kanonisches Repository: dieses Repository. Commits ausschließlich als
  `mojomedia1812 <mojomedia1812@users.noreply.github.com>` erstellen.
- Vor Änderungen `CONTRIBUTING.md`, Git-Status und den betroffenen Code lesen.
- README, öffentliche Page und Handbuch sind gemeinsam zu pflegen. Die aktuelle
  Gliederung, bestehenden Kapiteladressen und sämtliche historischen Inhalte
  erhalten. Überholte Anleitungen als gekennzeichnete Historie behalten.
- Für stabile Releases und Nightlys gilt derselbe dokumentierte Ablauf in
  `CONTRIBUTING.md`: `release_documentation.py prepare`, fachliche Prüfung der
  drei Dokumente, `review --content-reviewed --note ...`, danach der signierte
  Build. Die Prüfung umfasst tatsächlich enthaltene Funktionen, Einstellungen,
  Plattformgrenzen, Tests und die Verfügbarkeit vormals exklusiver Nightly-Funktionen.
- Eine technische Aktualisierung von Versionsnummern ersetzt diese fachliche
  Prüfung nicht. Geänderte Quellen oder Dokumente machen ihren Prüfvermerk ungültig.
- Dokumentationsmarker, Historieninventar und Build-Prüfungen nicht umgehen,
  zurücksetzen oder löschen, um einen Build zu ermöglichen. Fehler korrigieren.
- Historische Versionshinweise und Paket-URLs nicht ersetzen, kürzen oder
  automatisch löschen. Bereits veröffentlichte Pakete bleiben unverändert.
- Ein stabiler Release verändert den unabhängigen Nightly-Kanal nicht.
- Eine Nightly verändert weder Release-Download und Release-Prüfsumme noch die
  stabile Handbuch-Installationsanleitung. Nightly-Angaben, Paketdaten und der
  ergänzende Handbuchstand werden getrennt gepflegt. Auch Nightly-Builds verlangen
  den versions- und kanalgebundenen fachlichen Dokumentationsprüfvermerk.
- Die Kodi-Dateilistings und Repository-Metadaten gehören zur Updatefunktion.
  Nach Änderungen Downloadseite, Handbuch, ZIPs, Feeds und Prüfsummen prüfen.
- Jede künftig beauftragte Release- oder Nightly-Veröffentlichung umfasst auch
  den DEB-Ressourcenupdate-Eintrag, sofern der Nutzer ihn nicht ausdrücklich
  ausnimmt. Den Ablauf „DEB-Veröffentlichung und Abschlussprüfung“ in
  `CONTRIBUTING.md` vollständig ausführen: bisherige Einträge im internen Browser
  lesen, Stil übernehmen, über „Ressource aktualisieren“ veröffentlichen und
  den gespeicherten Beitrag erneut aufrufen. Ohne geprüften DEB-Direktlink ist
  die Gesamtveröffentlichung nicht vollständig; Hindernisse konkret melden.
- Jede beauftragte Release- oder Nightly-Veröffentlichung umfasst auch das
  RepoWork-Repo „Standard“ von `m0j01812`, sofern der Nutzer es nicht ausdrücklich
  ausnimmt. Das signierte Original nach dem RepoWork-Ablauf in
  `CONTRIBUTING.md` veröffentlichen. Scanstatus und Warnungen vor der Freigabe
  prüfen, danach den öffentlichen Eintrag, den Kodi-Index und die SHA-256 des
  heruntergeladenen Pakets. Der RepoWork-Prüfnachweis gehört zum Abschluss.
- Den Abschluss mit `tools/check_publication.py` nachweisen. Der normale Lauf
  verlangt den aktuellen Dokumentationsprüfvermerk, einen sauberen Git-Stand,
  öffentliche Dokumente, signierte Pakete und Feeds sowie den im internen Browser
  geprüften DEB-Direktlink mit konkretem Prüfvermerk. `--public-only` ist nur eine
  Diagnose und meldet ausdrücklich keinen vollständigen Veröffentlichungsabschluss.
  Bei Release-Promotion den geprüften Release-Worktree und den tatsächlich auf
  GitHub veröffentlichten Main-Commit über `--published-commit` getrennt angeben.
- Statistikseite unverändert lassen. Entfernte öffentliche Hinweise nicht
  wieder einführen. Geheimnisse bleiben außerhalb von Git und Add-on-Paketen.
- Keine Veröffentlichung ohne entsprechenden Nutzerauftrag. Eine reine
  Änderung am Veröffentlichungswerkzeug erzeugt keine neue Add-on-Version.
