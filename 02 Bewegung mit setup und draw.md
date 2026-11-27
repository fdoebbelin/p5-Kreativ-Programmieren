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

# 02 Bewegung mit setup und draw

Bisher lief jeder Sketch einmal durch und war dann fertig. Jetzt kommt Leben hinein: Ein Programm, das immer wieder zeichnet, kann auf die Maus und die Tastatur reagieren.

## Lernziele

- Du kennst den Unterschied zwischen `setup` und `draw`.
- Du nutzt `mouseX`, `mouseY`, `pmouseX` und `pmouseY` für Zeichnungen, die der Maus folgen.
- Du reagierst mit `mousePressed` und `keyPressed` auf einzelne Ereignisse.

```python
%load_ext p5magic
```

## Zwei Funktionen, zwei Aufgaben

Ein p5.js-Sketch hat meist zwei Funktionen:

- **`setup()`** läuft **einmal** beim Start. Hier legst du die Leinwand an und stellst ein, was sich nie ändert.
- **`draw()`** läuft danach **immer wieder**, etwa 60-mal pro Sekunde. Jeder Durchlauf ist ein Einzelbild (*Frame*) – wie beim Daumenkino.

Die Variable `frameCount` zählt mit, wie viele Bilder schon gezeichnet wurden.

```python
%%p5 400 200
function setup() {
  createCanvas(400, 200);
  textSize(32);
  textAlign(CENTER, CENTER);
}

function draw() {
  background(250);
  fill(0);
  text("Bild Nr. " + frameCount, width / 2, height / 2);
}
```

## Der Maus folgen

`mouseX` und `mouseY` enthalten in jedem Bild die aktuelle Mausposition. Setzt du sie als Koordinaten ein, folgt die Form der Maus.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
  rectMode(CENTER);
}

function draw() {
  background(230);
  fill(255, 120, 0);
  rect(mouseX, mouseY, 60, 60);
}
```

Was passiert, wenn `background` fehlt? Dann wird das alte Bild nicht übermalt, und jede Position bleibt stehen. So wird aus dem Sketch ein Malprogramm:

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
  background(255);
  noStroke();
}

function draw() {
  fill(0, 100, 255, 40);
  circle(mouseX, mouseY, 30);
}
```

## Die vorige Mausposition

`pmouseX` und `pmouseY` (*p* wie *previous*) speichern die Mausposition aus dem **letzten** Bild. Eine Linie von dort zur aktuellen Position ergibt einen lückenlosen Strich – egal, wie schnell du die Maus bewegst. Der Abstand zwischen beiden Punkten verrät außerdem die Geschwindigkeit: Je schneller die Maus, desto dicker der Strich.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
  background(255);
}

function draw() {
  const tempo = abs(mouseX - pmouseX) + abs(mouseY - pmouseY);
  strokeWeight(1 + tempo / 4);
  stroke(40);
  line(pmouseX, pmouseY, mouseX, mouseY);
}
```

`abs()` liefert den Betrag einer Zahl, also immer einen positiven Wert.

## Ereignisse: Klicks und Tasten

Manche Dinge sollen nicht in jedem Bild passieren, sondern genau dann, wenn etwas geschieht. Dafür gibt es Ereignisfunktionen, die p5.js selbst aufruft:

- `mousePressed()` – einmal pro Mausklick
- `keyPressed()` – einmal pro Tastendruck; die Variable `key` enthält die Taste

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
  background(255);
  rectMode(CENTER);
}

function draw() {
  // draw bleibt leer, muss aber existieren, damit Ereignisse ankommen
}

function mousePressed() {
  fill(random(255), random(255), random(255));
  rect(mouseX, mouseY, 30, 30);
}

function keyPressed() {
  background(255);
  print("Taste gedrückt:", key);
}
```

Klicke ein paar Mal in die Leinwand, dann drücke eine beliebige Taste. `random(255)` liefert jedes Mal eine andere Zufallszahl zwischen 0 und 255 – mehr dazu in der nächsten Lektion.

## Übung

Nimm die Figur aus Lektion 01 (oder eine eigene) und bring sie in Bewegung:

1. Die Figur folgt der Maus. Tipp: Ersetze die feste Mitte (z. B. 200) durch `mouseX` und rechne alle anderen x-Werte relativ dazu, also `mouseX - 30` statt `170`.
2. Die Augenfarbe hängt von `mouseX` ab.
3. Bei einem Mausklick schreibt die Figur mit `print` einen Satz in die Ausgabe.

```python
%%p5 400 400
function setup() {
  createCanvas(400, 400);
}

function draw() {
  background(200, 230, 255);
  // Deine Figur
}
```
