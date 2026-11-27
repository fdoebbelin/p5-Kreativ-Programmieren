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

# 07 Funktionen

Sketches werden schnell lang und unübersichtlich. Funktionen zerlegen ein Programm in benannte Teile, die man einzeln verstehen, testen und wiederverwenden kann.

## Lernziele

- Du definierst eigene Funktionen und rufst sie auf.
- Du übergibst Werte als Parameter.
- Du lieferst mit `return` ein Ergebnis zurück.
- Du zerlegst einen Sketch in Funktionen mit klaren Aufgaben.

```python
%load_ext p5magic
```

## Zerlegen statt Durchschreiben

Ein Sketch, der einen Ball bewegt, ihn an den Rändern abprallen lässt und ihn zeichnet, besteht aus drei Aufgaben. Packt man jede in eine eigene Funktion, liest sich `draw` wie eine Inhaltsangabe:

```python
%%p5 400 300
let x = 200;
let y = 150;
let vx = 3;
let vy = 2;

function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(240);
  bewegen();
  abprallen();
  zeichnen();
}

function bewegen() {
  x += vx;
  y += vy;
}

function abprallen() {
  if (x < 15 || x > width - 15) vx = -vx;
  if (y < 15 || y > height - 15) vy = -vy;
}

function zeichnen() {
  fill(0, 160, 120);
  circle(x, y, 30);
}
```

`setup` und `draw` sind auch nur Funktionen – mit dem Unterschied, dass p5.js sie selbst aufruft. Eigene Funktionen musst du selbst aufrufen.

## Parameter

Eine Funktion wird erst richtig nützlich, wenn sie mit verschiedenen Werten arbeiten kann. Diese Werte stehen bei der Definition als **Parameter** in den Klammern, beim Aufruf als **Argumente**.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
  background(30, 40, 80);
  for (let i = 0; i < 40; i++) {
    stern(random(width), random(height), random(4, 16));
  }
}

function stern(x, y, groesse) {
  push();
  translate(x, y);
  noStroke();
  fill(255, 240, 180);
  for (let i = 0; i < 5; i++) {
    triangle(0, -groesse, -groesse / 4, 0, groesse / 4, 0);
    rotate(TWO_PI / 5);
  }
  pop();
}
```

`push` und `pop` sorgen dafür, dass die Funktion keine Spuren im Koordinatensystem hinterlässt. So kann man sie gefahrlos überall aufrufen.

## Kopien, keine Originale

Zahlen werden als **Kopie** übergeben. Ändert die Funktion ihren Parameter, bleibt die Variable beim Aufrufer unverändert:

```python
%%p5 400 120
function verdoppeln(zahl) {
  zahl = zahl * 2;
  print("in der Funktion:", zahl);
}

function setup() {
  noCanvas();
  let wert = 5;
  verdoppeln(wert);
  print("beim Aufrufer:", wert);
}
```

Bei Objekten ist das anders: Die Funktion bekommt einen Verweis auf dasselbe Objekt und kann dessen Werte ändern.

## Rückgabewerte

Mit `return` liefert eine Funktion ein Ergebnis zurück, das der Aufrufer weiterverwenden kann. `return` beendet die Funktion sofort.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(250);
  const d = abstand(width / 2, height / 2, mouseX, mouseY);
  fill(istNah(d) ? color(255, 80, 80) : color(80, 80, 255));
  circle(width / 2, height / 2, 80);
  fill(0);
  text("Abstand: " + round(d), 10, 20);
}

function abstand(x1, y1, x2, y2) {
  const dx = x2 - x1;
  const dy = y2 - y1;
  return sqrt(dx * dx + dy * dy);
}

function istNah(d) {
  return d < 100;
}
```

`abstand` macht dasselbe wie das eingebaute `dist` – nach dem Satz des Pythagoras. Eine Funktion, die einen Wahrheitswert liefert, beginnt oft mit `ist` oder `hat`; so liest sich die Bedingung wie ein Satz.

## Eine Figur als Funktion

Mit Parametern für Position, Größe und Farbe wird eine Figur zum Stempel, den man beliebig oft setzen kann.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(200, 230, 255);
  figur(100, 180, 1, color(120, 200, 120));
  figur(250, 200, 0.6, color(255, 160, 80));
  figur(mouseX, mouseY, 0.8, color(200, 120, 255));
}

function figur(x, y, massstab, farbe) {
  push();
  translate(x, y);
  scale(massstab);
  fill(farbe);
  ellipse(0, 0, 100, 80);
  fill(255);
  circle(-20, -5, 26);
  circle(20, -5, 26);
  fill(0);
  circle(-18, -3, 10);
  circle(18, -3, 10);
  pop();
}
```

`scale(faktor)` vergrößert oder verkleinert alles, was danach gezeichnet wird. `color(r, g, b)` speichert eine Farbe in einer Variable.

## Übung

1. Schreibe eine Funktion `blume(x, y, blaetter)`, die eine Blume mit der angegebenen Zahl Blütenblätter zeichnet.
2. Pflanze mit einer Schleife eine Reihe Blumen mit unterschiedlich vielen Blättern.
3. Schreibe eine Funktion `istInKreis(px, py, kx, ky, d)`, die `true` liefert, wenn der Punkt im Kreis liegt. Nutze sie, um eine Blume beim Überfahren mit der Maus hervorzuheben.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(180, 230, 180);
}
```
