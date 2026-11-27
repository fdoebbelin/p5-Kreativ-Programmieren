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

# 03 Verschieben und Drehen

In Lektion 02 musstest du für eine bewegliche Figur jede Koordinate einzeln umrechnen. Das geht einfacher: Statt die Figur zu verschieben, verschiebst du das **Koordinatensystem**.

## Lernziele

- Du verschiebst den Ursprung mit `translate`.
- Du drehst Formen mit `rotate` um den Ursprung.
- Du sicherst und stellst den Zustand mit `push` und `pop` wieder her.

```python
%load_ext p5magic
```

## translate: den Ursprung verschieben

`translate(x, y)` legt den Punkt `(0, 0)` an eine neue Stelle. Alles, was danach gezeichnet wird, misst von dort aus. Eine Figur zeichnest du einmal um `(0, 0)` herum, und `translate` setzt sie an jede beliebige Position.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(235);
  translate(mouseX, mouseY);

  // Die Figur ist um (0, 0) herum gezeichnet
  fill(255, 200, 0);
  circle(0, 0, 80);
  fill(0);
  circle(-15, -10, 10);
  circle(15, -10, 10);
  noFill();
  arc(0, 5, 40, 30, 0, PI);
}
```

`translate` wirkt bis zum Ende von `draw`. Im nächsten Bild beginnt p5.js wieder mit dem ursprünglichen Koordinatensystem.

## rotate: um den Ursprung drehen

`rotate(winkel)` dreht das Koordinatensystem um den aktuellen Ursprung. Winkel misst p5.js standardmäßig im **Bogenmaß**: `PI` ist eine halbe, `TWO_PI` eine ganze Umdrehung. Wer lieber in Grad denkt, schaltet mit `angleMode(DEGREES)` um.

Weil `rotate` immer um `(0, 0)` dreht, verschiebt man fast immer zuerst mit `translate` zur Drehachse:

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
  angleMode(DEGREES);
  rectMode(CENTER);
}

function draw() {
  background(30);
  translate(width / 2, height / 2);
  rotate(frameCount);          // ein Grad pro Bild
  fill(0, 200, 255);
  rect(0, 0, 160, 40);
}
```

Probiere aus, was passiert, wenn du die Zeile mit `translate` löschst: Das Rechteck kreist dann um die linke obere Ecke.

## push und pop: Zustand sichern

`translate`, `rotate`, `fill` und `stroke` verändern den **Zustand**, der für alles Folgende gilt. Willst du nur ein einzelnes Teil drehen, sicherst du den Zustand vorher mit `push()` und stellst ihn mit `pop()` wieder her.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
  angleMode(DEGREES);
  rectMode(CENTER);
}

function draw() {
  background(250);

  push();
  translate(120, 150);
  rotate(frameCount * 2);
  fill(255, 80, 80);
  rect(0, 0, 80, 80);
  pop();

  push();
  translate(280, 150);
  rotate(-frameCount);
  fill(80, 80, 255);
  rect(0, 0, 80, 80);
  pop();

  // Hier gilt wieder das ursprüngliche Koordinatensystem
  fill(0);
  text("ungedreht", 10, 20);
}
```

`push` und `pop` treten immer paarweise auf – wie Klammern.

## Ein Windrad

Verschachtelte Transformationen bauen aus einfachen Teilen eine zusammengesetzte Bewegung. Das Windrad dreht sich, und die Maus bestimmt die Geschwindigkeit.

```python
%%p5 400 400
let winkel = 0;

function setup() {
  createCanvas(400, 400);
  angleMode(DEGREES);
}

function draw() {
  background(200, 230, 255);

  // Mast
  stroke(80);
  strokeWeight(8);
  line(200, 200, 200, 400);

  // Flügel
  translate(200, 200);
  rotate(winkel);
  noStroke();
  for (let i = 0; i < 4; i++) {
    fill(255, 100 + i * 40, 0);
    triangle(0, 0, 120, -20, 120, 20);
    rotate(90);
  }
  fill(60);
  circle(0, 0, 20);

  winkel += mouseX / 40;
}
```

Hier tauchen zwei Dinge auf, die erst später ausführlich kommen: die Variable `winkel` (Lektion 04) und die Schleife `for` (Lektion 06). Du kannst den Sketch trotzdem schon verändern – etwa die Zahl der Flügel.

## Übung

1. Lass die Figur aus der Übung von Lektion 02 mit `translate` der Maus folgen. Wie viel kürzer wird der Code?
2. Lass einen Teil der Figur (z. B. die Fühler oder einen Arm) mit `push`, `rotate` und `pop` wackeln.

```python
%%p5 400 400
function setup() {
  createCanvas(400, 400);
  angleMode(DEGREES);
}

function draw() {
  background(200, 230, 255);
  translate(mouseX, mouseY);
  // Deine Figur um (0, 0) herum
}
```
