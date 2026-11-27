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

# 01 Zeichnen auf der Leinwand

Bevor sich etwas bewegt, lernst du, ein ruhendes Bild zu zeichnen. Dafür brauchst du drei Dinge: ein Koordinatensystem, ein paar Grundformen und Farben.

## Lernziele

- Du kannst Punkte auf der Leinwand über x- und y-Koordinaten angeben.
- Du zeichnest Linien, Rechtecke, Ellipsen und Dreiecke.
- Du setzt Füll- und Linienfarben in Graustufen und RGB.

```python
%load_ext p5magic
```

## Das Koordinatensystem

Die Leinwand ist ein Raster aus Pixeln. Jedes Pixel hat eine Adresse aus zwei Zahlen: **x** zählt von links nach rechts, **y** von oben nach unten. Der Punkt `(0, 0)` liegt also in der **linken oberen Ecke** – anders als im Matheunterricht, wo y nach oben wächst.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
  background(240);

  // Ein paar Punkte mit ihrer Adresse beschriften
  strokeWeight(8);
  point(0, 0);
  point(200, 150);
  point(350, 50);
  point(50, 250);

  noStroke();
  fill(0);
  textSize(14);
  text("(0, 0)", 8, 20);
  text("(200, 150)", 210, 155);
  text("(350, 50)", 280, 75);
  text("(50, 250)", 60, 255);
}
```

Die Leinwand ist `width` Pixel breit und `height` Pixel hoch. Diese beiden Variablen stellt p5.js automatisch bereit, sobald `createCanvas` gelaufen ist.

## Grundformen

Jede Form ist eine Funktion. Die Zahlen in Klammern heißen **Argumente** und sagen, wo und wie groß die Form wird.

| Funktion | Argumente |
|---|---|
| `point(x, y)` | ein Punkt |
| `line(x1, y1, x2, y2)` | Linie von Punkt 1 zu Punkt 2 |
| `rect(x, y, breite, hoehe)` | Rechteck, `(x, y)` ist die linke obere Ecke |
| `ellipse(x, y, breite, hoehe)` | Ellipse, `(x, y)` ist der Mittelpunkt |
| `circle(x, y, durchmesser)` | Kreis um den Mittelpunkt `(x, y)` |
| `triangle(x1, y1, x2, y2, x3, y3)` | Dreieck aus drei Eckpunkten |

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
  background(255);

  line(20, 20, 380, 20);
  rect(20, 50, 120, 80);
  ellipse(250, 90, 160, 80);
  circle(80, 210, 100);
  triangle(200, 260, 260, 160, 320, 260);
}
```

Beachte den Unterschied: Beim Rechteck ist `(x, y)` eine **Ecke**, bei Ellipse und Kreis der **Mittelpunkt**. Mit `rectMode(CENTER)` misst auch das Rechteck vom Mittelpunkt aus – praktisch, wenn Formen übereinander zentriert sein sollen.

## Farben

Jede Form hat eine **Füllung** (`fill`) und eine **Kontur** (`stroke`). Beides gilt für alle Formen, die *danach* gezeichnet werden – wie ein Stift, den man einmal wechselt und dann behält.

- Eine Zahl von 0 bis 255 ist ein Grauton: 0 ist schwarz, 255 weiß.
- Drei Zahlen sind Rot, Grün und Blau (RGB), jeweils 0 bis 255.
- Eine vierte Zahl ist die Deckkraft (Alpha): 0 durchsichtig, 255 deckend.
- `noFill()` und `noStroke()` schalten Füllung oder Kontur ab, `strokeWeight(n)` setzt die Linienstärke.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
  background(30);

  noStroke();
  fill(255, 0, 0, 160);    // halbdurchsichtiges Rot
  circle(160, 130, 160);
  fill(0, 255, 0, 160);    // Grün
  circle(240, 130, 160);
  fill(0, 0, 255, 160);    // Blau
  circle(200, 200, 160);

  stroke(255);
  strokeWeight(4);
  noFill();
  rect(20, 20, 360, 260);
}
```

Die Reihenfolge zählt: Was später gezeichnet wird, liegt obenauf. p5.js arbeitet wie ein Maler, der Schicht um Schicht aufträgt.

## Eine Figur aus Grundformen

Mit wenigen Formen entsteht schon eine Figur. Zentrierte Rechtecke machen es einfacher, Teile übereinander auszurichten.

```python
%%p5 400 400
function setup() {
  createCanvas(400, 400);
  background(200, 230, 255);
  rectMode(CENTER);
  stroke(0);
  strokeWeight(2);

  // Körper
  fill(120, 200, 120);
  rect(200, 250, 100, 140, 20);

  // Kopf
  fill(150, 230, 150);
  ellipse(200, 140, 140, 110);

  // Augen
  fill(255);
  ellipse(170, 130, 36, 44);
  ellipse(230, 130, 36, 44);
  fill(0);
  circle(174, 134, 14);
  circle(226, 134, 14);

  // Fühler
  line(170, 90, 150, 50);
  line(230, 90, 250, 50);
  fill(255, 200, 0);
  circle(150, 50, 16);
  circle(250, 50, 16);

  // Beine
  line(180, 320, 170, 370);
  line(220, 320, 230, 370);
}
```

## Übung

1. Zeichne ein Haus: ein Rechteck als Wand, ein Dreieck als Dach, Rechtecke für Tür und Fenster.
2. Gib ihm Farben und setze eine Sonne mit `circle` in den Himmel.
3. Bonus: Probiere `arc(x, y, breite, hoehe, start, ende)` für einen lächelnden Mund. Winkel misst p5.js im Bogenmaß; `PI` ist ein halber Kreis.

```python
%%p5 400 400
function setup() {
  createCanvas(400, 400);
  background(180, 220, 255);
  // Dein Haus
}
```
