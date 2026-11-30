# JD2: nur den ausgewählten SerienStream-Link übergeben

Ausgangsstand: Nightly 2026.11.23.2, Commit a12a846, sauberer Git-Status.

SerienStream speichert eine stabile Episoden-URL mit Fragment xvault-link,
Hoster und Sprach-ID. JD2 kennt diese interne xVAULT-Referenz nicht. Die direkte
Übergabe lässt JD2 die Episodenseite crawlen und mehrere Uploads einsammeln.
Das ist eine URL-Übergabeursache, kein Fehler der Paketnamen oder Zielordner.

Der lokale JD2-Handler nutzt vor dem POST den vorhandenen SerienStream-
Resolver: aktuelle Episodenseite laden, exakte Link-ID/Hoster/Sprach-ID und
Staffel/Folge abgleichen und nur den externen Hosterlink übergeben. Es wird
kein Hoster-Medien-/CDN-Resolver gestartet. Bei fehlender Referenz, Fehler,
interner Weiterleitung oder bloßer Episodenseite erfolgt kein POST; Kodi zeigt
eine Fehlermeldung. Alte externe Quellen behalten ihren ausgewählten Hosterlink
anstelle der Episodenseite aus dem Referer. Ein breites jd_url überschreibt die
konkrete SerienStream-Auswahl nicht. Andere Anbieter und Download-Manager
bleiben im bestehenden Übergabepfad.

Deterministische Tests verwenden den echten SerienStream-Referenz-/Resolver-
Code mit einer kontrollierten Episodenseite: VOE/DE, VOE/EN und Doodstream/DE.
Für jede Auswahl genau ein HTTP-POST an einen lokalen JD2-Testendpunkt und nur
der zugehörige Hosterlink; Paketname und Zielordner bleiben erhalten. Fehlende
Link-ID, falsche Sprache/Staffel, aufgelöste interne oder ungültige Ziele und
unaufgelöste Verweise erzeugen keinen POST. Alte Hosterlinks mit Episodenreferer
bleiben einzeln. Kein echter JD2-/LibreELEC-Livetest und keine Live-Abnahme der
gemeldeten konkreten Serienepisode behauptet.

Vom Nutzer als Nightly 2026.11.30.2 zur Veröffentlichung inklusive Page und DEB freigegeben.
53 gezielte Tests einschließlich Release-/Updateprüfungen bestanden. Signatur,
Paketinhalt und sämtliche Dateihashes vor und nach Veröffentlichung prüfen.
Stabiler Release 2026.11.18.1 bleibt unverändert. Private Nachweise unter
`tools/diagnostics/private/2026-11-30/nightly-jd2-selected/`.
