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

# 33 Labyrinthe und Wegsuche

Wie findet ein Navigationsgerät den kürzesten Weg? Wie läuft ein Gegner in einem Spiel um Hindernisse herum auf dich zu? Beides sind Fragen der **Wegsuche**. In diesem Modul baust du zuerst Labyrinthe, dann lernst du zwei berühmte Suchverfahren kennen: die **Breitensuche** und den **A\*-Algorithmus**. Zum Schluss setzt du alles zu einem Spiel zusammen, in dem ein Verfolger dich durch das Labyrinth jagt.

## Lernziele

- Du speicherst ein Labyrinth als Raster von Zellen mit Wänden.
- Du erzeugst ein Labyrinth mit einem Stapel und Rücksetzen (Backtracking).
- Du durchsuchst ein Raster mit der Breitensuche und einer Warteschlange.
- Du rekonstruierst den kürzesten Weg über gespeicherte Vorgänger.
- Du beschleunigst die Suche mit einer Schätzfunktion (A\*).

```python
%load_ext p5magic
```

## Teil 1: Zellen mit Wänden

Ein Labyrinth ist ein Raster von Zellen. Jede Zelle hat vier Wände: oben, rechts, unten, links. Wir speichern sie als Array von Wahrheitswerten. Am Anfang stehen alle Wände. Ein Labyrinth entsteht, indem man gezielt Wände zwischen benachbarten Zellen einreißt.

Das Raster ist diesmal ein **eindimensionales** Array. Die Zelle in Spalte `s` und Zeile `z` liegt an der Stelle `s + z * spalten`. Diese Umrechnung erledigt die Funktion `index`. Außerhalb des Rasters liefert sie −1.

Klicke auf eine Zelle, um ihre rechte Wand umzuschalten, mit gedrückter Umschalttaste die untere.

```python
%%p5 400 400
const GROESSE = 40;
let spalten, zeilen;
let zellen = [];

class Zelle {
  constructor(s, z) {
    this.s = s;
    this.z = z;
    this.waende = [true, true, true, true]; // oben, rechts, unten, links
  }

  zeichnen() {
    const x = this.s * GROESSE;
    const y = this.z * GROESSE;
    stroke(30);
    strokeWeight(2);
    if (this.waende[0]) line(x, y, x + GROESSE, y);
    if (this.waende[1]) line(x + GROESSE, y, x + GROESSE, y + GROESSE);
    if (this.waende[2]) line(x + GROESSE, y + GROESSE, x, y + GROESSE);
    if (this.waende[3]) line(x, y + GROESSE, x, y);
  }
}

function index(s, z) {
  if (s < 0 || z < 0 || s >= spalten || z >= zeilen) return -1;
  return s + z * spalten;
}

function setup() {
  createCanvas(400, 400);
  spalten = floor(width / GROESSE);
  zeilen = floor(height / GROESSE);
  for (let z = 0; z < zeilen; z++) {
    for (let s = 0; s < spalten; s++) zellen.push(new Zelle(s, z));
  }
}

function mousePressed() {
  const s = floor(mouseX / GROESSE);
  const z = floor(mouseY / GROESSE);
  const i = index(s, z);
  if (i === -1) return;
  const a = zellen[i];
  if (keyIsDown(SHIFT)) {
    const b = zellen[index(s, z + 1)];
    if (!b) return;
    a.waende[2] = !a.waende[2];
    b.waende[0] = a.waende[2];  // die gemeinsame Wand gehört beiden
  } else {
    const b = zellen[index(s + 1, z)];
    if (!b) return;
    a.waende[1] = !a.waende[1];
    b.waende[3] = a.waende[1];
  }
}

function draw() {
  background(250);
  for (const c of zellen) c.zeichnen();
}
```

Jede Wand zwischen zwei Zellen ist doppelt gespeichert: als rechte Wand der linken und als linke Wand der rechten Zelle. Beim Einreißen müssen deshalb immer beide geändert werden.

## Teil 2: Ein Labyrinth wächst

Das bekannteste Verfahren, ein Labyrinth zu erzeugen, heißt **rekursives Backtracking**. Man stelle sich einen Maulwurf vor, der Gänge gräbt:

1. Er beginnt in einer Zelle und markiert sie als besucht.
2. Er wählt zufällig eine **unbesuchte** Nachbarzelle, reißt die Wand dazwischen ein und geht hinüber.
3. Hat er keine unbesuchten Nachbarn mehr, geht er seinen Weg zurück, bis er an eine Zelle mit unbesuchten Nachbarn kommt.
4. Ist er ganz am Anfang angekommen, ist das Labyrinth fertig.

Für den Rückweg braucht er einen **Stapel** (englisch *stack*): ein Array, bei dem man mit `push` oben etwas auflegt und mit `pop` das oberste wieder herunternimmt. Weil jede Zelle genau einmal betreten wird und nie ein Kreis entsteht, gibt es zwischen zwei beliebigen Zellen immer **genau einen** Weg.

Hier gräbt der Maulwurf langsam, damit du zusehen kannst. Die orangefarbene Zelle ist er selbst, die hellblauen Zellen liegen auf dem Stapel.

```python
%%p5 400 400
const GROESSE = 25;
let spalten, zeilen;
let zellen = [];
let stapel = [];
let aktuell;

class Zelle {
  constructor(s, z) {
    this.s = s;
    this.z = z;
    this.waende = [true, true, true, true];
    this.besucht = false;
  }

  zeichnen(farbe) {
    const x = this.s * GROESSE;
    const y = this.z * GROESSE;
    noStroke();
    if (farbe) {
      fill(farbe);
      rect(x, y, GROESSE, GROESSE);
    } else if (this.besucht) {
      fill(250);
      rect(x, y, GROESSE, GROESSE);
    }
    stroke(30);
    strokeWeight(2);
    if (this.waende[0]) line(x, y, x + GROESSE, y);
    if (this.waende[1]) line(x + GROESSE, y, x + GROESSE, y + GROESSE);
    if (this.waende[2]) line(x + GROESSE, y + GROESSE, x, y + GROESSE);
    if (this.waende[3]) line(x, y + GROESSE, x, y);
  }
}

function index(s, z) {
  if (s < 0 || z < 0 || s >= spalten || z >= zeilen) return -1;
  return s + z * spalten;
}

function unbesuchteNachbarn(c) {
  const kandidaten = [
    zellen[index(c.s, c.z - 1)],
    zellen[index(c.s + 1, c.z)],
    zellen[index(c.s, c.z + 1)],
    zellen[index(c.s - 1, c.z)],
  ];
  return kandidaten.filter((n) => n && !n.besucht);
}

function wandEinreissen(a, b) {
  const ds = b.s - a.s;
  const dz = b.z - a.z;
  if (ds === 1) { a.waende[1] = false; b.waende[3] = false; }
  if (ds === -1) { a.waende[3] = false; b.waende[1] = false; }
  if (dz === 1) { a.waende[2] = false; b.waende[0] = false; }
  if (dz === -1) { a.waende[0] = false; b.waende[2] = false; }
}

function graben() {
  const nachbarn = unbesuchteNachbarn(aktuell);
  if (nachbarn.length > 0) {
    const naechste = random(nachbarn);
    stapel.push(aktuell);
    wandEinreissen(aktuell, naechste);
    naechste.besucht = true;
    aktuell = naechste;
  } else if (stapel.length > 0) {
    aktuell = stapel.pop(); // zurückgehen
  }
}

function setup() {
  createCanvas(400, 400);
  spalten = floor(width / GROESSE);
  zeilen = floor(height / GROESSE);
  for (let z = 0; z < zeilen; z++) {
    for (let s = 0; s < spalten; s++) zellen.push(new Zelle(s, z));
  }
  aktuell = zellen[0];
  aktuell.besucht = true;
}

function draw() {
  background(70);
  for (let i = 0; i < 2; i++) graben();
  for (const c of zellen) c.zeichnen();
  for (const c of stapel) c.zeichnen(color(190, 215, 245));
  if (stapel.length > 0) aktuell.zeichnen(color(240, 150, 40));
}
```

`kandidaten.filter((n) => n && !n.besucht)` behält nur die Nachbarn, die es gibt (am Rand liefert `zellen[-1]` den Wert `undefined`) und die noch nicht besucht sind. Die kurze Funktionsschreibweise `(n) => …` heißt **Pfeilfunktion**. Modul 35 erklärt sie genauer.

## Teil 3: Breitensuche

Jetzt soll der Computer einen Weg **finden**. Die **Breitensuche** breitet sich wie eine Welle aus, die von einem Stein im Wasser ausgeht: Erst werden alle Zellen im Abstand 1 besucht, dann alle im Abstand 2, und so weiter. Dafür braucht sie eine **Warteschlange** (englisch *queue*): Neue Zellen kommen hinten dazu (`push`), bearbeitet wird immer die vorderste (`shift`). Wer zuerst kommt, wird zuerst bearbeitet.

<!-- #region -->
```javascript
schlange.push(start);
abstand[start] = 0;
while (schlange.length > 0) {
  const c = schlange.shift();
  for (const n of offeneNachbarn(c)) {
    if (abstand[n] === undefined) {
      abstand[n] = abstand[c] + 1;
      schlange.push(n);
    }
  }
}
```
<!-- #endregion -->

Im Beispiel wird zuerst sofort ein Labyrinth erzeugt (dieselbe Methode wie in Teil 2, nur ohne Pause). Danach breitet sich die Welle von der Zelle aus, auf die du klickst. Die Farbe zeigt den Abstand. Neu ist `offeneNachbarn`: Sie liefert nur Nachbarn, zu denen keine Wand im Weg steht.

```python
%%p5 400 400
const GROESSE = 20;
let spalten, zeilen;
let zellen = [];
let abstand = [];
let schlange = [];
let groesster = 1;

class Zelle {
  constructor(s, z) {
    this.s = s;
    this.z = z;
    this.waende = [true, true, true, true];
    this.besucht = false;
  }
}

function index(s, z) {
  if (s < 0 || z < 0 || s >= spalten || z >= zeilen) return -1;
  return s + z * spalten;
}

function nachbar(c, richtung) {
  const ds = [0, 1, 0, -1][richtung];
  const dz = [-1, 0, 1, 0][richtung];
  return zellen[index(c.s + ds, c.z + dz)];
}

function labyrinthErzeugen() {
  const stapel = [zellen[0]];
  zellen[0].besucht = true;
  while (stapel.length > 0) {
    const c = stapel[stapel.length - 1];
    const moeglich = [0, 1, 2, 3].filter((r) => nachbar(c, r) && !nachbar(c, r).besucht);
    if (moeglich.length === 0) {
      stapel.pop();
      continue;
    }
    const r = random(moeglich);
    const n = nachbar(c, r);
    c.waende[r] = false;
    n.waende[(r + 2) % 4] = false; // die gegenüberliegende Wand
    n.besucht = true;
    stapel.push(n);
  }
}

function offeneNachbarn(c) {
  const liste = [];
  for (let r = 0; r < 4; r++) {
    if (!c.waende[r]) liste.push(nachbar(c, r));
  }
  return liste;
}

function sucheStarten(start) {
  abstand = [];
  abstand[index(start.s, start.z)] = 0;
  schlange = [start];
  groesster = 1;
}

function sucheSchritt() {
  // eine ganze Welle pro Bild: alle Zellen, die gerade in der Schlange sind
  const anzahl = schlange.length;
  for (let i = 0; i < anzahl; i++) {
    const c = schlange.shift();
    const dc = abstand[index(c.s, c.z)];
    for (const n of offeneNachbarn(c)) {
      const ni = index(n.s, n.z);
      if (abstand[ni] === undefined) {
        abstand[ni] = dc + 1;
        groesster = max(groesster, dc + 1);
        schlange.push(n);
      }
    }
  }
}

function setup() {
  createCanvas(400, 400);
  colorMode(HSB);
  spalten = floor(width / GROESSE);
  zeilen = floor(height / GROESSE);
  for (let z = 0; z < zeilen; z++) {
    for (let s = 0; s < spalten; s++) zellen.push(new Zelle(s, z));
  }
  labyrinthErzeugen();
  sucheStarten(zellen[0]);
}

function mousePressed() {
  const i = index(floor(mouseX / GROESSE), floor(mouseY / GROESSE));
  if (i !== -1) sucheStarten(zellen[i]);
}

function draw() {
  background(0, 0, 98);
  sucheSchritt();
  for (const c of zellen) {
    const x = c.s * GROESSE;
    const y = c.z * GROESSE;
    const d = abstand[index(c.s, c.z)];
    if (d !== undefined) {
      noStroke();
      fill(map(d, 0, groesster, 0, 280), 60, 95);
      rect(x, y, GROESSE, GROESSE);
    }
    stroke(0, 0, 15);
    strokeWeight(2);
    if (c.waende[0]) line(x, y, x + GROESSE, y);
    if (c.waende[1]) line(x + GROESSE, y, x + GROESSE, y + GROESSE);
    if (c.waende[2]) line(x + GROESSE, y + GROESSE, x, y + GROESSE);
    if (c.waende[3]) line(x, y + GROESSE, x, y);
  }
}
```

Mit den Richtungen 0 bis 3 (oben, rechts, unten, links) wird der Code kürzer: Die gegenüberliegende Wand von Richtung `r` ist immer `(r + 2) % 4`. Statt rekursiv arbeitet `labyrinthErzeugen` mit einer Schleife und benutzt das letzte Element des Stapels als aktuelle Zelle.

## Teil 4: Den Weg zurückverfolgen

Die Breitensuche kennt jetzt für jede Zelle den Abstand zum Start. Den **Weg** kennt sie noch nicht. Dafür merken wir uns beim Ausbreiten für jede Zelle, **von wo** die Welle gekommen ist: ihren **Vorgänger**. Am Ziel angekommen, folgen wir den Vorgängern rückwärts bis zum Start.

<!-- #region -->
```javascript
const weg = [];
let c = ziel;
while (c !== undefined) {
  weg.push(c);
  c = vorgaenger[c];
}
weg.reverse();   // jetzt vom Start zum Ziel
```
<!-- #endregion -->

Weil die Breitensuche in Wellen vorgeht, ist der gefundene Weg immer ein **kürzester** Weg. Diesmal ist das Labyrinth kein perfektes Labyrinth, sondern ein offenes Feld mit Mauern, sodass es viele Wege gibt. Der Start ist oben links, das Ziel folgt der Maus. Ein Klick verteilt neue Mauern.

```python
%%p5 500 400
const GROESSE = 20;
let spalten, zeilen;
let mauer = [];

function setup() {
  createCanvas(500, 400);
  spalten = width / GROESSE;
  zeilen = height / GROESSE;
  mauernSetzen();
}

function mauernSetzen() {
  for (let i = 0; i < spalten * zeilen; i++) mauer[i] = random() < 0.3;
  mauer[0] = false;
}

function mousePressed() {
  mauernSetzen();
}

function breitensuche(start, ziel) {
  const vorgaenger = [];
  const gesehen = [];
  const schlange = [start];
  gesehen[start] = true;
  while (schlange.length > 0) {
    const c = schlange.shift();
    if (c === ziel) break;
    const s = c % spalten;
    const z = floor(c / spalten);
    for (const [ds, dz] of [[0, -1], [1, 0], [0, 1], [-1, 0]]) {
      const ns = s + ds;
      const nz = z + dz;
      if (ns < 0 || nz < 0 || ns >= spalten || nz >= zeilen) continue;
      const n = ns + nz * spalten;
      if (mauer[n] || gesehen[n]) continue;
      gesehen[n] = true;
      vorgaenger[n] = c;
      schlange.push(n);
    }
  }
  if (!gesehen[ziel]) return { weg: [], gesehen };
  const weg = [];
  for (let c = ziel; c !== undefined; c = vorgaenger[c]) weg.push(c);
  return { weg: weg.reverse(), gesehen };
}

function draw() {
  background(250);
  const zs = constrain(floor(mouseX / GROESSE), 0, spalten - 1);
  const zz = constrain(floor(mouseY / GROESSE), 0, zeilen - 1);
  const ziel = zs + zz * spalten;
  const { weg, gesehen } = breitensuche(0, ziel);

  noStroke();
  for (let i = 0; i < spalten * zeilen; i++) {
    const x = (i % spalten) * GROESSE;
    const y = floor(i / spalten) * GROESSE;
    if (mauer[i]) fill(40);
    else if (gesehen[i]) fill(215, 230, 245);
    else continue;
    rect(x, y, GROESSE, GROESSE);
  }

  noFill();
  stroke(220, 120, 0);
  strokeWeight(5);
  beginShape();
  for (const c of weg) vertex((c % spalten) * GROESSE + GROESSE / 2, floor(c / spalten) * GROESSE + GROESSE / 2);
  endShape();

  noStroke();
  fill(0);
  text(weg.length > 0 ? "Weglänge: " + (weg.length - 1) : "kein Weg", 8, height - 8);
}
```

Hier werden Zellen einfach als Zahlen gespeichert, ohne Klasse. `c % spalten` und `floor(c / spalten)` rechnen eine Zahl in Spalte und Zeile zurück. Die hellblauen Zellen hat die Suche angeschaut, bevor sie das Ziel fand. Das sind ziemlich viele, wie Teil 5 zeigt.

## Teil 5: A* – gezielt suchen

Die Breitensuche breitet sich in alle Richtungen gleich aus, auch weg vom Ziel. Der **A\*-Algorithmus** (gesprochen „A-Stern“) ist klüger. Er bewertet jede Zelle mit zwei Zahlen:

- `g`: die bekannte Weglänge vom Start bis hierher,
- `h`: eine **Schätzung** der Entfernung von hier zum Ziel, die sogenannte Heuristik. Im Raster ohne Diagonalen nimmt man die **Manhattan-Distanz** `|Δs| + |Δz|`, also die Zahl der Schritte, wenn keine Mauer im Weg wäre.

Als Nächstes wird immer die Zelle mit dem kleinsten `f = g + h` untersucht. So zieht es die Suche zum Ziel hin. Solange die Schätzung nie zu groß ist, findet A\* trotzdem garantiert einen kürzesten Weg.

Im Beispiel suchen beide Verfahren denselben Weg von oben links nach unten rechts. Links siehst du die Breitensuche, rechts A\*. Hellblau sind die untersuchten Zellen. Ein Klick erzeugt neue Mauern. Weil sich sonst nichts bewegt, hält `noLoop()` die Wiederholung von `draw` an, und `redraw()` zeichnet nach einem Klick ein neues Bild.

```python
%%p5 640 340
const GROESSE = 10;
const SPALTEN = 30;
const ZEILEN = 30;
let mauer = [];
const START = 0;
const ZIEL = SPALTEN * ZEILEN - 1;

function setup() {
  createCanvas(640, 340);
  mauernSetzen();
  noLoop(); // nur nach einem Klick neu zeichnen
}

function mauernSetzen() {
  for (let i = 0; i < SPALTEN * ZEILEN; i++) mauer[i] = random() < 0.28;
  mauer[START] = false;
  mauer[ZIEL] = false;
}

function mousePressed() {
  mauernSetzen();
  redraw();
}

function nachbarn(c) {
  const s = c % SPALTEN;
  const z = floor(c / SPALTEN);
  const liste = [];
  if (z > 0) liste.push(c - SPALTEN);
  if (s < SPALTEN - 1) liste.push(c + 1);
  if (z < ZEILEN - 1) liste.push(c + SPALTEN);
  if (s > 0) liste.push(c - 1);
  return liste.filter((n) => !mauer[n]);
}

function schaetzung(a, b) {
  return abs((a % SPALTEN) - (b % SPALTEN)) + abs(floor(a / SPALTEN) - floor(b / SPALTEN));
}

function suchen(mitSchaetzung) {
  const g = [];
  const vorgaenger = [];
  const untersucht = [];
  let offen = [START];
  g[START] = 0;

  while (offen.length > 0) {
    // die offene Zelle mit dem kleinsten f = g + h heraussuchen
    let beste = 0;
    const f = (c) => g[c] + (mitSchaetzung ? schaetzung(c, ZIEL) : 0);
    for (let i = 1; i < offen.length; i++) {
      if (f(offen[i]) < f(offen[beste])) beste = i;
    }
    const c = offen[beste];
    offen.splice(beste, 1);
    if (untersucht[c]) continue;
    untersucht[c] = true;
    if (c === ZIEL) break;

    for (const n of nachbarn(c)) {
      if (g[n] === undefined || g[c] + 1 < g[n]) {
        g[n] = g[c] + 1;
        vorgaenger[n] = c;
        offen.push(n);
      }
    }
  }

  const weg = [];
  if (untersucht[ZIEL]) {
    for (let c = ZIEL; c !== undefined; c = vorgaenger[c]) weg.push(c);
  }
  return { weg, untersucht };
}

function zeichnen(ergebnis, ox, titel) {
  noStroke();
  let anzahl = 0;
  for (let i = 0; i < SPALTEN * ZEILEN; i++) {
    const x = ox + (i % SPALTEN) * GROESSE;
    const y = 30 + floor(i / SPALTEN) * GROESSE;
    if (mauer[i]) fill(40);
    else if (ergebnis.untersucht[i]) { fill(200, 220, 245); anzahl++; }
    else fill(250);
    rect(x, y, GROESSE, GROESSE);
  }
  fill(220, 120, 0);
  for (const c of ergebnis.weg) {
    rect(ox + (c % SPALTEN) * GROESSE + 2, 30 + floor(c / SPALTEN) * GROESSE + 2, GROESSE - 4, GROESSE - 4);
  }
  fill(0);
  const laenge = ergebnis.weg.length > 0 ? ergebnis.weg.length - 1 : "–";
  text(titel + ": " + anzahl + " Zellen untersucht, Weg " + laenge, ox, 20);
}

function draw() {
  background(235);
  zeichnen(suchen(false), 10, "Breitensuche");
  zeichnen(suchen(true), 330, "A*");
}
```

Beide Wege sind gleich lang, aber A\* untersucht meist viel weniger Zellen. Mit `mitSchaetzung = false` ist die Funktion übrigens wieder eine Breitensuche, denn dann zählt nur `g`. Das Heraussuchen der besten Zelle mit einer Schleife ist einfach, aber langsam. Große Programme benutzen dafür eine spezielle Datenstruktur, eine *Prioritätswarteschlange*.

## Teil 6: Flucht aus dem Labyrinth

Im Projekt steuerst du einen blauen Punkt mit den Pfeiltasten durch ein Labyrinth vom Start oben links zum Ausgang unten rechts. Ein roter Verfolger startet in der Mitte und berechnet alle paar Bilder mit der Breitensuche den kürzesten Weg zu dir. Er ist etwas langsamer als du, kennt aber immer den direkten Weg.

Damit das Labyrinth zur Flucht taugt, reißen wir nach dem Erzeugen einige zusätzliche Wände ein. Ein perfektes Labyrinth hat nur einen Weg zwischen zwei Punkten, mit den zusätzlichen Durchgängen gibt es Umwege, auf denen du den Verfolger abhängen kannst.

Erreichst du den Ausgang, beginnt die nächste Runde mit einem größeren Labyrinth. Wirst du gefangen, startet die Runde mit der Leertaste neu.

```python
%%p5 520 560
let spalten, zeilen, groesse;
let zellen;
let spieler, verfolger;
let runde = 1;
let zustand = "laeuft";
let weg = [];

function nachbarIndex(i, r) {
  const s = i % spalten;
  const z = floor(i / spalten);
  const ns = s + [0, 1, 0, -1][r];
  const nz = z + [-1, 0, 1, 0][r];
  if (ns < 0 || nz < 0 || ns >= spalten || nz >= zeilen) return -1;
  return ns + nz * spalten;
}

function labyrinthErzeugen() {
  spalten = 8 + runde * 2;
  zeilen = spalten;
  groesse = 500 / spalten;
  zellen = [];
  for (let i = 0; i < spalten * zeilen; i++) zellen.push({ waende: [true, true, true, true], besucht: false });

  const stapel = [0];
  zellen[0].besucht = true;
  while (stapel.length > 0) {
    const c = stapel[stapel.length - 1];
    const moeglich = [0, 1, 2, 3].filter((r) => {
      const n = nachbarIndex(c, r);
      return n !== -1 && !zellen[n].besucht;
    });
    if (moeglich.length === 0) {
      stapel.pop();
      continue;
    }
    const r = random(moeglich);
    const n = nachbarIndex(c, r);
    zellen[c].waende[r] = false;
    zellen[n].waende[(r + 2) % 4] = false;
    zellen[n].besucht = true;
    stapel.push(n);
  }

  // zusätzliche Durchgänge für Umwege
  for (let k = 0; k < spalten * 2; k++) {
    const c = floor(random(spalten * zeilen));
    const r = floor(random(4));
    const n = nachbarIndex(c, r);
    if (n !== -1) {
      zellen[c].waende[r] = false;
      zellen[n].waende[(r + 2) % 4] = false;
    }
  }
}

function rundeStarten() {
  labyrinthErzeugen();
  spieler = { zelle: 0, warten: 0 };
  verfolger = { zelle: floor(zeilen / 2) * spalten + floor(spalten / 2), warten: 30 };
  zustand = "laeuft";
  weg = [];
}

function wegSuchen(start, ziel) {
  const vorgaenger = [];
  const gesehen = [];
  const schlange = [start];
  gesehen[start] = true;
  while (schlange.length > 0) {
    const c = schlange.shift();
    if (c === ziel) break;
    for (let r = 0; r < 4; r++) {
      if (zellen[c].waende[r]) continue;
      const n = nachbarIndex(c, r);
      if (gesehen[n]) continue;
      gesehen[n] = true;
      vorgaenger[n] = c;
      schlange.push(n);
    }
  }
  const w = [];
  for (let c = ziel; c !== undefined && c !== start; c = vorgaenger[c]) w.push(c);
  return w.reverse(); // ohne die Startzelle
}

function spielerBewegen() {
  if (spieler.warten > 0) {
    spieler.warten--;
    return;
  }
  let r = -1;
  if (keyIsDown(UP_ARROW)) r = 0;
  else if (keyIsDown(RIGHT_ARROW)) r = 1;
  else if (keyIsDown(DOWN_ARROW)) r = 2;
  else if (keyIsDown(LEFT_ARROW)) r = 3;
  if (r !== -1 && !zellen[spieler.zelle].waende[r]) {
    spieler.zelle = nachbarIndex(spieler.zelle, r);
    spieler.warten = 6;
  }
}

function verfolgerBewegen() {
  if (verfolger.warten > 0) {
    verfolger.warten--;
    return;
  }
  weg = wegSuchen(verfolger.zelle, spieler.zelle);
  if (weg.length > 0) verfolger.zelle = weg[0];
  verfolger.warten = max(8, 14 - runde);
}

function mitte(i) {
  return createVector(
    10 + (i % spalten) * groesse + groesse / 2,
    50 + floor(i / spalten) * groesse + groesse / 2
  );
}

function setup() {
  createCanvas(520, 560);
  rundeStarten();
}

function keyPressed() {
  if (key === " " && zustand !== "laeuft") {
    if (zustand === "gewonnen") runde++;
    rundeStarten();
  }
  return false;
}

function draw() {
  if (zustand === "laeuft") {
    spielerBewegen();
    verfolgerBewegen();
    if (spieler.zelle === verfolger.zelle) zustand = "gefangen";
    if (spieler.zelle === spalten * zeilen - 1) zustand = "gewonnen";
  }

  background(250);
  // Ausgang
  noStroke();
  fill(120, 200, 120);
  const ausgang = mitte(spalten * zeilen - 1);
  rect(ausgang.x - groesse / 2, ausgang.y - groesse / 2, groesse, groesse);

  // Wände
  stroke(30);
  strokeWeight(2);
  for (let i = 0; i < zellen.length; i++) {
    const x = 10 + (i % spalten) * groesse;
    const y = 50 + floor(i / spalten) * groesse;
    const w = zellen[i].waende;
    if (w[0]) line(x, y, x + groesse, y);
    if (w[1]) line(x + groesse, y, x + groesse, y + groesse);
    if (w[2]) line(x + groesse, y + groesse, x, y + groesse);
    if (w[3]) line(x, y + groesse, x, y);
  }

  // geplanter Weg des Verfolgers
  noFill();
  stroke(220, 60, 60, 80);
  strokeWeight(3);
  beginShape();
  const v = mitte(verfolger.zelle);
  vertex(v.x, v.y);
  for (const c of weg) {
    const p = mitte(c);
    vertex(p.x, p.y);
  }
  endShape();

  noStroke();
  fill(220, 60, 60);
  circle(v.x, v.y, groesse * 0.6);
  const p = mitte(spieler.zelle);
  fill(40, 90, 200);
  circle(p.x, p.y, groesse * 0.6);

  fill(0);
  textSize(16);
  let meldung = "Runde " + runde + "   Pfeiltasten: zum grünen Ausgang";
  if (zustand === "gefangen") meldung = "Gefangen!   Leertaste: nochmal";
  if (zustand === "gewonnen") meldung = "Entkommen!   Leertaste: nächste Runde";
  text(meldung, 10, 30);
}
```

Die Zellen sind hier einfache Objekte `{ waende, besucht }` ohne eigene Klasse, und der Spieler und der Verfolger merken sich nur ihre Zellnummer. Der Zähler `warten` bremst beide: Der Spieler darf alle 6 Bilder einen Schritt machen, der Verfolger anfangs alle 13 und mit jeder Runde etwas öfter.

## Übung

1. Lass das Labyrinth in Teil 2 von einer zufälligen Zelle aus wachsen und färbe jede Zelle nach dem Zeitpunkt, zu dem sie zum ersten Mal besucht wurde.
2. Erlaube in Teil 4 auch diagonale Schritte. Dafür kommen vier weitere Richtungen in die Liste `[ds, dz]`.
3. Ersetze in Teil 5 die Manhattan-Distanz durch die normale Entfernung `dist`. Untersucht A\* dann mehr oder weniger Zellen?
4. Bonus: Gib dem Spiel in Teil 6 einen zweiten Verfolger, der nicht zu dir läuft, sondern zu der Zelle, an der du in vier Schritten wärst, wenn du geradeaus weitergehst.

```python
%%p5 520 560
function setup() {
  createCanvas(520, 560);
}

function draw() {
  background(250);
}
```
