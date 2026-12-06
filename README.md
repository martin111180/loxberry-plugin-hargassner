# LoxBerry-Plugin: Hargassner Heizung

Liest den Datenstrom einer Hargassner-Steuerung (Hackgut/Pellets, „pm“-Datensätze, ca. 1/s) und
veröffentlicht die Werte per MQTT auf dem LoxBerry-Broker. Das MQTT Gateway des LoxBerry gibt sie an den
Loxone Miniserver weiter.

* **Zwei Anschlussarten:** USB-RS232-Adapter direkt am LoxBerry oder Seriell-Ethernet-Wandler im Netzwerk
  (z. B. Waveshare RS232/485/422 TO POE ETH, Modus „TCP Server“, Port 4196)
* **Live-Ansicht** aller Werte mit Änderungszähler zum Zuordnen der Indizes (ersetzt Monitor und ID-Finder)
* **Feldnamen und Bitmasken:** Digitalwerte (immer hexadezimal, bis 32 Bits) werden in einzelne Bits zerlegt, z. B. die Störlampe
* **Sicherung als Datei** (Einstellungen und Feldnamen): nach einer Neuinstallation einfach wieder einspielen
* Sendet nur Änderungen, verwirft fehlerhafte Datensätze, verbindet sich selbst neu, mit Watchdog

## Installation

ZIP aus den [Releases](https://github.com/martin111180/loxberry-plugin-hargassner/releases) in der
LoxBerry-Plugin-Verwaltung installieren (ab LoxBerry 3.0). Danach unter **Einstellungen** die Verbindung wählen.

## MQTT-Topics

Basis-Topic standardmäßig `hargassner` (bis Version 0.1.4: `hargassner/kessel`; bestehende Installationen behalten ihre Einstellung). Gesendet werden nur Werte, denen unter **Werte** ein Name gegeben wurde; welche davon an den Miniserver gehen, entscheidet das MQTT Gateway.

| Topic | Inhalt |
|---|---|
| `…/<name>` | Wert unter dem vergebenen Feldnamen, z. B. `…/kesseltemp` – nur benannte Werte werden gesendet |
| `…/<bitname>` | 0/1 für benannte Bits einer Bitmaske, z. B. `…/stoerlampe` |
| `…/bridge/status` | `online` / `offline` (Last Will) |
| `…/bridge/connected` | 1 = Daten von der Heizung kommen an |
| `…/bridge/error` | Fehlertext, `OK` = alles in Ordnung |

Im MQTT Gateway wird daraus z. B. der Eingang `hargassner_stoerlampe`.

## Die Störlampe finden

1. Unter **Werte** die Digitalwerte am Ende des Datensatzes (bei der Hackgut-Anlage Index 82–88) auf **Bitmaske (hex)** stellen – jedes Bit bekommt eine eigene Zeile.
2. „nur geänderte Werte“ anhaken und bei der nächsten Störung beobachten, welches Bit umspringt (die Bitzeile blinkt, ihr Zähler steigt).
3. In der Bitzeile einen Namen eintragen, z. B. `Störlampe`. Im MQTT Gateway gibt es dann `hargassner_stoerlampe` (0/1). Kandidaten für die Bitbedeutungen stehen in [docs/protokoll.md](docs/protokoll.md).

## Momentaufnahme bei Störungen

Ändert sich das Topic `stoerung` (Einstellung `snapshot_topics` in `hargassner.json`, Vorgabe `["stoerung"]`), schreibt
die Bridge den kompletten Datensatz ins Log – beim Wechsel und noch einmal 60 s später – samt allen Werten, die sich
gegenüber vorher geändert haben (Log: Plugin-Seite → **Log**, Einträge „Momentaufnahme“). Bei der Hackgut-Anlage
steht die Störungsnummer nicht im Datenstrom (siehe [docs/protokoll.md](docs/protokoll.md)) – sie zeigt nur das Display.

## Weitere Doku

* [Prüfung der Gemini-Lösung und Umstieg von den alten Skripten](docs/pruefung-gemini.md)
* [Datenprotokoll (Hainzl-Doku HSV15) und Vergleich mit der Hackgut-Anlage](docs/protokoll.md)
* [Entwicklung und Releases](docs/entwicklung.md)

## Hinweis

Inoffizielles Community-Projekt, nicht mit der Hargassner GmbH verbunden und nicht von ihr geprüft oder
unterstützt. Name und Logo „Hargassner“ sind Marken ihres Inhabers und werden hier nur verwendet, um die unterstützten
Heizungen zu bezeichnen.
