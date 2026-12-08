---
jupyter:
  jupytext:
    text_representation:
      extension: .md
      format_name: markdown
  kernelspec:
    display_name: Python 3
    language: python
    name: python3
---

# 32 Generative Kunst mit Rauschen

Bei **generativer Kunst** malt nicht die Künstlerin oder der Künstler das Bild, sondern ein Programm. Der Mensch legt die Regeln fest, und das Programm erzeugt daraus unzählige Varianten. Das wichtigste Werkzeug dafür kennst du seit Lektion 11: `noise`, das Perlin-Rauschen. Es liefert Zufall, der sich weich und natürlich anfühlt. In diesem Modul lernst du es gründlich kennen und baust damit Landschaften, Strömungsbilder und endlos fließende Animationen.

## Lernziele

- Du steuerst mit `noiseDetail` und der Schrittweite, wie grob oder fein das Rauschen ist.
- Du verwendest zwei- und dreidimensionales Rauschen für Flächen und Animationen.
- Du lässt Teilchen ein Bild malen, indem du den Hintergrund nicht löschst.
- Du baust mit einem Kreis im Rauschraum eine Animation, die sich nahtlos wiederholt.
- Du machst ein generatives Bild mit `randomSeed` und `noiseSeed` wiederholbar.

```python
%load_ext p5magic
```

## Teil 1: Schrittweite und Oktaven

`noise(x)` liefert für jedes `x` eine Zahl zwischen 0 und 1. Benachbarte `x` ergeben ähnliche Werte. Wie ähnlich, hängt von der **Schrittweite** ab: Gehst du in Schritten von 0.005 voran, entsteht eine sanfte Hügellandschaft. Bei Schritten von 0.1 wird sie zackig.

Perlin-Rauschen ist aus mehreren Schichten zusammengesetzt, den **Oktaven**. Die erste Schicht liefert die großen Hügel, jede weitere feinere Details mit weniger Gewicht. `noiseDetail(oktaven, abfall)` legt fest, wie viele Schichten es gibt und wie stark jede weitere zählt.

Die Maus steuert beides: waagrecht die Schrittweite, senkrecht die Zahl der Oktaven.

```python
%%p5 600 400
function setup() {
  createCanvas(600, 400);
}

function draw() {
  background(250);
  const schritt = map(mouseX, 0, width, 0.002, 0.08, true);
  const oktaven = floor(map(mouseY, 0, height, 1, 9, true));
  noiseDetail(oktaven, 0.5);

  noStroke();
  fill(90, 140, 80);
  beginShape();
  vertex(0, height);
  for (let x = 0; x <= width; x += 2) {
    const y = map(noise(x * schritt), 0, 1, 50, height);
    vertex(x, y);
  }
  vertex(width, height);
  endShape(CLOSE);

  fill(0);
  text("Schrittweite: " + schritt.toFixed(3) + "   Oktaven: " + oktaven, 8, 18);
}
```

## Teil 2: Rauschen auf der Fläche

Mit zwei Eingaben, `noise(x, y)`, liefert das Rauschen für jeden Punkt einer Fläche einen Wert. Wir zerlegen die Leinwand in kleine Quadrate und färben jedes nach seinem Rauschwert. Je nach Farbwahl sehen wir Wolken, Marmor oder eine Landkarte.

Die Landkarte entsteht, indem wir die Werte in **Stufen** einteilen: unter 0.35 Wasser, dann Strand, Wiese, Wald, Fels und Schnee. Ein Klick erzeugt mit `noiseSeed` eine neue Welt. Da das Zeichnen aufwendig ist, geschieht es nur einmal. `noLoop()` hält `draw` danach an, und `redraw()` zeichnet nach einem Klick ein einziges neues Bild.

```python
%%p5 600 400
const ZELLE = 4;
const SKALA = 0.012;

function setup() {
  createCanvas(600, 400);
  noLoop();
}

function mousePressed() {
  noiseSeed(floor(random(100000)));
  redraw();
}

function farbe(h) {
  if (h < 0.35) return color(40, 80, 160);
  if (h < 0.40) return color(60, 110, 190);
  if (h < 0.42) return color(225, 210, 150);
  if (h < 0.55) return color(110, 170, 80);
  if (h < 0.65) return color(50, 120, 60);
  if (h < 0.72) return color(120, 110, 100);
  return color(245);
}

function draw() {
  noiseDetail(5, 0.5);
  noStroke();
  for (let x = 0; x < width; x += ZELLE) {
    for (let y = 0; y < height; y += ZELLE) {
      fill(farbe(noise(x * SKALA, y * SKALA)));
      rect(x, y, ZELLE, ZELLE);
    }
  }
  fill(0);
  text("Klick: neue Welt", 8, 18);
}
```

## Teil 3: Die dritte Dimension ist die Zeit

Gibt man `noise` eine dritte Eingabe und lässt sie langsam wachsen, verändert sich die ganze Fläche allmählich. Man bewegt sich sozusagen durch einen Würfel aus Rauschen und sieht in jedem Bild eine andere Scheibe.

Hier zeichnen wir viele waagrechte Linien übereinander. Jede Linie ist eine Reihe von Rauschwerten, die in der Mitte stärker ausschlagen als am Rand. Jede Linie verdeckt mit ihrer Füllfarbe die Linien dahinter. So entsteht der Eindruck einer bewegten Gebirgskette.

```python
%%p5 500 500
function setup() {
  createCanvas(500, 500);
  noiseDetail(4, 0.5);
}

function draw() {
  background(15);
  const zeit = frameCount * 0.01;
  stroke(240);
  strokeWeight(1.5);
  fill(15);

  for (let zeile = 0; zeile < 40; zeile++) {
    const grundY = 80 + zeile * 9;
    beginShape();
    for (let x = 60; x <= width - 60; x += 4) {
      // in der Mitte hoch, zum Rand hin flach
      const mitte = 1 - abs(x - width / 2) / (width / 2 - 60);
      const hoehe = pow(max(mitte, 0), 2) * 90;
      const y = grundY - noise(x * 0.02, zeile * 0.3, zeit) * hoehe;
      vertex(x, y);
    }
    endShape();
  }
}
```

Die Zeilen werden von oben nach unten gezeichnet. Jede neue Zeile liegt also weiter vorne und verdeckt mit ihrer dunklen Füllung die Spitzen der Zeilen dahinter.

## Teil 4: Teilchen malen ein Bild

In Modul 24 sind Agenten einem Flussfeld gefolgt. Jetzt lassen wir sie **malen**: Der Hintergrund wird nur einmal in `setup` gezeichnet und danach nie gelöscht. Jedes Teilchen hinterlässt eine fast durchsichtige Spur. Wo viele Teilchen entlangfließen, wird das Bild dichter.

Wir brauchen dafür kein gespeichertes Feld wie in Modul 24. Jedes Teilchen fragt `noise` an seiner eigenen Position nach dem Winkel. Die Geschwindigkeit ist direkt der Richtungsvektor, ohne Beschleunigung. Das ergibt besonders glatte Linien.

```python
%%p5 600 400
let teilchen = [];

function setup() {
  createCanvas(600, 400);
  background(245, 240, 230);
  for (let i = 0; i < 600; i++) {
    teilchen.push(createVector(random(width), random(height)));
  }
}

function draw() {
  stroke(30, 50, 90, 12);
  strokeWeight(1);
  for (const p of teilchen) {
    const winkel = noise(p.x * 0.004, p.y * 0.004) * TWO_PI * 2;
    const schritt = p5.Vector.fromAngle(winkel);
    const alt = p.copy();
    p.add(schritt);
    line(alt.x, alt.y, p.x, p.y);

    // wer die Leinwand verlässt, startet an zufälliger Stelle neu
    if (p.x < 0 || p.x > width || p.y < 0 || p.y > height) {
      p.set(random(width), random(height));
    }
  }
}
```

Die Deckkraft 12 von 255 ist entscheidend. Eine einzelne Spur ist kaum zu sehen. Erst hunderte übereinander ergeben die feinen Strömungslinien. Lass das Bild eine Minute laufen und beobachte, wie es dichter wird.

## Teil 5: Endlosschleifen im Rauschen

Manchmal soll eine Animation sich **nahtlos wiederholen**, zum Beispiel für ein animiertes Bild, das in einer Endlosschleife läuft. Mit `noise(frameCount * 0.01)` geht das nicht: Der Wert am Ende passt nicht zum Wert am Anfang.

Der Trick: Statt auf einer geraden Linie durch das Rauschen zu laufen, laufen wir auf einem **Kreis**. Nach einer vollen Runde sind wir wieder am Startpunkt und bekommen genau denselben Wert.

<!-- #region -->
```javascript
const t = (frameCount % DAUER) / DAUER * TWO_PI;    // 0 bis 2π
const wert = noise(radius * cos(t) + 100, radius * sin(t) + 100);
```
<!-- #endregion -->

Der Radius bestimmt, wie stark sich der Wert während einer Runde ändert. Im Beispiel ist jeder Punkt am Rand eines Blobs ein eigener Kreis im Rauschraum. Der Blob verformt sich wild und ist nach genau 240 Bildern wieder in seiner Ausgangsform. Der Balken unten zeigt, wo in der Schleife wir sind.

```python
%%p5 500 500
const DAUER = 240;

function setup() {
  createCanvas(500, 500);
  noiseDetail(3, 0.5);
}

function draw() {
  background(250);
  const t = ((frameCount % DAUER) / DAUER) * TWO_PI;
  const zeitX = cos(t) * 1.2;
  const zeitY = sin(t) * 1.2;

  translate(width / 2, height / 2);
  noStroke();
  fill(40, 90, 200, 200);
  beginShape();
  for (let w = 0; w < TWO_PI; w += 0.05) {
    // Ort auf dem Rand (cos w, sin w) und Ort in der Zeit (zeitX, zeitY)
    const n = noise(cos(w) + 2 + zeitX, sin(w) + 2 + zeitY);
    const r = map(n, 0, 1, 80, 220);
    vertex(r * cos(w), r * sin(w));
  }
  endShape(CLOSE);

  resetMatrix();
  fill(220, 120, 0);
  rect(0, height - 6, (t / TWO_PI) * width, 6);
}
```

Hier steckt ein weiterer Kreis: Auch der Rand des Blobs ist ein Kreis im Rauschraum. Würden wir den Winkel `w` direkt verwenden, passte der Wert bei `w = 2π` nicht zum Wert bei `w = 0`, und der Blob hätte eine Kante.

## Teil 6: Ein generatives Poster

Im Projekt entstehen Poster, die jedes Mal anders aussehen und trotzdem zusammenpassen. Das Programm würfelt eine **Startzahl** aus. Aus ihr folgen über `randomSeed` und `noiseSeed` alle weiteren Entscheidungen: die Farbpalette, die Form des Flussfelds und die Startpunkte der Linien. Dieselbe Startzahl ergibt immer dasselbe Poster. Das ist bei generativer Kunst üblich, damit man ein gelungenes Bild wiederfinden kann.

Die Linien werden diesmal nicht Bild für Bild gemalt, sondern jede in einem Rutsch: Eine Linie beginnt an einem zufälligen Punkt, folgt dem Feld, bis sie zu lang wird, eine andere Linie berührt oder die Leinwand verlässt. Damit sich Linien nicht kreuzen, merkt sich ein grobes Raster, welche Stellen schon belegt sind.

Ein Klick erzeugt ein neues Poster. Mit den Pfeiltasten links und rechts blätterst du zur vorigen und nächsten Startzahl.

```python
%%p5 500 650
const PALETTEN = [
  ["#264653", "#2a9d8f", "#e9c46a", "#f4a261", "#e76f51"],
  ["#03045e", "#0077b6", "#00b4d8", "#90e0ef", "#caf0f8"],
  ["#582f0e", "#7f4f24", "#936639", "#a68a64", "#b6ad90"],
  ["#ff006e", "#fb5607", "#ffbe0b", "#8338ec", "#3a86ff"],
];
const RAND = 40;
const ABSTAND = 6; // Mindestabstand zwischen Linien
let startzahl = 1;

function setup() {
  createCanvas(500, 650);
  noLoop();
}

function mousePressed() {
  startzahl = floor(random(1, 100000));
  redraw();
}

function keyPressed() {
  if (keyCode === LEFT_ARROW) startzahl = max(1, startzahl - 1);
  if (keyCode === RIGHT_ARROW) startzahl++;
  redraw();
  return false;
}

function draw() {
  randomSeed(startzahl);
  noiseSeed(startzahl);
  noiseDetail(3, 0.4);

  const palette = random(PALETTEN);
  const skala = random(0.002, 0.008);
  const verdrehung = random(1, 4);

  background(250, 247, 240);

  // belegt[s][z] merkt sich, ob in dieser Rasterzelle schon eine Linie verläuft
  const spalten = ceil(width / ABSTAND);
  const zeilen = ceil(height / ABSTAND);
  const belegt = [];
  for (let s = 0; s < spalten; s++) belegt[s] = new Array(zeilen).fill(false);

  noFill();
  strokeCap(ROUND);
  for (let versuch = 0; versuch < 1500; versuch++) {
    let x = random(RAND, width - RAND);
    let y = random(RAND, height - RAND);
    const punkte = [];
    const eigene = new Set();

    for (let schritt = 0; schritt < 300; schritt++) {
      const s = floor(x / ABSTAND);
      const z = floor(y / ABSTAND);
      if (x < RAND || x > width - RAND || y < RAND || y > height - RAND) break;
      if (belegt[s][z] && !eigene.has(s + "," + z)) break;
      eigene.add(s + "," + z);
      punkte.push([x, y]);
      const winkel = noise(x * skala, y * skala) * TWO_PI * verdrehung;
      x += cos(winkel) * 2;
      y += sin(winkel) * 2;
    }

    if (punkte.length < 20) continue; // zu kurze Linien weglassen
    for (const zelle of eigene) {
      const [s, z] = zelle.split(",").map(Number);
      belegt[s][z] = true;
    }
    stroke(random(palette));
    strokeWeight(random([1.5, 2.5, 4]));
    beginShape();
    for (const [px, py] of punkte) vertex(px, py);
    endShape();
  }

  noStroke();
  fill(40);
  textSize(12);
  text("Nr. " + startzahl + "   (Klick: neu, Pfeiltasten: blättern)", RAND, height - 15);
}
```

Einige Werkzeuge sind neu:

- `random(PALETTEN)` mit einem Array wählt ein zufälliges Element daraus.
- `new Array(zeilen).fill(false)` legt ein Array mit `zeilen` Einträgen an, die alle `false` sind.
- Ein `Set` ist eine Sammlung ohne Doppelte. Hier merkt es sich, welche Rasterzellen die gerade entstehende Linie schon selbst belegt hat. Sonst würde sie sofort an ihrem eigenen Anfang anhalten.
- `zelle.split(",").map(Number)` zerlegt den Text `"12,7"` wieder in die Zahlen 12 und 7. Mehr zu `map` in Modul 35.

## Übung

1. Ergänze Teil 2 um eine Steuerung mit den Pfeiltasten, mit der du über die Landkarte wanderst. Verschiebe dafür die Rauschkoordinaten um einen Versatz.
2. Färbe in Teil 4 die Spuren je nach Startposition unterschiedlich, zum Beispiel links blau und rechts rot.
3. Baue eine eigene Endlosschleife wie in Teil 5: Viele Punkte auf einem Raster bewegen sich auf kleinen Kreisen, deren Radius aus dem Rauschen kommt.
4. Bonus: Erweitere das Poster um eine zweite Ebene: Bevor die Linien gezeichnet werden, füllen ein paar große, halbdurchsichtige Kreise aus der Palette den Hintergrund.

```python
%%p5 500 650
function setup() {
  createCanvas(500, 650);
}

function draw() {
  background(250);
}
```
