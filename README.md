# TikTok Content

Ablage für einen TikTok-Kanal: Vorlagen, Skripte, Monatspläne und Medienlinks.

Kontodaten (Cloudinary-Name, Kanalname) stehen nur lokal in `konfig.json`, die nicht ins Repository gelangt. Vorlage: `konfig.beispiel.json`.

## So läuft es ab

1. **Monatsplan** in `monatsplaene/` anlegen (Datum, Thema, Produkt, Status)
2. **Skripte** in `skripte/JJJJ-MM/` schreiben, auf Basis der Vorlagen in `vorlagen/`
3. **Video** fertigstellen und in Cloudinary ablegen (Ordner `tiktok/JJJJ-MM`)
4. **Link** in `medien-links/` eintragen
5. **Einplanen** über Metricool, Status im Monatsplan auf „eingeplant“ setzen

## Ordner

| Ordner | Inhalt |
|---|---|
| `vorlagen/` | feste Muster für Skript, Bildtext und Hashtags |
| `skripte/` | fertige Sprechtexte, ein Unterordner pro Monat |
| `monatsplaene/` | ein Plan pro Monat |
| `medien-links/` | Cloudinary-Links zu jedem Video |
| `skill/` | der TikTok-Skill mit allen Vorgaben |

## Status im Monatsplan

`Idee` → `Skript fertig` → `Video fertig` → `eingeplant` → `veröffentlicht`
