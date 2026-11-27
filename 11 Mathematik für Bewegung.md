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

# 11 Mathematik für Bewegung

Hinter vielen schönen Effekten steckt ein bisschen Mathematik – aber keine Angst: Du musst nichts beweisen, nur ausprobieren. Diese Lektion stellt Werkzeuge vor, die Bewegungen natürlicher, Muster reicher und Zufall interessanter machen.

## Lernziele

- Du nutzt den Rest einer Division (`%`) für Wiederholungen.
- Du steuerst Wahrscheinlichkeiten mit `random`.
- Du erzeugst weiche, natürliche Zufallsbewegungen mit `noise`.
- Du lässt Dinge mit `sin` und `cos` schwingen und kreisen.
- Du zeichnest mit Rekursion selbstähnliche Formen.
- Du speicherst ein Raster in einem zweidimensionalen Array.

```python
%load_ext p5magic
```

## Modulo: der Rest

`a % b` ist der Rest, der bei der Division von `a` durch `b` übrig bleibt: `7 % 3` ist 1, `9 % 3` ist 0. Weil der Rest immer zwischen 0 und `b - 1` bleibt, eignet sich Modulo für alles, was sich wiederholt – Takte, Farbzyklen, Positionen, die am Rand neu beginnen.

```python
%%p5 400 200
function setup() {
  createCanvas(400, 200);
  noStroke();
}

function draw() {
  background(30);
  const x = (frameCount * 3) % width;        // läuft rechts hinaus und links wieder hinein
  fill(255);
  circle(x, 60, 30);

  for (let i = 0; i < 8; i++) {
    const aktiv = floor(frameCount / 15) % 8 === i;  // ein Lauflicht
    fill(aktiv ? color(255, 200, 0) : color(70));
    circle(40 + i * 45, 150, 30);
  }
}
```

## Wahrscheinlichkeiten

`random(1)` liefert eine Zahl zwischen 0 und 1. Prüft man, ob sie kleiner als 0,1 ist, trifft das in etwa 10 % der Fälle zu. So lassen sich Ereignisse mit einer bestimmten Wahrscheinlichkeit auslösen.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
  background(255);
  noStroke();
}

function draw() {
  const r = random(1);
  if (r < 0.6) {
    fill(100, 180, 255, 150);      // 60 %: kleiner blauer Punkt
    circle(random(width), random(height), 6);
  } else if (r < 0.9) {
    fill(255, 160, 0, 150);        // 30 %: mittlerer oranger Punkt
    circle(random(width), random(height), 14);
  } else {
    fill(220, 0, 80, 150);         // 10 %: großer roter Punkt
    circle(random(width), random(height), 30);
  }
}
```

Nach einer Weile zeigt das Bild die Verteilung: Blaue Punkte sind am häufigsten, rote am seltensten.

## Weicher Zufall: noise

`random` springt wild hin und her. Natürliche Bewegungen – ein Blatt im Wind, eine Hügelkette – ändern sich dagegen allmählich. Dafür gibt es `noise(t)`: Es liefert Werte zwischen 0 und 1, und benachbarte Eingaben ergeben ähnliche Ausgaben. Man wandert in kleinen Schritten durch `t` und bekommt eine sanfte Kurve.

```python
%%p5 400 300
let t = 0;

function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(240);

  // Oben: random springt
  stroke(220, 0, 80);
  noFill();
  beginShape();
  for (let x = 0; x < width; x += 5) {
    vertex(x, 30 + random(80));
  }
  endShape();

  // Unten: noise gleitet
  stroke(0, 120, 220);
  beginShape();
  for (let x = 0; x < width; x += 5) {
    vertex(x, 160 + noise(t + x * 0.01) * 120);
  }
  endShape();

  t += 0.01;
}
```

`beginShape`, `vertex` und `endShape` verbinden viele Punkte zu einer Linie. Je kleiner der Faktor (`0.01`), desto ruhiger die Kurve.

## Schwingen und Kreisen: sin und cos

`sin(winkel)` schwankt zwischen −1 und 1 hin und her, während der Winkel wächst. Multipliziert man mit einem Ausschlag und addiert eine Mitte, wird daraus ein Pendel. `cos` macht dasselbe, nur um eine Viertelschwingung versetzt. Zusammen beschreiben sie einen Kreis.

```python
%%p5 400 300
let winkel = 0;

function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(250);
  noStroke();

  // Schwingen: y folgt sin
  const y = 150 + sin(winkel) * 100;
  fill(220, 60, 60);
  circle(80, y, 30);

  // Kreisen: x mit cos, y mit sin
  const kx = 280 + cos(winkel) * 80;
  const ky = 150 + sin(winkel) * 80;
  stroke(200);
  noFill();
  circle(280, 150, 160);
  noStroke();
  fill(60, 60, 220);
  circle(kx, ky, 24);

  winkel += 0.04;
}
```

Viele Schwingungen nebeneinander, jede leicht versetzt, ergeben eine Welle:

```python
%%p5 400 200
function setup() {
  createCanvas(400, 200);
  noStroke();
}

function draw() {
  background(10, 30, 60);
  for (let x = 0; x <= width; x += 12) {
    const y = height / 2 + sin(frameCount * 0.05 + x * 0.03) * 50;
    fill(100, 200, 255);
    circle(x, y, 10);
  }
}
```

## Rekursion: Formen, die sich selbst enthalten

Eine **rekursive** Funktion ruft sich selbst auf – mit kleineren Werten, bis eine Abbruchbedingung erreicht ist. Ein Baum besteht aus einem Stamm, auf dem zwei kleinere Bäume sitzen; auf jedem davon wieder zwei kleinere, und so weiter.

```python
%%p5 400 400
function setup() {
  createCanvas(400, 400);
}

function draw() {
  background(250);
  const spreizung = map(mouseX, 0, width, 0, PI / 2);
  stroke(60, 40, 20);
  translate(width / 2, height);
  ast(110, spreizung);
}

function ast(laenge, spreizung) {
  strokeWeight(laenge / 10);
  line(0, 0, 0, -laenge);
  translate(0, -laenge);

  if (laenge > 8) {               // Abbruchbedingung
    push();
    rotate(spreizung);
    ast(laenge * 0.67, spreizung);
    pop();

    push();
    rotate(-spreizung);
    ast(laenge * 0.67, spreizung);
    pop();
  }
}
```

Bewege die Maus waagerecht, um die Äste zu spreizen. Ohne die Abbruchbedingung würde sich `ast` endlos selbst aufrufen – wie eine Schleife ohne Ende.

## Zweidimensionale Arrays

Ein Raster aus Zeilen und Spalten speichert man als Array von Arrays: `raster[zeile][spalte]`. So kann sich jede Zelle einen eigenen Wert merken.

```python
%%p5 400 400
const n = 20;
let raster = [];

function setup() {
  createCanvas(400, 400);
  for (let z = 0; z < n; z++) {
    raster[z] = [];
    for (let s = 0; s < n; s++) {
      raster[z][s] = random(255);
    }
  }
}

function draw() {
  const g = width / n;
  noStroke();
  for (let z = 0; z < n; z++) {
    for (let s = 0; s < n; s++) {
      raster[z][s] = (raster[z][s] + 2) % 255;   // jede Zelle läuft durch die Farben
      fill(raster[z][s], 120, 255 - raster[z][s]);
      rect(s * g, z * g, g, g);
    }
  }
}

function mousePressed() {
  const s = floor(mouseX / (width / n));
  const z = floor(mouseY / (height / n));
  if (z >= 0 && z < n && s >= 0 && s < n) {
    raster[z][s] = 0;
  }
}
```

`floor` rundet ab und rechnet so eine Mausposition in Zeile und Spalte um.

## Ausblick

p5.js kann noch viel mehr: Bilder und Töne laden, Text gestalten, Webcam-Bilder verarbeiten und mit `createCanvas(400, 400, WEBGL)` in drei Dimensionen zeichnen, wo `translate` und `rotate` eine z-Achse bekommen. Die Referenz unter [p5js.org/reference](https://p5js.org/reference/) beschreibt jede Funktion mit Beispiel.

## Übung

1. Lass einen Ball mit `noise` ziellos, aber weich über die Leinwand wandern.
2. Baue eine Uhr: Sekunden-, Minuten- und Stundenzeiger kreisen mit `cos` und `sin`. Die aktuelle Zeit liefern `second()`, `minute()` und `hour()`.
3. Bonus: Zeichne rekursiv Kreise, in denen jeweils zwei kleinere Kreise sitzen.

```python
%%p5 400 400
function setup() {
  createCanvas(400, 400);
}

function draw() {
  background(250);
}
```
