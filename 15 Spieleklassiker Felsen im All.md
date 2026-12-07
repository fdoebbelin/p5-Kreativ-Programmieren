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

# 15 Spieleklassiker: Felsen im All

Ein kleines Raumschiff treibt zwischen Felsbrocken durch die Schwerelosigkeit. Jeder Treffer zerlegt einen Brocken in zwei kleinere, bis nur noch Staub übrig ist. Spiele mit diesem Prinzip kamen Ende der 1970er-Jahre auf und wurden mit Linien statt Bildpunkten gezeichnet. Diesen Stil übernehmen wir: weiße Umrisse auf Schwarz.

Das Modul fasst vieles aus dem Kurs zusammen: Drehen mit `translate` und `rotate` (Lektion 03), Modulo und `sin`/`cos` (Lektion 11), Arrays mit `splice` (Lektion 09).

## Lernziele

- Du beschreibst Position, Geschwindigkeit und Beschleunigung mit Vektoren.
- Du drehst ein Objekt und bewegst es in Blickrichtung.
- Du lässt Objekte am Rand verschwinden und gegenüber wieder auftauchen.
- Du zeichnest unregelmäßige Formen mit `beginShape` und `vertex`.
- Du lässt Objekte in kleinere zerfallen.

```python
%load_ext p5magic
```

## Das Spielprinzip

Die Steuerung:

- **Pfeil links / rechts**: drehen
- **Pfeil hoch**: Schub
- **Leertaste**: schießen, nach Spielende: neues Spiel

Die Teile:

1. **Das Schiff dreht sich.**
2. **Schub und Trägheit**: Bewegung im All.
3. **Schießen.**
4. **Die Felsbrocken.**
5. **Treffer und Zerfall.**
6. **Alles zusammen** mit Wellen und Spielende.

## Teil 1: Das Schiff dreht sich

Das Schiff ist ein Dreieck, dessen Spitze nach rechts zeigt, also in Richtung des Winkels 0. Mit `translate` verschieben wir den Nullpunkt an die Position des Schiffs, mit `rotate` drehen wir das Koordinatensystem. Danach zeichnen wir das Dreieck immer gleich, um den Nullpunkt herum. `push` und `pop` sorgen dafür, dass Verschiebung und Drehung nur für das Schiff gelten.

Der Startwinkel ist `-HALF_PI`, also −90°: Das Schiff zeigt nach oben. Klicke in die Leinwand und drehe mit den Pfeiltasten.

```python
%%p5 640 480
let schiff;

function setup() {
  createCanvas(640, 480);
  schiff = { x: width / 2, y: height / 2, winkel: -HALF_PI };
}

function draw() {
  background(0);
  if (keyIsDown(LEFT_ARROW)) schiff.winkel -= 0.08;
  if (keyIsDown(RIGHT_ARROW)) schiff.winkel += 0.08;

  stroke(255);
  strokeWeight(1.5);
  noFill();
  push();
  translate(schiff.x, schiff.y);
  rotate(schiff.winkel);
  triangle(15, 0, -10, -8, -10, 8);
  pop();
}

function keyPressed() {
  return false; // Pfeiltasten und Leertaste sollen nicht die Seite verschieben
}
```

## Teil 2: Schub und Trägheit

Im All gibt es keine Bremse. Wer Schub gibt, wird schneller, und wer loslässt, treibt mit gleichem Tempo weiter. Das beschreiben drei Größen:

- **Position**: wo das Schiff ist,
- **Geschwindigkeit**: um wie viel sich die Position pro Bild ändert,
- **Beschleunigung**: um wie viel sich die Geschwindigkeit pro Bild ändert, hier der Schub.

Jede dieser Größen hat eine x- und eine y-Richtung. Dafür sind Vektoren gemacht (siehe auch Modul 13): `createVector(x, y)` erzeugt einen, `pos.add(vel)` addiert die Geschwindigkeit zur Position.

Den Schub in Blickrichtung liefert `p5.Vector.fromAngle(winkel)`. Das ist ein Pfeil der Länge 1, der in Richtung `winkel` zeigt. Mit `mult(0.15)` wird er kürzer, das Schiff beschleunigt also sanft. Ein wenig Reibung (`vel.mult(0.99)`) ist im echten All nicht vorhanden, macht das Schiff aber leichter steuerbar.

Fliegt das Schiff über den Rand, taucht es gegenüber wieder auf. Das erledigt der Modulo-Trick aus Modul 13: `(x + width) % width` bleibt immer zwischen 0 und `width`.

```python
%%p5 640 480
let schiff;

function setup() {
  createCanvas(640, 480);
  schiff = { pos: createVector(width / 2, height / 2), vel: createVector(0, 0), winkel: -HALF_PI };
}

function umbrechen(p) {
  p.x = (p.x + width) % width;
  p.y = (p.y + height) % height;
}

function draw() {
  background(0);

  if (keyIsDown(LEFT_ARROW)) schiff.winkel -= 0.08;
  if (keyIsDown(RIGHT_ARROW)) schiff.winkel += 0.08;
  if (keyIsDown(UP_ARROW)) {
    const schub = p5.Vector.fromAngle(schiff.winkel).mult(0.15);
    schiff.vel.add(schub);
  }
  schiff.vel.mult(0.99);
  schiff.pos.add(schiff.vel);
  umbrechen(schiff.pos);

  stroke(255);
  strokeWeight(1.5);
  noFill();
  push();
  translate(schiff.pos.x, schiff.pos.y);
  rotate(schiff.winkel);
  triangle(15, 0, -10, -8, -10, 8);
  // flackernde Flamme, solange Schub gegeben wird
  if (keyIsDown(UP_ARROW) && frameCount % 4 < 2) line(-10, 0, -18, 0);
  pop();

  noStroke();
  fill(255);
  text("Tempo: " + schiff.vel.mag().toFixed(1), 10, 20);
}

function keyPressed() {
  return false;
}
```

`vel.mag()` liefert die Länge des Vektors, also das Tempo. Probiere: Gib kurz Schub, drehe das Schiff um 180° und gib Gegenschub. So bremst man im All.

## Teil 3: Schießen

Ein Geschoss startet an der Position des Schiffs und fliegt mit festem Tempo in Blickrichtung. Damit es nicht ewig über den Bildschirm kreist, bekommt es eine Lebensdauer: `leben` zählt in jedem Bild eins herunter, bei 0 verschwindet es.

Wichtig ist `schiff.pos.copy()`. Ohne `copy` wären Geschoss und Schiff **derselbe** Vektor, und das Geschoss würde mit dem Schiff mitfahren.

```python
%%p5 640 480
let schiff;
let geschosse = [];

function setup() {
  createCanvas(640, 480);
  schiff = { pos: createVector(width / 2, height / 2), vel: createVector(0, 0), winkel: -HALF_PI };
}

function umbrechen(p) {
  p.x = (p.x + width) % width;
  p.y = (p.y + height) % height;
}

function keyPressed() {
  if (key === " ") {
    geschosse.push({
      pos: schiff.pos.copy(),
      vel: p5.Vector.fromAngle(schiff.winkel).mult(8),
      leben: 50, // so viele Bilder bleibt das Geschoss
    });
  }
  return false;
}

function draw() {
  background(0);

  if (keyIsDown(LEFT_ARROW)) schiff.winkel -= 0.08;
  if (keyIsDown(RIGHT_ARROW)) schiff.winkel += 0.08;
  if (keyIsDown(UP_ARROW)) schiff.vel.add(p5.Vector.fromAngle(schiff.winkel).mult(0.15));
  schiff.vel.mult(0.99);
  schiff.pos.add(schiff.vel);
  umbrechen(schiff.pos);

  stroke(255);
  strokeWeight(3);
  for (let i = geschosse.length - 1; i >= 0; i--) {
    const g = geschosse[i];
    g.pos.add(g.vel);
    umbrechen(g.pos);
    g.leben--;
    if (g.leben <= 0) geschosse.splice(i, 1);
    else point(g.pos.x, g.pos.y);
  }

  strokeWeight(1.5);
  noFill();
  push();
  translate(schiff.pos.x, schiff.pos.y);
  rotate(schiff.winkel);
  triangle(15, 0, -10, -8, -10, 8);
  pop();

  noStroke();
  fill(255);
  text("Geschosse unterwegs: " + geschosse.length, 10, 20);
}
```

## Teil 4: Die Felsbrocken

Ein Felsbrocken soll nicht kreisrund aussehen, sondern zackig, und jeder ein bisschen anders. Die Idee: Wir gehen einmal im Kreis herum und setzen in gleichen Winkelabständen Eckpunkte. Jeder Eckpunkt liegt aber nicht genau auf dem Kreis, sondern etwas weiter innen oder außen.

Diese Abweichungen würfeln wir **einmal** beim Erzeugen aus und speichern sie im Array `form`, zum Beispiel `[0.9, 1.1, 0.75, …]`. Würfelten wir sie in jedem Bild neu, würde der Brocken flackern.

Gezeichnet wird mit `beginShape()`, dann einem `vertex(x, y)` pro Eckpunkt und `endShape(CLOSE)`, das den Umriss schließt. Die Eckpunkte berechnen `cos` und `sin` wie beim Kreisen in Lektion 11.

Kleine Brocken sollen schneller fliegen als große: Das Tempo wird mit `40 / r` multipliziert. `p5.Vector.random2D()` liefert eine zufällige Richtung.

```python
%%p5 640 480
let brocken = [];

function setup() {
  createCanvas(640, 480);
  for (const r of [40, 40, 20, 20, 10]) {
    brocken.push(neuerBrocken(createVector(random(width), random(height)), r));
  }
}

function neuerBrocken(pos, r) {
  const form = [];
  const ecken = floor(random(8, 13));
  for (let i = 0; i < ecken; i++) form.push(random(0.7, 1.2));
  const tempo = random(0.5, 1.5) * (40 / r);
  return { pos, vel: p5.Vector.random2D().mult(tempo), r, form };
}

function umbrechen(p) {
  p.x = (p.x + width) % width;
  p.y = (p.y + height) % height;
}

function zeichneBrocken(b) {
  beginShape();
  b.form.forEach((f, k) => {
    const w = (TWO_PI * k) / b.form.length;
    vertex(b.pos.x + cos(w) * b.r * f, b.pos.y + sin(w) * b.r * f);
  });
  endShape(CLOSE);
}

function draw() {
  background(0);
  stroke(255);
  strokeWeight(1.5);
  noFill();
  for (const b of brocken) {
    b.pos.add(b.vel);
    umbrechen(b.pos);
    zeichneBrocken(b);
  }
}
```

`{ pos, vel: …, r, form }` ist eine Kurzschreibweise: `pos` allein bedeutet `pos: pos`. Das Objekt bekommt also die gleichnamigen Variablen als Eigenschaften.

## Teil 5: Treffer und Zerfall

Ein Geschoss trifft einen Brocken, wenn sein Abstand zum Mittelpunkt kleiner als der Radius ist. Wir rechnen mit dem Kreis um den Brocken, die Zacken ignorieren wir. Bei einem Treffer verschwinden Brocken und Geschoss. Ist der Brocken groß genug, entstehen an seiner Stelle zwei neue mit dem halben Radius. Die kleinsten Brocken (Radius 10) zerfallen nicht mehr.

Damit du den Zerfall ohne Raumschiff ausprobieren kannst, schießt hier ein **Mausklick**: Ein Klick auf einen Brocken zählt als Treffer.

```python
%%p5 640 480
let brocken = [];
let punkte = 0;

function setup() {
  createCanvas(640, 480);
  for (let i = 0; i < 4; i++) {
    brocken.push(neuerBrocken(createVector(random(width), random(height)), 40));
  }
}

function neuerBrocken(pos, r) {
  const form = [];
  const ecken = floor(random(8, 13));
  for (let i = 0; i < ecken; i++) form.push(random(0.7, 1.2));
  const tempo = random(0.5, 1.5) * (40 / r);
  return { pos, vel: p5.Vector.random2D().mult(tempo), r, form };
}

function umbrechen(p) {
  p.x = (p.x + width) % width;
  p.y = (p.y + height) % height;
}

function zeichneBrocken(b) {
  beginShape();
  b.form.forEach((f, k) => {
    const w = (TWO_PI * k) / b.form.length;
    vertex(b.pos.x + cos(w) * b.r * f, b.pos.y + sin(w) * b.r * f);
  });
  endShape(CLOSE);
}

function zerlegen(i) {
  const b = brocken[i];
  brocken.splice(i, 1);
  // kleine Brocken sind schwerer zu treffen und bringen mehr Punkte
  if (b.r > 30) punkte += 20;
  else if (b.r > 15) punkte += 50;
  else punkte += 100;
  if (b.r > 15) {
    brocken.push(neuerBrocken(b.pos.copy(), b.r / 2));
    brocken.push(neuerBrocken(b.pos.copy(), b.r / 2));
  }
}

function mousePressed() {
  const maus = createVector(mouseX, mouseY);
  for (let i = brocken.length - 1; i >= 0; i--) {
    if (maus.dist(brocken[i].pos) < brocken[i].r) {
      zerlegen(i);
      break; // ein Klick, ein Treffer
    }
  }
}

function draw() {
  background(0);
  stroke(255);
  strokeWeight(1.5);
  noFill();
  for (const b of brocken) {
    b.pos.add(b.vel);
    umbrechen(b.pos);
    zeichneBrocken(b);
  }
  noStroke();
  fill(255);
  text("Punkte: " + punkte + "   Brocken: " + brocken.length, 10, 20);
}
```

`a.dist(b)` gibt den Abstand zweier Vektoren an, genau wie `dist(x1, y1, x2, y2)` aus Lektion 06. Die neuen Brocken werden ans **Ende** des Arrays gehängt. Weil die Schleife rückwärts läuft und nach dem Treffer abbricht, stört das nicht.

## Teil 6: Alles zusammen

Jetzt kommen alle Teile zusammen. Neu ist nur noch:

- **Wellen**: Sind alle Brocken zerstört, beginnt eine neue Welle mit einem Brocken mehr als zuvor.
- **Abstand beim Start**: Neue Brocken entstehen nie direkt auf dem Schiff. Wie beim Futter in Modul 13 würfelt eine `do … while`-Schleife so lange, bis der Abstand groß genug ist.
- **Zusammenstoß**: Kommt ein Brocken dem Schiff zu nahe, ist das Spiel vorbei. Die Leertaste startet dann ein neues.

```python
%%p5 640 480
let schiff, geschosse, brocken;
let punkte, welle;
let spielVorbei = false;

function setup() {
  createCanvas(640, 480);
  neustart();
}

function neustart() {
  schiff = { pos: createVector(width / 2, height / 2), vel: createVector(0, 0), winkel: -HALF_PI };
  geschosse = [];
  brocken = [];
  punkte = 0;
  welle = 0;
  spielVorbei = false;
  neueWelle();
}

function neueWelle() {
  welle++;
  for (let i = 0; i < 3 + welle; i++) {
    brocken.push(neuerBrocken(positionMitAbstand(), 40));
  }
}

function positionMitAbstand() {
  let p;
  do {
    p = createVector(random(width), random(height));
  } while (p.dist(schiff.pos) < 150);
  return p;
}

function neuerBrocken(pos, r) {
  const form = [];
  const ecken = floor(random(8, 13));
  for (let i = 0; i < ecken; i++) form.push(random(0.7, 1.2));
  const tempo = random(0.5, 1.5) * (40 / r);
  return { pos, vel: p5.Vector.random2D().mult(tempo), r, form };
}

function umbrechen(p) {
  p.x = (p.x + width) % width;
  p.y = (p.y + height) % height;
}

function keyPressed() {
  if (key === " ") {
    if (spielVorbei) {
      neustart();
    } else {
      geschosse.push({
        pos: schiff.pos.copy(),
        vel: p5.Vector.fromAngle(schiff.winkel).mult(8),
        leben: 50,
      });
    }
  }
  return false;
}

function draw() {
  background(0);
  stroke(255);
  strokeWeight(1.5);
  noFill();

  if (!spielVorbei) steuereSchiff();
  bewegeGeschosse();
  bewegeBrocken();
  pruefeTreffer();

  if (!spielVorbei && brocken.some((b) => b.pos.dist(schiff.pos) < b.r * 0.9 + 8)) {
    spielVorbei = true;
  }
  if (brocken.length === 0) neueWelle();

  if (!spielVorbei) zeichneSchiff();
  zeichneAnzeige();
}

function steuereSchiff() {
  if (keyIsDown(LEFT_ARROW)) schiff.winkel -= 0.08;
  if (keyIsDown(RIGHT_ARROW)) schiff.winkel += 0.08;
  if (keyIsDown(UP_ARROW)) schiff.vel.add(p5.Vector.fromAngle(schiff.winkel).mult(0.15));
  schiff.vel.mult(0.99);
  schiff.pos.add(schiff.vel);
  umbrechen(schiff.pos);
}

function bewegeGeschosse() {
  strokeWeight(3);
  for (let i = geschosse.length - 1; i >= 0; i--) {
    const g = geschosse[i];
    g.pos.add(g.vel);
    umbrechen(g.pos);
    g.leben--;
    if (g.leben <= 0) geschosse.splice(i, 1);
    else point(g.pos.x, g.pos.y);
  }
  strokeWeight(1.5);
}

function bewegeBrocken() {
  for (const b of brocken) {
    b.pos.add(b.vel);
    umbrechen(b.pos);
    beginShape();
    b.form.forEach((f, k) => {
      const w = (TWO_PI * k) / b.form.length;
      vertex(b.pos.x + cos(w) * b.r * f, b.pos.y + sin(w) * b.r * f);
    });
    endShape(CLOSE);
  }
}

function pruefeTreffer() {
  for (let i = brocken.length - 1; i >= 0; i--) {
    const b = brocken[i];
    for (let j = geschosse.length - 1; j >= 0; j--) {
      if (geschosse[j].pos.dist(b.pos) < b.r) {
        geschosse.splice(j, 1);
        brocken.splice(i, 1);
        if (b.r > 30) punkte += 20;
        else if (b.r > 15) punkte += 50;
        else punkte += 100;
        if (b.r > 15) {
          brocken.push(neuerBrocken(b.pos.copy(), b.r / 2));
          brocken.push(neuerBrocken(b.pos.copy(), b.r / 2));
        }
        break;
      }
    }
  }
}

function zeichneSchiff() {
  push();
  translate(schiff.pos.x, schiff.pos.y);
  rotate(schiff.winkel);
  triangle(15, 0, -10, -8, -10, 8);
  if (keyIsDown(UP_ARROW) && frameCount % 4 < 2) line(-10, 0, -18, 0);
  pop();
}

function zeichneAnzeige() {
  noStroke();
  fill(255);
  textSize(18);
  textAlign(LEFT, TOP);
  text("Punkte: " + punkte + "   Welle: " + welle, 10, 10);
  if (spielVorbei) {
    textAlign(CENTER, CENTER);
    textSize(30);
    text("Spiel vorbei\nLeertaste = Neustart", width / 2, height / 2);
  }
}
```

Beim Zusammenstoß rechnen wir mit `b.r * 0.9 + 8`: 90 % des Brockenradius plus ungefähr die halbe Schiffsgröße. Die `0.9` ist etwas großzügig, denn die zackigen Brocken sind an manchen Stellen schmaler als ihr Radius. Ein Spiel fühlt sich fairer an, wenn knappe Fälle zugunsten der Spielenden ausgehen.

## Übung

1. Das Schiff hat drei Leben. Nach einem Zusammenstoß erscheint es in der Mitte und ist zwei Sekunden lang unverwundbar (es blinkt in dieser Zeit). Tipp: `millis()` aus Lektion 10.
2. Es dürfen höchstens fünf Geschosse gleichzeitig unterwegs sein.
3. Die Taste **H** schickt das Schiff in den „Hyperraum“: Es taucht an einer zufälligen Stelle wieder auf, mit Geschwindigkeit 0.
4. Bonus: Ein zerstörter Brocken hinterlässt für einen Moment ein paar auseinanderfliegende Punkte als Explosion.

```python
%%p5 640 480
// Kopiere das fertige Spiel hierher und erweitere es.
function setup() {
  createCanvas(640, 480);
}

function draw() {
  background(0);
}
```
