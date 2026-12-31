# wetter.com Sonnenstunden (Home Assistant / HACS)

Holt einmal täglich (Standard 23:50 Uhr) die Sonnenstunden-Vorhersage über die
Meteonomiqs/wetter.com-API und stellt Summen für 8 und 14 Tage bereit. Ein Zähler
begrenzt die Abfragen pro Monat (Standard 100).

> Die API liefert Vorhersagen nur bis 14 Tage. Eine 16-Tage-Summe ist damit nicht möglich.

## Installation über HACS

1. HACS → ⋮ → **Benutzerdefinierte Repositories** → URL dieses Repos eintragen, Kategorie **Integration**.
2. **wetter.com Sonnenstunden** installieren und Home Assistant neu starten.
3. Einstellungen → Geräte & Dienste → **Integration hinzufügen** → *wetter.com Sonnenstunden*.
4. API-Key eintragen. Standort ist mit deiner Home-Zone vorbelegt.

Beim Einrichten wird keine API-Abfrage gestellt, der Key wird also nicht geprüft.

## Entitäten

| Entität | Inhalt |
|---|---|
| `sensor.sonnenstunden_8_tage` | Summe der Sonnenstunden der nächsten 8 Tage |
| `sensor.sonnenstunden_14_tage` | Summe der nächsten 14 Tage |
| `sensor.sonnenstunden_ubersicht_8_tage` | Text mit allen 8 Tagen, z. B. `01.01.2027: 0,0 h \| 02.01.2027: 3,2 h ...` |
| `sensor.sonnenstunden_tag_1` … `_tag_8` | Sonnenstunden je Tag, Attribute `datum` und `text` ("Am 01.01.2027 scheint die Sonne 0,0 h") |
| `sensor.sonnenstunden_tageswerte` | Anzahl Tage, Attribute: Liste `tage` und jedes Datum mit seinem Wert |
| `sensor.wetter_com_abfragen_monat` | Abfragen im laufenden Monat, Attribute `limit`, `verbleibend`, `monat` |
| `sensor.wetter_com_letzter_abruf` | Zeitpunkt des letzten erfolgreichen Abrufs |
| `button.wetter_com_jetzt_abrufen` | Manueller Abruf (zählt gegen das Monatslimit) |

Der manuelle Abruf geht auch aus Automationen und Scripts:

```yaml
action: button.press
target:
  entity_id: button.wetter_com_jetzt_abrufen
```

## Einstellungen (Zahnrad der Integration)

- **Abfragen pro Monat**: Standard 100. Danach wird nicht mehr abgefragt.
- **Uhrzeit des täglichen Abrufs**: Standard 23:50:00.
- **Heutigen Tag mitzählen**: Standard aus. Die Summen beginnen dann mit morgen.

## Hinweise

- Jede Abfrage wird vor dem Aufruf gezählt, auch fehlgeschlagene.
- Der Zähler springt am Monatsersten auf 0 (Kalendermonat).
- Zähler und letzte Werte überstehen einen Neustart.
- Bei ungenauen Werten oder leeren Sensoren: Logs unter `custom_components.wettercom_sonne` prüfen.
- Das Icon liegt in `custom_components/wettercom_sonne/brand/` und wird von Home Assistant ab 2026.3 direkt verwendet.
