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

# 42 Neuronale Netze

Ein einzelnes Perzeptron kann nur trennen, was sich mit einer geraden Linie trennen lässt (Modul 41). Schaltet man aber mehrere Neuronen in **Schichten** hintereinander, entsteht ein **neuronales Netz**, das fast beliebige Muster lernen kann. Solche Netze stecken heute in Spracherkennung, Übersetzungsprogrammen und Bildgeneratoren. Die großen sind riesig, aber das Prinzip ist dasselbe wie in dem kleinen Netz, das du hier von Grund auf programmierst.

## Lernziele

- Du verstehst, wie eine versteckte Schicht das XOR-Problem löst.
- Du kennst die Sigmoid-Funktion als weiche Aktivierungsfunktion.
- Du programmierst ein Netz mit einer versteckten Schicht und berechnest seine Ausgabe.
- Du trainierst das Netz mit Backpropagation und beobachtest, wie der Fehler sinkt.
- Du kombinierst neuronale Netze mit einem genetischen Algorithmus (Neuroevolution).

```python
%load_ext p5magic
```

## Teil 1: Zwei Schichten lösen XOR

Erinnerung: XOR ist 1, wenn **genau eine** der beiden Eingaben 1 ist. Ein Perzeptron schafft das nicht. Man kann XOR aber in Teilfragen zerlegen, die jeweils mit einer geraden Linie lösbar sind:

- Neuron A fragt: Ist **mindestens eine** Eingabe 1? (ODER)
- Neuron B fragt: Sind **nicht beide** Eingaben 1? (NICHT-UND)
- Neuron C fragt: Sagen **A und B beide** ja? (UND)

C ist genau dann 1, wenn mindestens eine, aber nicht beide Eingaben 1 sind, und das ist XOR. A und B bilden die **versteckte Schicht**, C ist die **Ausgabeschicht**. Hier sind die Gewichte von Hand gewählt. Klicke auf die Eingaben links, um sie umzuschalten. Die Linien zeigen die Gewichte: Blau ist positiv, Orange negativ, die Dicke zeigt die Stärke.

```python
%%p5 600 400
let eingabe = [0, 1];
// Gewichte [für Eingabe 1, für Eingabe 2] und Bias jedes Neurons
const A = { w: [1, 1], b: -0.5 };    // ODER
const B = { w: [-1, -1], b: 1.5 };   // NICHT-UND
const C = { w: [1, 1], b: -1.5 };    // UND

function neuron(n, x) {
  const summe = n.w[0] * x[0] + n.w[1] * x[1] + n.b;
  return summe >= 0 ? 1 : 0;
}

const pos = {
  e0: [100, 130], e1: [100, 270],
  A: [300, 130], B: [300, 270],
  C: [500, 200],
};

function verbindung(von, nach, w) {
  stroke(w > 0 ? color(40, 90, 200) : color(220, 120, 0));
  strokeWeight(abs(w) * 4);
  line(...pos[von], ...pos[nach]);
}

function knoten(name, wert, titel) {
  stroke(30);
  strokeWeight(2);
  fill(wert === 1 ? color(255, 210, 60) : color(235));
  circle(...pos[name], 70);
  noStroke();
  fill(0);
  textAlign(CENTER, CENTER);
  textSize(26);
  text(wert, ...pos[name]);
  textSize(13);
  text(titel, pos[name][0], pos[name][1] + 50);
}

function setup() {
  createCanvas(600, 400);
}

function mousePressed() {
  for (const k of [0, 1]) {
    const [x, y] = pos["e" + k];
    if (dist(mouseX, mouseY, x, y) < 35) eingabe[k] = 1 - eingabe[k];
  }
}

function draw() {
  background(250);
  const a = neuron(A, eingabe);
  const b = neuron(B, eingabe);
  const c = neuron(C, [a, b]);

  verbindung("e0", "A", A.w[0]);
  verbindung("e1", "A", A.w[1]);
  verbindung("e0", "B", B.w[0]);
  verbindung("e1", "B", B.w[1]);
  verbindung("A", "C", C.w[0]);
  verbindung("B", "C", C.w[1]);

  knoten("e0", eingabe[0], "Eingabe 1 (Klick)");
  knoten("e1", eingabe[1], "Eingabe 2 (Klick)");
  knoten("A", a, "A: ODER");
  knoten("B", b, "B: NICHT-UND");
  knoten("C", c, "C: UND = XOR");

  textAlign(LEFT, BASELINE);
  textSize(14);
  text(`${eingabe[0]} XOR ${eingabe[1]} = ${c}`, 20, 30);
}
```

Das Problem: Hier hat ein Mensch die Gewichte ausgedacht. Bei größeren Aufgaben geht das nicht. Das Netz muss sie selbst lernen. Dafür braucht es zwei Werkzeuge, die die nächsten Teile vorstellen.

## Teil 2: Die Sigmoid-Funktion

Das Perzeptron entscheidet hart: Ist die Summe positiv, antwortet es 1, sonst 0. Für das Lernen in mehreren Schichten ist das ungünstig, denn eine winzige Änderung eines Gewichts ändert die Antwort entweder gar nicht oder schlagartig. Man kann nicht erkennen, in welche Richtung man die Gewichte verschieben muss.

Deshalb verwenden neuronale Netze eine **weiche** Aktivierungsfunktion. Die klassische ist die **Sigmoid-Funktion**:

<!-- #region -->
```javascript
function sigmoid(x) {
  return 1 / (1 + exp(-x));
}
```
<!-- #endregion -->

Sie liefert für große negative Summen fast 0, für große positive fast 1 und dazwischen einen sanften Übergang. Ihre **Steigung** lässt sich besonders einfach ausrechnen: Ist `s = sigmoid(x)`, dann ist die Steigung `s · (1 − s)`. Das wird beim Lernen wichtig.

Oben siehst du die Kurve. Unten wird ein einzelnes Neuron mit Sigmoid über der ganzen Fläche ausgewertet. Die Maus verändert waagrecht die Gewichte (wie steil der Übergang ist) und senkrecht den Bias (wo er liegt).

```python
%%p5 500 560
function sigmoid(x) {
  return 1 / (1 + exp(-x));
}

function setup() {
  createCanvas(500, 560);
}

function draw() {
  background(250);
  const staerke = map(mouseX, 0, width, 0.5, 15, true);
  const bias = map(mouseY, 0, height, 3, -3, true);

  // Kurve
  stroke(220);
  line(20, 110, 480, 110);
  line(250, 20, 250, 200);
  noFill();
  stroke(40, 90, 200);
  strokeWeight(2);
  beginShape();
  for (let px = 20; px <= 480; px += 2) {
    const x = map(px, 20, 480, -8, 8);
    vertex(px, map(sigmoid(x), 0, 1, 190, 30));
  }
  endShape();
  strokeWeight(1);
  noStroke();
  fill(0);
  text("sigmoid(x) für x von −8 bis 8", 20, 20);
  text("1", 255, 34);
  text("0", 255, 188);

  // Neuron auf der Fläche: Eingaben x, y von -1 bis 1
  for (let gx = 0; gx < 500; gx += 10) {
    for (let gy = 0; gy < 300; gy += 10) {
      const x = map(gx + 5, 0, 500, -1, 1);
      const y = map(gy + 5, 0, 300, 1, -1);
      const s = sigmoid(staerke * (0.8 * x + 0.6 * y) + bias);
      fill(lerpColor(color(220, 120, 0), color(40, 90, 200), s));
      rect(gx, 220 + gy, 10, 10);
    }
  }
  fill(0);
  text(`Gewichte × ${staerke.toFixed(1)}   Bias ${bias.toFixed(2)}   (Maus waagrecht / senkrecht)`, 10, 545);
}
```

Mit großen Gewichten wird der Übergang scharf wie beim Perzeptron. Mit kleinen Gewichten ist er weich, und das Neuron drückt Unsicherheit aus.

## Teil 3: Ein Netz mit versteckter Schicht

Jetzt bauen wir die Klasse `NeuronalesNetz`. Sie hat eine Eingabeschicht, eine versteckte Schicht und eine Ausgabeschicht. Jedes Neuron der versteckten Schicht ist mit jeder Eingabe verbunden, jedes Ausgabeneuron mit jedem versteckten Neuron. Die Gewichte speichern wir als **Matrix**, also als Array von Arrays: `w1[j][i]` ist das Gewicht von Eingabe `i` zum versteckten Neuron `j`.

Die Berechnung von vorn nach hinten heißt **Vorwärtsdurchlauf**. Jedes Neuron rechnet, was du vom Perzeptron kennst: gewichtete Summe plus Bias, dann die Aktivierungsfunktion.

<!-- #region -->
```javascript
vorwaerts(x) {
  const h = this.w1.map((zeile, j) =>
    sigmoid(zeile.reduce((s, w, i) => s + w * x[i], this.b1[j])));
  const o = this.w2.map((zeile, k) =>
    sigmoid(zeile.reduce((s, w, j) => s + w * h[j], this.b2[k])));
  return { h, o };
}
```
<!-- #endregion -->

Im Beispiel hat das Netz zwei Eingaben (die Mausposition), vier versteckte Neuronen und eine Ausgabe. Die Gewichte sind zufällig, das Netz hat noch nichts gelernt. Bewege die Maus und beobachte, wie die Werte durch das Netz fließen. Ein Klick würfelt neue Gewichte.

```python
%%p5 600 420
function sigmoid(x) {
  return 1 / (1 + exp(-x));
}

class NeuronalesNetz {
  constructor(eingaben, versteckt, ausgaben) {
    const zufall = (z, s) => Array.from({ length: z }, () => Array.from({ length: s }, () => random(-2, 2)));
    this.w1 = zufall(versteckt, eingaben);
    this.b1 = Array.from({ length: versteckt }, () => random(-1, 1));
    this.w2 = zufall(ausgaben, versteckt);
    this.b2 = Array.from({ length: ausgaben }, () => random(-1, 1));
  }

  vorwaerts(x) {
    const h = this.w1.map((zeile, j) => sigmoid(zeile.reduce((s, w, i) => s + w * x[i], this.b1[j])));
    const o = this.w2.map((zeile, k) => sigmoid(zeile.reduce((s, w, j) => s + w * h[j], this.b2[k])));
    return { h, o };
  }
}

let netz;

function setup() {
  createCanvas(600, 420);
  netz = new NeuronalesNetz(2, 4, 1);
}

function mousePressed() {
  netz = new NeuronalesNetz(2, 4, 1);
}

function schichtPositionen(anzahl, x) {
  return Array.from({ length: anzahl }, (_, i) => [x, 210 + (i - (anzahl - 1) / 2) * 90]);
}

function draw() {
  background(250);
  const x = [map(mouseX, 0, width, -1, 1, true), map(mouseY, 0, height, 1, -1, true)];
  const { h, o } = netz.vorwaerts(x);

  const pe = schichtPositionen(2, 100);
  const ph = schichtPositionen(4, 300);
  const po = schichtPositionen(1, 500);

  // Verbindungen
  for (let j = 0; j < 4; j++) {
    for (let i = 0; i < 2; i++) {
      const w = netz.w1[j][i];
      stroke(w > 0 ? color(40, 90, 200, 160) : color(220, 120, 0, 160));
      strokeWeight(abs(w) * 2.5);
      line(...pe[i], ...ph[j]);
    }
    const w = netz.w2[0][j];
    stroke(w > 0 ? color(40, 90, 200, 160) : color(220, 120, 0, 160));
    strokeWeight(abs(w) * 2.5);
    line(...ph[j], ...po[0]);
  }

  // Neuronen: Helligkeit = Wert
  const zeichnen = (p, wert, beschriftung) => {
    stroke(30);
    strokeWeight(2);
    fill(lerpColor(color(40), color(255, 220, 80), constrain(wert, 0, 1)));
    circle(...p, 56);
    noStroke();
    fill(wert > 0.5 ? 0 : 255);
    textAlign(CENTER, CENTER);
    textSize(13);
    text(wert.toFixed(2), ...p);
    fill(0);
    text(beschriftung, p[0], p[1] + 42);
  };
  zeichnen(pe[0], (x[0] + 1) / 2, "x = " + x[0].toFixed(2));
  zeichnen(pe[1], (x[1] + 1) / 2, "y = " + x[1].toFixed(2));
  h.forEach((wert, j) => zeichnen(ph[j], wert, ""));
  zeichnen(po[0], o[0], "Ausgabe");

  textAlign(LEFT, BASELINE);
  fill(0);
  textSize(13);
  text("Eingabe: Mausposition   Linien: blau positiv, orange negativ   Klick: neue Gewichte", 10, 20);
}
```

## Teil 4: Lernen mit Backpropagation

Wie lernt das Netz? Beim Perzeptron war es einfach: Fehler mal Eingabe mal Lernrate. Beim Netz kennen wir den Fehler aber nur an der **Ausgabe**. Wie viel Schuld trägt jedes versteckte Neuron daran?

Die Antwort heißt **Backpropagation** (Rückwärtsverteilung des Fehlers):

1. Fehler an der Ausgabe berechnen: `ziel − ausgabe`.
2. Diesen Fehler mit der Steigung der Sigmoid-Funktion `o · (1 − o)` multiplizieren. Das ergibt, wie stark die Ausgabesumme verändert werden soll.
3. Den Fehler **rückwärts** über die Gewichte auf die versteckten Neuronen verteilen: Ein Neuron, das über ein großes Gewicht verbunden ist, bekommt einen großen Anteil.
4. Alle Gewichte ein Stück in die Richtung schieben, die den Fehler verkleinert: Anteil des Neurons mal seine Eingabe mal Lernrate.

<!-- #region -->
```javascript
const dO = o.map((ok, k) => (ziel[k] - ok) * ok * (1 - ok));                        // Schritt 1+2
const dH = h.map((hj, j) => dO.reduce((s, d, k) => s + d * this.w2[k][j], 0) * hj * (1 - hj)); // Schritt 3
this.w2[k][j] += lernrate * dO[k] * h[j];                                            // Schritt 4
this.w1[j][i] += lernrate * dH[j] * x[i];
```
<!-- #endregion -->

Mathematisch steckt dahinter die Kettenregel der Differentialrechnung. Man muss sie aber nicht beherrschen, um das Verfahren zu benutzen.

Das Netz lernt jetzt XOR mit Zahlen zwischen 0 und 1. Links siehst du seine Antwort für jeden Punkt der Fläche. Die vier Ecken sind die vier Trainingsbeispiele. Rechts sinkt der **Fehler** (die mittlere quadratische Abweichung) im Lauf des Trainings. Ein Klick startet mit neuen Zufallsgewichten.

```python
%%p5 640 360
function sigmoid(x) {
  return 1 / (1 + exp(-x));
}

class NeuronalesNetz {
  constructor(eingaben, versteckt, ausgaben, lernrate) {
    const zufall = (z, s) => Array.from({ length: z }, () => Array.from({ length: s }, () => random(-1, 1)));
    this.w1 = zufall(versteckt, eingaben);
    this.b1 = Array.from({ length: versteckt }, () => random(-1, 1));
    this.w2 = zufall(ausgaben, versteckt);
    this.b2 = Array.from({ length: ausgaben }, () => random(-1, 1));
    this.lernrate = lernrate;
  }

  vorwaerts(x) {
    const h = this.w1.map((zeile, j) => sigmoid(zeile.reduce((s, w, i) => s + w * x[i], this.b1[j])));
    const o = this.w2.map((zeile, k) => sigmoid(zeile.reduce((s, w, j) => s + w * h[j], this.b2[k])));
    return { h, o };
  }

  trainieren(x, ziel) {
    const { h, o } = this.vorwaerts(x);
    const dO = o.map((ok, k) => (ziel[k] - ok) * ok * (1 - ok));
    const dH = h.map((hj, j) => dO.reduce((s, d, k) => s + d * this.w2[k][j], 0) * hj * (1 - hj));
    for (let k = 0; k < this.w2.length; k++) {
      for (let j = 0; j < h.length; j++) this.w2[k][j] += this.lernrate * dO[k] * h[j];
      this.b2[k] += this.lernrate * dO[k];
    }
    for (let j = 0; j < this.w1.length; j++) {
      for (let i = 0; i < x.length; i++) this.w1[j][i] += this.lernrate * dH[j] * x[i];
      this.b1[j] += this.lernrate * dH[j];
    }
  }
}

const DATEN = [
  { x: [0, 0], ziel: [0] },
  { x: [1, 0], ziel: [1] },
  { x: [0, 1], ziel: [1] },
  { x: [1, 1], ziel: [0] },
];
let netz;
let verlauf = [];

function neustart() {
  netz = new NeuronalesNetz(2, 4, 1, 0.5);
  verlauf = [];
}

function fehler() {
  return DATEN.reduce((s, d) => s + sq(d.ziel[0] - netz.vorwaerts(d.x).o[0]), 0) / DATEN.length;
}

function setup() {
  createCanvas(640, 360);
  neustart();
}

function mousePressed() {
  neustart();
}

function draw() {
  for (let k = 0; k < 100; k++) {
    const d = random(DATEN);
    netz.trainieren(d.x, d.ziel);
  }
  verlauf.push(fehler());
  if (verlauf.length > 400) verlauf.shift();

  background(250);
  // Antwort des Netzes auf der Fläche 0..1
  noStroke();
  for (let gx = 0; gx < 300; gx += 10) {
    for (let gy = 0; gy < 300; gy += 10) {
      const o = netz.vorwaerts([(gx + 5) / 300, 1 - (gy + 5) / 300]).o[0];
      fill(o * 255);
      rect(30 + gx, 30 + gy, 10, 10);
    }
  }
  for (const d of DATEN) {
    stroke(d.ziel[0] ? color(40, 90, 200) : color(220, 120, 0));
    strokeWeight(4);
    noFill();
    circle(30 + d.x[0] * 300, 330 - d.x[1] * 300, 24);
  }

  // Fehlerkurve
  noStroke();
  fill(0);
  text("Antwort des Netzes (weiß = 1, schwarz = 0)", 30, 20);
  text("Fehler im Lauf des Trainings", 360, 20);
  stroke(200);
  line(360, 330, 620, 330);
  line(360, 30, 360, 330);
  noFill();
  stroke(200, 40, 40);
  strokeWeight(2);
  beginShape();
  verlauf.forEach((f, i) => vertex(map(i, 0, 400, 360, 620), map(f, 0, 0.3, 330, 30, true)));
  endShape();

  noStroke();
  fill(0);
  textSize(12);
  DATEN.forEach((d, i) => {
    const o = netz.vorwaerts(d.x).o[0];
    text(`${d.x[0]} XOR ${d.x[1]} → ${o.toFixed(3)}   (Ziel ${d.ziel[0]})`, 400, 230 + i * 18);
  });
  text(`Fehler: ${verlauf[verlauf.length - 1].toFixed(4)}   Klick: neu starten`, 400, 310);
}
```

Manchmal bleibt das Netz eine Weile hängen, bevor der Fehler plötzlich absinkt. Selten findet es aus einer ungünstigen Startlage gar nicht heraus. Dann hilft ein Neustart mit anderen Zufallsgewichten.

## Teil 5: Schwierigere Muster

Mit mehr versteckten Neuronen kann ein Netz kompliziertere Grenzen lernen. Jedes versteckte Neuron steuert gewissermaßen eine eigene gerade Kante bei, und die Ausgabe setzt sie zu einer Form zusammen.

Das Beispiel bietet drei Muster an, die ein Perzeptron nie lernen könnte: einen **Kreis**, ein **Schachbrett** aus 3×3 Feldern und eine **Welle**. Mit den Tasten `+` und `−` änderst du die Zahl der versteckten Neuronen (dabei beginnt das Training neu). Mit zu wenigen Neuronen bleibt der Fehler hoch, weil das Netz die Form gar nicht darstellen kann.

```python
%%p5 640 400
function sigmoid(x) {
  return 1 / (1 + exp(-x));
}

class NeuronalesNetz {
  constructor(eingaben, versteckt, ausgaben, lernrate) {
    const zufall = (z, s) => Array.from({ length: z }, () => Array.from({ length: s }, () => random(-1, 1)));
    this.w1 = zufall(versteckt, eingaben);
    this.b1 = Array.from({ length: versteckt }, () => random(-1, 1));
    this.w2 = zufall(ausgaben, versteckt);
    this.b2 = Array.from({ length: ausgaben }, () => random(-1, 1));
    this.lernrate = lernrate;
  }

  vorwaerts(x) {
    const h = this.w1.map((zeile, j) => sigmoid(zeile.reduce((s, w, i) => s + w * x[i], this.b1[j])));
    const o = this.w2.map((zeile, k) => sigmoid(zeile.reduce((s, w, j) => s + w * h[j], this.b2[k])));
    return { h, o };
  }

  trainieren(x, ziel) {
    const { h, o } = this.vorwaerts(x);
    const dO = o.map((ok, k) => (ziel[k] - ok) * ok * (1 - ok));
    const dH = h.map((hj, j) => dO.reduce((s, d, k) => s + d * this.w2[k][j], 0) * hj * (1 - hj));
    for (let k = 0; k < this.w2.length; k++) {
      for (let j = 0; j < h.length; j++) this.w2[k][j] += this.lernrate * dO[k] * h[j];
      this.b2[k] += this.lernrate * dO[k];
    }
    for (let j = 0; j < this.w1.length; j++) {
      for (let i = 0; i < x.length; i++) this.w1[j][i] += this.lernrate * dH[j] * x[i];
      this.b1[j] += this.lernrate * dH[j];
    }
  }
}

const MUSTER = {
  Kreis: (x, y) => (x * x + y * y < 0.4 ? 1 : 0),
  Schachbrett: (x, y) => (floor((x + 1) * 1.5) + floor((y + 1) * 1.5)) % 2,
  Welle: (x, y) => (y > 0.5 * sin(x * 4) ? 1 : 0),
};
let muster = "Kreis";
let versteckt = 8;
let netz, daten, verlauf;

function neustart() {
  netz = new NeuronalesNetz(2, versteckt, 1, 0.3);
  daten = Array.from({ length: 300 }, () => {
    const x = random(-1, 1);
    const y = random(-1, 1);
    return { x: [x, y], ziel: [MUSTER[muster](x, y)] };
  });
  verlauf = [];
}

function setup() {
  createCanvas(640, 400);
  neustart();
}

function keyPressed() {
  if (!["1", "2", "3", "+", "-"].includes(key)) return;
  if (key === "1") muster = "Kreis";
  if (key === "2") muster = "Schachbrett";
  if (key === "3") muster = "Welle";
  if (key === "+") versteckt = min(versteckt + 1, 30);
  if (key === "-") versteckt = max(versteckt - 1, 1);
  neustart();
}

function draw() {
  for (let k = 0; k < 600; k++) {
    const d = random(daten);
    netz.trainieren(d.x, d.ziel);
  }
  const fehler = daten.reduce((s, d) => s + sq(d.ziel[0] - netz.vorwaerts(d.x).o[0]), 0) / daten.length;
  verlauf.push(fehler);

  background(250);
  noStroke();
  for (let gx = 0; gx < 360; gx += 12) {
    for (let gy = 0; gy < 360; gy += 12) {
      const o = netz.vorwaerts([map(gx + 6, 0, 360, -1, 1), map(gy + 6, 0, 360, 1, -1)]).o[0];
      fill(lerpColor(color(250, 225, 195), color(200, 215, 245), o));
      rect(20 + gx, 30 + gy, 12, 12);
    }
  }
  for (const d of daten) {
    fill(d.ziel[0] ? color(40, 90, 200) : color(220, 120, 0));
    circle(20 + map(d.x[0], -1, 1, 0, 360), 30 + map(d.x[1], 1, -1, 0, 360), 5);
  }

  stroke(200);
  line(400, 370, 620, 370);
  line(400, 120, 400, 370);
  noFill();
  stroke(200, 40, 40);
  strokeWeight(2);
  beginShape();
  const sicht = verlauf.slice(-300);
  sicht.forEach((f, i) => vertex(map(i, 0, 300, 400, 620), map(f, 0, 0.25, 370, 120, true)));
  endShape();
  strokeWeight(1);

  noStroke();
  fill(0);
  text(`Muster: ${muster}  (Tasten 1, 2, 3)`, 400, 40);
  text(`Versteckte Neuronen: ${versteckt}  (Tasten + und −)`, 400, 60);
  text(`Fehler: ${fehler.toFixed(4)}   Durchgänge: ${verlauf.length * 600}`, 400, 80);
  text("Fehlerverlauf", 400, 110);
}
```

Das Schachbrett ist am schwersten: Das Netz muss neun Felder auseinanderhalten und braucht dafür deutlich mehr Neuronen und Zeit. Manchmal lernt es nur einen Teil der Felder. Echte Netze haben deshalb oft viele versteckte Schichten hintereinander, man spricht dann von **Deep Learning**.

## Teil 6: Fahrzeuge lernen fahren

Im Projekt verbinden wir neuronale Netze mit dem genetischen Algorithmus aus Modul 40. Diese Kombination heißt **Neuroevolution**. Es gibt keine Trainingsdaten mit richtigen Antworten. Stattdessen bekommt jedes Fahrzeug ein Netz als „Gehirn“, und die Evolution sucht die Gewichte, mit denen es am weitesten kommt.

- **Sinne:** Jedes Fahrzeug hat fünf Sensoren, die wie Fühler nach vorn und zur Seite zeigen. Jeder misst, wie weit es bis zum Rand der Strecke ist. Diese fünf Werte sind die Eingaben des Netzes.
- **Gehirn:** ein Netz mit 5 Eingaben, 6 versteckten Neuronen und einer Ausgabe. Die Ausgabe zwischen 0 und 1 bestimmt den Lenkeinschlag: unter 0.5 links, über 0.5 rechts.
- **Fitness:** wie weit das Fahrzeug um die Strecke gekommen ist, bevor es von der Fahrbahn abkommt.
- **Vermehrung:** Das Erbgut ist die Liste aller Gewichte. Kinder entstehen als Kopie eines Elternteils, bei der einige Gewichte leicht verändert werden. Das beste Fahrzeug wird unverändert übernommen (Elitismus).

Die Strecke ist in **Polarkoordinaten** beschrieben (Modul 22): Für jeden Winkel liefert die Funktion `streckenRadius` den Abstand der Fahrbahnmitte vom Mittelpunkt. Ob ein Punkt auf der Fahrbahn liegt, prüft man, indem man seinen Winkel und Abstand ausrechnet und mit dem Radius vergleicht.

Die Taste `s` schaltet einen Schnelldurchlauf ein. Die Sensoren des besten noch fahrenden Fahrzeugs werden eingezeichnet.

```python
%%p5 700 500
const ANZAHL = 60;
const BREITE = 30;     // halbe Fahrbahnbreite
const TEMPO = 2.5;
const SENSOR_WINKEL = [-1.2, -0.6, 0, 0.6, 1.2];
const SENSOR_LAENGE = 100;
let fahrzeuge = [];
let generation = 1;
let bild = 0;
let schnell = false;
let besteRunden = 0;

function sigmoid(x) {
  return 1 / (1 + exp(-x));
}

class NeuronalesNetz {
  constructor(eingaben, versteckt, ausgaben) {
    const zufall = (z, s) => Array.from({ length: z }, () => Array.from({ length: s }, () => random(-1, 1)));
    this.w1 = zufall(versteckt, eingaben);
    this.b1 = Array.from({ length: versteckt }, () => random(-1, 1));
    this.w2 = zufall(ausgaben, versteckt);
    this.b2 = Array.from({ length: ausgaben }, () => random(-1, 1));
  }

  vorwaerts(x) {
    const h = this.w1.map((zeile, j) => sigmoid(zeile.reduce((s, w, i) => s + w * x[i], this.b1[j])));
    return this.w2.map((zeile, k) => sigmoid(zeile.reduce((s, w, j) => s + w * h[j], this.b2[k])));
  }

  kopieren() {
    const k = Object.create(NeuronalesNetz.prototype);
    k.w1 = this.w1.map((z) => [...z]);
    k.b1 = [...this.b1];
    k.w2 = this.w2.map((z) => [...z]);
    k.b2 = [...this.b2];
    return k;
  }

  mutieren(rate) {
    const m = (w) => (random() < rate ? w + randomGaussian(0, 0.5) : w);
    this.w1 = this.w1.map((z) => z.map(m));
    this.b1 = this.b1.map(m);
    this.w2 = this.w2.map((z) => z.map(m));
    this.b2 = this.b2.map(m);
    return this;
  }
}

// --- die Strecke ---
function streckenRadius(winkel) {
  return 150 + 32 * sin(3 * winkel) + 18 * cos(2 * winkel + 1);
}

// Leinwandpunkt in (Winkel, Abstand) umrechnen; die Strecke ist waagrecht gestreckt
function polar(x, y) {
  const dx = (x - width / 2) / 1.4;
  const dy = (y - height / 2) / 0.95;
  return { winkel: atan2(dy, dx), abstand: sqrt(dx * dx + dy * dy) };
}

function kartesisch(winkel, r) {
  return createVector(width / 2 + r * cos(winkel) * 1.4, height / 2 + r * sin(winkel) * 0.95);
}

function aufStrecke(x, y) {
  const p = polar(x, y);
  return abs(p.abstand - streckenRadius(p.winkel)) < BREITE;
}

class Fahrzeug {
  constructor(gehirn) {
    this.gehirn = gehirn ?? new NeuronalesNetz(5, 6, 1);
    this.pos = kartesisch(0, streckenRadius(0));
    const voraus = kartesisch(0.05, streckenRadius(0.05));
    this.richtung = atan2(voraus.y - this.pos.y, voraus.x - this.pos.x);
    this.lebt = true;
    this.strecke = 0;               // zurückgelegter Winkel
    this.letzterWinkel = 0;
    this.sensoren = [];
  }

  messen() {
    this.sensoren = SENSOR_WINKEL.map((w) => {
      const r = this.richtung + w;
      let d = 0;
      while (d < SENSOR_LAENGE && aufStrecke(this.pos.x + cos(r) * d, this.pos.y + sin(r) * d)) d += 5;
      return d;
    });
  }

  bewegen() {
    if (!this.lebt) return;
    this.messen();
    const [lenkung] = this.gehirn.vorwaerts(this.sensoren.map((d) => d / SENSOR_LAENGE));
    this.richtung += (lenkung - 0.5) * 0.3;
    this.pos.x += cos(this.richtung) * TEMPO;
    this.pos.y += sin(this.richtung) * TEMPO;

    const w = polar(this.pos.x, this.pos.y).winkel;
    let dw = w - this.letzterWinkel;
    if (dw > PI) dw -= TWO_PI;
    if (dw < -PI) dw += TWO_PI;
    this.strecke += dw;
    this.letzterWinkel = w;

    if (!aufStrecke(this.pos.x, this.pos.y) || this.strecke < -0.5) this.lebt = false;
  }

  fitness() {
    return pow(max(this.strecke, 0.01), 2);
  }

  zeichnen(farbe) {
    push();
    translate(this.pos.x, this.pos.y);
    rotate(this.richtung);
    noStroke();
    fill(farbe);
    rectMode(CENTER);
    rect(0, 0, 14, 7, 2);
    pop();
  }
}

function neueGeneration() {
  const sortiert = [...fahrzeuge].sort((a, b) => b.fitness() - a.fitness());
  besteRunden = max(besteRunden, sortiert[0].strecke / TWO_PI);
  const summe = fahrzeuge.reduce((s, f) => s + f.fitness(), 0);
  const waehlen = () => {
    let r = random(summe);
    for (const f of fahrzeuge) {
      r -= f.fitness();
      if (r <= 0) return f;
    }
    return fahrzeuge[0];
  };
  const neu = [new Fahrzeug(sortiert[0].gehirn.kopieren())]; // Elitismus
  while (neu.length < ANZAHL) neu.push(new Fahrzeug(waehlen().gehirn.kopieren().mutieren(0.15)));
  fahrzeuge = neu;
  generation++;
  bild = 0;
}

function setup() {
  createCanvas(700, 500);
  for (let i = 0; i < ANZAHL; i++) fahrzeuge.push(new Fahrzeug());
}

function keyPressed() {
  if (key === "s") schnell = !schnell;
}

function streckeZeichnen() {
  noStroke();
  fill(90);
  beginShape();
  for (let w = 0; w < TWO_PI; w += 0.02) {
    const p = kartesisch(w, streckenRadius(w) + BREITE);
    vertex(p.x, p.y);
  }
  endShape(CLOSE);
  fill(40, 110, 50);
  beginShape();
  for (let w = 0; w < TWO_PI; w += 0.02) {
    const p = kartesisch(w, streckenRadius(w) - BREITE);
    vertex(p.x, p.y);
  }
  endShape(CLOSE);
  // Startlinie
  stroke(255);
  strokeWeight(3);
  const a = kartesisch(0, streckenRadius(0) - BREITE);
  const b = kartesisch(0, streckenRadius(0) + BREITE);
  line(a.x, a.y, b.x, b.y);
}

function draw() {
  const schritte = schnell ? 10 : 1;
  for (let k = 0; k < schritte; k++) {
    for (const f of fahrzeuge) f.bewegen();
    bild++;
    const alleTot = fahrzeuge.every((f) => !f.lebt);
    const rundenGeschafft = fahrzeuge.some((f) => f.strecke > 3 * TWO_PI);
    if (alleTot || rundenGeschafft || bild > 3000) neueGeneration();
  }

  background(40, 110, 50);
  streckeZeichnen();

  const lebende = fahrzeuge.filter((f) => f.lebt);
  for (const f of fahrzeuge) if (!f.lebt) f.zeichnen(color(150, 60, 60, 120));
  for (const f of lebende) f.zeichnen(color(255, 220, 60));

  if (lebende.length > 0) {
    const bester = lebende.reduce((b, f) => (f.strecke > b.strecke ? f : b));
    stroke(80, 200, 255);
    strokeWeight(1);
    bester.sensoren.forEach((d, i) => {
      const r = bester.richtung + SENSOR_WINKEL[i];
      line(bester.pos.x, bester.pos.y, bester.pos.x + cos(r) * d, bester.pos.y + sin(r) * d);
    });
    bester.zeichnen(color(80, 200, 255));
  }

  noStroke();
  fill(255);
  textSize(13);
  text(`Generation ${generation}   unterwegs: ${lebende.length}/${ANZAHL}   beste Leistung bisher: ${besteRunden.toFixed(2)} Runden`, 10, 20);
  text("s: Schnelldurchlauf " + (schnell ? "an" : "aus"), 10, height - 10);
}
```

In den ersten Generationen fahren fast alle Fahrzeuge geradeaus von der Strecke. Nach wenigen Generationen schaffen die ersten die erste Kurve, und oft fährt schon vor der zehnten Generation eines mehrere Runden. Niemand hat dem Netz gesagt, dass es bei kurzem linkem Sensor nach rechts lenken soll. Diese Regel steckt jetzt in seinen Gewichten.

## Übung

1. Ändere in Teil 1 die Gewichte so, dass das Netz XNOR berechnet (1, wenn beide Eingaben gleich sind).
2. Probiere in Teil 4 verschiedene Lernraten aus (0.05, 0.5, 5). Wie verändert sich die Fehlerkurve?
3. Gib den Fahrzeugen in Teil 6 eine zweite Ausgabe für das Tempo (zwischen 1 und 4). Die Fitness sollte dann auch belohnen, wer schnell ist.
4. Bonus: Speichere in Teil 6 das beste Gehirn als Text mit `JSON.stringify(gehirn)` und gib es mit `print` aus. Starte damit eine neue Simulation, in der alle Fahrzeuge dieses Gehirn bekommen, und verändere die Strecke. Fährt es auch auf einer Strecke, die es nie gesehen hat?

```python
%%p5 700 500
function setup() {
  createCanvas(700, 500);
}

function draw() {
  background(250);
}
```
