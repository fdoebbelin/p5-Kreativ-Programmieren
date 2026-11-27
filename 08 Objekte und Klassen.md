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

# 08 Objekte und Klassen

In Lektion 07 lagen die Daten des Balls in globalen Variablen, sein Verhalten in Funktionen. Für einen Ball geht das. Für zwei Bälle braucht man schon doppelt so viele Variablen – und für zwanzig wird es unhaltbar. Eine **Klasse** bündelt Daten und Verhalten zu einem Bauplan, aus dem man beliebig viele Objekte herstellen kann.

## Lernziele

- Du beschreibst ein Ding durch seine Daten (Eigenschaften) und sein Verhalten (Methoden).
- Du schreibst eine Klasse mit `constructor` und Methoden.
- Du erzeugst Objekte mit `new` und übergibst ihnen Startwerte.

```python
%load_ext p5magic
```

## Daten und Verhalten

Was macht einen Ball aus?

- **Daten:** Position, Geschwindigkeit, Größe, Farbe
- **Verhalten:** sich bewegen, an Rändern abprallen, sich zeichnen

Eine Klasse schreibt beides an einem Ort auf. Man kann sie sich als Ausstechform vorstellen: Die Form selbst ist kein Keks, aber mit ihr entstehen beliebig viele Kekse, die alle gleich gebaut sind und doch jeder für sich existieren.

## Die erste Klasse

```python
%%p5 400 300
class Ball {
  constructor() {
    this.x = width / 2;
    this.y = height / 2;
    this.vx = 3;
    this.vy = 2;
    this.d = 30;
  }

  bewegen() {
    this.x += this.vx;
    this.y += this.vy;
  }

  abprallen() {
    if (this.x < this.d / 2 || this.x > width - this.d / 2) this.vx *= -1;
    if (this.y < this.d / 2 || this.y > height - this.d / 2) this.vy *= -1;
  }

  zeichnen() {
    fill(255, 100, 0);
    circle(this.x, this.y, this.d);
  }
}

let ball;

function setup() {
  createCanvas(400, 300);
  ball = new Ball();
}

function draw() {
  background(240);
  ball.bewegen();
  ball.abprallen();
  ball.zeichnen();
}
```

Die Bausteine im Einzelnen:

- **`class Ball { ... }`** definiert den Bauplan. Klassennamen schreibt man groß.
- **`constructor()`** läuft einmal, wenn ein neues Objekt entsteht, und legt die Startwerte fest.
- **`this`** bedeutet „dieses Objekt“. `this.x` ist das x *dieses* Balls, nicht irgendeines anderen.
- **Methoden** wie `bewegen()` sind Funktionen, die zum Objekt gehören.
- **`new Ball()`** stellt ein Objekt nach dem Bauplan her.

Das Objekt wird in `setup` erzeugt, nicht oben bei `let ball;`: Erst nach `createCanvas` stehen `width` und `height` fest.

## Startwerte übergeben

Damit nicht alle Bälle gleich aussehen, nimmt der Konstruktor Parameter an:

```python
%%p5 400 300
class Ball {
  constructor(x, y, d, farbe) {
    this.x = x;
    this.y = y;
    this.d = d;
    this.farbe = farbe;
    this.vx = random(-3, 3);
    this.vy = random(-3, 3);
  }

  aktualisieren() {
    this.x += this.vx;
    this.y += this.vy;
    if (this.x < this.d / 2 || this.x > width - this.d / 2) this.vx *= -1;
    if (this.y < this.d / 2 || this.y > height - this.d / 2) this.vy *= -1;
  }

  zeichnen() {
    noStroke();
    fill(this.farbe);
    circle(this.x, this.y, this.d);
  }
}

let rot;
let blau;
let gelb;

function setup() {
  createCanvas(400, 300);
  rot = new Ball(100, 100, 50, color(230, 60, 60));
  blau = new Ball(300, 200, 30, color(60, 90, 230));
  gelb = new Ball(200, 150, 70, color(240, 200, 40));
}

function draw() {
  background(30);
  for (const b of [rot, blau, gelb]) {
    b.aktualisieren();
    b.zeichnen();
  }
}
```

Drei Objekte, ein Bauplan. Jedes hat seine eigenen Werte und bewegt sich unabhängig. Die Schleife `for (const b of [...])` geht der Reihe nach alle Objekte in der Liste durch – Listen sind das Thema der nächsten Lektion.

## Objekte, die reagieren

Methoden können auch Fragen beantworten. Diese Blase weiß selbst, ob die Maus über ihr ist, und platzt beim Klick.

```python
%%p5 400 300
class Blase {
  constructor(x, y) {
    this.x = x;
    this.y = y;
    this.d = random(40, 90);
    this.geplatzt = false;
  }

  enthaelt(px, py) {
    return dist(px, py, this.x, this.y) < this.d / 2;
  }

  aufsteigen() {
    this.y -= 1;
    this.x += random(-1, 1);
    if (this.y < -this.d) this.y = height + this.d;
  }

  zeichnen() {
    if (this.geplatzt) return;
    stroke(255);
    fill(this.enthaelt(mouseX, mouseY) ? color(255, 255, 255, 120) : color(150, 200, 255, 80));
    circle(this.x, this.y, this.d);
  }
}

let a;
let b;

function setup() {
  createCanvas(400, 300);
  a = new Blase(130, 200);
  b = new Blase(270, 250);
}

function draw() {
  background(20, 60, 120);
  a.aufsteigen();
  b.aufsteigen();
  a.zeichnen();
  b.zeichnen();
}

function mousePressed() {
  if (a.enthaelt(mouseX, mouseY)) a.geplatzt = true;
  if (b.enthaelt(mouseX, mouseY)) b.geplatzt = true;
}
```

## Übung

1. Schreibe eine Klasse `Auto` mit Position, Farbe und Geschwindigkeit. Es fährt von links nach rechts und taucht links wieder auf, wenn es rechts verschwindet.
2. Erzeuge drei Autos mit unterschiedlichen Farben und Geschwindigkeiten.
3. Bonus: Gib der Klasse eine Methode `bremsen()`, die beim Mausklick die Geschwindigkeit halbiert.

```python
%%p5 400 300
class Auto {
  constructor() {
  }
}

function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(120);
}
```
