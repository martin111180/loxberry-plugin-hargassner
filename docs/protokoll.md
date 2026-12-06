# Datenprotokoll der Hargassner-Steuerung

## Quelle

„Serielle Datenübertragung für Produkt HAICO-HSV15“, Hainzl Industriesysteme GmbH & Co KG, Linz, 17.08.2007
(5 Seiten). Hainzl entwickelt und fertigt die Steuerungen für Hargassner. Das Dokument beschreibt den
**Pelletskessel HSV15** – nicht die Hackgut-Anlage, an der das Plugin entwickelt wurde. Es liegt nicht im
Repository; hier steht nur, was daraus für das Plugin wichtig ist.

## Was allgemein gilt (bestätigt durch die Anlage)

* 19200 Baud, 8 Datenbits, 1 Stoppbit, keine Parität, ASCII
* jede Sekunde ein Datensatz, beginnt mit `pm`, endet mit `\r`, Werte durch Leerzeichen getrennt
* die Messdaten stammen aus dem internen Busprotokoll; Hainzl nennt die zugehörige Prüfstands-Software „DAQ-Access“
  (daher der Name der DAQ-Dateien neuerer Steuerungen)
* **Digitalwerte sind hexadezimal** (Typ „Hex“ im Protokoll, Beispiel `0015` = Bits 0, 2, 4)

## Belegung HSV15 (Element 1 = erster Wert nach `pm`)

| Element | Bezeichnung | Einheit |
|---|---|---|
| 1 | Kesselzustand | – |
| 2 | Sauerstoff im Rauchgas (im Dokument „CO2“, Bereich 0–21) | % |
| 3 | Kesseltemperatur | °C |
| 4 | Rauchgastemperatur | °C |
| 5 | Außentemperatur aktuell | °C |
| 6 | Außentemperatur gemittelt | °C |
| 7 / 8 | Vorlauf HK1 / HK2 | °C |
| 9 / 10 | Vorlauf Soll HK1 / HK2 | °C |
| 11 | Boilertemperatur | °C |
| 12 | Puffertemperatur | °C |
| 13 | Brennstoffmenge | % |
| 14 | Kesselsolltemperatur | °C |
| 15 / 16 | Fernbedienung HK1 / HK2 | °C |
| 17 | Strom Einschubschnecke | mA |
| 18 | Strom Raumaustragung | A |
| 19 | Strom Schieberost | mA |
| 20 | Strom Putzeinrichtung | A |
| 21 | Luftmenge | % |
| 22–26 | Digitalwert 1–5 (hex) | |
| 27–29 | immer 0 | |

### Digitalwerte HSV15

| Bit | Digitalwert 1 | Digitalwert 2 | Digitalwert 3 | Digitalwert 4 | Digitalwert 5 |
|---|---|---|---|---|---|
| 0 | Mischer HK1 zu | Pufferladepumpe | Putzeinrichtung Freigabe | STB | Fernbedienung HK1 Uhr |
| 1 | Mischer HK1 auf | – | Putzeinrichtung ein | Füllstand | Fernbedienung HK1 Nacht |
| 2 | Mischer HK2 zu | Raumaustragung | Schieberost ein | Externe Heizkreisanforderung | Fernbedienung HK1 Tag |
| 3 | Mischer HK2 auf | Raumaustragung rück | Schieberost rück | – | Fernbedienung HK2 Uhr |
| 4 | Pumpe HK1 | Netzrelais | Zündung Gebläse | – | Fernbedienung HK2 Nacht |
| 5 | Pumpe HK2 | Zündung Heizung | Einschubschnecke rück | – | Fernbedienung HK2 Tag |
| 6 | Boilerpumpe | Pellets-Sauger | Einschubschnecke ein | – | – |
| 7 | **Störlampe** | Lambdaheizung | – | – | – |

## Vergleich mit der Hackgut-Anlage (I/O-Platine 30-100, Serie 06-10)

Die Anlage sendet **91 Werte** nach `pm` (HSV15: 29) – Aufbau und Reihenfolge sind also anders, das Dokument
ist nur ein Anhaltspunkt:

* Der Anfang ist gleich aufgebaut, aber um eine Stelle verschoben: die Anlage hat an Index 1 einen zusätzlichen
  Wert (0/100). Danach Kesselzustand (2), O2 (3), Kesseltemperatur (4), Rauchgas (5), Außen aktuell (6) und
  gemittelt (7) – genau wie HSV15 Element 1–6.
* Heizkreise wie HSV15 erst Ist, dann Soll: 8/9 = HK1/HK2 Ist, 10/11 = HK1/HK2 Soll, 20/21 = HK3/HK4 Ist,
  22/23 = HK3/HK4 Soll (siehe Abgleich mit dem Display unten).
* Digitalwerte: Die Anlage sendet am Ende **sieben** Hex-Werte (Index 82–88), zum Teil mit mehr als 8 Bits
  (`df1`, `ffff`). HSV15 hat fünf 8-Bit-Werte. Die Bitbedeutungen oben sind deshalb **Kandidaten**: Welche Bits
  bei der Hackgut-Steuerung was bedeuten, muss in der Live-Ansicht bestätigt werden (z. B. Pumpe HK1 schalten
  und schauen, welches Bit umspringt).

## Bestätigte Zuordnungen der Hackgut-Anlage

| Index | Bit | Bedeutung | Beleg |
|---|---|---|---|
| 82 | 11 | **Störung** (bestätigt) | Am 05.12.2026 während einer Störung dauerhaft 1 (Wert `928`/`2928`), ohne Störung 0. Beim Quittieren ging das Bit um 07:51:44 auf 0 – eine Sekunde nach dem separat verdrahteten Störmeldekontakt der Heizung (1-Wire, 07:51:43). Eine andere Hargassner-Hackgutanlage ([bwurst/hargassner-monitor](https://github.com/bwurst/hargassner-monitor)) wertet die Störung ebenfalls mit `0x800` = Bit 11 aus. |
| 82 | 7 | **nicht** die Störlampe | Bleibt während der Störung 0 und schaltet sonst gelegentlich kurz – vermutlich ein Antrieb. Die HSV15-Belegung (Digitalwert 1, Bit 7 = Störlampe) gilt hier also nicht. |

### Abgleich mit dem Display (06.12.2026, Steuerung „HSV30-50 RA/RAP“, Software SMS V5.1d)

Display-Seiten fotografiert und mit dem Datensatz 1–2 Minuten später verglichen:

| Index | Bedeutung | Display | Datensatz |
|---|---|---|---|
| 1 | Luft (Gebläse) | 60 % | 60 |
| 3 / 47 | O2 Ist / O2 Soll | 8,6 / 10 % | 8,0 / 10,0 |
| 4 / 15 | Kesseltemperatur / Kessel-Soll | 70 / 69 ° | 70 / 69 |
| 5 | Rauchgas | 166 ° | 171 |
| 6 / 7 | Außen aktuell / gemittelt | −2 / −3 ° | −1,7 / −3,0 |
| 8 / 10 | HK1 Ist / Soll | 38 / 38 ° | 37,8 / 38,3 |
| 9 / 11 | HK2 Ist / Soll | 44 / 43 ° | 43,5 / 43,3 |
| 20 / 22 | HK3 Ist / Soll | 37 / **52** ° | 39,4 / **52,6** |
| 21 / 23 | HK4 Ist / Soll | 39 / 37 ° | 38,6 / 37,2 |
| 12 | Rücklauf Ist | 65 ° | 65 |
| 13 | Boiler Ist | 46 ° | 46 |
| 14 | Fördermenge (Einschub) | 42 % | 41 |

Eindeutig ist HK3 Soll = Index 22; die übrigen Heizkreise folgen demselben Muster. Nicht im Datenstrom:
Boiler-Soll, Rücklauf-Soll, die Heizgrenzen und die Anzeigen „F“/„K“ auf der Verbrennungsseite. Fremdwärme 22 °
passt zu Index 38 (21) oder 41 (22), beide waren konstant.

**Keine Fehlernummer im Datenstrom:** Bei den Störungen am 06.12.2026 (05:59 bis 07:18 und ab 08:29, Display: „Störung
Nr. 0039 – Batterie leer“) hat die Momentaufnahme
den kompletten Datensatz beim Wechsel, 60 s danach und beim Quittieren
aufgezeichnet. Außer Bit 11 von Index 82 änderte sich kein Wert, der eine Fehlernummer sein könnte: Index 1 blieb 60,
Index 2 (Kesselzustand) blieb 1, Index 81 sprang auch während der Störung zwischen 300 und 305, und Index 44/45 (0,0 → 0,7)
verhalten sich wie Messwerte. Weder 39 noch `27` (hex) kommt im Datensatz vor. Welche Störung vorliegt, zeigt nur
das Display. Die Batterie-Störung ist nur eine Meldung: Der Kessel heizte währenddessen normal weiter (Kesselzustand
unverändert, Rauchgas um 175 °C); die Steuerung setzt aber dasselbe Bit 11 und denselben Störmeldekontakt.
