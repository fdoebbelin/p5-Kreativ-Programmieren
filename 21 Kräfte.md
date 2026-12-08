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

# 21 Kräfte

In Modul 20 hast du gelernt, dass die Beschleunigung die Geschwindigkeit ändert und die Geschwindigkeit die Position. Offen blieb: **Woher kommt die Beschleunigung?** Die Antwort lieferte Isaac Newton vor über 300 Jahren: aus **Kräften**. Schwerkraft, Wind, Reibung und Anziehung sind Kräfte. Hier programmierst du eine kleine Physik-Werkstatt, die mit all diesen Kräften umgehen kann.

## Lernziele

- Du kennst das zweite newtonsche Gesetz: Beschleunigung = Kraft ÷ Masse.
- Du schreibst eine Klasse, die beliebig viele Kräfte aufsammeln kann.
- Du verstehst, warum die Beschleunigung in jedem Bild auf null gesetzt wird.
- Du programmierst Schwerkraft, Wind, Reibung, Luftwiderstand und gegenseitige Anziehung.

```python
%load_ext p5magic
```

## Teil 1: Kräfte aufsammeln

Newtons zweites Gesetz lautet **F = m · a**: Kraft gleich Masse mal Beschleunigung. Umgestellt nach der Beschleunigung:

<!-- #region -->
```javascript
a = F / m
```
<!-- #endregion -->

Wirken mehrere Kräfte gleichzeitig, addieren sich ihre Beschleunigungen. Deshalb bekommt unsere Klasse `Koerper` eine Methode `kraftAnwenden`, die jede Kraft durch die Masse teilt und zur Beschleunigung **addiert**. In `bewegen` wird die gesammelte Beschleunigung verbraucht und danach mit `mult(0)` auf null gesetzt. So beginnt jedes Bild mit einem leeren Kraftkonto.

Wichtig: `kraft.copy()` vor dem Teilen. Sonst veränderten wir den Kraftvektor des Aufrufers, wie in Modul 20 besprochen.

Als erste Kraft nehmen wir die **Schwerkraft**: ein Pfeil, der gerade nach unten zeigt. Am Boden prallt der Körper ab und verliert dabei etwas Schwung.

```python
%%p5 500 400
class Koerper {
  constructor(x, y, masse) {
    this.pos = createVector(x, y);
    this.vel = createVector(0, 0);
    this.acc = createVector(0, 0);
    this.masse = masse;
    this.r = sqrt(masse) * 10;
  }

  kraftAnwenden(kraft) {
    const a = kraft.copy().div(this.masse);
    this.acc.add(a);
  }

  bewegen() {
    this.vel.add(this.acc);
    this.pos.add(this.vel);
    this.acc.mult(0); // Kraftkonto leeren
  }

  raender() {
    if (this.pos.y > height - this.r) {
      this.pos.y = height - this.r;
      this.vel.y *= -0.9; // Abprall mit etwas Verlust
    }
  }

  zeichnen() {
    stroke(0);
    strokeWeight(2);
    fill(40, 90, 200, 180);
    circle(this.pos.x, this.pos.y, this.r * 2);
  }
}

let ball;

function setup() {
  createCanvas(500, 400);
  ball = new Koerper(width / 2, 50, 4);
}

function draw() {
  background(250);
  const schwerkraft = createVector(0, 0.4);
  ball.kraftAnwenden(schwerkraft);
  ball.bewegen();
  ball.raender();
  ball.zeichnen();
}
```

Der Ball springt und wird mit jedem Aufprall flacher. Der Faktor `-0.9` nimmt bei jedem Abprall ein Zehntel der Geschwindigkeit weg.

## Teil 2: Wind

Eine zweite Kraft hinzuzufügen ist jetzt eine einzige Zeile. Solange die Maustaste gedrückt ist, bläst Wind von links. Damit der Ball auch seitlich nicht verschwindet, prallt er nun an allen vier Rändern ab.

```python
%%p5 500 400
class Koerper {
  constructor(x, y, masse) {
    this.pos = createVector(x, y);
    this.vel = createVector(0, 0);
    this.acc = createVector(0, 0);
    this.masse = masse;
    this.r = sqrt(masse) * 10;
  }

  kraftAnwenden(kraft) {
    this.acc.add(kraft.copy().div(this.masse));
  }

  bewegen() {
    this.vel.add(this.acc);
    this.pos.add(this.vel);
    this.acc.mult(0);
  }

  raender() {
    if (this.pos.x < this.r) { this.pos.x = this.r; this.vel.x *= -0.9; }
    if (this.pos.x > width - this.r) { this.pos.x = width - this.r; this.vel.x *= -0.9; }
    if (this.pos.y > height - this.r) { this.pos.y = height - this.r; this.vel.y *= -0.9; }
  }

  zeichnen() {
    stroke(0);
    strokeWeight(2);
    fill(40, 90, 200, 180);
    circle(this.pos.x, this.pos.y, this.r * 2);
  }
}

let ball;

function setup() {
  createCanvas(500, 400);
  ball = new Koerper(100, 50, 4);
}

function draw() {
  background(250);
  ball.kraftAnwenden(createVector(0, 0.4));
  if (mouseIsPressed) {
    ball.kraftAnwenden(createVector(0.5, 0));
  }
  ball.bewegen();
  ball.raender();
  ball.zeichnen();

  noStroke();
  fill(0);
  text("Maustaste gedrückt halten: Wind", 10, 20);
}
```

## Teil 3: Masse

Jetzt lassen wir mehrere Körper mit unterschiedlicher Masse fallen. Bei Wind ist das Ergebnis wie erwartet: Leichte Körper werden stärker weggeblasen, denn dieselbe Kraft geteilt durch eine kleine Masse ergibt eine große Beschleunigung.

Bei der Schwerkraft gibt es eine Besonderheit. In der echten Welt fallen schwere und leichte Körper gleich schnell (ohne Luft). Der Grund: Die Erde zieht an einem schweren Körper auch stärker. Die Schwerkraft ist proportional zur Masse. Wir multiplizieren sie deshalb mit der Masse, bevor wir sie anwenden, und in `kraftAnwenden` wird wieder durch die Masse geteilt. Das Ergebnis ist für alle Körper dieselbe Fallbeschleunigung.

<!-- #region -->
```javascript
const schwerkraft = createVector(0, 0.2 * k.masse);
```
<!-- #endregion -->

```python
%%p5 500 400
class Koerper {
  constructor(x, y, masse) {
    this.pos = createVector(x, y);
    this.vel = createVector(0, 0);
    this.acc = createVector(0, 0);
    this.masse = masse;
    this.r = sqrt(masse) * 10;
  }

  kraftAnwenden(kraft) {
    this.acc.add(kraft.copy().div(this.masse));
  }

  bewegen() {
    this.vel.add(this.acc);
    this.pos.add(this.vel);
    this.acc.mult(0);
  }

  raender() {
    if (this.pos.x < this.r) { this.pos.x = this.r; this.vel.x *= -0.9; }
    if (this.pos.x > width - this.r) { this.pos.x = width - this.r; this.vel.x *= -0.9; }
    if (this.pos.y > height - this.r) { this.pos.y = height - this.r; this.vel.y *= -0.9; }
  }

  zeichnen() {
    stroke(0);
    strokeWeight(2);
    fill(40, 90, 200, 120);
    circle(this.pos.x, this.pos.y, this.r * 2);
  }
}

let koerper = [];

function setup() {
  createCanvas(500, 400);
  for (let i = 0; i < 5; i++) {
    koerper.push(new Koerper(60 + i * 90, 50, 1 + i * 2));
  }
}

function draw() {
  background(250);
  for (const k of koerper) {
    k.kraftAnwenden(createVector(0, 0.2 * k.masse)); // Schwerkraft ~ Masse
    if (mouseIsPressed) {
      k.kraftAnwenden(createVector(0.5, 0));         // Wind: für alle gleich
    }
    k.bewegen();
    k.raender();
    k.zeichnen();
  }
  noStroke();
  fill(0);
  text("Alle fallen gleich schnell. Wind (Maustaste) bläst die kleinen weiter.", 10, 20);
}
```

## Teil 4: Reibung

Rollt ein Körper über den Boden, bremst ihn die **Reibung**. Sie zeigt immer **entgegen der Bewegungsrichtung** und hat eine feste Stärke. Den Pfeil bauen wir in drei Schritten:

<!-- #region -->
```javascript
const reibung = this.vel.copy();   // Richtung der Bewegung
reibung.mult(-1);                   // umdrehen
reibung.setMag(0.15);               // feste Stärke
```
<!-- #endregion -->

Reibung wirkt nur, solange der Körper den Boden berührt. Klicke, um alle Körper mit einem Schubs nach rechts neu zu starten.

```python
%%p5 500 400
class Koerper {
  constructor(x, y, masse) {
    this.pos = createVector(x, y);
    this.vel = createVector(random(4, 10), 0);
    this.acc = createVector(0, 0);
    this.masse = masse;
    this.r = sqrt(masse) * 10;
  }

  kraftAnwenden(kraft) {
    this.acc.add(kraft.copy().div(this.masse));
  }

  amBoden() {
    return this.pos.y >= height - this.r - 1;
  }

  reibungAnwenden() {
    if (this.amBoden() && this.vel.mag() > 0.01) {
      const reibung = this.vel.copy().mult(-1).setMag(0.15 * this.masse);
      this.kraftAnwenden(reibung);
    }
  }

  bewegen() {
    this.vel.add(this.acc);
    this.pos.add(this.vel);
    this.acc.mult(0);
  }

  raender() {
    if (this.pos.x < this.r) { this.pos.x = this.r; this.vel.x *= -0.9; }
    if (this.pos.x > width - this.r) { this.pos.x = width - this.r; this.vel.x *= -0.9; }
    if (this.pos.y > height - this.r) { this.pos.y = height - this.r; this.vel.y *= -0.5; }
  }

  zeichnen() {
    stroke(0);
    strokeWeight(2);
    fill(220, 120, 0, 150);
    circle(this.pos.x, this.pos.y, this.r * 2);
  }
}

let koerper = [];

function neuStarten() {
  koerper = [];
  for (let i = 0; i < 4; i++) {
    koerper.push(new Koerper(40, 60 + i * 40, 2 + i * 2));
  }
}

function setup() {
  createCanvas(500, 400);
  neuStarten();
}

function mousePressed() {
  neuStarten();
}

function draw() {
  background(250);
  for (const k of koerper) {
    k.kraftAnwenden(createVector(0, 0.3 * k.masse));
    k.reibungAnwenden();
    k.bewegen();
    k.raender();
    k.zeichnen();
  }
  noStroke();
  fill(0);
  text("Klicken: neuer Schubs", 10, 20);
}
```

Weil die Reibung mit `setMag` auf eine feste Länge gesetzt wird, könnte sie einen fast stehenden Körper rückwärts schieben. Die Bedingung `this.vel.mag() > 0.01` verhindert das Zittern.

## Teil 5: Luftwiderstand

Wasser und Luft bremsen anders als Reibung: Je schneller ein Körper ist, desto stärker der Widerstand. Genauer wächst er mit dem **Quadrat** der Geschwindigkeit. Wer doppelt so schnell ist, spürt viermal so viel Widerstand.

<!-- #region -->
```javascript
const tempo = this.vel.mag();
const widerstand = this.vel.copy().mult(-1).setMag(c * tempo * tempo);
```
<!-- #endregion -->

In der unteren Hälfte liegt ein Wasserbecken mit dem Widerstandsbeiwert `c = 0.08`. Die Körper fallen schnell bis zur Oberfläche und werden dann stark abgebremst. Klicke für einen neuen Versuch.

```python
%%p5 500 400
class Koerper {
  constructor(x, y, masse) {
    this.pos = createVector(x, y);
    this.vel = createVector(0, 0);
    this.acc = createVector(0, 0);
    this.masse = masse;
    this.r = sqrt(masse) * 8;
  }

  kraftAnwenden(kraft) {
    this.acc.add(kraft.copy().div(this.masse));
  }

  bewegen() {
    this.vel.add(this.acc);
    this.pos.add(this.vel);
    this.acc.mult(0);
  }

  raender() {
    if (this.pos.y > height - this.r) {
      this.pos.y = height - this.r;
      this.vel.y *= -0.5;
    }
  }

  zeichnen() {
    stroke(0);
    strokeWeight(2);
    fill(220, 120, 0, 180);
    circle(this.pos.x, this.pos.y, this.r * 2);
  }
}

class Becken {
  constructor(y, c) {
    this.y = y;
    this.c = c;
  }

  enthaelt(k) {
    return k.pos.y > this.y;
  }

  widerstand(k) {
    const tempo = k.vel.mag();
    return k.vel.copy().mult(-1).setMag(this.c * tempo * tempo);
  }

  zeichnen() {
    noStroke();
    fill(60, 140, 220, 80);
    rect(0, this.y, width, height - this.y);
  }
}

let koerper = [];
let wasser;

function neuStarten() {
  koerper = [];
  for (let i = 0; i < 6; i++) {
    koerper.push(new Koerper(50 + i * 80, random(20, 80), random(1, 6)));
  }
}

function setup() {
  createCanvas(500, 400);
  wasser = new Becken(height / 2, 0.08);
  neuStarten();
}

function mousePressed() {
  neuStarten();
}

function draw() {
  background(250);
  wasser.zeichnen();
  for (const k of koerper) {
    if (wasser.enthaelt(k)) {
      k.kraftAnwenden(wasser.widerstand(k));
    }
    k.kraftAnwenden(createVector(0, 0.2 * k.masse));
    k.bewegen();
    k.raender();
    k.zeichnen();
  }
}
```

Die Reihenfolge ist wichtig: Erst den Widerstand berechnen (er hängt von der aktuellen Geschwindigkeit ab), dann die Schwerkraft dazu, dann bewegen. Schwere Körper sinken im Wasser schneller, weil der Widerstand nicht von der Masse abhängt, die Schwerkraft aber schon.

## Teil 6: Anziehung – ein Planetensystem

Die letzte Kraft ist die eindrucksvollste. Nach Newton zieht jeder Körper jeden anderen an. Die Stärke hängt von beiden Massen und vom Abstand ab:

<!-- #region -->
```javascript
// F = G · m1 · m2 / d²
const richtung = p5.Vector.sub(sonne.pos, planet.pos);
let d = richtung.mag();
d = constrain(d, 10, 200);               // zu kleine Abstände ergeben riesige Kräfte
const staerke = (G * sonne.masse * planet.masse) / (d * d);
richtung.setMag(staerke);
```
<!-- #endregion -->

Das `d²` im Nenner bedeutet: Halber Abstand, vierfache Kraft. Kommt ein Planet der Sonne sehr nahe, würde die Kraft riesig und er schösse davon. `constrain` begrenzt den Abstand für die Rechnung nach unten und nach oben.

Im Projekt kreisen Planeten um eine Sonne in der Mitte. Jeder bekommt am Anfang eine Geschwindigkeit **quer** zur Richtung zur Sonne, sonst würde er einfach hineinfallen. `richtung.rotate(HALF_PI)` dreht den Pfeil um 90 Grad. Ein Klick setzt an der Mausposition einen neuen Planeten ein. Jeder Planet merkt sich seine letzten Positionen und zeichnet sie als Spur.

```python
%%p5 600 500
const G = 1;

class Himmelskoerper {
  constructor(x, y, masse) {
    this.pos = createVector(x, y);
    this.vel = createVector(0, 0);
    this.acc = createVector(0, 0);
    this.masse = masse;
    this.r = sqrt(masse) * 2;
    this.spur = [];
    this.farbton = random(360);
  }

  kraftAnwenden(kraft) {
    this.acc.add(kraft.copy().div(this.masse));
  }

  anziehen(anderer) {
    const richtung = p5.Vector.sub(this.pos, anderer.pos);
    const d = constrain(richtung.mag(), 10, 200);
    const staerke = (G * this.masse * anderer.masse) / (d * d);
    richtung.setMag(staerke);
    anderer.kraftAnwenden(richtung);
  }

  bewegen() {
    this.vel.add(this.acc);
    this.pos.add(this.vel);
    this.acc.mult(0);
    this.spur.push(this.pos.copy());
    if (this.spur.length > 80) this.spur.shift();
  }

  zeichnen() {
    noFill();
    stroke(this.farbton, 60, 100, 0.5);
    strokeWeight(1.5);
    beginShape();
    for (const p of this.spur) vertex(p.x, p.y);
    endShape();

    noStroke();
    fill(this.farbton, 60, 100);
    circle(this.pos.x, this.pos.y, this.r * 2);
  }
}

let sonne;
let planeten = [];

function planetEinsetzen(x, y) {
  const p = new Himmelskoerper(x, y, random(4, 12));
  // Startgeschwindigkeit quer zur Richtung zur Sonne
  const quer = p5.Vector.sub(sonne.pos, p.pos);
  const abstand = quer.mag();
  quer.rotate(HALF_PI);
  quer.setMag(sqrt((G * sonne.masse) / max(abstand, 20)));
  p.vel = quer;
  planeten.push(p);
}

function setup() {
  createCanvas(600, 500);
  colorMode(HSB);
  sonne = new Himmelskoerper(width / 2, height / 2, 500);
  for (let i = 0; i < 6; i++) {
    const winkel = random(TWO_PI);
    const abstand = random(80, 220);
    planetEinsetzen(width / 2 + cos(winkel) * abstand, height / 2 + sin(winkel) * abstand);
  }
}

function mousePressed() {
  if (dist(mouseX, mouseY, sonne.pos.x, sonne.pos.y) > 30) {
    planetEinsetzen(mouseX, mouseY);
  }
}

function draw() {
  background(240, 60, 8);
  for (const p of planeten) {
    sonne.anziehen(p);
    p.bewegen();
    p.zeichnen();
  }
  noStroke();
  fill(50, 80, 100);
  circle(sonne.pos.x, sonne.pos.y, 40);

  fill(0, 0, 100);
  text("Klicken: neuer Planet   (" + planeten.length + " Planeten)", 10, 20);
}
```

Die Startgeschwindigkeit `sqrt(G · M / d)` ist genau die Geschwindigkeit, bei der ein Planet auf einer Kreisbahn bleibt. Weil `constrain` die Kraft verändert, werden die Bahnen trotzdem leicht elliptisch. Das macht das Bild lebendiger.

Die Sonne bewegt sich nicht, denn wir rufen für sie nie `bewegen` auf. In Wahrheit zieht natürlich auch jeder Planet die Sonne an. Das ist Übung 3.

## Übung

1. Ergänze in Teil 2 einen Wind, der mit `noise` langsam seine Stärke ändert, statt nur bei gedrückter Maustaste zu wehen.
2. Baue in Teil 5 ein zweites Becken mit Honig (großer Widerstandsbeiwert) über dem Wasser ein. Gib jedem Becken eine eigene Farbe.
3. Lass im Planetensystem auch die Planeten die Sonne anziehen (`p.anziehen(sonne)`) und bewege die Sonne. Was passiert, wenn die Sonne nur wenig schwerer ist als die Planeten?
4. Bonus: Alle Körper ziehen einander an. Verwende zwei verschachtelte Schleifen, die jedes Paar genau einmal betrachten, und starte mit drei gleich schweren Körpern.

```python
%%p5 600 500
function setup() {
  createCanvas(600, 500);
}

function draw() {
  background(250);
}
```
