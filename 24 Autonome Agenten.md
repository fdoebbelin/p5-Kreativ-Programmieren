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

# 24 Autonome Agenten

Bisher haben äußere Kräfte die Körper herumgeschoben: Schwerkraft, Wind, Federn. Jetzt sollen Körper **selbst entscheiden**, wohin sie wollen. Ein solcher Körper heißt **autonomer Agent**. Er nimmt seine Umgebung wahr (Wo ist das Ziel? Wo sind die Nachbarn?) und berechnet daraus eine eigene Steuerkraft. Die Ideen stammen von Craig Reynolds, der damit 1986 die ersten glaubwürdigen Vogelschwärme am Computer erzeugte.

Dieses Modul schließt den Block **Natur simulieren** ab. Es nutzt alles aus den Modulen 20 bis 23.

## Lernziele

- Du berechnest eine Steuerkraft als Differenz aus gewünschter und tatsächlicher Geschwindigkeit.
- Du programmierst die Verhaltensweisen Suchen, Ankommen, Fliehen und Umherwandern.
- Du lässt Agenten einem Flussfeld aus Perlin-Rauschen folgen.
- Du baust einen Schwarm aus den drei Regeln Abstand, Ausrichtung und Zusammenhalt.

```python
%load_ext p5magic
```

## Teil 1: Suchen

Die Verfolger aus Modul 20 beschleunigten einfach in Richtung Maus. Deshalb schossen sie immer über das Ziel hinaus. Ein Agent denkt einen Schritt weiter. Er fragt:

1. **Wie möchte ich mich bewegen?** Mit Höchsttempo direkt zum Ziel. Das ist die **gewünschte Geschwindigkeit**.
2. **Wie bewege ich mich gerade?** Das ist die aktuelle Geschwindigkeit `vel`.
3. **Was muss ich ändern?** Die Differenz der beiden. Das ist die **Steuerkraft**.

<!-- #region -->
```javascript
const gewuenscht = p5.Vector.sub(ziel, this.pos).setMag(this.maxTempo);
const steuerung = p5.Vector.sub(gewuenscht, this.vel);
steuerung.limit(this.maxKraft);   // wie wendig ist der Agent?
```
<!-- #endregion -->

`maxKraft` entscheidet über den Charakter: Ein kleiner Wert ergibt ein träges Schiff, das weite Bögen fährt, ein großer Wert eine flinke Fliege. Im Beispiel jagen zwei Agenten mit unterschiedlicher Wendigkeit der Maus nach.

```python
%%p5 600 450
class Agent {
  constructor(x, y, maxTempo, maxKraft, farbe) {
    this.pos = createVector(x, y);
    this.vel = createVector(0, -2);
    this.acc = createVector(0, 0);
    this.maxTempo = maxTempo;
    this.maxKraft = maxKraft;
    this.farbe = farbe;
  }

  kraftAnwenden(kraft) {
    this.acc.add(kraft);
  }

  suchen(ziel) {
    const gewuenscht = p5.Vector.sub(ziel, this.pos).setMag(this.maxTempo);
    const steuerung = p5.Vector.sub(gewuenscht, this.vel);
    steuerung.limit(this.maxKraft);
    return steuerung;
  }

  bewegen() {
    this.vel.add(this.acc);
    this.vel.limit(this.maxTempo);
    this.pos.add(this.vel);
    this.acc.mult(0);
  }

  zeichnen() {
    push();
    translate(this.pos.x, this.pos.y);
    rotate(this.vel.heading());
    stroke(0);
    fill(this.farbe);
    triangle(14, 0, -10, -7, -10, 7);
    pop();
  }
}

let traege, flink;

function setup() {
  createCanvas(600, 450);
  traege = new Agent(150, 300, 5, 0.08, color(40, 90, 200));
  flink = new Agent(450, 300, 5, 0.6, color(220, 120, 0));
}

function draw() {
  background(250);
  const ziel = createVector(mouseX, mouseY);
  noFill();
  stroke(150);
  circle(ziel.x, ziel.y, 20);

  for (const a of [traege, flink]) {
    a.kraftAnwenden(a.suchen(ziel));
    a.bewegen();
    a.zeichnen();
  }

  noStroke();
  fill(0);
  text("blau: maxKraft 0.08 (träge)   orange: maxKraft 0.6 (flink)", 10, 20);
}
```

## Teil 2: Ankommen

Beim Suchen fliegt der Agent immer mit Höchsttempo und zittert deshalb um das Ziel herum. Ein Auto, das an einer Ampel halten soll, bremst vorher ab. Dieses Verhalten heißt **Ankommen**: Innerhalb eines Bremsradius wird das gewünschte Tempo umso kleiner, je näher das Ziel ist. `map` aus Lektion 11 rechnet das um.

<!-- #region -->
```javascript
let tempo = this.maxTempo;
if (d < BREMSRADIUS) tempo = map(d, 0, BREMSRADIUS, 0, this.maxTempo);
```
<!-- #endregion -->

Klicke irgendwo, um ein neues Ziel zu setzen. Der graue Kreis zeigt den Bremsradius.

```python
%%p5 600 450
const BREMSRADIUS = 120;

class Agent {
  constructor(x, y) {
    this.pos = createVector(x, y);
    this.vel = createVector(0, 0);
    this.acc = createVector(0, 0);
    this.maxTempo = 6;
    this.maxKraft = 0.3;
  }

  kraftAnwenden(kraft) {
    this.acc.add(kraft);
  }

  ankommen(ziel) {
    const gewuenscht = p5.Vector.sub(ziel, this.pos);
    const d = gewuenscht.mag();
    let tempo = this.maxTempo;
    if (d < BREMSRADIUS) {
      tempo = map(d, 0, BREMSRADIUS, 0, this.maxTempo);
    }
    gewuenscht.setMag(tempo);
    const steuerung = p5.Vector.sub(gewuenscht, this.vel);
    steuerung.limit(this.maxKraft);
    return steuerung;
  }

  bewegen() {
    this.vel.add(this.acc);
    this.vel.limit(this.maxTempo);
    this.pos.add(this.vel);
    this.acc.mult(0);
  }

  zeichnen() {
    push();
    translate(this.pos.x, this.pos.y);
    rotate(this.vel.heading());
    stroke(0);
    fill(40, 90, 200);
    triangle(14, 0, -10, -7, -10, 7);
    pop();
  }
}

let agent, ziel;

function setup() {
  createCanvas(600, 450);
  agent = new Agent(80, 80);
  ziel = createVector(450, 300);
}

function mousePressed() {
  ziel = createVector(mouseX, mouseY);
}

function draw() {
  background(250);
  noFill();
  stroke(200);
  circle(ziel.x, ziel.y, BREMSRADIUS * 2);
  fill(220, 120, 0);
  noStroke();
  circle(ziel.x, ziel.y, 14);

  agent.kraftAnwenden(agent.ankommen(ziel));
  agent.bewegen();
  agent.zeichnen();

  fill(0);
  text("Klicken: neues Ziel   Tempo: " + agent.vel.mag().toFixed(2), 10, 20);
}
```

## Teil 3: Fliehen

**Fliehen** ist Suchen mit umgekehrter Richtung: Die gewünschte Geschwindigkeit zeigt vom Gegner weg. Damit die Agenten nicht ständig weglaufen, fliehen sie nur, wenn der Gegner (die Maus) näher als 100 Pixel ist. Sonst grasen sie langsam umher wie eine Herde.

Verhaltensweisen lassen sich **kombinieren**: Jede liefert eine Kraft, und alle Kräfte werden addiert. Hier kommt noch eine Kraft dazu, die die Agenten von den Rändern zurück in die Mitte lenkt.

```python
%%p5 600 450
class Agent {
  constructor() {
    this.pos = createVector(random(width), random(height));
    this.vel = p5.Vector.random2D();
    this.acc = createVector(0, 0);
    this.maxTempo = 4;
    this.maxKraft = 0.25;
  }

  kraftAnwenden(kraft) {
    this.acc.add(kraft);
  }

  lenken(gewuenscht) {
    const steuerung = p5.Vector.sub(gewuenscht, this.vel);
    steuerung.limit(this.maxKraft);
    return steuerung;
  }

  fliehen(gegner) {
    const weg = p5.Vector.sub(this.pos, gegner);
    if (weg.mag() > 100) return createVector(0, 0);
    return this.lenken(weg.setMag(this.maxTempo));
  }

  raender() {
    const rand = 40;
    let gewuenscht = null;
    if (this.pos.x < rand) gewuenscht = createVector(this.maxTempo, this.vel.y);
    if (this.pos.x > width - rand) gewuenscht = createVector(-this.maxTempo, this.vel.y);
    if (this.pos.y < rand) gewuenscht = createVector(this.vel.x, this.maxTempo);
    if (this.pos.y > height - rand) gewuenscht = createVector(this.vel.x, -this.maxTempo);
    if (gewuenscht === null) return createVector(0, 0);
    return this.lenken(gewuenscht);
  }

  bewegen() {
    this.vel.add(this.acc);
    this.vel.limit(this.maxTempo);
    if (this.vel.mag() < 0.5) this.vel.setMag(0.5); // grasen
    this.pos.add(this.vel);
    this.acc.mult(0);
  }

  zeichnen() {
    push();
    translate(this.pos.x, this.pos.y);
    rotate(this.vel.heading());
    stroke(0);
    fill(120, 180, 90);
    triangle(12, 0, -8, -6, -8, 6);
    pop();
  }
}

let herde = [];

function setup() {
  createCanvas(600, 450);
  for (let i = 0; i < 30; i++) herde.push(new Agent());
}

function draw() {
  background(235, 245, 225);
  const maus = createVector(mouseX, mouseY);
  for (const a of herde) {
    a.kraftAnwenden(a.fliehen(maus));
    a.kraftAnwenden(a.raender());
    a.vel.mult(0.98); // langsam zur Ruhe kommen
    a.bewegen();
    a.zeichnen();
  }
  noFill();
  stroke(200, 60, 60);
  circle(mouseX, mouseY, 200);
}
```

## Teil 4: Umherwandern

Wie sieht ein Agent aus, der ohne Ziel durch die Gegend streift? Reine Zufallskräfte wie in Modul 20 Teil 5 wirken zappelig. Reynolds schlug einen eleganten Trick vor: Der Agent stellt sich einen **Kreis vor sich** vor. Auf diesem Kreis liegt ein Zielpunkt, der in jedem Bild ein kleines Stück zufällig hin- und herrutscht. Der Agent sucht diesen Punkt. Weil der Punkt immer vor ihm liegt und nur langsam wandert, entstehen weiche, natürliche Kurven.

Die Hilfslinien zeigen den gedachten Kreis und den Zielpunkt. Mit einem Klick schaltest du sie aus und ein.

```python
%%p5 600 450
class Wanderer {
  constructor() {
    this.pos = createVector(width / 2, height / 2);
    this.vel = createVector(2, 0);
    this.acc = createVector(0, 0);
    this.maxTempo = 3;
    this.maxKraft = 0.15;
    this.wanderWinkel = 0;
    this.spur = [];
  }

  wandern() {
    const kreisAbstand = 80;
    const kreisRadius = 30;
    this.wanderWinkel += random(-0.3, 0.3);

    // Mittelpunkt des Kreises vor dem Agenten
    this.kreisMitte = this.vel.copy().setMag(kreisAbstand).add(this.pos);
    // Punkt auf dem Kreis, relativ zur Fahrtrichtung
    const winkel = this.wanderWinkel + this.vel.heading();
    this.zielPunkt = p5.Vector.fromAngle(winkel, kreisRadius).add(this.kreisMitte);

    const gewuenscht = p5.Vector.sub(this.zielPunkt, this.pos).setMag(this.maxTempo);
    const steuerung = p5.Vector.sub(gewuenscht, this.vel).limit(this.maxKraft);
    this.acc.add(steuerung);
  }

  bewegen() {
    this.vel.add(this.acc);
    this.vel.limit(this.maxTempo);
    this.pos.add(this.vel);
    this.acc.mult(0);

    // am Rand gegenüber wieder auftauchen, Spur dann neu beginnen
    if (this.pos.x < 0 || this.pos.x > width || this.pos.y < 0 || this.pos.y > height) {
      this.pos.x = (this.pos.x + width) % width;
      this.pos.y = (this.pos.y + height) % height;
      this.spur = [];
    }
    this.spur.push(this.pos.copy());
    if (this.spur.length > 200) this.spur.shift();
  }

  zeichnen(hilfslinien) {
    noFill();
    stroke(40, 90, 200, 120);
    strokeWeight(2);
    beginShape();
    for (const p of this.spur) vertex(p.x, p.y);
    endShape();

    if (hilfslinien) {
      strokeWeight(1);
      stroke(150);
      circle(this.kreisMitte.x, this.kreisMitte.y, 60);
      line(this.pos.x, this.pos.y, this.kreisMitte.x, this.kreisMitte.y);
      fill(220, 120, 0);
      noStroke();
      circle(this.zielPunkt.x, this.zielPunkt.y, 8);
    }

    push();
    translate(this.pos.x, this.pos.y);
    rotate(this.vel.heading());
    stroke(0);
    fill(40, 90, 200);
    triangle(14, 0, -10, -7, -10, 7);
    pop();
  }
}

let wanderer;
let hilfslinien = true;

function setup() {
  createCanvas(600, 450);
  wanderer = new Wanderer();
}

function mousePressed() {
  hilfslinien = !hilfslinien;
}

function draw() {
  background(250);
  wanderer.wandern();
  wanderer.bewegen();
  wanderer.zeichnen(hilfslinien);
}
```

## Teil 5: Flussfeld

Stell dir vor, über der Leinwand liegt ein Raster, und in jeder Zelle steckt ein kleiner Pfeil, der angibt, in welche Richtung die Strömung dort fließt. Das ist ein **Flussfeld**. Ein Agent schaut nach, in welcher Zelle er sich befindet, und nimmt den Pfeil dort als gewünschte Geschwindigkeit.

Die Pfeile erzeugen wir mit `noise` (Lektion 11). Weil benachbarte Werte von Perlin-Rauschen ähnlich sind, zeigen benachbarte Pfeile in ähnliche Richtungen, und es entstehen Strömungen und Wirbel. Mit der dritten noise-Koordinate verändert sich das Feld langsam mit der Zeit.

Das Raster ist ein **zweidimensionales Array**: ein Array von Spalten, jede Spalte ein Array von Vektoren. `feld[spalte][zeile]` liefert einen Pfeil.

```python
%%p5 600 450
const ZELLE = 25;
let spalten, zeilen;
let feld = [];
let agenten = [];
let pfeileZeigen = true;

function feldBerechnen(zeit) {
  for (let s = 0; s < spalten; s++) {
    feld[s] = [];
    for (let z = 0; z < zeilen; z++) {
      const winkel = noise(s * 0.1, z * 0.1, zeit) * TWO_PI * 2;
      feld[s][z] = p5.Vector.fromAngle(winkel);
    }
  }
}

function feldNachschlagen(pos) {
  const s = constrain(floor(pos.x / ZELLE), 0, spalten - 1);
  const z = constrain(floor(pos.y / ZELLE), 0, zeilen - 1);
  return feld[s][z].copy();
}

class Agent {
  constructor() {
    this.pos = createVector(random(width), random(height));
    this.vel = createVector(0, 0);
    this.acc = createVector(0, 0);
    this.maxTempo = random(2, 4);
    this.maxKraft = 0.2;
  }

  folgen() {
    const gewuenscht = feldNachschlagen(this.pos).setMag(this.maxTempo);
    const steuerung = p5.Vector.sub(gewuenscht, this.vel).limit(this.maxKraft);
    this.acc.add(steuerung);
  }

  bewegen() {
    this.vel.add(this.acc);
    this.vel.limit(this.maxTempo);
    this.pos.add(this.vel);
    this.acc.mult(0);
    this.pos.x = (this.pos.x + width) % width;
    this.pos.y = (this.pos.y + height) % height;
  }

  zeichnen() {
    push();
    translate(this.pos.x, this.pos.y);
    rotate(this.vel.heading());
    noStroke();
    fill(220, 120, 0);
    triangle(9, 0, -6, -4, -6, 4);
    pop();
  }
}

function setup() {
  createCanvas(600, 450);
  spalten = ceil(width / ZELLE);
  zeilen = ceil(height / ZELLE);
  for (let i = 0; i < 120; i++) agenten.push(new Agent());
}

function mousePressed() {
  pfeileZeigen = !pfeileZeigen;
}

function draw() {
  background(250);
  feldBerechnen(frameCount * 0.003);

  if (pfeileZeigen) {
    stroke(190);
    strokeWeight(1);
    for (let s = 0; s < spalten; s++) {
      for (let z = 0; z < zeilen; z++) {
        const v = feld[s][z].copy().mult(ZELLE * 0.4);
        const mx = s * ZELLE + ZELLE / 2;
        const my = z * ZELLE + ZELLE / 2;
        line(mx - v.x, my - v.y, mx + v.x, my + v.y);
      }
    }
  }

  for (const a of agenten) {
    a.folgen();
    a.bewegen();
    a.zeichnen();
  }

  noStroke();
  fill(0);
  text("Klicken: Pfeile ein/aus", 10, 20);
}
```

## Teil 6: Schwarm

Zum Abschluss das berühmteste Beispiel: der Schwarm, im Englischen *Boids* genannt. Reynolds fand heraus, dass drei einfache Regeln genügen. Jeder Agent betrachtet nur seine Nachbarn in einem kleinen Umkreis und

1. **hält Abstand** (*separation*): Er lenkt von Nachbarn weg, die ihm zu nahe kommen.
2. **richtet sich aus** (*alignment*): Er lenkt in die durchschnittliche Flugrichtung seiner Nachbarn.
3. **hält zusammen** (*cohesion*): Er lenkt zum Mittelpunkt seiner Nachbarn.

Keiner der Agenten kennt den ganzen Schwarm, es gibt keinen Anführer. Trotzdem entstehen Schwärme, die sich teilen, wieder vereinen und wie ein einziges Wesen bewegen. So etwas nennt man **Emergenz**: Aus einfachen lokalen Regeln entsteht ein komplexes Gesamtverhalten.

Alle drei Regeln folgen demselben Muster: Sie berechnen eine gewünschte Geschwindigkeit und daraus eine Steuerkraft. Damit du mit den Regeln experimentieren kannst, gewichtet das Hauptprogramm die drei Kräfte. Die Tasten `1`, `2` und `3` schalten je eine Regel aus und wieder ein. Ein Klick setzt weitere Agenten ein.

```python
%%p5 700 500
const SICHT = 50;          // Umkreis, in dem Nachbarn wahrgenommen werden
const ABSTAND = 24;        // darunter wird ausgewichen
let regeln = { abstand: true, ausrichtung: true, zusammenhalt: true };

class Boid {
  constructor(x, y) {
    this.pos = createVector(x, y);
    this.vel = p5.Vector.random2D().mult(random(2, 4));
    this.acc = createVector(0, 0);
    this.maxTempo = 4;
    this.maxKraft = 0.08;
  }

  lenken(gewuenscht) {
    gewuenscht.setMag(this.maxTempo);
    return p5.Vector.sub(gewuenscht, this.vel).limit(this.maxKraft);
  }

  abstandHalten(schwarm) {
    const weg = createVector(0, 0);
    let anzahl = 0;
    for (const anderer of schwarm) {
      const d = p5.Vector.dist(this.pos, anderer.pos);
      if (anderer !== this && d > 0 && d < ABSTAND) {
        // je näher, desto stärker weg
        weg.add(p5.Vector.sub(this.pos, anderer.pos).div(d * d));
        anzahl++;
      }
    }
    if (anzahl === 0) return createVector(0, 0);
    return this.lenken(weg);
  }

  ausrichten(schwarm) {
    const richtung = createVector(0, 0);
    let anzahl = 0;
    for (const anderer of schwarm) {
      const d = p5.Vector.dist(this.pos, anderer.pos);
      if (anderer !== this && d < SICHT) {
        richtung.add(anderer.vel);
        anzahl++;
      }
    }
    if (anzahl === 0) return createVector(0, 0);
    return this.lenken(richtung);
  }

  zusammenhalten(schwarm) {
    const mitte = createVector(0, 0);
    let anzahl = 0;
    for (const anderer of schwarm) {
      const d = p5.Vector.dist(this.pos, anderer.pos);
      if (anderer !== this && d < SICHT) {
        mitte.add(anderer.pos);
        anzahl++;
      }
    }
    if (anzahl === 0) return createVector(0, 0);
    mitte.div(anzahl);
    return this.lenken(p5.Vector.sub(mitte, this.pos));
  }

  schwaermen(schwarm) {
    if (regeln.abstand) this.acc.add(this.abstandHalten(schwarm).mult(1.5));
    if (regeln.ausrichtung) this.acc.add(this.ausrichten(schwarm).mult(1.0));
    if (regeln.zusammenhalt) this.acc.add(this.zusammenhalten(schwarm).mult(1.0));
  }

  bewegen() {
    this.vel.add(this.acc);
    this.vel.limit(this.maxTempo);
    this.pos.add(this.vel);
    this.acc.mult(0);
    this.pos.x = (this.pos.x + width) % width;
    this.pos.y = (this.pos.y + height) % height;
  }

  zeichnen() {
    push();
    translate(this.pos.x, this.pos.y);
    rotate(this.vel.heading());
    noStroke();
    fill(map(this.vel.heading(), -PI, PI, 0, 360), 60, 95);
    triangle(9, 0, -6, -4, -6, 4);
    pop();
  }
}

let schwarm = [];

function setup() {
  createCanvas(700, 500);
  colorMode(HSB);
  for (let i = 0; i < 100; i++) {
    schwarm.push(new Boid(random(width), random(height)));
  }
}

function mousePressed() {
  for (let i = 0; i < 10; i++) {
    schwarm.push(new Boid(mouseX + random(-10, 10), mouseY + random(-10, 10)));
  }
}

function keyPressed() {
  if (key === "1") regeln.abstand = !regeln.abstand;
  if (key === "2") regeln.ausrichtung = !regeln.ausrichtung;
  if (key === "3") regeln.zusammenhalt = !regeln.zusammenhalt;
}

function draw() {
  background(230, 40, 12);
  for (const b of schwarm) b.schwaermen(schwarm);
  for (const b of schwarm) {
    b.bewegen();
    b.zeichnen();
  }

  fill(0, 0, 100);
  noStroke();
  const an = (wert) => (wert ? "an" : "aus");
  text("1 Abstand: " + an(regeln.abstand) +
       "   2 Ausrichtung: " + an(regeln.ausrichtung) +
       "   3 Zusammenhalt: " + an(regeln.zusammenhalt) +
       "   Boids: " + schwarm.length, 10, 20);
}
```

Einige Beobachtungen zum Ausprobieren:

- Nur **Abstand**: Die Boids verteilen sich gleichmäßig wie Gasteilchen.
- Nur **Ausrichtung**: Große Gruppen fliegen parallel, bleiben aber locker.
- Nur **Zusammenhalt**: Die Boids klumpen sich zusammen und kreisen umeinander.
- Erst alle drei zusammen ergeben einen echten Schwarm.

Die Farbe hängt von der Flugrichtung ab. Daran erkennst du auf einen Blick, welche Boids gemeinsam unterwegs sind.

Zwei Feinheiten im Programm: Erst werden für alle Boids die Kräfte berechnet, danach werden alle bewegt. So sieht jeder Boid den Schwarm im selben Zustand. Und beim Abstandhalten wird der Wegpfeil durch `d²` geteilt, damit sehr nahe Nachbarn viel stärker zählen als entferntere.

## Übung

1. Kombiniere in Teil 2 Ankommen mit einem Array von Zielen: Ist das aktuelle Ziel erreicht (Abstand unter 5), fährt der Agent zum nächsten. So entsteht eine Rundfahrt.
2. Lass in Teil 3 die Herde vor der Maus fliehen und gleichzeitig eine schwache Zusammenhaltskraft aus Teil 6 spüren. Wird die Herde dadurch glaubwürdiger?
3. Gib den Agenten im Flussfeld eine Lebensdauer wie in Modul 23 und zeichne nur ihre Spuren auf einen Hintergrund, der nicht gelöscht wird. Es entstehen Bilder wie Pinselstriche.
4. Bonus: Ergänze den Schwarm um einen Raubvogel, der den nächstgelegenen Boid sucht (Teil 1). Alle Boids im Umkreis von 80 Pixeln fliehen vor ihm (Teil 3).

```python
%%p5 700 500
function setup() {
  createCanvas(700, 500);
}

function draw() {
  background(250);
}
```
