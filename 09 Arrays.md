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

# 09 Arrays

Mit Klassen ist der Bauplan für viele Objekte fertig – aber für jedes Objekt brauchte es noch eine eigene Variable. Ein **Array** ist eine Liste, die beliebig viele Werte unter einem Namen speichert. Zusammen mit Schleifen und Klassen wird daraus das wichtigste Werkzeug dieses Kurses.

## Lernziele

- Du legst Arrays an, liest und änderst ihre Elemente über den Index.
- Du fügst Elemente mit `push` hinzu und entfernst sie mit `shift` und `splice`.
- Du durchläufst Arrays mit `for` und `for ... of`.
- Du verwaltest viele Objekte in einem Array.

```python
%load_ext p5magic
```

## Ein Array anlegen

<!-- #region -->
```javascript
const farben = ["rot", "grün", "blau"];
const zahlen = [];          // leeres Array
```
<!-- #endregion -->

Jedes Element hat eine Nummer, den **Index**. Gezählt wird ab **0**: `farben[0]` ist `"rot"`, `farben[2]` ist `"blau"`. `farben.length` gibt die Anzahl der Elemente an, hier 3. Das letzte Element hat also immer den Index `length - 1`.

```python
%%p5 400 160
function setup() {
  noCanvas();
  const tiere = ["Hund", "Katze", "Maus"];
  print("Erstes Tier:", tiere[0]);
  print("Anzahl:", tiere.length);

  tiere[1] = "Igel";           // Element ersetzen
  tiere.push("Fuchs");         // hinten anhängen
  print("Jetzt:", tiere);

  const erstes = tiere.shift(); // vorne entfernen
  print("Entfernt:", erstes, "– übrig:", tiere);
}
```

## Arrays durchlaufen

Mit einer `for`-Schleife über den Index erreichst du jedes Element. Brauchst du den Index nicht, ist `for ... of` kürzer:

```python
%%p5 400 200
const hoehen = [40, 120, 80, 160, 60, 140, 100];

function setup() {
  createCanvas(400, 200);
  background(255);
  const breite = width / hoehen.length;

  for (let i = 0; i < hoehen.length; i++) {
    fill(100, 150, 255);
    rect(i * breite, height - hoehen[i], breite - 4, hoehen[i]);
  }

  let summe = 0;
  for (const h of hoehen) {
    summe += h;
  }
  fill(0);
  text("Durchschnitt: " + round(summe / hoehen.length), 10, 20);
}
```

## Die Schlange

Ein Array kann die letzten Mauspositionen speichern. In jedem Bild kommt vorne die neue Position dazu; wird das Array zu lang, fällt die älteste heraus. Die gespeicherten Punkte ergeben einen Schweif.

```python
%%p5 400 300
const spur = [];
const laenge = 40;

function setup() {
  createCanvas(400, 300);
  noStroke();
}

function draw() {
  background(20);
  spur.push({ x: mouseX, y: mouseY });
  if (spur.length > laenge) {
    spur.shift();
  }

  for (let i = 0; i < spur.length; i++) {
    const p = spur[i];
    fill(0, 255, 150, map(i, 0, spur.length, 20, 255));
    circle(p.x, p.y, map(i, 0, spur.length, 4, 30));
  }
}
```

Der Index `i` steuert Größe und Deckkraft: Alte Punkte am Anfang des Arrays sind klein und blass, neue am Ende groß und kräftig.

## Viele Objekte

Jetzt fügt sich alles zusammen: eine Klasse als Bauplan, ein Array für die Objekte, eine Schleife, die sie alle bewegt und zeichnet.

```python
%%p5 400 300
class Tropfen {
  constructor(x, y) {
    this.x = x;
    this.y = y;
    this.vy = random(1, 3);
    this.d = random(4, 10);
  }

  fallen() {
    this.y += this.vy;
    this.vy += 0.05;
  }

  istUnten() {
    return this.y > height + this.d;
  }

  zeichnen() {
    fill(120, 180, 255);
    noStroke();
    ellipse(this.x, this.y, this.d, this.d * 2);
  }
}

const tropfen = [];

function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(40, 50, 70);
  tropfen.push(new Tropfen(random(width), -10));

  // Rückwärts laufen, damit das Entfernen keine Elemente überspringt
  for (let i = tropfen.length - 1; i >= 0; i--) {
    tropfen[i].fallen();
    tropfen[i].zeichnen();
    if (tropfen[i].istUnten()) {
      tropfen.splice(i, 1);
    }
  }

  fill(255);
  text("Tropfen: " + tropfen.length, 10, 20);
}
```

`splice(i, 1)` entfernt ein Element an der Stelle `i`. Warum rückwärts? Entfernt man beim Vorwärtslaufen das Element `i`, rutscht das nächste auf den Platz `i` – und die Schleife springt mit `i + 1` darüber hinweg.

Die Anzeige unten links zeigt, dass die Zahl der Tropfen stabil bleibt: Es kommen so viele hinzu, wie unten verschwinden.

## Mit der Maus Objekte erzeugen

```python
%%p5 400 300
class Funke {
  constructor(x, y) {
    this.x = x;
    this.y = y;
    const winkel = random(TWO_PI);
    const tempo = random(1, 5);
    this.vx = cos(winkel) * tempo;
    this.vy = sin(winkel) * tempo;
    this.leben = 255;
  }

  aktualisieren() {
    this.x += this.vx;
    this.y += this.vy;
    this.leben -= 4;
  }

  zeichnen() {
    noStroke();
    fill(255, 200, 50, this.leben);
    circle(this.x, this.y, 6);
  }
}

let funken = [];

function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(10);
  for (const f of funken) {
    f.aktualisieren();
    f.zeichnen();
  }
  funken = funken.filter((f) => f.leben > 0);
}

function mousePressed() {
  for (let i = 0; i < 60; i++) {
    funken.push(new Funke(mouseX, mouseY));
  }
}
```

Klicke in die Leinwand. `filter` erzeugt ein neues Array mit allen Elementen, für die die Bedingung wahr ist – eine kurze Alternative zum rückwärts laufenden `splice`. `cos` und `sin` verteilen die Funken in alle Richtungen; mehr dazu in Lektion 11.

## Übung

1. Erzeuge mit einer Schleife 20 Bälle aus der Klasse `Ball` (Lektion 08) und speichere sie in einem Array.
2. Bei jedem Mausklick kommt ein Ball an der Mausposition dazu.
3. Bonus: Ein Tastendruck entfernt den ältesten Ball.

```python
%%p5 400 300
const baelle = [];

function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(240);
}
```
