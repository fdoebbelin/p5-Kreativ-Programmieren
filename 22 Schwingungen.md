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

# 22 Schwingungen

Vieles in der Natur wiederholt sich: Ein Pendel schwingt hin und her, eine Feder federt, Wellen laufen über das Wasser. Für solche Bewegungen braucht man **Winkel** und die Funktionen **Sinus** und **Kosinus**. Lektion 11 hat sie eingeführt. Hier verbindest du sie mit Vektoren und Kräften aus den Modulen 20 und 21.

## Lernziele

- Du drehst Objekte mit Winkelgeschwindigkeit und Winkelbeschleunigung.
- Du richtest ein Objekt mit `heading()` nach seiner Bewegungsrichtung aus.
- Du rechnest zwischen Polarkoordinaten (Winkel, Radius) und kartesischen Koordinaten (x, y) um.
- Du beschreibst eine Schwingung mit Amplitude und Periode und baust daraus Wellen.
- Du simulierst eine Feder mit dem hookeschen Gesetz und ein Pendel mit einer Winkelbeschleunigung.

```python
%load_ext p5magic
```

## Teil 1: Drehen mit Tempo

Ein Winkel lässt sich genauso behandeln wie eine Position. Statt `pos`, `vel` und `acc` gibt es `winkel`, `winkelTempo` und `winkelBeschl`:

<!-- #region -->
```javascript
winkelTempo += winkelBeschl;
winkel += winkelTempo;
```
<!-- #endregion -->

Der Stab im Beispiel beschleunigt seine Drehung, solange die Maustaste gedrückt ist, und wird sonst durch eine Art Reibung (`winkelTempo *= 0.98`) langsam abgebremst.

```python
%%p5 500 400
let winkel = 0;
let winkelTempo = 0;

function setup() {
  createCanvas(500, 400);
}

function draw() {
  background(250);

  let winkelBeschl = 0;
  if (mouseIsPressed) winkelBeschl = 0.005;
  winkelTempo += winkelBeschl;
  winkelTempo *= 0.98;
  winkel += winkelTempo;

  translate(width / 2, height / 2);
  rotate(winkel);
  stroke(0);
  strokeWeight(3);
  line(-120, 0, 120, 0);
  fill(40, 90, 200);
  circle(-120, 0, 36);
  fill(220, 120, 0);
  circle(120, 0, 36);

  resetMatrix();
  noStroke();
  fill(0);
  text("Maustaste gedrückt halten: andrehen", 10, 20);
  text("Winkeltempo: " + winkelTempo.toFixed(3), 10, 40);
}
```

## Teil 2: In Fahrtrichtung zeigen

Ein Fahrzeug soll immer in die Richtung zeigen, in die es fährt. Diese Richtung steckt in der Geschwindigkeit, und ihr Winkel ist `vel.heading()`. Du hast das bei den Verfolgern in Modul 20 schon gesehen. Hier steuerst du ein kleines Auto mit den Pfeiltasten: Links und rechts lenken, oben gibt Gas.

Lenken heißt: Die Geschwindigkeit wird mit `rotate` gedreht. Ihre Länge bleibt gleich.

```python
%%p5 500 400
let pos, vel;

function setup() {
  createCanvas(500, 400);
  pos = createVector(width / 2, height / 2);
  vel = createVector(1, 0);
}

function draw() {
  background(250);

  if (keyIsDown(LEFT_ARROW)) vel.rotate(-0.06);
  if (keyIsDown(RIGHT_ARROW)) vel.rotate(0.06);
  if (keyIsDown(UP_ARROW)) vel.setMag(min(vel.mag() + 0.1, 6));
  else vel.setMag(max(vel.mag() * 0.99, 1));

  pos.add(vel);
  pos.x = (pos.x + width) % width;
  pos.y = (pos.y + height) % height;

  push();
  translate(pos.x, pos.y);
  rotate(vel.heading());
  rectMode(CENTER);
  stroke(0);
  fill(220, 60, 60);
  rect(0, 0, 36, 18, 4);
  fill(255);
  rect(10, 0, 8, 14, 2); // Windschutzscheibe vorne
  pop();

  noStroke();
  fill(0);
  text("Pfeiltasten: lenken und Gas geben (vorher in die Leinwand klicken)", 10, 20);
}

function keyPressed() {
  return false; // Seite nicht scrollen
}
```

## Teil 3: Polarkoordinaten

Bisher beschreiben wir Punkte mit `x` und `y`. Man kann einen Punkt aber auch mit einem **Winkel** und einem **Abstand** vom Ursprung beschreiben. Das sind **Polarkoordinaten**. Umgerechnet wird so:

<!-- #region -->
```javascript
const x = r * cos(winkel);
const y = r * sin(winkel);
```
<!-- #endregion -->

p5 kann das auch selbst: `p5.Vector.fromAngle(winkel, r)` liefert den Vektor direkt.

Lässt man den Winkel wachsen und den Radius gleich, entsteht ein Kreis. Lässt man auch den Radius langsam wachsen, entsteht eine **Spirale**. Mit der Maus änderst du, wie schnell der Radius wächst.

```python
%%p5 500 500
let winkel = 0;
let r = 0;

function setup() {
  createCanvas(500, 500);
  background(250);
  colorMode(HSB);
}

function draw() {
  translate(width / 2, height / 2);
  const wachstum = map(mouseX, 0, width, 0.05, 0.6);

  for (let i = 0; i < 5; i++) {
    const p = p5.Vector.fromAngle(winkel, r);
    noStroke();
    fill((winkel * 20) % 360, 70, 90);
    circle(p.x, p.y, 6);
    winkel += 0.05;
    r += wachstum;
  }

  if (r > width * 0.7) {
    r = 0;
    background(250);
  }
}
```

## Teil 4: Schwingungen und Wellen

Eine **harmonische Schwingung** ist eine Bewegung, die einer Sinuskurve folgt. Zwei Zahlen beschreiben sie:

- die **Amplitude**: wie weit sie von der Mitte ausschlägt (in Pixeln),
- die **Periode**: wie lange eine vollständige Schwingung dauert (in Bildern).

<!-- #region -->
```javascript
const x = amplitude * sin(TWO_PI * frameCount / periode);
```
<!-- #endregion -->

Zeichnet man viele schwingende Punkte nebeneinander und gibt jedem einen etwas größeren Startwinkel, entsteht eine **Welle**. Oben siehst du einen einzelnen schwingenden Körper, darunter eine Welle. Die Maus verändert Amplitude (senkrecht) und Wellenlänge (waagrecht).

```python
%%p5 600 400
function setup() {
  createCanvas(600, 400);
}

function draw() {
  background(250);

  // Einzelne Schwingung
  const amplitude = 100;
  const periode = 120;
  const x = amplitude * sin((TWO_PI * frameCount) / periode);
  stroke(0);
  strokeWeight(2);
  line(width / 2, 80, width / 2 + x, 80);
  fill(40, 90, 200);
  circle(width / 2 + x, 80, 30);

  // Welle
  const wellenAmplitude = map(mouseY, 0, height, 10, 100);
  const abstandWinkel = map(mouseX, 0, width, 0.05, 0.4);
  let startWinkel = frameCount * 0.05;
  noStroke();
  fill(220, 120, 0, 180);
  for (let px = 0; px <= width; px += 20) {
    const y = 260 + wellenAmplitude * sin(startWinkel);
    circle(px, y, 18);
    startWinkel += abstandWinkel;
  }
}
```

## Teil 5: Eine Feder

Die Bewegung in Teil 4 ist mit `sin` vorgegeben. Eine echte Feder schwingt aber, weil eine **Kraft** wirkt. Das **hookesche Gesetz** beschreibt sie: Die Kraft ist umso stärker, je weiter die Feder aus ihrer Ruhelänge gedehnt ist, und zeigt zurück zur Ruhelage.

<!-- #region -->
```javascript
// F = -k · Dehnung
const feder = p5.Vector.sub(gewicht.pos, aufhaengung);
const dehnung = feder.mag() - ruheLaenge;
feder.setMag(-k * dehnung);
```
<!-- #endregion -->

Zusammen mit der Schwerkraft und der Klasse aus Modul 21 schwingt das Gewicht von selbst. Ein Dämpfungsfaktor (`vel.mult(0.99)`) sorgt dafür, dass die Schwingung langsam ausklingt. Ziehe das Gewicht mit der Maus und lass es los.

```python
%%p5 500 450
class Gewicht {
  constructor(x, y) {
    this.pos = createVector(x, y);
    this.vel = createVector(0, 0);
    this.acc = createVector(0, 0);
    this.masse = 2;
    this.gezogen = false;
  }

  kraftAnwenden(kraft) {
    this.acc.add(kraft.copy().div(this.masse));
  }

  bewegen() {
    if (this.gezogen) {
      this.pos.set(mouseX, mouseY);
      this.vel.mult(0);
    } else {
      this.vel.add(this.acc);
      this.vel.mult(0.99); // Dämpfung
      this.pos.add(this.vel);
    }
    this.acc.mult(0);
  }

  zeichnen() {
    stroke(0);
    strokeWeight(2);
    fill(this.gezogen ? color(220, 120, 0) : color(40, 90, 200));
    circle(this.pos.x, this.pos.y, 40);
  }
}

const k = 0.05;
const ruheLaenge = 150;
let aufhaengung, gewicht;

function setup() {
  createCanvas(500, 450);
  aufhaengung = createVector(width / 2, 20);
  gewicht = new Gewicht(width / 2 + 100, 200);
}

function draw() {
  background(250);

  const feder = p5.Vector.sub(gewicht.pos, aufhaengung);
  const dehnung = feder.mag() - ruheLaenge;
  feder.setMag(-k * dehnung);
  gewicht.kraftAnwenden(feder);
  gewicht.kraftAnwenden(createVector(0, 0.2 * gewicht.masse));
  gewicht.bewegen();

  stroke(0);
  strokeWeight(2);
  line(aufhaengung.x, aufhaengung.y, gewicht.pos.x, gewicht.pos.y);
  fill(80);
  rect(aufhaengung.x - 15, aufhaengung.y - 10, 30, 10);
  gewicht.zeichnen();
}

function mousePressed() {
  if (dist(mouseX, mouseY, gewicht.pos.x, gewicht.pos.y) < 20) {
    gewicht.gezogen = true;
  }
}

function mouseReleased() {
  gewicht.gezogen = false;
}
```

## Teil 6: Pendelwelle

Ein Pendel ist ein Gewicht an einem starren Stab. Es schwingt, weil die Schwerkraft es zur Mitte zurückzieht. Statt mit Vektoren rechnet man hier einfacher mit dem **Winkel** des Pendels, wie in Teil 1. Die Physik liefert die Winkelbeschleunigung:

<!-- #region -->
```javascript
winkelBeschl = (-g / laenge) * sin(winkel);
```
<!-- #endregion -->

Die Länge steht im Nenner: **Lange Pendel schwingen langsamer als kurze.** Daraus entsteht ein verblüffendes Kunstwerk, die **Pendelwelle**. Fünfzehn Pendel hängen nebeneinander. Ihre Längen sind so gewählt, dass in derselben Zeit jedes eine Schwingung mehr macht als sein längerer Nachbar. Alle starten im gleichen Winkel. Zuerst laufen sie als Welle auseinander, dann entstehen Schlangenlinien, Muster in zwei und drei Reihen, und nach einer vollen Runde schwingen alle wieder gemeinsam.

Für die Längen nutzen wir die Formel für die Schwingungsdauer eines Pendels, `T = 2π · sqrt(laenge / g)`, nach der Länge umgestellt. Sie gilt genau genommen nur für kleine Ausschläge. Bei 30 Grad schwingt ein Pendel knapp 2 % langsamer. Das klingt wenig, aber nach 40 Schwingungen wären die Pendel deutlich aus dem Takt. Der Faktor `korrektur` gleicht das aus.

Wir schauen von oben auf die Pendelreihe: Jedes Pendel ist eine Zeile, seine Kugel bewegt sich waagrecht mit dem Ausschlag hin und her. Oben hängt das längste, unten das kürzeste Pendel. Klicke, um alle Pendel neu zu starten.

```python
%%p5 600 450
const g = 0.4;
const ANZAHL = 15;
const ZYKLUS = 3600;   // Bilder, bis alle wieder gleichauf sind (etwa 1 Minute)
const START = 30;      // Schwingungen des längsten Pendels pro Zyklus
const AUSSCHLAG = Math.PI / 6; // Startwinkel 30 Grad (Math.PI, weil p5-Konstanten erst in setup bereitstehen)

class Pendel {
  constructor(laenge, farbton) {
    this.laenge = laenge;
    this.farbton = farbton;
    this.neuStarten();
  }

  neuStarten() {
    this.winkel = AUSSCHLAG;
    this.winkelTempo = 0;
  }

  bewegen() {
    const winkelBeschl = (-g / this.laenge) * sin(this.winkel);
    this.winkelTempo += winkelBeschl;
    this.winkel += this.winkelTempo;
  }

  ausschlag() {
    return this.laenge * sin(this.winkel);
  }
}

let pendel = [];

function setup() {
  createCanvas(600, 450);
  colorMode(HSB);
  // große Ausschläge verlängern die Schwingungsdauer etwas
  const korrektur = 1 + sq(AUSSCHLAG) / 16 + (11 * pow(AUSSCHLAG, 4)) / 3072;
  for (let i = 0; i < ANZAHL; i++) {
    const periode = ZYKLUS / (START + i);                      // in Bildern
    const laenge = g * sq(periode / (TWO_PI * korrektur));      // T = 2π·sqrt(l/g)
    pendel.push(new Pendel(laenge, map(i, 0, ANZAHL, 180, 330)));
  }
}

function mousePressed() {
  for (const p of pendel) p.neuStarten();
}

function draw() {
  background(230, 40, 12);
  const mitte = width / 2;
  const groessteLaenge = pendel[0].laenge;

  for (let i = 0; i < ANZAHL; i++) {
    const p = pendel[i];
    p.bewegen();
    const y = 40 + i * 26;
    // Ausschlag auf die Bildbreite skalieren
    const x = mitte + (p.ausschlag() / (groessteLaenge * sin(AUSSCHLAG))) * 220;

    stroke(0, 0, 60);
    strokeWeight(1);
    line(mitte, y, x, y);
    noStroke();
    fill(p.farbton, 70, 95);
    circle(x, y, 20);
  }

  fill(0, 0, 100);
  text("Klicken: neu starten", 10, height - 10);
}
```

Nach einer halben Minute bilden die Pendel zwei Reihen, die gegeneinander schwingen. Nach 3600 Bildern, also etwa einer Minute, sind alle wieder gleichauf. Probiere aus, was passiert, wenn du `korrektur` auf 1 setzt.

## Übung

1. Gib dem Stab in Teil 1 eine Winkelbeschleunigung, die vom Mausabstand zur Mitte abhängt.
2. Zeichne in Teil 3 statt Punkten eine Rose: Der Radius ist `200 * cos(4 * winkel)`. Probiere andere Zahlen statt 4.
3. Hänge in Teil 5 ein zweites Gewicht an das erste (eine Federkette). Das zweite Gewicht braucht eine eigene Feder, deren Aufhängung die Position des ersten ist, und die Gegenkraft wirkt auf das erste.
4. Bonus: Zeichne die Pendelwelle von vorne als echte Pendel mit Stäben. Die Aufhängungen liegen dann alle im selben Punkt, und nur die Länge unterscheidet sich.

```python
%%p5 600 450
function setup() {
  createCanvas(600, 450);
}

function draw() {
  background(250);
}
```
