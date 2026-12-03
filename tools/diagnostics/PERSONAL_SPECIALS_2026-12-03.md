# Specials aus Mein xVAULT fortsetzen

## Ursache und Änderung

`personal.item_meta` stellt gespeicherte Folgen korrekt als `mediatype=episode`
wieder her. Die reguläre Suche verwendet für den Quellenkollektor dagegen
`tvshow`. SerienStream beendet bei Staffel 00 die Suche sofort, wenn sein
interner Medientyp nicht `tvshow` ist. Auch Aliasabfrage, Seriencache und
Serienpriorisierung hängen an diesem internen Typ.

`sources.get` normalisiert nun `episode`, `season` und `tv` für den Kollektor
auf `tvshow`. Das ursprüngliche sysmeta bleibt unverändert, ebenso Staffel,
Folge, Identitätsdaten und Wiedergabestand. Filme bleiben Filme.

## Prüfung

- 35 Tests bestanden: persönlicher Bereich, neue Übergabe-Regression,
  Episodenquellencache, SerienStream, Movie2k2-Anbietereinschränkung und
  Einstellungen/Suchzeitlimit.
- Im laufenden lokalen Windows-Kodi isolierten Kandidatencode per RunScript
  ausgeführt (lokaler EventServer; Verfügbarkeit vorher per JSON-RPC geprüft).
  Echte SerienStream-Anfragen mit xVAULTs RequestHandler, 25 Sekunden Budget.
- Stargate Universe (2009), IMDb tt1286039, S00E01: bisheriger Typ `episode`
  liefert 0 Quellen; normalisierter Typ `tvshow` liefert 2 Quellen in 2,45 s:
  VOE/Deutsch und Doodstream/Deutsch.
- Anschließender echter Player-Test im lokalen Windows-Kodi: SerienStream / VOE /
  Deutsch liefert Stargate Universe S00E01. Nach Sprung auf 300 Sekunden und
  Stop bei 304,886 Sekunden speichert der normale Player 304 Sekunden.
  `personal.continuing` lädt diesen Datensatz, `personal.item_meta` stellt den
  Folgenkontext wieder her, und `personal.play` findet die Quellen erneut bzw.
  aus dem Cache. Die gewählte VOE-Referenz wird frisch aufgelöst. Kodis realer
  Player setzt über den normalen AV-Start-Callback exakt bei 304,0 Sekunden
  fort, läuft bis 308,463 Sekunden und speichert anschließend 308 Sekunden.
- Testprofil und lokale Fortschrittsdateien sind isoliert; Cloud-Sync und
  Telemetrie sind im Prüflauf deaktiviert. Auswahl des VOE-/Deutsch-Eintrags
  automatisiert, echter Resolver und echter Kodi-Player unverändert. Kein
  kompletter Episodendurchlauf und kein Fire-TV-Test. Keine Nutzerdaten gelöscht.
- Erweiterter Prüflauf vor Nightly 2026.12.03.2: 117 Tests bestanden, einschließlich
  Wiedergabezustand, Wiederaufnahme, Sitzungsbesitz, JD2, AniWorld und Updates.

Private Probe und Ergebnis: `private/2026-12-03/resume/` (ignoriert).
