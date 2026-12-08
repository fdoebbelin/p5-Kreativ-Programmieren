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

# 41 Das Perzeptron

Im Gehirn verarbeiten Milliarden von Nervenzellen, den **Neuronen**, gemeinsam Informationen. Jedes einzelne ist einfach: Es empfängt Signale von anderen Neuronen, gewichtet sie und „feuert“, wenn die Summe groß genug ist. 1958 baute Frank Rosenblatt ein künstliches Neuron nach diesem Vorbild, das **Perzeptron**. Es ist der Urahn aller heutigen neuronalen Netze. In diesem Modul programmierst du ein Perzeptron und siehst ihm beim Lernen zu.

## Lernziele

- Du verstehst ein Neuron als gewichtete Summe mit anschließender Entscheidung.
- Du trainierst ein Perzeptron mit überwachtem Lernen: Beispiel zeigen, Fehler messen, Gewichte anpassen.
- Du erklärst, warum ein Perzeptron einen Bias braucht.
- Du liest aus den Gewichten die Trennlinie ab, die das Perzeptron gelernt hat.
- Du erkennst die Grenze des Perzeptrons: Es kann nur trennen, was sich mit einer Geraden trennen lässt.

```python
%load_ext p5magic
```

## Teil 1: Die Aufgabe

Ein Perzeptron soll Punkte in zwei Gruppen einteilen: Punkte **oberhalb** einer Linie und Punkte **unterhalb**. Für uns ist das leicht, wir kennen die Linie ja. Das Perzeptron soll es aus Beispielen lernen, ohne die Linie zu kennen.

Damit die Rechnung übersichtlich bleibt, verwenden wir ein eigenes Koordinatensystem: `x` und `y` laufen von −1 bis +1, und `y` zeigt nach **oben**. Die Funktion `pixel` rechnet in Bildschirmkoordinaten um. Die gesuchte Linie ist `y = 0.4·x + 0.1`.

Jeder Punkt bekommt eine **Beschriftung** (englisch *label*): +1 für oberhalb, −1 für unterhalb. Solche beschrifteten Beispiele heißen **Trainingsdaten**.

```python
%%p5 500 500
const linie = (x) => 0.4 * x + 0.1;
let punkte = [];

function pixel(x, y) {
  return [map(x, -1, 1, 0, width), map(y, -1, 1, height, 0)];
}

function setup() {
  createCanvas(500, 500);
  for (let i = 0; i < 200; i++) {
    const x = random(-1, 1);
    const y = random(-1, 1);
    punkte.push({ x, y, label: y > linie(x) ? 1 : -1 });
  }
}

function draw() {
  background(250);
  stroke(0);
  strokeWeight(2);
  const [x1, y1] = pixel(-1, linie(-1));
  const [x2, y2] = pixel(1, linie(1));
  line(x1, y1, x2, y2);

  strokeWeight(1);
  for (const p of punkte) {
    const [px, py] = pixel(p.x, p.y);
    fill(p.label === 1 ? color(40, 90, 200) : color(220, 120, 0));
    circle(px, py, 12);
  }
  noStroke();
  fill(0);
  text("blau: +1 (oberhalb)   orange: −1 (unterhalb)", 8, 18);
}
```

## Teil 2: Ein Neuron rechnet

Ein Perzeptron bekommt **Eingaben**, hier die Koordinaten `x` und `y` eines Punktes. Jede Eingabe wird mit einem **Gewicht** multipliziert, und alles wird addiert. Ist die Summe positiv, lautet die Antwort +1, sonst −1. Diese Entscheidungsfunktion heißt **Aktivierungsfunktion**.

<!-- #region -->
```javascript
summe = x * w0 + y * w1;
antwort = summe >= 0 ? 1 : -1;
```
<!-- #endregion -->

Das ganze Wissen des Perzeptrons steckt in den Gewichten. Am Anfang sind sie zufällig, und das Perzeptron rät. Im Beispiel siehst du seine Antworten: Ein voller Kreis heißt richtig geraten, ein Ring falsch. Ein Klick würfelt neue Gewichte.

```python
%%p5 500 500
const linie = (x) => 0.4 * x + 0.1;
let punkte = [];
let gewichte;

function pixel(x, y) {
  return [map(x, -1, 1, 0, width), map(y, -1, 1, height, 0)];
}

function raten(eingaben) {
  let summe = 0;
  for (let i = 0; i < gewichte.length; i++) summe += eingaben[i] * gewichte[i];
  return summe >= 0 ? 1 : -1;
}

function setup() {
  createCanvas(500, 500);
  gewichte = [random(-1, 1), random(-1, 1)];
  for (let i = 0; i < 200; i++) {
    const x = random(-1, 1);
    const y = random(-1, 1);
    punkte.push({ x, y, label: y > linie(x) ? 1 : -1 });
  }
}

function mousePressed() {
  gewichte = [random(-1, 1), random(-1, 1)];
}

function draw() {
  background(250);
  stroke(0);
  strokeWeight(2);
  const [x1, y1] = pixel(-1, linie(-1));
  const [x2, y2] = pixel(1, linie(1));
  line(x1, y1, x2, y2);

  let richtig = 0;
  strokeWeight(2);
  for (const p of punkte) {
    const [px, py] = pixel(p.x, p.y);
    const geraten = raten([p.x, p.y]);
    const farbe = geraten === 1 ? color(40, 90, 200) : color(220, 120, 0);
    stroke(farbe);
    if (geraten === p.label) {
      fill(farbe);
      richtig++;
    } else {
      noFill();
    }
    circle(px, py, 12);
  }
  noStroke();
  fill(0);
  text(`Gewichte: ${gewichte.map((w) => w.toFixed(2)).join(", ")}   richtig: ${richtig} von ${punkte.length}`, 8, 18);
  text("Klick: neue zufällige Gewichte", 8, height - 8);
}
```

## Teil 3: Aus Fehlern lernen

Jetzt bringen wir dem Perzeptron etwas bei. Wir zeigen ihm einen Punkt, lassen es raten und vergleichen mit der richtigen Antwort. Der **Fehler** ist die Differenz:

| richtig | geraten | Fehler |
|---|---|---|
| +1 | +1 | 0 |
| −1 | −1 | 0 |
| +1 | −1 | +2 |
| −1 | +1 | −2 |

War die Antwort falsch, werden die Gewichte ein kleines Stück in die richtige Richtung verschoben, und zwar umso mehr, je größer die zugehörige Eingabe war:

<!-- #region -->
```javascript
gewichte[i] += fehler * eingaben[i] * lernrate;
```
<!-- #endregion -->

Die **Lernrate** bestimmt die Schrittweite. Ist sie zu groß, springen die Gewichte hin und her. Ist sie zu klein, dauert das Lernen ewig. Dieses Vorgehen heißt **überwachtes Lernen**: Ein Lehrer (die Beschriftung) sagt bei jedem Beispiel, was richtig gewesen wäre.

Im Beispiel wird in jedem Bild ein Punkt trainiert. Der Punkt, an dem gerade gelernt wird, ist schwarz umrandet.

```python
%%p5 500 500
const linie = (x) => 0.4 * x + 0.1;
const LERNRATE = 0.01;
let punkte = [];
let gewichte;
let schritt = 0;

function pixel(x, y) {
  return [map(x, -1, 1, 0, width), map(y, -1, 1, height, 0)];
}

function raten(eingaben) {
  let summe = 0;
  for (let i = 0; i < gewichte.length; i++) summe += eingaben[i] * gewichte[i];
  return summe >= 0 ? 1 : -1;
}

function trainieren(eingaben, ziel) {
  const fehler = ziel - raten(eingaben);
  for (let i = 0; i < gewichte.length; i++) gewichte[i] += fehler * eingaben[i] * LERNRATE;
}

function setup() {
  createCanvas(500, 500);
  gewichte = [random(-1, 1), random(-1, 1)];
  for (let i = 0; i < 200; i++) {
    const x = random(-1, 1);
    const y = random(-1, 1);
    punkte.push({ x, y, label: y > linie(x) ? 1 : -1 });
  }
}

function draw() {
  const aktuell = punkte[schritt % punkte.length];
  trainieren([aktuell.x, aktuell.y], aktuell.label);
  schritt++;

  background(250);
  stroke(0);
  strokeWeight(2);
  const [x1, y1] = pixel(-1, linie(-1));
  const [x2, y2] = pixel(1, linie(1));
  line(x1, y1, x2, y2);

  let richtig = 0;
  for (const p of punkte) {
    const [px, py] = pixel(p.x, p.y);
    const geraten = raten([p.x, p.y]);
    const farbe = geraten === 1 ? color(40, 90, 200) : color(220, 120, 0);
    stroke(farbe);
    strokeWeight(2);
    if (geraten === p.label) {
      fill(farbe);
      richtig++;
    } else {
      noFill();
    }
    circle(px, py, 12);
  }
  const [ax, ay] = pixel(aktuell.x, aktuell.y);
  noFill();
  stroke(0);
  strokeWeight(2);
  circle(ax, ay, 22);

  noStroke();
  fill(0);
  text(`Schritt ${schritt}   richtig: ${richtig} von ${punkte.length}`, 8, 18);
}
```

Wahrscheinlich wird das Perzeptron nicht ganz fehlerfrei. Einige Punkte in der Nähe der Linie bleiben falsch, egal wie lange es übt. Warum, klärt Teil 4.

## Teil 4: Der Bias und die gelernte Linie

Das Perzeptron aus Teil 3 hat ein grundsätzliches Problem. Liegt ein Punkt genau im Ursprung, bei `x = 0` und `y = 0`, ist die Summe immer 0, ganz gleich, welche Gewichte es hat. Seine Trennlinie muss also immer durch den Ursprung gehen. Unsere Linie `y = 0.4·x + 0.1` tut das aber nicht.

Die Lösung ist eine dritte Eingabe, die immer **1** ist, mit einem eigenen Gewicht. Sie heißt **Bias** (Verzerrung). Mit ihr kann die Trennlinie sich vom Ursprung lösen.

Jetzt lässt sich die gelernte Linie sogar aus den Gewichten ablesen. Das Perzeptron wechselt seine Antwort dort, wo die Summe genau 0 ist:

<!-- #region -->
```javascript
x * w0 + y * w1 + 1 * w2 = 0
// nach y umgestellt:
y = -(w0 / w1) * x - (w2 / w1)
```
<!-- #endregion -->

Diese Linie zeichnen wir gestrichelt ein. Du siehst, wie sie sich Schritt für Schritt an die echte Linie heranschiebt. Die Maus steuert die Lernrate. Ein Klick setzt die Gewichte zurück.

```python
%%p5 500 540
const linie = (x) => 0.4 * x + 0.1;
let punkte = [];
let gewichte;
let schritt = 0;

function pixel(x, y) {
  return [map(x, -1, 1, 0, width), map(y, -1, 1, 500, 0)];
}

function raten(eingaben) {
  let summe = 0;
  for (let i = 0; i < gewichte.length; i++) summe += eingaben[i] * gewichte[i];
  return summe >= 0 ? 1 : -1;
}

function trainieren(eingaben, ziel, lernrate) {
  const fehler = ziel - raten(eingaben);
  for (let i = 0; i < gewichte.length; i++) gewichte[i] += fehler * eingaben[i] * lernrate;
}

function zuruecksetzen() {
  gewichte = [random(-1, 1), random(-1, 1), random(-1, 1)];
  schritt = 0;
}

function setup() {
  createCanvas(500, 540);
  zuruecksetzen();
  for (let i = 0; i < 200; i++) {
    const x = random(-1, 1);
    const y = random(-1, 1);
    punkte.push({ x, y, label: y > linie(x) ? 1 : -1 });
  }
}

function mousePressed() {
  zuruecksetzen();
}

function draw() {
  const lernrate = map(mouseX, 0, width, 0.001, 0.1, true);
  for (let k = 0; k < 5; k++) {
    const p = punkte[schritt % punkte.length];
    trainieren([p.x, p.y, 1], p.label, lernrate); // dritte Eingabe: Bias
    schritt++;
  }

  background(250);
  stroke(0);
  strokeWeight(2);
  let [x1, y1] = pixel(-1, linie(-1));
  let [x2, y2] = pixel(1, linie(1));
  line(x1, y1, x2, y2);

  let richtig = 0;
  for (const p of punkte) {
    const [px, py] = pixel(p.x, p.y);
    const geraten = raten([p.x, p.y, 1]);
    const farbe = geraten === 1 ? color(40, 90, 200) : color(220, 120, 0);
    stroke(farbe);
    if (geraten === p.label) {
      fill(farbe);
      richtig++;
    } else {
      noFill();
    }
    circle(px, py, 12);
  }

  // gelernte Linie aus den Gewichten
  const [w0, w1, w2] = gewichte;
  const gelernt = (x) => -(w0 / w1) * x - w2 / w1;
  [x1, y1] = pixel(-1, gelernt(-1));
  [x2, y2] = pixel(1, gelernt(1));
  stroke(200, 40, 40);
  strokeWeight(2);
  drawingContext.setLineDash([8, 6]);
  line(x1, y1, x2, y2);
  drawingContext.setLineDash([]);

  noStroke();
  fill(250);
  rect(0, 500, width, 40);
  fill(0);
  text(`Schritt ${schritt}   richtig: ${richtig}/${punkte.length}   Lernrate: ${lernrate.toFixed(3)} (Maus waagrecht)`, 8, 518);
  text(`Gewichte: ${gewichte.map((w) => w.toFixed(3)).join(", ")}   Klick: zurücksetzen`, 8, 534);
}
```

`drawingContext` gibt Zugriff auf die Zeichenfläche des Browsers unter p5. Ihre Methode `setLineDash([8, 6])` zeichnet Linien gestrichelt: 8 Pixel Strich, 6 Pixel Lücke.

## Teil 5: Die Grenze des Perzeptrons

Das Perzeptron kann alles lernen, was sich mit **einer geraden Linie** trennen lässt. Das ist eine harte Grenze. Ein berühmtes Beispiel, an dem es scheitert, ist die **XOR-Funktion** (exklusives Oder): Sie ist 1, wenn **genau eine** von zwei Eingaben 1 ist.

| x | y | XOR |
|---|---|---|
| 0 | 0 | 0 |
| 1 | 0 | 1 |
| 0 | 1 | 1 |
| 1 | 1 | 0 |

Zeichnet man die vier Fälle auf, liegen die Einsen auf der einen Diagonale und die Nullen auf der anderen. Keine gerade Linie trennt sie. Das Beispiel zeigt Punkte nach diesem Muster: Blau sind Punkte, bei denen genau eine Koordinate positiv ist. Das Perzeptron trainiert und trainiert, aber es kommt nie über etwa drei Viertel richtige Antworten hinaus. Der Hintergrund zeigt, was das Perzeptron an jeder Stelle antworten würde. Er ist immer durch eine gerade Kante geteilt.

```python
%%p5 500 540
const LERNRATE = 0.01;
let punkte = [];
let gewichte = [];
let schritt = 0;
let bestes = 0;

function pixel(x, y) {
  return [map(x, -1, 1, 0, width), map(y, -1, 1, 500, 0)];
}

function raten(eingaben) {
  let summe = 0;
  for (let i = 0; i < gewichte.length; i++) summe += eingaben[i] * gewichte[i];
  return summe >= 0 ? 1 : -1;
}

function setup() {
  createCanvas(500, 540);
  gewichte = [random(-1, 1), random(-1, 1), random(-1, 1)];
  for (let i = 0; i < 200; i++) {
    const x = random(-1, 1);
    const y = random(-1, 1);
    punkte.push({ x, y, label: (x > 0) !== (y > 0) ? 1 : -1 }); // XOR
  }
}

function draw() {
  for (let k = 0; k < 10; k++) {
    const p = punkte[schritt % punkte.length];
    const fehler = p.label - raten([p.x, p.y, 1]);
    const e = [p.x, p.y, 1];
    for (let i = 0; i < 3; i++) gewichte[i] += fehler * e[i] * LERNRATE;
    schritt++;
  }

  background(250);
  noStroke();
  for (let gx = 0; gx < width; gx += 10) {
    for (let gy = 0; gy < 500; gy += 10) {
      const x = map(gx + 5, 0, width, -1, 1);
      const y = map(gy + 5, 0, 500, 1, -1);
      fill(raten([x, y, 1]) === 1 ? color(200, 215, 245) : color(250, 225, 195));
      rect(gx, gy, 10, 10);
    }
  }

  let richtig = 0;
  strokeWeight(2);
  for (const p of punkte) {
    const [px, py] = pixel(p.x, p.y);
    const farbe = p.label === 1 ? color(40, 90, 200) : color(220, 120, 0);
    stroke(farbe);
    fill(farbe);
    if (raten([p.x, p.y, 1]) === p.label) richtig++;
    circle(px, py, 10);
  }
  bestes = max(bestes, richtig);

  noStroke();
  fill(250);
  rect(0, 500, width, 40);
  fill(0);
  text(`Schritt ${schritt}   richtig: ${richtig}/${punkte.length}   bisher bestes Ergebnis: ${bestes}`, 8, 518);
  text("Die Punkte zeigen die richtige Antwort, der Hintergrund die des Perzeptrons.", 8, 534);
}
```

1969 bewiesen Marvin Minsky und Seymour Papert diese Grenze in einem einflussreichen Buch. Danach ging das Interesse an neuronalen Netzen für viele Jahre zurück. Die Lösung, mehrere Schichten von Neuronen hintereinander, ist das Thema von Modul 42.

## Teil 6: Ein Perzeptron zum Anfassen

Im Projekt baust du die Trainingsdaten selbst. Mit einem Klick setzt du einen Punkt. Die Taste `1` wählt die blaue Gruppe, `2` die orange. Das Perzeptron lernt ständig im Hintergrund, und der eingefärbte Hintergrund zeigt seine aktuelle Meinung über die ganze Fläche. So kannst du ausprobieren, welche Muster es lernen kann und welche nicht.

Das Perzeptron ist diesmal eine eigene **Klasse** mit den Methoden `raten` und `trainieren`. Statt der festen Antwort ±1 liefert es zusätzlich die Summe selbst. Daran sieht man, wie **sicher** es sich ist: Je weiter ein Ort von der Trennlinie entfernt liegt, desto größer ist die Summe, und desto kräftiger wird die Farbe.

Weitere Tasten: `c` löscht alle Punkte, `r` würfelt die Gewichte neu.

```python
%%p5 500 560
class Perzeptron {
  constructor(anzahl, lernrate) {
    this.lernrate = lernrate;
    this.gewichte = Array.from({ length: anzahl }, () => random(-1, 1));
  }

  summe(eingaben) {
    return eingaben.reduce((s, e, i) => s + e * this.gewichte[i], 0);
  }

  raten(eingaben) {
    return this.summe(eingaben) >= 0 ? 1 : -1;
  }

  trainieren(eingaben, ziel) {
    const fehler = ziel - this.raten(eingaben);
    this.gewichte = this.gewichte.map((w, i) => w + fehler * eingaben[i] * this.lernrate);
    return fehler !== 0;
  }
}

let perzeptron;
let punkte = [];
let gruppe = 1;
let schritt = 0;

function pixel(x, y) {
  return [map(x, -1, 1, 0, width), map(y, -1, 1, 500, 0)];
}

function setup() {
  createCanvas(500, 560);
  perzeptron = new Perzeptron(3, 0.02);
  // ein paar Startpunkte
  for (let i = 0; i < 6; i++) {
    punkte.push({ x: random(-0.9, -0.2), y: random(0.1, 0.9), label: 1 });
    punkte.push({ x: random(0.2, 0.9), y: random(-0.9, -0.1), label: -1 });
  }
}

function mousePressed() {
  if (mouseY < 500 && mouseX >= 0 && mouseX < width) {
    punkte.push({ x: map(mouseX, 0, width, -1, 1), y: map(mouseY, 0, 500, 1, -1), label: gruppe });
  }
}

function keyPressed() {
  if (key === "1") gruppe = 1;
  if (key === "2") gruppe = -1;
  if (key === "c") punkte = [];
  if (key === "r") perzeptron = new Perzeptron(3, 0.02);
}

function draw() {
  // in jedem Bild jeden Punkt einmal trainieren, in zufälliger Reihenfolge
  for (const p of shuffle([...punkte])) perzeptron.trainieren([p.x, p.y, 1], p.label);
  schritt++;

  background(250);
  noStroke();
  for (let gx = 0; gx < width; gx += 10) {
    for (let gy = 0; gy < 500; gy += 10) {
      const x = map(gx + 5, 0, width, -1, 1);
      const y = map(gy + 5, 0, 500, 1, -1);
      const s = perzeptron.summe([x, y, 1]);
      const staerke = constrain(abs(s) * 150, 20, 160);
      fill(s >= 0 ? color(40, 90, 200, staerke) : color(220, 120, 0, staerke));
      rect(gx, gy, 10, 10);
    }
  }
  const richtig = punkte.filter((p) => perzeptron.raten([p.x, p.y, 1]) === p.label).length;
  for (const p of punkte) {
    const [px, py] = pixel(p.x, p.y);
    stroke(255);
    strokeWeight(2);
    fill(p.label === 1 ? color(40, 90, 200) : color(220, 120, 0));
    circle(px, py, 14);
  }

  noStroke();
  fill(250);
  rect(0, 500, width, 60);
  fill(0);
  const name = gruppe === 1 ? "blau (1)" : "orange (2)";
  text(`Klick setzt einen Punkt der Gruppe ${name}.   Tasten: 1, 2, c löschen, r neu`, 8, 520);
  text(`richtig: ${richtig}/${punkte.length}   Gewichte: ${perzeptron.gewichte.map((w) => w.toFixed(2)).join(", ")}`, 8, 540);
}
```

`shuffle` aus p5 bringt ein Array in eine zufällige Reihenfolge. Das ist beim Training wichtig: Kommen die Beispiele immer in derselben Reihenfolge, gewöhnt sich das Perzeptron an die zuletzt gezeigten Punkte.

## Übung

1. Ändere in Teil 4 die Linie zu `y = -2·x + 0.5`. Findet das Perzeptron sie auch? Wie lange dauert es?
2. Lass in Teil 3 das Training nur so lange laufen, bis in einem ganzen Durchgang durch alle Punkte kein Fehler mehr passiert ist, und zeige dann „fertig“ an.
3. Zeichne in Teil 6 die Trennlinie des Perzeptrons als Linie ein, wie in Teil 4.
4. Bonus: Erweitere das Perzeptron in Teil 6 um zwei zusätzliche Eingaben `x²` und `y²`. Jetzt kann es auch einen Kreis von seiner Umgebung trennen. Probiere es aus, indem du blaue Punkte in die Mitte und orange Punkte außen herum setzt.

```python
%%p5 500 560
function setup() {
  createCanvas(500, 560);
}

function draw() {
  background(250);
}
```
