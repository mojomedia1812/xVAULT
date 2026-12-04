# Falscher Stillstand nach Zurückspulen

## Anlass und Ursache

Der Nutzer ergänzt zur Fire-TV-Loganalyse, dass der Abbruch von Geklaute
Weihnachten nach dem Zurückspulen auftrat. Im Player vergleicht der Watchdog
die aktuelle Position nur mit der höchsten zuvor beobachteten Position.
Rückwärtssprünge setzen diesen Bezugspunkt nicht zurück. Auch bei normal
weiterlaufendem Video unterhalb dieses Wertes verstreichen daher 90 Sekunden
ohne anerkannten Fortschritt; xVAULT löst irrtümlich Wiederaufnahme bzw. Stop aus.

Das ist ein allgemeiner xVAULT-Fehler, nicht auf VOE oder einen Titel begrenzt.
Die Logeinträge zu Netzwerk-Empfangsfehlern sind davon unabhängig. Die konkrete
Sprungposition wird im vorliegenden normalen Kodi-Log nicht protokolliert;
der Codefehler ist mit Positionsverläufen reproduziert, die historische
Zuordnung zum Nutzerereignis ist damit sehr plausibel, aber kein Seek-Trace.

## Änderung

Ausreichende Positionsänderungen in beiden Richtungen setzen den Bezugspunkt
und den Watchdog-Zeitpunkt neu. Ein anschließend wirklich stehendes Video
bleibt erkennbar. Keine Änderung an Retry-Budget, Quelle, Sprache oder Position.

## Prüfung

Der echte vollständige `keepPlaybackAlive`-Loop wird mit kontrollierter Uhr und
Positionsfolge ausgeführt. Vor der Korrektur scheitern drei Regressionen:
Weiterlaufen unterhalb der alten Position, kontinuierliche Rückwärtsbewegung
und der Beginn eines echten Stillstands nach Rücksprung. Mit der Korrektur
bestehen alle vier Fälle einschließlich unverändertem echtem Stillstand.
23 Tests zu Watchdog, Wiederaufnahme und Player-Sitzungsbesitz bestehen.

Der erste Kurzvergleich mit verkürztem Zeitlimit war keine erfolgreiche
Live-Abnahme. Anschließend wurde die vollständige Prüfung auf diesem Computer
mit einer isolierten portablen Kopie derselben installierten Kodi-Version und
dem echten korrigierten xVAULT-Player erfolgreich durchgeführt:

- 30-minütiger lokaler Testfilm, unverändertes Watchdog-Zeitlimit 90 Sekunden.
- Absoluter Sprung auf 1000 Sekunden, verifizierte Wiedergabe bei 1003,794 s.
- Rücksprung auf 300 Sekunden, verifizierte Wiedergabe bei 300,710 s.
- Mehr als 100 Sekunden echte Wiedergabe ohne Abbruch; Endposition 400,984 s,
  damit weiterhin deutlich unter der alten Position.
- 109 beobachtete Watchdog-Abfragen, Sitzungsbesitz weiterhin gültig und
  keine angeforderte Wiederaufnahme. Der Test wurde anschließend bewusst gestoppt.
- Die ersten Versuche im regulären Profil wurden unter anderem durch den beim
  Beenden blockierenden externen Dienst `service.subsmangler` erschwert. Dieser
  Dienst wurde nicht geändert; für die erfolgreiche Prüfung war er im isolierten
  Profil nicht vorhanden.

127 gezielte Regressionstests vor Nightly 2026.12.04.4 bestanden.
Kein erneuter VOE-Netzwerk- oder Fire-TV-Livetest: Transportabbrüche zur CDN
sind unabhängig vom hier geprüften Rücksprungfehler.

Private Nachweise: `private/2026-12-04/rewind-full/`, `rewind/` und `firetv-voe/`.
