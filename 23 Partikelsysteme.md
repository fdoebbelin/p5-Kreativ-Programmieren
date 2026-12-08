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

# 23 Partikelsysteme

Feuer, Rauch, Funken, Regen und Wasserfälle haben etwas gemeinsam: Sie bestehen aus sehr vielen kleinen Teilchen, die entstehen, sich eine Weile bewegen und wieder vergehen. Ein **Partikelsystem** bildet genau das nach. Jedes Teilchen ist einfach, aber hunderte zusammen ergeben ein überzeugendes Bild. Nebenbei lernst du hier zwei wichtige Ideen der objektorientierten Programmierung kennen: **Vererbung** und **Polymorphie**.

## Lernziele

- Du gibst Objekten eine Lebensdauer und entfernst sie, wenn sie abgelaufen ist.
- Du durchläufst ein Array rückwärts, um gefahrlos Elemente zu löschen.
- Du verwaltest viele Teilchen in einer eigenen Klasse, dem Emitter.
- Du leitest mit `extends` eine Klasse von einer anderen ab und rufst mit `super` die Elternklasse auf.
- Du nutzt Polymorphie: verschiedene Objekte, derselbe Methodenaufruf, unterschiedliches Verhalten.

```python
%load_ext p5magic
```

## Teil 1: Ein einzelnes Teilchen

Ein Partikel ist ein Körper aus Modul 21 mit einer zusätzlichen Eigenschaft: der **Lebensdauer**. Sie beginnt bei 255 und nimmt in jedem Bild ab. Gleichzeitig dient sie als Deckkraft, sodass das Teilchen langsam verblasst. Die Methode `istTot()` meldet, wann es vorbei ist.

Hier entsteht immer ein neues Teilchen, sobald das alte vergangen ist.

```python
%%p5 500 400
class Partikel {
  constructor(x, y) {
    this.pos = createVector(x, y);
    this.vel = createVector(random(-1, 1), random(-3, -1));
    this.acc = createVector(0, 0);
    this.leben = 255;
  }

  kraftAnwenden(kraft) {
    this.acc.add(kraft);
  }

  bewegen() {
    this.vel.add(this.acc);
    this.pos.add(this.vel);
    this.acc.mult(0);
    this.leben -= 2;
  }

  istTot() {
    return this.leben <= 0;
  }

  zeigen() {
    stroke(0, this.leben);
    strokeWeight(2);
    fill(40, 90, 200, this.leben);
    circle(this.pos.x, this.pos.y, 24);
  }
}

let p;

function setup() {
  createCanvas(500, 400);
  p = new Partikel(width / 2, 80);
}

function draw() {
  background(250);
  p.kraftAnwenden(createVector(0, 0.05));
  p.bewegen();
  p.zeigen();
  if (p.istTot()) {
    p = new Partikel(width / 2, 80);
  }

  noStroke();
  fill(0);
  text("Lebensdauer: " + p.leben, 10, 20);
}
```

## Teil 2: Viele Teilchen

Jetzt entsteht in jedem Bild ein neues Teilchen. Sie kommen in ein Array. Abgelaufene Teilchen müssen wir entfernen, sonst wächst das Array endlos und das Programm wird immer langsamer.

Entfernt wird mit `splice(i, 1)`. Dabei gibt es eine Falle: Löscht man beim Vorwärtslaufen das Element `i`, rutscht das nächste auf Platz `i` nach und wird übersprungen. Läuft man **rückwärts**, betrifft das Nachrutschen nur Elemente, die schon erledigt sind.

<!-- #region -->
```javascript
for (let i = teilchen.length - 1; i >= 0; i--) {
  ...
  if (teilchen[i].istTot()) teilchen.splice(i, 1);
}
```
<!-- #endregion -->

```python
%%p5 500 400
class Partikel {
  constructor(x, y) {
    this.pos = createVector(x, y);
    this.vel = createVector(random(-1, 1), random(-3, -1));
    this.acc = createVector(0, 0);
    this.leben = 255;
  }

  kraftAnwenden(kraft) {
    this.acc.add(kraft);
  }

  bewegen() {
    this.vel.add(this.acc);
    this.pos.add(this.vel);
    this.acc.mult(0);
    this.leben -= 2;
  }

  istTot() {
    return this.leben <= 0;
  }

  zeigen() {
    noStroke();
    fill(40, 90, 200, this.leben);
    circle(this.pos.x, this.pos.y, 16);
  }
}

let teilchen = [];

function setup() {
  createCanvas(500, 400);
}

function draw() {
  background(250);
  teilchen.push(new Partikel(width / 2, 80));

  for (let i = teilchen.length - 1; i >= 0; i--) {
    const t = teilchen[i];
    t.kraftAnwenden(createVector(0, 0.05));
    t.bewegen();
    t.zeigen();
    if (t.istTot()) {
      teilchen.splice(i, 1);
    }
  }

  fill(0);
  text("Teilchen im Array: " + teilchen.length, 10, 20);
}
```

Die Anzeige pendelt sich bei etwa 128 ein: Jedes Teilchen lebt 255 ÷ 2 Bilder, und in jedem Bild kommt eines dazu.

## Teil 3: Emitter

Möchte man mehrere Quellen, lohnt sich eine eigene Klasse für das ganze System. Ein **Emitter** hat einen Ursprung und ein Array von Teilchen. Er erzeugt neue Teilchen, bewegt alle und räumt die toten weg. Das Hauptprogramm muss sich um die einzelnen Teilchen nicht mehr kümmern.

Klicke, um weitere Emitter aufzustellen.

```python
%%p5 600 400
class Partikel {
  constructor(x, y, farbton) {
    this.pos = createVector(x, y);
    this.vel = createVector(random(-1, 1), random(-3, -1));
    this.acc = createVector(0, 0);
    this.leben = 255;
    this.farbton = farbton;
  }

  kraftAnwenden(kraft) {
    this.acc.add(kraft);
  }

  bewegen() {
    this.vel.add(this.acc);
    this.pos.add(this.vel);
    this.acc.mult(0);
    this.leben -= 3;
  }

  istTot() {
    return this.leben <= 0;
  }

  zeigen() {
    noStroke();
    fill(this.farbton, 70, 95, this.leben / 255);
    circle(this.pos.x, this.pos.y, 12);
  }
}

class Emitter {
  constructor(x, y) {
    this.ursprung = createVector(x, y);
    this.teilchen = [];
    this.farbton = random(360);
  }

  hinzufuegen() {
    this.teilchen.push(new Partikel(this.ursprung.x, this.ursprung.y, this.farbton));
  }

  laufen() {
    for (let i = this.teilchen.length - 1; i >= 0; i--) {
      const t = this.teilchen[i];
      t.kraftAnwenden(createVector(0, 0.05));
      t.bewegen();
      t.zeigen();
      if (t.istTot()) this.teilchen.splice(i, 1);
    }
  }
}

let emitter = [];

function setup() {
  createCanvas(600, 400);
  colorMode(HSB);
  emitter.push(new Emitter(width / 2, 100));
}

function mousePressed() {
  emitter.push(new Emitter(mouseX, mouseY));
}

function draw() {
  background(230, 30, 12);
  for (const e of emitter) {
    e.hinzufuegen();
    e.hinzufuegen();
    e.laufen();
  }
  fill(0, 0, 100);
  text("Klicken: neuer Emitter (" + emitter.length + ")", 10, 20);
}
```

## Teil 4: Kräfte auf das ganze System

Der Emitter kann Kräfte an alle seine Teilchen weitergeben. Dafür bekommt er eine eigene Methode `kraftAnwenden`, die einfach jedes Teilchen aufruft. Das Hauptprogramm wendet eine Kraft auf den Emitter an, und alle Teilchen spüren sie.

Im Beispiel entsteht eine Flamme: Die Teilchen steigen auf (eine Kraft nach oben), werden kleiner und färben sich von Gelb nach Rot. Die Maus bläst Wind in die Flamme. Er wird umso stärker, je weiter die Maus von der Mitte entfernt ist.

Damit die Flamme leuchtet, verwenden wir `blendMode(ADD)`: Übereinander liegende Farben addieren sich und werden heller. Davor muss der Hintergrund im normalen Modus gezeichnet werden.

```python
%%p5 500 450
class Partikel {
  constructor(x, y) {
    this.pos = createVector(x + random(-8, 8), y);
    this.vel = createVector(random(-0.5, 0.5), random(-2, -0.5));
    this.acc = createVector(0, 0);
    this.leben = 255;
  }

  kraftAnwenden(kraft) {
    this.acc.add(kraft);
  }

  bewegen() {
    this.vel.add(this.acc);
    this.pos.add(this.vel);
    this.acc.mult(0);
    this.leben -= 4;
  }

  istTot() {
    return this.leben <= 0;
  }

  zeigen() {
    noStroke();
    const anteil = this.leben / 255;          // 1 = jung, 0 = alt
    fill(255, 80 + 170 * anteil, 40 * anteil, 60 * anteil);
    circle(this.pos.x, this.pos.y, 10 + 30 * anteil);
  }
}

class Emitter {
  constructor(x, y) {
    this.ursprung = createVector(x, y);
    this.teilchen = [];
  }

  hinzufuegen(anzahl) {
    for (let i = 0; i < anzahl; i++) {
      this.teilchen.push(new Partikel(this.ursprung.x, this.ursprung.y));
    }
  }

  kraftAnwenden(kraft) {
    for (const t of this.teilchen) t.kraftAnwenden(kraft);
  }

  laufen() {
    for (let i = this.teilchen.length - 1; i >= 0; i--) {
      const t = this.teilchen[i];
      t.bewegen();
      t.zeigen();
      if (t.istTot()) this.teilchen.splice(i, 1);
    }
  }
}

let flamme;

function setup() {
  createCanvas(500, 450);
  flamme = new Emitter(width / 2, height - 60);
}

function draw() {
  blendMode(BLEND);
  background(15);
  blendMode(ADD);

  const wind = map(mouseX, 0, width, -0.08, 0.08);
  flamme.kraftAnwenden(createVector(wind, -0.03));
  flamme.hinzufuegen(4);
  flamme.laufen();

  blendMode(BLEND);
  fill(255);
  text("Maus links/rechts: Wind", 10, 20);
}
```

## Teil 5: Vererbung und Polymorphie

Angenommen, wir wollen neben runden Teilchen auch **Funken** haben, die als kurze Striche in Flugrichtung gezeichnet werden. Alles andere (Bewegung, Lebensdauer, Kräfte) bleibt gleich. Die ganze Klasse zu kopieren wäre unschön: Jede Verbesserung müsste man zweimal machen.

Stattdessen **erbt** die neue Klasse von der alten:

<!-- #region -->
```javascript
class Funke extends Partikel {
  constructor(x, y) {
    super(x, y);           // erst den Konstruktor von Partikel ausführen
    this.laenge = random(6, 14);
  }

  zeigen() {               // nur diese Methode wird ersetzt
    ...
  }
}
```
<!-- #endregion -->

`extends` bedeutet: Ein `Funke` ist ein `Partikel` und kann alles, was ein Partikel kann. `super(x, y)` ruft den Konstruktor der Elternklasse auf. Danach kann der Funke eigene Eigenschaften ergänzen. Die Methode `zeigen` wird **überschrieben**, alle anderen werden geerbt.

Das Schöne zeigt sich im Emitter: Er ruft `t.zeigen()` auf, ohne zu wissen, ob `t` ein Partikel oder ein Funke ist. Jedes Objekt zeichnet sich auf seine eigene Weise. Das nennt man **Polymorphie** (Vielgestaltigkeit).

```python
%%p5 500 400
class Partikel {
  constructor(x, y) {
    this.pos = createVector(x, y);
    this.vel = p5.Vector.random2D().mult(random(1, 4));
    this.acc = createVector(0, 0);
    this.leben = 255;
  }

  kraftAnwenden(kraft) {
    this.acc.add(kraft);
  }

  bewegen() {
    this.vel.add(this.acc);
    this.pos.add(this.vel);
    this.acc.mult(0);
    this.leben -= 3;
  }

  istTot() {
    return this.leben <= 0;
  }

  zeigen() {
    noStroke();
    fill(40, 90, 200, this.leben);
    circle(this.pos.x, this.pos.y, 12);
  }
}

class Funke extends Partikel {
  constructor(x, y) {
    super(x, y);
    this.laenge = random(6, 14);
    this.vel.mult(1.5); // Funken sind schneller
  }

  zeigen() {
    const ende = this.vel.copy().setMag(this.laenge);
    stroke(220, 120, 0, this.leben);
    strokeWeight(2);
    line(this.pos.x, this.pos.y, this.pos.x - ende.x, this.pos.y - ende.y);
  }
}

let teilchen = [];

function setup() {
  createCanvas(500, 400);
}

function draw() {
  background(250);
  const x = mouseX || width / 2;
  const y = mouseY || height / 2;
  for (let i = 0; i < 3; i++) {
    if (random() < 0.5) teilchen.push(new Partikel(x, y));
    else teilchen.push(new Funke(x, y));
  }

  for (let i = teilchen.length - 1; i >= 0; i--) {
    const t = teilchen[i];
    t.kraftAnwenden(createVector(0, 0.08));
    t.bewegen();
    t.zeigen(); // Partikel oder Funke? Jedes zeichnet sich selbst.
    if (t.istTot()) teilchen.splice(i, 1);
  }

  noStroke();
  fill(0);
  text("Kreise: Partikel   Striche: Funke extends Partikel", 10, 20);
}
```

Mit `t instanceof Funke` könnte man nachfragen, welche Art ein Objekt ist. Bei guter Polymorphie braucht man das aber fast nie.

## Teil 6: Feuerwerk

Im Projekt fügen sich alle Teile zusammen. Eine **Rakete** ist selbst ein Partikel: Sie startet am unteren Rand mit kräftigem Schwung nach oben und wird von der Schwerkraft gebremst. Am höchsten Punkt, wenn ihre Geschwindigkeit nach unten zu zeigen beginnt (`vel.y >= 0`), explodiert sie in hundert Funken.

Die Klasse `Rakete` erbt von `Partikel`. Sie überschreibt `istTot()`, denn eine Rakete stirbt nicht durch Alter, sondern durch die Explosion. Die Klasse `Feuerwerk` verwaltet die Raketen und alle Funken. Mit einem Klick startest du eine zusätzliche Rakete an der Mausposition.

```python
%%p5 600 500
const SCHWERKRAFT = 0.12;

class Partikel {
  constructor(x, y, farbton) {
    this.pos = createVector(x, y);
    this.vel = createVector(0, 0);
    this.acc = createVector(0, 0);
    this.leben = 255;
    this.farbton = farbton;
  }

  kraftAnwenden(kraft) {
    this.acc.add(kraft);
  }

  bewegen() {
    this.vel.add(this.acc);
    this.pos.add(this.vel);
    this.acc.mult(0);
  }

  istTot() {
    return this.leben <= 0;
  }

  zeigen() {
    stroke(this.farbton, 60, 100, this.leben / 255);
    strokeWeight(3);
    point(this.pos.x, this.pos.y);
  }
}

class Funke extends Partikel {
  constructor(x, y, farbton) {
    super(x, y, farbton + random(-20, 20));
    this.vel = p5.Vector.random2D().mult(random(1, 6));
  }

  bewegen() {
    this.vel.mult(0.96); // Luftwiderstand
    super.bewegen();     // dann wie jedes Partikel
    this.leben -= 4;
  }
}

class Rakete extends Partikel {
  constructor(x) {
    super(x, height, random(360));
    this.vel = createVector(random(-1, 1), random(-12, -8));
    this.explodiert = false;
  }

  bewegen() {
    super.bewegen();
    if (this.vel.y >= 0) this.explodiert = true;
  }

  istTot() {
    return this.explodiert;
  }

  zeigen() {
    stroke(this.farbton, 30, 100);
    strokeWeight(5);
    point(this.pos.x, this.pos.y);
  }
}

class Feuerwerk {
  constructor() {
    this.raketen = [];
    this.funken = [];
  }

  starten(x) {
    this.raketen.push(new Rakete(x));
  }

  explosion(rakete) {
    for (let i = 0; i < 100; i++) {
      this.funken.push(new Funke(rakete.pos.x, rakete.pos.y, rakete.farbton));
    }
  }

  laufen() {
    const schwerkraft = createVector(0, SCHWERKRAFT);

    for (let i = this.raketen.length - 1; i >= 0; i--) {
      const r = this.raketen[i];
      r.kraftAnwenden(schwerkraft);
      r.bewegen();
      r.zeigen();
      if (r.istTot()) {
        this.explosion(r);
        this.raketen.splice(i, 1);
      }
    }

    for (let i = this.funken.length - 1; i >= 0; i--) {
      const f = this.funken[i];
      f.kraftAnwenden(schwerkraft);
      f.bewegen();
      f.zeigen();
      if (f.istTot()) this.funken.splice(i, 1);
    }
  }
}

let feuerwerk;

function setup() {
  createCanvas(600, 500);
  colorMode(HSB);
  feuerwerk = new Feuerwerk();
  background(0);
}

function mousePressed() {
  feuerwerk.starten(mouseX);
}

function draw() {
  background(0, 0, 0, 0.2); // Leuchtspuren
  if (random() < 0.04) {
    feuerwerk.starten(random(width * 0.1, width * 0.9));
  }
  feuerwerk.laufen();
}
```

Beachte, wie `super.bewegen()` in `Funke` und `Rakete` arbeitet: Die Kindklasse ergänzt die geerbte Methode, statt sie zu ersetzen. Der Funke bremst erst ab und bewegt sich dann wie jedes Partikel. Die Rakete bewegt sich wie jedes Partikel und prüft danach, ob sie den Gipfel erreicht hat.

## Übung

1. Lass in Teil 2 die Teilchen am unteren Rand abprallen, bevor sie verblassen.
2. Gib dem Emitter in Teil 4 eine Methode `verschieben(x, y)` und lass die Flamme der Maus folgen.
3. Schreibe eine weitere Unterklasse `Stern extends Partikel`, die einen kleinen, sich drehenden Stern zeichnet, und mische sie in Teil 5 dazu.
4. Bonus: Raketen explodieren im Feuerwerk in Herzform. Die Herzkurve in Parameterform lautet `x = 16 sin³(t)`, `y = −(13 cos t − 5 cos 2t − 2 cos 3t − cos 4t)`. Gib jedem Funken als Startgeschwindigkeit einen Punkt dieser Kurve, passend verkleinert.

```python
%%p5 600 500
function setup() {
  createCanvas(600, 500);
}

function draw() {
  background(250);
}
```
