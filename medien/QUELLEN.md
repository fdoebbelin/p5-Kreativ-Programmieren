# Quellen der Medien

Die Sketches in Block D laden diese Dateien über jsDelivr direkt aus dem Repository, zum Beispiel
`https://cdn.jsdelivr.net/gh/fdoebbelin/p5-Kreativ-Programmieren@main/medien/katze.jpg`.
jsDelivr liefert sie mit CORS-Freigabe aus, deshalb darf ein Sketch ihre Pixel lesen.

| Datei | Inhalt | Urheber und Lizenz |
|---|---|---|
| `katze.jpg` | Katze Chelsea, Ausschnitt 450 × 300 | Stefan van der Walt, CC0 (aus den Beispieldaten von scikit-image) |
| `kaffee.jpg` | Kaffeetasse, verkleinert auf 450 × 300 | Rachel Michetti, CC0 (aus den Beispieldaten von scikit-image) |
| `planeten.json` | Durchmesser, Abstand, Umlaufzeit, Tageslänge und Temperatur der acht Planeten | Werte aus dem NASA Planetary Fact Sheet (gemeinfrei) |
| `kuesten.json` | Umrisse der Landflächen (`land`) und Binnenmeere (`seen`) als Listen von `[Länge, Breite]`, auf 0,1 Grad gerundet, Umrisse an der Datumsgrenze (±180°) geteilt | Natural Earth 1:110m (gemeinfrei), umgewandelt aus dem npm-Paket `world-atlas` 2.0.2 |
