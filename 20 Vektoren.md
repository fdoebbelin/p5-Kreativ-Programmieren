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

# 20 Vektoren

Mit diesem Modul beginnt der Block **Natur simulieren**. Er zeigt, wie man Bewegungen programmiert, die sich natürlich anfühlen: fallende Körper, schwingende Pendel, Funkenregen, ganze Vogelschwärme. Das wichtigste Werkzeug dafür ist der **Vektor**. In den Spieleklassikern hast du ihn schon benutzt. Hier lernst du ihn richtig kennen.

## Lernziele

- Du stellst dir einen Vektor als Pfeil mit Richtung und Länge vor.
- Du addierst, subtrahierst und skalierst Vektoren.
- Du bestimmst die Länge eines Vektors und setzt sie auf einen festen Wert.
- Du beschreibst Bewegung mit Position, Geschwindigkeit und Beschleunigung.
- Du unterscheidest Methoden, die einen Vektor verändern, von statischen Funktionen, die einen neuen liefern.

```python
%load_ext p5magic
```

## Teil 1: Ein Vektor ist ein Pfeil

Ein Vektor besteht aus zwei Zahlen, `x` und `y`. Man kann ihn als **Position** lesen („der Punkt bei 300, 200“) oder als **Verschiebung** („300 nach rechts, 200 nach unten“). Die zweite Sichtweise ist die wichtigere: Ein Vektor ist ein Pfeil mit einer **Richtung** und einer **Länge**.

Die Länge liefert `v.mag()` (von englisch *magnitude*, Betrag). Sie folgt aus dem Satz des Pythagoras: `sqrt(x² + y²)`.

Damit wir Vektoren sehen können, schreiben wir eine kleine Hilfsfunktion `pfeil`, die einen Vektor ab einem Startpunkt zeichnet. Die Spitze entsteht mit `rotate` wie in Lektion 03. `v.heading()` liefert den Winkel des Pfeils.

```python
%%p5 500 400
function pfeil(start, v, farbe) {
  push();
  stroke(farbe);
  strokeWeight(3);
  fill(farbe);
  translate(start.x, start.y);
  line(0, 0, v.x, v.y);
  rotate(v.heading());
  translate(v.mag(), 0);
  triangle(0, 0, -12, -6, -12, 6);
  pop();
}

function setup() {
  createCanvas(500, 400);
}

function draw() {
  background(250);
  const mitte = createVector(width / 2, height / 2);
  const v = createVector(mouseX - mitte.x, mouseY - mitte.y);

  pfeil(mitte, v, color(40, 90, 200));

  noStroke();
  fill(0);
  textSize(16);
  text("x: " + v.x.toFixed(0) + "   y: " + v.y.toFixed(0), 10, 24);
  text("Länge: " + v.mag().toFixed(1), 10, 46);
}
```

Bewege die Maus. Der Pfeil zeigt immer von der Mitte zur Maus. Beachte: Zeigt er nach oben, ist `y` negativ, denn die y-Achse der Leinwand zeigt nach unten.

## Teil 2: Addieren und Subtrahieren

**Addieren** heißt: Pfeile aneinanderhängen. `a.add(b)` setzt den Pfeil `b` an die Spitze von `a`. Das Ergebnis zeigt vom Anfang von `a` zur Spitze von `b`.

**Subtrahieren** beantwortet die Frage: Welcher Pfeil führt von `b` nach `a`? Das ist `a − b`. Genau so haben wir in Teil 1 den Pfeil von der Mitte zur Maus berechnet. Mit Vektoren schreibt man es kürzer.

Dabei gibt es eine Falle. `a.add(b)` und `a.sub(b)` **verändern `a`**. Braucht man `a` danach noch unverändert, gibt es zwei Auswege:

<!-- #region -->
```javascript
const summe = a.copy().add(b);         // erst kopieren, dann die Kopie verändern
const summe = p5.Vector.add(a, b);     // statische Funktion: liefert einen neuen Vektor
```
<!-- #endregion -->

Funktionen, die direkt an `p5.Vector` hängen, heißen **statisch**. Sie verändern keinen ihrer Eingänge.

```python
%%p5 500 400
function pfeil(start, v, farbe) {
  push();
  stroke(farbe);
  strokeWeight(3);
  fill(farbe);
  translate(start.x, start.y);
  line(0, 0, v.x, v.y);
  rotate(v.heading());
  translate(v.mag(), 0);
  triangle(0, 0, -12, -6, -12, 6);
  pop();
}

function setup() {
  createCanvas(500, 400);
}

function draw() {
  background(250);
  const start = createVector(60, 340);
  const a = createVector(200, -80);
  const b = createVector(mouseX - (start.x + a.x), mouseY - (start.y + a.y));
  const summe = p5.Vector.add(a, b);

  pfeil(start, a, color(40, 90, 200));                 // a: blau
  pfeil(p5.Vector.add(start, a), b, color(220, 120, 0)); // b: orange, an der Spitze von a
  pfeil(start, summe, color(30, 160, 60));             // a + b: grün

  noStroke();
  fill(0);
  textSize(15);
  text("blau: a   orange: b   grün: a + b", 10, 22);
}
```

Der orange Pfeil `b` endet immer an der Maus. Der grüne Pfeil `a + b` führt auf direktem Weg dorthin, unabhängig davon, wie `a` und `b` einzeln aussehen.

## Teil 3: Skalieren, Länge und Richtung

Mit `v.mult(2)` wird ein Pfeil doppelt so lang, mit `v.mult(0.5)` halb so lang, mit `v.mult(-1)` dreht er sich um. `v.div(n)` teilt entsprechend.

Oft interessiert nur die **Richtung** eines Vektors, nicht seine Länge. Dann bringt man ihn auf die Länge 1: `v.normalize()`. Einen solchen Vektor nennt man **Einheitsvektor**. Multipliziert man ihn danach mit einer Zahl, hat er genau diese Länge. Für beides zusammen gibt es eine Abkürzung:

<!-- #region -->
```javascript
v.setMag(80);    // gleiche Richtung, Länge genau 80
v.limit(80);     // nur kürzen, falls v länger als 80 ist
```
<!-- #endregion -->

Im Beispiel zeigen drei Pfeile zur Maus: der vollständige Vektor (grau), einer mit fester Länge 80 (blau) und einer, der höchstens 150 lang wird (orange).

```python
%%p5 500 400
function pfeil(start, v, farbe) {
  push();
  stroke(farbe);
  strokeWeight(3);
  fill(farbe);
  translate(start.x, start.y);
  line(0, 0, v.x, v.y);
  rotate(v.heading());
  translate(v.mag(), 0);
  triangle(0, 0, -12, -6, -12, 6);
  pop();
}

function setup() {
  createCanvas(500, 400);
}

function draw() {
  background(250);
  const mitte = createVector(width / 2, height / 2);
  const zurMaus = createVector(mouseX, mouseY).sub(mitte);

  pfeil(mitte, zurMaus, color(190));
  pfeil(mitte, zurMaus.copy().limit(150), color(220, 120, 0));
  pfeil(mitte, zurMaus.copy().setMag(80), color(40, 90, 200));

  noFill();
  stroke(220);
  circle(mitte.x, mitte.y, 160);
  circle(mitte.x, mitte.y, 300);
}
```

Die beiden Kreise zeigen die Grenzen: Der blaue Pfeil endet immer auf dem inneren Kreis, der orange nie außerhalb des äußeren.

## Teil 4: Bewegung mit Vektoren

Der springende Ball aus Lektion 05 brauchte vier Variablen: `x`, `y`, `xTempo`, `yTempo`. Mit Vektoren sind es zwei: die **Position** `pos` und die **Geschwindigkeit** `vel` (von englisch *velocity*). Eine Zeile bewegt den Ball, egal in welche Richtung:

<!-- #region -->
```javascript
pos.add(vel);
```
<!-- #endregion -->

Nur beim Abprallen brauchen wir die einzelnen Komponenten, denn an einer senkrechten Wand kehrt sich nur `vel.x` um.

```python
%%p5 500 400
let pos, vel;
const R = 20;

function setup() {
  createCanvas(500, 400);
  pos = createVector(100, 100);
  vel = createVector(3, 2.2);
}

function draw() {
  background(250);
  pos.add(vel);

  if (pos.x < R) vel.x = abs(vel.x);
  if (pos.x > width - R) vel.x = -abs(vel.x);
  if (pos.y < R) vel.y = abs(vel.y);
  if (pos.y > height - R) vel.y = -abs(vel.y);

  noStroke();
  fill(40, 90, 200);
  circle(pos.x, pos.y, R * 2);
}
```

Das Abprallen mit `abs` kennst du aus dem Mauerbrecher (Modul 14). Es verhindert, dass der Ball an der Wand kleben bleibt.

## Teil 5: Beschleunigung

Bisher ist die Geschwindigkeit konstant. Natürliche Bewegungen ändern aber ständig ihr Tempo: Ein Auto fährt an, ein Stein fällt immer schneller. Die Änderung der Geschwindigkeit heißt **Beschleunigung** (`acc`, von *acceleration*). Damit hat jedes bewegte Objekt drei Vektoren, und jedes Bild läuft gleich ab:

<!-- #region -->
```javascript
vel.add(acc);   // Beschleunigung ändert die Geschwindigkeit
vel.limit(6);   // höchstens so schnell
pos.add(vel);   // Geschwindigkeit ändert die Position
```
<!-- #endregion -->

Dieses Muster ist das Herz aller folgenden Module. Im Beispiel bekommt der Körper in jedem Bild eine kleine, zufällige Beschleunigung. `p5.Vector.random2D()` liefert einen Pfeil der Länge 1 in eine zufällige Richtung. Das Ergebnis ist ein nervöses, aber stetiges Umherirren. Am Rand taucht der Körper gegenüber wieder auf, wie das Schiff in Modul 15.

```python
%%p5 500 400
let pos, vel;

function setup() {
  createCanvas(500, 400);
  pos = createVector(width / 2, height / 2);
  vel = createVector(0, 0);
  background(250);
}

function draw() {
  // halbdurchsichtiger Hintergrund: alte Bilder verblassen langsam
  background(250, 25);

  const acc = p5.Vector.random2D().mult(0.4);
  vel.add(acc);
  vel.limit(4);
  pos.add(vel);

  pos.x = (pos.x + width) % width;
  pos.y = (pos.y + height) % height;

  noStroke();
  fill(40, 90, 200);
  circle(pos.x, pos.y, 16);
}
```

Ohne `vel.limit(4)` würde sich die Geschwindigkeit mit der Zeit aufschaukeln. Probiere es aus, indem du die Zeile auskommentierst.

## Teil 6: Verfolger

Jetzt soll ein Körper nicht zufällig, sondern **zur Maus** beschleunigen. Die Richtung zur Maus kennen wir aus Teil 2: Maus minus Position. Ihre Länge setzen wir mit `setMag` auf einen kleinen Wert, dann ist das die Beschleunigung:

<!-- #region -->
```javascript
const acc = p5.Vector.sub(maus, this.pos);   // Pfeil zur Maus
acc.setMag(this.antrieb);                     // nur die Richtung zählt
```
<!-- #endregion -->

Weil der Körper schon Geschwindigkeit hat, schießt er über die Maus hinaus, wird abgebremst, kehrt um und kreist um sie wie ein Mond. Viele solche Verfolger mit unterschiedlichem Antrieb und Höchsttempo ergeben einen lebendigen Schwarm. Jeder ist ein Objekt der Klasse `Verfolger` (Lektion 08), alle zusammen liegen in einem Array (Lektion 09).

```python
%%p5 600 450
class Verfolger {
  constructor() {
    this.pos = createVector(random(width), random(height));
    this.vel = createVector(0, 0);
    this.antrieb = random(0.1, 0.5);
    this.hoechstTempo = random(2, 7);
    this.farbton = random(180, 260);
  }

  bewegen(ziel) {
    const acc = p5.Vector.sub(ziel, this.pos);
    acc.setMag(this.antrieb);
    this.vel.add(acc);
    this.vel.limit(this.hoechstTempo);
    this.pos.add(this.vel);
  }

  zeichnen() {
    push();
    translate(this.pos.x, this.pos.y);
    rotate(this.vel.heading()); // in Flugrichtung drehen
    noStroke();
    fill(this.farbton, 70, 90);
    triangle(10, 0, -6, -5, -6, 5);
    pop();
  }
}

let verfolger = [];

function setup() {
  createCanvas(600, 450);
  colorMode(HSB);
  for (let i = 0; i < 25; i++) verfolger.push(new Verfolger());
}

function draw() {
  background(230, 30, 15, 0.3);
  const maus = createVector(mouseX, mouseY);
  for (const v of verfolger) {
    v.bewegen(maus);
    v.zeichnen();
  }
}
```

Drei Dinge lohnen einen genaueren Blick:

- `rotate(this.vel.heading())` dreht jedes Dreieck in seine Flugrichtung. Die Geschwindigkeit ist ja ein Pfeil, und `heading()` liefert seinen Winkel.
- `p5.Vector.sub(ziel, this.pos)` ist statisch. Würden wir `ziel.sub(this.pos)` schreiben, veränderten wir den Mausvektor, und alle folgenden Verfolger bekämen ein falsches Ziel.
- In `colorMode(HSB)` (Modul 14) ist der vierte Wert von `background` die Deckkraft zwischen 0 und 1. Daher die Leuchtspuren.

## Übung

1. Verändere Teil 5 so, dass die zufällige Beschleunigung von `noise` statt von `random2D` kommt. Tipp: `p5.Vector.fromAngle(noise(frameCount * 0.01) * TWO_PI * 2)`.
2. Die Verfolger fliehen vor der Maus, solange die Maustaste gedrückt ist. Es genügt, die Beschleunigung umzudrehen.
3. Zeichne in Teil 4 die Geschwindigkeit als Pfeil am Ball. Verwende `pfeil` aus Teil 1 und verlängere den Vektor zur besseren Sichtbarkeit mit `copy().mult(10)`.
4. Bonus: Jeder Verfolger hinterlässt eine Spur aus seinen letzten 20 Positionen. Speichere sie in einem Array (`push` und `shift`) und zeichne sie mit `beginShape`/`vertex`.

```python
%%p5 600 450
function setup() {
  createCanvas(600, 450);
}

function draw() {
  background(250);
}
```
