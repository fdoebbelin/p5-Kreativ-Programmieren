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

# 19 Spieleklassiker: Kistenschieber

Ein kleiner Roboter steht in einem Lagerraum voller Kisten. Er soll jede Kiste auf ein markiertes Feld schieben. Dabei kann er nur **schieben**, nie ziehen, und immer nur eine Kiste auf einmal. Steht eine Kiste erst in einer Ecke, bekommt er sie nie wieder heraus. Jeder Zug will also überlegt sein. Das Prinzip stammt aus Japan, Anfang der 1980er-Jahre, und wird bis heute in Rätselheften, Apps und sogar in der KI-Forschung verwendet. Die vier Level in diesem Modul sind eigens für den Kurs gebaut.

## Lernziele

- Du liest ein Level aus Textzeilen ein.
- Du trennst Dinge, die sich bewegen, von Dingen, die stillstehen.
- Du prüfst vor einem Zug zwei Felder im Voraus.
- Du erkennst, wann ein Level gelöst ist.
- Du baust mit einem Stapel eine Rückgängig-Funktion und lernst den Unterschied zwischen Kopie und Verweis.

```python
%load_ext p5magic
```

## Das Spielprinzip

Die **Pfeiltasten** bewegen den Roboter. Die Teile:

1. **Das Level aus Text** einlesen und zeichnen.
2. **Den Roboter bewegen**, Wände halten ihn auf.
3. **Kisten schieben**, aber nur, wenn dahinter Platz ist.
4. **Geschafft?** Alle Kisten auf ihren Zielen.
5. **Rückgängig** mit einem Stapel aus Spielständen.
6. **Alles zusammen** mit vier Leveln, Zählern und Levelwechsel.

## Teil 1: Das Level aus Text

Ein Level ist ein Array aus Textzeilen. Jedes Zeichen steht für ein Feld:

| Zeichen | Bedeutung |
|---|---|
| `#` | Wand |
| Leerzeichen | Boden |
| `.` | Ziel |
| `K` | Kiste |
| `*` | Kiste, die schon auf einem Ziel steht |
| `S` | Spielfigur, also der Roboter |
| `+` | Spielfigur, die auf einem Ziel steht |

So lässt sich ein Level direkt im Code »malen«. Neue Level zu bauen ist dann ganz leicht.

Beim Einlesen teilen wir die Dinge in zwei Gruppen:

- **Was stillsteht:** Wände und Ziele. Die Wände kommen in ein zweidimensionales Array `waende[z][s]` mit `true` oder `false`. Die Ziele kommen in eine Liste.
- **Was sich bewegt:** Kisten und Roboter. Jede Kiste ist ein Objekt `{ s, z }` in der Liste `kisten`. Der Roboter ist ein einzelnes Objekt `spieler`.

Die Trennung zahlt sich aus: Später ändert sich nur die zweite Gruppe. Nur sie muss für die Rückgängig-Funktion gespeichert werden.

`{ s, z }` ist eine Kurzschreibweise für `{ s: s, z: z }`. Sie geht immer dann, wenn die Variable genauso heißt wie die Eigenschaft.

Das Level wird in der Leinwand zentriert. Fahre mit der Maus darüber, und oben steht das Zeichen aus dem Text:

```python
%%p5 480 400
const LEVEL = [
  "########",
  "#  .   #",
  "# K##  #",
  "#S K . #",
  "#   ## #",
  "########",
];
const Z = 40;     // Feldgröße
const OBEN = 40;  // Platz für die Anzeige

let waende, ziele, kisten, spieler;

function setup() {
  createCanvas(480, 400);
  levelLesen(LEVEL);
}

function levelLesen(level) {
  waende = [];
  ziele = [];
  kisten = [];
  for (let z = 0; z < level.length; z++) {
    waende[z] = [];
    for (let s = 0; s < level[z].length; s++) {
      const zeichen = level[z][s];
      waende[z][s] = zeichen === "#";
      if (zeichen === "." || zeichen === "*" || zeichen === "+") ziele.push({ s, z });
      if (zeichen === "K" || zeichen === "*") kisten.push({ s, z });
      if (zeichen === "S" || zeichen === "+") spieler = { s, z };
    }
  }
}

// vom Feld zum Pixel, das Level steht in der Mitte
function bildX(s) {
  return (width - waende[0].length * Z) / 2 + s * Z;
}
function bildY(z) {
  return OBEN + (height - OBEN - waende.length * Z) / 2 + z * Z;
}

function draw() {
  background(25, 25, 35);
  zeichneLevel();

  // welches Zeichen liegt unter der Maus?
  const s = floor((mouseX - bildX(0)) / Z);
  const z = floor((mouseY - bildY(0)) / Z);
  noStroke();
  fill(255);
  textSize(16);
  if (z >= 0 && z < LEVEL.length && s >= 0 && s < LEVEL[z].length) {
    text("Zeichen im Text: \"" + LEVEL[z][s] + "\"", 10, 26);
  }
  text(kisten.length + " Kisten, " + ziele.length + " Ziele", 300, 26);
}

function zeichneLevel() {
  for (let z = 0; z < waende.length; z++) {
    for (let s = 0; s < waende[z].length; s++) {
      if (waende[z][s]) zeichneWand(bildX(s), bildY(z));
      else zeichneBoden(bildX(s), bildY(z));
    }
  }
  for (const ziel of ziele) zeichneZiel(bildX(ziel.s), bildY(ziel.z));
  for (const k of kisten) zeichneKiste(bildX(k.s), bildY(k.z));
  zeichneRoboter(bildX(spieler.s), bildY(spieler.z));
}

function zeichneBoden(x, y) {
  stroke(60, 56, 72);
  fill(72, 68, 86);
  rect(x, y, Z, Z);
}

function zeichneWand(x, y) {
  noStroke();
  fill(45, 85, 100);
  rect(x, y, Z, Z);
  // Fugen wie bei Mauersteinen
  stroke(30, 60, 72);
  strokeWeight(2);
  line(x, y + Z / 2, x + Z, y + Z / 2);
  line(x + Z / 2, y, x + Z / 2, y + Z / 2);
  line(x + Z / 4, y + Z / 2, x + Z / 4, y + Z);
  line(x + Z * 3 / 4, y + Z / 2, x + Z * 3 / 4, y + Z);
  strokeWeight(1);
}

function zeichneZiel(x, y) {
  noFill();
  stroke(255, 210, 80);
  strokeWeight(3);
  circle(x + Z / 2, y + Z / 2, Z * 0.45);
  strokeWeight(1);
}

function zeichneKiste(x, y) {
  noStroke();
  fill(190, 130, 70);
  rect(x + 4, y + 4, Z - 8, Z - 8, 4);
  stroke(130, 80, 40);
  strokeWeight(3);
  noFill();
  rect(x + 9, y + 9, Z - 18, Z - 18, 2);
  line(x + 9, y + 9, x + Z - 9, y + Z - 9);
  strokeWeight(1);
}

function zeichneRoboter(x, y) {
  const mx = x + Z / 2;
  const my = y + Z / 2;
  stroke(230);
  strokeWeight(2);
  line(mx, my - 12, mx, my - 18); // Antenne
  noStroke();
  fill(255, 90, 90);
  circle(mx, my - 18, 6);
  fill(230);
  circle(mx, my, Z * 0.7);
  fill(80, 170, 230);
  rect(mx - 10, my + 3, 20, 5, 2);
  fill(30);
  circle(mx - 6, my - 4, 6);
  circle(mx + 6, my - 4, 6);
}
```

`level[z][s]` liest aus der Textzeile `z` das Zeichen an der Stelle `s`. Texte lassen sich in JavaScript nämlich wie Arrays aus Zeichen abfragen.

## Teil 2: Den Roboter bewegen

Statt vier ähnlicher `if`-Abfragen legen wir eine kleine Tabelle an. Sie ordnet jedem Tastennamen eine Richtung zu:

<!-- #region -->
```javascript
const RICHTUNGEN = {
  ArrowLeft: { ds: -1, dz: 0 },
  ArrowRight: { ds: 1, dz: 0 },
  ArrowUp: { ds: 0, dz: -1 },
  ArrowDown: { ds: 0, dz: 1 },
};
```
<!-- #endregion -->

`RICHTUNGEN[key]` liefert dann direkt die Richtung, bei allen anderen Tasten `undefined`. Mit dieser Richtung prüfen wir das Feld, auf das der Roboter treten will. Ist dort eine Wand, bleibt er stehen. Kisten wirken vorerst ebenfalls wie Wände. Den Rand des Feldes müssen wir hier nicht eigens prüfen, denn jedes Level ist rundherum von Wänden umschlossen.

Die Augen des Roboters schauen jetzt in die Richtung seines letzten Schritts:

```python
%%p5 480 400
const LEVEL = [
  "########",
  "#  .   #",
  "# K##  #",
  "#S K . #",
  "#   ## #",
  "########",
];
const Z = 40;
const OBEN = 40;
const RICHTUNGEN = {
  ArrowLeft: { ds: -1, dz: 0 },
  ArrowRight: { ds: 1, dz: 0 },
  ArrowUp: { ds: 0, dz: -1 },
  ArrowDown: { ds: 0, dz: 1 },
};

let waende, ziele, kisten, spieler;
let blick = { ds: 0, dz: 1 };

function setup() {
  createCanvas(480, 400);
  levelLesen(LEVEL);
}

function levelLesen(level) {
  waende = [];
  ziele = [];
  kisten = [];
  for (let z = 0; z < level.length; z++) {
    waende[z] = [];
    for (let s = 0; s < level[z].length; s++) {
      const zeichen = level[z][s];
      waende[z][s] = zeichen === "#";
      if (zeichen === "." || zeichen === "*" || zeichen === "+") ziele.push({ s, z });
      if (zeichen === "K" || zeichen === "*") kisten.push({ s, z });
      if (zeichen === "S" || zeichen === "+") spieler = { s, z };
    }
  }
}

function kisteBei(s, z) {
  return kisten.findIndex((k) => k.s === s && k.z === z);
}

function keyPressed() {
  const r = RICHTUNGEN[key];
  if (!r) return;
  blick = r;
  const ns = spieler.s + r.ds;
  const nz = spieler.z + r.dz;
  if (!waende[nz][ns] && kisteBei(ns, nz) === -1) {
    spieler.s = ns;
    spieler.z = nz;
  }
  return false; // die Seite soll nicht scrollen
}

function bildX(s) {
  return (width - waende[0].length * Z) / 2 + s * Z;
}
function bildY(z) {
  return OBEN + (height - OBEN - waende.length * Z) / 2 + z * Z;
}

function draw() {
  background(25, 25, 35);
  zeichneLevel();
  noStroke();
  fill(255);
  textSize(16);
  text("Roboter bei s = " + spieler.s + ", z = " + spieler.z, 10, 26);
}

function zeichneLevel() {
  for (let z = 0; z < waende.length; z++) {
    for (let s = 0; s < waende[z].length; s++) {
      if (waende[z][s]) zeichneWand(bildX(s), bildY(z));
      else zeichneBoden(bildX(s), bildY(z));
    }
  }
  for (const ziel of ziele) zeichneZiel(bildX(ziel.s), bildY(ziel.z));
  for (const k of kisten) zeichneKiste(bildX(k.s), bildY(k.z));
  zeichneRoboter(bildX(spieler.s), bildY(spieler.z));
}

function zeichneBoden(x, y) {
  stroke(60, 56, 72);
  fill(72, 68, 86);
  rect(x, y, Z, Z);
}

function zeichneWand(x, y) {
  noStroke();
  fill(45, 85, 100);
  rect(x, y, Z, Z);
  stroke(30, 60, 72);
  strokeWeight(2);
  line(x, y + Z / 2, x + Z, y + Z / 2);
  line(x + Z / 2, y, x + Z / 2, y + Z / 2);
  line(x + Z / 4, y + Z / 2, x + Z / 4, y + Z);
  line(x + Z * 3 / 4, y + Z / 2, x + Z * 3 / 4, y + Z);
  strokeWeight(1);
}

function zeichneZiel(x, y) {
  noFill();
  stroke(255, 210, 80);
  strokeWeight(3);
  circle(x + Z / 2, y + Z / 2, Z * 0.45);
  strokeWeight(1);
}

function zeichneKiste(x, y) {
  noStroke();
  fill(190, 130, 70);
  rect(x + 4, y + 4, Z - 8, Z - 8, 4);
  stroke(130, 80, 40);
  strokeWeight(3);
  noFill();
  rect(x + 9, y + 9, Z - 18, Z - 18, 2);
  line(x + 9, y + 9, x + Z - 9, y + Z - 9);
  strokeWeight(1);
}

function zeichneRoboter(x, y) {
  const mx = x + Z / 2;
  const my = y + Z / 2;
  stroke(230);
  strokeWeight(2);
  line(mx, my - 12, mx, my - 18);
  noStroke();
  fill(255, 90, 90);
  circle(mx, my - 18, 6);
  fill(230);
  circle(mx, my, Z * 0.7);
  fill(80, 170, 230);
  rect(mx - 10, my + 3, 20, 5, 2);
  // Augen schauen in Blickrichtung
  fill(30);
  circle(mx - 6 + blick.ds * 3, my - 4 + blick.dz * 3, 6);
  circle(mx + 6 + blick.ds * 3, my - 4 + blick.dz * 3, 6);
}
```

`findIndex` sucht im Array das erste Element, für das die Bedingung stimmt, und liefert seine Nummer. Gibt es keins, liefert es `-1`. So beantwortet `kisteBei` zwei Fragen auf einmal: Steht hier eine Kiste? Und wenn ja, welche?

## Teil 3: Kisten schieben

Will der Roboter auf ein Feld mit einer Kiste, schauen wir **ein Feld weiter**, also hinter die Kiste:

```
Roboter → Kiste → dahinter
   S        K        ?
```

- Ist dahinter Boden oder ein Ziel, rutscht die Kiste dorthin, und der Roboter rückt nach.
- Ist dahinter eine Wand oder eine zweite Kiste, passiert gar nichts. Zwei Kisten auf einmal sind zu schwer.

Außerdem zählen wir mit: **Züge** sind alle Schritte des Roboters, **Schübe** nur die Schritte, bei denen eine Kiste bewegt wurde. Beide Zahlen zeigen später, wie gut eine Lösung ist.

```python
%%p5 480 400
const LEVEL = [
  "########",
  "#  .   #",
  "# K##  #",
  "#S K . #",
  "#   ## #",
  "########",
];
const Z = 40;
const OBEN = 40;
const RICHTUNGEN = {
  ArrowLeft: { ds: -1, dz: 0 },
  ArrowRight: { ds: 1, dz: 0 },
  ArrowUp: { ds: 0, dz: -1 },
  ArrowDown: { ds: 0, dz: 1 },
};

let waende, ziele, kisten, spieler;
let blick = { ds: 0, dz: 1 };
let zuege = 0;
let schuebe = 0;

function setup() {
  createCanvas(480, 400);
  levelLesen(LEVEL);
}

function levelLesen(level) {
  waende = [];
  ziele = [];
  kisten = [];
  for (let z = 0; z < level.length; z++) {
    waende[z] = [];
    for (let s = 0; s < level[z].length; s++) {
      const zeichen = level[z][s];
      waende[z][s] = zeichen === "#";
      if (zeichen === "." || zeichen === "*" || zeichen === "+") ziele.push({ s, z });
      if (zeichen === "K" || zeichen === "*") kisten.push({ s, z });
      if (zeichen === "S" || zeichen === "+") spieler = { s, z };
    }
  }
}

function kisteBei(s, z) {
  return kisten.findIndex((k) => k.s === s && k.z === z);
}

function ziehen(r) {
  blick = r;
  const ns = spieler.s + r.ds; // dorthin will der Roboter
  const nz = spieler.z + r.dz;
  if (waende[nz][ns]) return;

  const k = kisteBei(ns, nz);
  if (k !== -1) {
    const ks = ns + r.ds; // dorthin müsste die Kiste
    const kz = nz + r.dz;
    if (waende[kz][ks] || kisteBei(ks, kz) !== -1) return; // blockiert
    kisten[k].s = ks;
    kisten[k].z = kz;
    schuebe++;
  }
  spieler.s = ns;
  spieler.z = nz;
  zuege++;
}

function keyPressed() {
  const r = RICHTUNGEN[key];
  if (!r) return;
  ziehen(r);
  return false;
}

function bildX(s) {
  return (width - waende[0].length * Z) / 2 + s * Z;
}
function bildY(z) {
  return OBEN + (height - OBEN - waende.length * Z) / 2 + z * Z;
}

function draw() {
  background(25, 25, 35);
  zeichneLevel();
  noStroke();
  fill(255);
  textSize(16);
  text("Züge: " + zuege + "    Schübe: " + schuebe, 10, 26);
}

function zeichneLevel() {
  for (let z = 0; z < waende.length; z++) {
    for (let s = 0; s < waende[z].length; s++) {
      if (waende[z][s]) zeichneWand(bildX(s), bildY(z));
      else zeichneBoden(bildX(s), bildY(z));
    }
  }
  for (const ziel of ziele) zeichneZiel(bildX(ziel.s), bildY(ziel.z));
  for (const k of kisten) zeichneKiste(bildX(k.s), bildY(k.z));
  zeichneRoboter(bildX(spieler.s), bildY(spieler.z));
}

function zeichneBoden(x, y) {
  stroke(60, 56, 72);
  fill(72, 68, 86);
  rect(x, y, Z, Z);
}

function zeichneWand(x, y) {
  noStroke();
  fill(45, 85, 100);
  rect(x, y, Z, Z);
  stroke(30, 60, 72);
  strokeWeight(2);
  line(x, y + Z / 2, x + Z, y + Z / 2);
  line(x + Z / 2, y, x + Z / 2, y + Z / 2);
  line(x + Z / 4, y + Z / 2, x + Z / 4, y + Z);
  line(x + Z * 3 / 4, y + Z / 2, x + Z * 3 / 4, y + Z);
  strokeWeight(1);
}

function zeichneZiel(x, y) {
  noFill();
  stroke(255, 210, 80);
  strokeWeight(3);
  circle(x + Z / 2, y + Z / 2, Z * 0.45);
  strokeWeight(1);
}

function zeichneKiste(x, y) {
  noStroke();
  fill(190, 130, 70);
  rect(x + 4, y + 4, Z - 8, Z - 8, 4);
  stroke(130, 80, 40);
  strokeWeight(3);
  noFill();
  rect(x + 9, y + 9, Z - 18, Z - 18, 2);
  line(x + 9, y + 9, x + Z - 9, y + Z - 9);
  strokeWeight(1);
}

function zeichneRoboter(x, y) {
  const mx = x + Z / 2;
  const my = y + Z / 2;
  stroke(230);
  strokeWeight(2);
  line(mx, my - 12, mx, my - 18);
  noStroke();
  fill(255, 90, 90);
  circle(mx, my - 18, 6);
  fill(230);
  circle(mx, my, Z * 0.7);
  fill(80, 170, 230);
  rect(mx - 10, my + 3, 20, 5, 2);
  fill(30);
  circle(mx - 6 + blick.ds * 3, my - 4 + blick.dz * 3, 6);
  circle(mx + 6 + blick.ds * 3, my - 4 + blick.dz * 3, 6);
}
```

Schiebe eine Kiste in eine Ecke, und du siehst das Kernproblem des Spiels: Von dort bekommst du sie nie wieder weg. Den Ausweg bauen wir in Teil 5.

## Teil 4: Geschafft?

Ein Level ist gelöst, wenn **jede** Kiste auf einem Ziel steht. Weil es genauso viele Kisten wie Ziele gibt, ist dann auch jedes Ziel belegt. Für »jede« hat JavaScript die Methode `every`:

<!-- #region -->
```javascript
function istZiel(s, z) {
  return ziele.some((ziel) => ziel.s === s && ziel.z === z);
}

function geloest() {
  return kisten.every((k) => istZiel(k.s, k.z));
}
```
<!-- #endregion -->

`some` fragt, ob **mindestens ein** Element die Bedingung erfüllt, `every`, ob **alle** sie erfüllen.

Kisten auf einem Ziel färben wir grün. So sieht man den Fortschritt auf einen Blick. Mit der Taste **R** beginnt das Level von vorn, wenn eine Kiste festsitzt. Dieses Level ist etwas schwieriger:

```python
%%p5 480 400
const LEVEL = [
  "#########",
  "##  .  ##",
  "#  K#K  #",
  "#  .S.  #",
  "#   K   #",
  "##     ##",
  "#########",
];
const Z = 40;
const OBEN = 40;
const RICHTUNGEN = {
  ArrowLeft: { ds: -1, dz: 0 },
  ArrowRight: { ds: 1, dz: 0 },
  ArrowUp: { ds: 0, dz: -1 },
  ArrowDown: { ds: 0, dz: 1 },
};

let waende, ziele, kisten, spieler, blick, zuege, schuebe;

function setup() {
  createCanvas(480, 400);
  levelLesen(LEVEL);
}

function levelLesen(level) {
  waende = [];
  ziele = [];
  kisten = [];
  blick = { ds: 0, dz: 1 };
  zuege = 0;
  schuebe = 0;
  for (let z = 0; z < level.length; z++) {
    waende[z] = [];
    for (let s = 0; s < level[z].length; s++) {
      const zeichen = level[z][s];
      waende[z][s] = zeichen === "#";
      if (zeichen === "." || zeichen === "*" || zeichen === "+") ziele.push({ s, z });
      if (zeichen === "K" || zeichen === "*") kisten.push({ s, z });
      if (zeichen === "S" || zeichen === "+") spieler = { s, z };
    }
  }
}

function kisteBei(s, z) {
  return kisten.findIndex((k) => k.s === s && k.z === z);
}

function istZiel(s, z) {
  return ziele.some((ziel) => ziel.s === s && ziel.z === z);
}

function geloest() {
  return kisten.every((k) => istZiel(k.s, k.z));
}

function ziehen(r) {
  blick = r;
  const ns = spieler.s + r.ds;
  const nz = spieler.z + r.dz;
  if (waende[nz][ns]) return;
  const k = kisteBei(ns, nz);
  if (k !== -1) {
    const ks = ns + r.ds;
    const kz = nz + r.dz;
    if (waende[kz][ks] || kisteBei(ks, kz) !== -1) return;
    kisten[k].s = ks;
    kisten[k].z = kz;
    schuebe++;
  }
  spieler.s = ns;
  spieler.z = nz;
  zuege++;
}

function keyPressed() {
  if (key === "r") levelLesen(LEVEL);
  const r = RICHTUNGEN[key];
  if (!r) return;
  if (!geloest()) ziehen(r); // nach dem Sieg steht der Roboter still
  return false;
}

function bildX(s) {
  return (width - waende[0].length * Z) / 2 + s * Z;
}
function bildY(z) {
  return OBEN + (height - OBEN - waende.length * Z) / 2 + z * Z;
}

function draw() {
  background(25, 25, 35);
  zeichneLevel();
  noStroke();
  fill(255);
  textSize(16);
  text("Züge: " + zuege + "    Schübe: " + schuebe, 10, 26);
  textAlign(RIGHT);
  text("R = von vorn", width - 10, 26);
  textAlign(LEFT);
  if (geloest()) {
    fill(140, 240, 140);
    textSize(24);
    textAlign(CENTER, CENTER);
    text("Geschafft!", width / 2, height - 22); // unter dem Level
    textAlign(LEFT, BASELINE);
  }
}

function zeichneLevel() {
  for (let z = 0; z < waende.length; z++) {
    for (let s = 0; s < waende[z].length; s++) {
      if (waende[z][s]) zeichneWand(bildX(s), bildY(z));
      else zeichneBoden(bildX(s), bildY(z));
    }
  }
  for (const ziel of ziele) zeichneZiel(bildX(ziel.s), bildY(ziel.z));
  for (const k of kisten) zeichneKiste(bildX(k.s), bildY(k.z), istZiel(k.s, k.z));
  zeichneRoboter(bildX(spieler.s), bildY(spieler.z));
}

function zeichneBoden(x, y) {
  stroke(60, 56, 72);
  fill(72, 68, 86);
  rect(x, y, Z, Z);
}

function zeichneWand(x, y) {
  noStroke();
  fill(45, 85, 100);
  rect(x, y, Z, Z);
  stroke(30, 60, 72);
  strokeWeight(2);
  line(x, y + Z / 2, x + Z, y + Z / 2);
  line(x + Z / 2, y, x + Z / 2, y + Z / 2);
  line(x + Z / 4, y + Z / 2, x + Z / 4, y + Z);
  line(x + Z * 3 / 4, y + Z / 2, x + Z * 3 / 4, y + Z);
  strokeWeight(1);
}

function zeichneZiel(x, y) {
  noFill();
  stroke(255, 210, 80);
  strokeWeight(3);
  circle(x + Z / 2, y + Z / 2, Z * 0.45);
  strokeWeight(1);
}

function zeichneKiste(x, y, aufZiel) {
  noStroke();
  fill(aufZiel ? color(110, 200, 110) : color(190, 130, 70));
  rect(x + 4, y + 4, Z - 8, Z - 8, 4);
  stroke(aufZiel ? color(60, 140, 60) : color(130, 80, 40));
  strokeWeight(3);
  noFill();
  rect(x + 9, y + 9, Z - 18, Z - 18, 2);
  line(x + 9, y + 9, x + Z - 9, y + Z - 9);
  strokeWeight(1);
}

function zeichneRoboter(x, y) {
  const mx = x + Z / 2;
  const my = y + Z / 2;
  stroke(230);
  strokeWeight(2);
  line(mx, my - 12, mx, my - 18);
  noStroke();
  fill(255, 90, 90);
  circle(mx, my - 18, 6);
  fill(230);
  circle(mx, my, Z * 0.7);
  fill(80, 170, 230);
  rect(mx - 10, my + 3, 20, 5, 2);
  fill(30);
  circle(mx - 6 + blick.ds * 3, my - 4 + blick.dz * 3, 6);
  circle(mx + 6 + blick.ds * 3, my - 4 + blick.dz * 3, 6);
}
```

Das Level geht in 20 Zügen. Schaffst du es in so wenigen?

## Teil 5: Rückgängig

Neu anfangen ist lästig, wenn nur der letzte Zug falsch war. Besser ist eine Taste, die einen Zug zurücknimmt, und dann noch einen und noch einen. Dafür merken wir uns vor jedem Zug den **Spielstand**: Wo steht der Roboter, wo stehen die Kisten? Die Spielstände kommen auf einen **Stapel**, ein Array, bei dem wir nur oben etwas ablegen (`push`) und wegnehmen (`pop`). Der zuletzt abgelegte Stand ist also der erste, den wir wieder herausholen.

Dabei lauert eine Falle. Diese Zeile speichert **keine** Kopie:

<!-- #region -->
```javascript
verlauf.push({ spieler: spieler, kisten: kisten }); // falsch!
```
<!-- #endregion -->

Objekte und Arrays werden in JavaScript nicht kopiert, wenn man sie einer Variablen zuweist oder in ein Array legt. Gespeichert wird nur ein **Verweis**, eine Art Adresse. Ändert sich danach `spieler.s`, ändert sich auch der »gespeicherte« Stand, denn beide zeigen auf dasselbe Objekt. Wir brauchen echte Kopien:

<!-- #region -->
```javascript
verlauf.push({
  spieler: { ...spieler },               // neues Objekt mit denselben Werten
  kisten: kisten.map((k) => ({ ...k })), // neues Array mit kopierten Kisten
});
```
<!-- #endregion -->

Die drei Punkte `...` heißen **Spread-Operator**. Sie packen die Eigenschaften eines Objekts aus, und die geschweiften Klammern packen sie in ein neues Objekt. Weil `kisten` ein Array von Objekten ist, muss auch jede Kiste einzeln kopiert werden. Das erledigt `map`.

Wir speichern den Stand nur, wenn der Zug auch wirklich stattfindet. Sonst müsste man nach einem Lauf gegen die Wand mehrmals zurücknehmen, ohne dass sich etwas tut. Deshalb gibt `ziehen` jetzt `true` oder `false` zurück. **Z** oder **Rücktaste** nimmt einen Zug zurück:

```python
%%p5 480 400
const LEVEL = [
  "#########",
  "##  .  ##",
  "#  K#K  #",
  "#  .S.  #",
  "#   K   #",
  "##     ##",
  "#########",
];
const Z = 40;
const OBEN = 40;
const RICHTUNGEN = {
  ArrowLeft: { ds: -1, dz: 0 },
  ArrowRight: { ds: 1, dz: 0 },
  ArrowUp: { ds: 0, dz: -1 },
  ArrowDown: { ds: 0, dz: 1 },
};

let waende, ziele, kisten, spieler, blick, zuege, schuebe;
let verlauf = [];

function setup() {
  createCanvas(480, 400);
  levelLesen(LEVEL);
}

function levelLesen(level) {
  waende = [];
  ziele = [];
  kisten = [];
  verlauf = [];
  blick = { ds: 0, dz: 1 };
  zuege = 0;
  schuebe = 0;
  for (let z = 0; z < level.length; z++) {
    waende[z] = [];
    for (let s = 0; s < level[z].length; s++) {
      const zeichen = level[z][s];
      waende[z][s] = zeichen === "#";
      if (zeichen === "." || zeichen === "*" || zeichen === "+") ziele.push({ s, z });
      if (zeichen === "K" || zeichen === "*") kisten.push({ s, z });
      if (zeichen === "S" || zeichen === "+") spieler = { s, z };
    }
  }
}

function kisteBei(s, z) {
  return kisten.findIndex((k) => k.s === s && k.z === z);
}

function istZiel(s, z) {
  return ziele.some((ziel) => ziel.s === s && ziel.z === z);
}

function geloest() {
  return kisten.every((k) => istZiel(k.s, k.z));
}

function standMerken() {
  verlauf.push({
    spieler: { ...spieler },
    kisten: kisten.map((k) => ({ ...k })),
    zuege: zuege,
    schuebe: schuebe,
  });
}

function zuruecknehmen() {
  if (verlauf.length === 0) return;
  const stand = verlauf.pop();
  spieler = stand.spieler;
  kisten = stand.kisten;
  zuege = stand.zuege;
  schuebe = stand.schuebe;
}

function ziehen(r) {
  blick = r;
  const ns = spieler.s + r.ds;
  const nz = spieler.z + r.dz;
  if (waende[nz][ns]) return false;
  const k = kisteBei(ns, nz);
  if (k !== -1) {
    const ks = ns + r.ds;
    const kz = nz + r.dz;
    if (waende[kz][ks] || kisteBei(ks, kz) !== -1) return false;
    standMerken(); // erst merken, dann ändern
    kisten[k].s = ks;
    kisten[k].z = kz;
    schuebe++;
  } else {
    standMerken();
  }
  spieler.s = ns;
  spieler.z = nz;
  zuege++;
  return true;
}

function keyPressed() {
  if (key === "r") levelLesen(LEVEL);
  if (key === "z" || key === "Backspace") {
    zuruecknehmen();
    return false;
  }
  const r = RICHTUNGEN[key];
  if (!r) return;
  if (!geloest()) ziehen(r);
  return false;
}

function bildX(s) {
  return (width - waende[0].length * Z) / 2 + s * Z;
}
function bildY(z) {
  return OBEN + (height - OBEN - waende.length * Z) / 2 + z * Z;
}

function draw() {
  background(25, 25, 35);
  zeichneLevel();
  noStroke();
  fill(255);
  textSize(16);
  text("Züge: " + zuege + "    Stapel: " + verlauf.length, 10, 26);
  textAlign(RIGHT);
  text("Z = zurück, R = von vorn", width - 10, 26);
  textAlign(LEFT);
  if (geloest()) {
    fill(140, 240, 140);
    textSize(24);
    textAlign(CENTER, CENTER);
    text("Geschafft!", width / 2, height - 22); // unter dem Level
    textAlign(LEFT, BASELINE);
  }
}

function zeichneLevel() {
  for (let z = 0; z < waende.length; z++) {
    for (let s = 0; s < waende[z].length; s++) {
      if (waende[z][s]) zeichneWand(bildX(s), bildY(z));
      else zeichneBoden(bildX(s), bildY(z));
    }
  }
  for (const ziel of ziele) zeichneZiel(bildX(ziel.s), bildY(ziel.z));
  for (const k of kisten) zeichneKiste(bildX(k.s), bildY(k.z), istZiel(k.s, k.z));
  zeichneRoboter(bildX(spieler.s), bildY(spieler.z));
}

function zeichneBoden(x, y) {
  stroke(60, 56, 72);
  fill(72, 68, 86);
  rect(x, y, Z, Z);
}

function zeichneWand(x, y) {
  noStroke();
  fill(45, 85, 100);
  rect(x, y, Z, Z);
  stroke(30, 60, 72);
  strokeWeight(2);
  line(x, y + Z / 2, x + Z, y + Z / 2);
  line(x + Z / 2, y, x + Z / 2, y + Z / 2);
  line(x + Z / 4, y + Z / 2, x + Z / 4, y + Z);
  line(x + Z * 3 / 4, y + Z / 2, x + Z * 3 / 4, y + Z);
  strokeWeight(1);
}

function zeichneZiel(x, y) {
  noFill();
  stroke(255, 210, 80);
  strokeWeight(3);
  circle(x + Z / 2, y + Z / 2, Z * 0.45);
  strokeWeight(1);
}

function zeichneKiste(x, y, aufZiel) {
  noStroke();
  fill(aufZiel ? color(110, 200, 110) : color(190, 130, 70));
  rect(x + 4, y + 4, Z - 8, Z - 8, 4);
  stroke(aufZiel ? color(60, 140, 60) : color(130, 80, 40));
  strokeWeight(3);
  noFill();
  rect(x + 9, y + 9, Z - 18, Z - 18, 2);
  line(x + 9, y + 9, x + Z - 9, y + Z - 9);
  strokeWeight(1);
}

function zeichneRoboter(x, y) {
  const mx = x + Z / 2;
  const my = y + Z / 2;
  stroke(230);
  strokeWeight(2);
  line(mx, my - 12, mx, my - 18);
  noStroke();
  fill(255, 90, 90);
  circle(mx, my - 18, 6);
  fill(230);
  circle(mx, my, Z * 0.7);
  fill(80, 170, 230);
  rect(mx - 10, my + 3, 20, 5, 2);
  fill(30);
  circle(mx - 6 + blick.ds * 3, my - 4 + blick.dz * 3, 6);
  circle(mx + 6 + blick.ds * 3, my - 4 + blick.dz * 3, 6);
}
```

Beim Zurücknehmen übernehmen wir die gespeicherten Objekte einfach als neue `spieler` und `kisten`. Hier ist keine Kopie nötig, denn der Stand liegt danach nicht mehr auf dem Stapel, und niemand sonst verweist auf ihn.

## Teil 6: Alles zusammen

Das fertige Spiel hat vier Level, vom Aufwärmen bis zur Knobelei. Die Level stehen in einem Array `LEVELS`, und `levelNr` sagt, welches gerade läuft. Ist ein Level gelöst, startet die **Leertaste** das nächste. Mit den Tasten **1** bis **4** springst du direkt zu einem Level. Für jedes Level merkt sich das Spiel die beste Zahl an Zügen.

Alle vier Level sind lösbar. Die kürzesten Lösungen brauchen 2, 9, 20 und 30 Züge.

```python
%%p5 480 440
const LEVELS = [
  [
    "#######",
    "#     #",
    "# S K.#",
    "#     #",
    "#######",
  ],
  [
    "########",
    "#  .   #",
    "# K##  #",
    "#S K . #",
    "#   ## #",
    "########",
  ],
  [
    "#########",
    "##  .  ##",
    "#  K#K  #",
    "#  .S.  #",
    "#   K   #",
    "##     ##",
    "#########",
  ],
  [
    "##########",
    "#  ##    #",
    "#  K  K  #",
    "#.### ## #",
    "#  S  K .#",
    "## .    ##",
    "##########",
  ],
];
const Z = 40;
const OBEN = 40;  // Anzeige oben
const UNTEN = 40; // Meldungen unten
const RICHTUNGEN = {
  ArrowLeft: { ds: -1, dz: 0 },
  ArrowRight: { ds: 1, dz: 0 },
  ArrowUp: { ds: 0, dz: -1 },
  ArrowDown: { ds: 0, dz: 1 },
};

let waende, ziele, kisten, spieler, blick, zuege, schuebe, verlauf;
let levelNr = 0;
let bestwerte = [];

function setup() {
  createCanvas(480, 440);
  levelLesen(LEVELS[levelNr]);
}

function levelLesen(level) {
  waende = [];
  ziele = [];
  kisten = [];
  verlauf = [];
  blick = { ds: 0, dz: 1 };
  zuege = 0;
  schuebe = 0;
  for (let z = 0; z < level.length; z++) {
    waende[z] = [];
    for (let s = 0; s < level[z].length; s++) {
      const zeichen = level[z][s];
      waende[z][s] = zeichen === "#";
      if (zeichen === "." || zeichen === "*" || zeichen === "+") ziele.push({ s, z });
      if (zeichen === "K" || zeichen === "*") kisten.push({ s, z });
      if (zeichen === "S" || zeichen === "+") spieler = { s, z };
    }
  }
}

function levelStarten(nr) {
  levelNr = nr;
  levelLesen(LEVELS[levelNr]);
}

function kisteBei(s, z) {
  return kisten.findIndex((k) => k.s === s && k.z === z);
}

function istZiel(s, z) {
  return ziele.some((ziel) => ziel.s === s && ziel.z === z);
}

function geloest() {
  return kisten.every((k) => istZiel(k.s, k.z));
}

function standMerken() {
  verlauf.push({
    spieler: { ...spieler },
    kisten: kisten.map((k) => ({ ...k })),
    zuege: zuege,
    schuebe: schuebe,
  });
}

function zuruecknehmen() {
  if (verlauf.length === 0) return;
  const stand = verlauf.pop();
  spieler = stand.spieler;
  kisten = stand.kisten;
  zuege = stand.zuege;
  schuebe = stand.schuebe;
}

function ziehen(r) {
  blick = r;
  const ns = spieler.s + r.ds;
  const nz = spieler.z + r.dz;
  if (waende[nz][ns]) return false;
  const k = kisteBei(ns, nz);
  if (k !== -1) {
    const ks = ns + r.ds;
    const kz = nz + r.dz;
    if (waende[kz][ks] || kisteBei(ks, kz) !== -1) return false;
    standMerken();
    kisten[k].s = ks;
    kisten[k].z = kz;
    schuebe++;
  } else {
    standMerken();
  }
  spieler.s = ns;
  spieler.z = nz;
  zuege++;

  if (geloest()) {
    const bisher = bestwerte[levelNr];
    if (bisher === undefined || zuege < bisher) bestwerte[levelNr] = zuege;
  }
  return true;
}

function keyPressed() {
  if (key === "r") levelStarten(levelNr);
  if (key >= "1" && key <= String(LEVELS.length)) levelStarten(int(key) - 1);
  if (key === "z" || key === "Backspace") {
    if (!geloest()) zuruecknehmen();
    return false;
  }
  if (key === " ") {
    if (geloest() && levelNr < LEVELS.length - 1) levelStarten(levelNr + 1);
    return false;
  }
  const r = RICHTUNGEN[key];
  if (!r) return;
  if (!geloest()) ziehen(r);
  return false;
}

function bildX(s) {
  return (width - waende[0].length * Z) / 2 + s * Z;
}
function bildY(z) {
  return OBEN + (height - OBEN - UNTEN - waende.length * Z) / 2 + z * Z;
}

function draw() {
  background(25, 25, 35);
  zeichneLevel();

  noStroke();
  fill(255);
  textSize(16);
  text("Level " + (levelNr + 1) + "/" + LEVELS.length, 10, 26);
  text("Züge: " + zuege + "   Schübe: " + schuebe, 120, 26);
  textAlign(RIGHT);
  const best = bestwerte[levelNr];
  text("Bestwert: " + (best === undefined ? "–" : best), width - 10, 26);

  // Meldungszeile unten
  textAlign(CENTER, CENTER);
  if (geloest()) {
    fill(140, 240, 140);
    textSize(18);
    if (levelNr === LEVELS.length - 1) {
      text("Alle Level geschafft!  1 = von vorn", width / 2, height - UNTEN / 2);
    } else {
      text("Level geschafft!  Leertaste = nächstes Level", width / 2, height - UNTEN / 2);
    }
  } else {
    fill(150);
    textSize(13);
    text("Z = zurück   R = von vorn   1–4 = Level", width / 2, height - UNTEN / 2);
  }
  textAlign(LEFT, BASELINE);
}

function zeichneLevel() {
  for (let z = 0; z < waende.length; z++) {
    for (let s = 0; s < waende[z].length; s++) {
      if (waende[z][s]) zeichneWand(bildX(s), bildY(z));
      else zeichneBoden(bildX(s), bildY(z));
    }
  }
  for (const ziel of ziele) zeichneZiel(bildX(ziel.s), bildY(ziel.z));
  for (const k of kisten) zeichneKiste(bildX(k.s), bildY(k.z), istZiel(k.s, k.z));
  zeichneRoboter(bildX(spieler.s), bildY(spieler.z));
}

function zeichneBoden(x, y) {
  stroke(60, 56, 72);
  fill(72, 68, 86);
  rect(x, y, Z, Z);
}

function zeichneWand(x, y) {
  noStroke();
  fill(45, 85, 100);
  rect(x, y, Z, Z);
  stroke(30, 60, 72);
  strokeWeight(2);
  line(x, y + Z / 2, x + Z, y + Z / 2);
  line(x + Z / 2, y, x + Z / 2, y + Z / 2);
  line(x + Z / 4, y + Z / 2, x + Z / 4, y + Z);
  line(x + Z * 3 / 4, y + Z / 2, x + Z * 3 / 4, y + Z);
  strokeWeight(1);
}

function zeichneZiel(x, y) {
  noFill();
  stroke(255, 210, 80);
  strokeWeight(3);
  circle(x + Z / 2, y + Z / 2, Z * 0.45);
  strokeWeight(1);
}

function zeichneKiste(x, y, aufZiel) {
  noStroke();
  fill(aufZiel ? color(110, 200, 110) : color(190, 130, 70));
  rect(x + 4, y + 4, Z - 8, Z - 8, 4);
  stroke(aufZiel ? color(60, 140, 60) : color(130, 80, 40));
  strokeWeight(3);
  noFill();
  rect(x + 9, y + 9, Z - 18, Z - 18, 2);
  line(x + 9, y + 9, x + Z - 9, y + Z - 9);
  strokeWeight(1);
}

function zeichneRoboter(x, y) {
  const mx = x + Z / 2;
  const my = y + Z / 2;
  stroke(230);
  strokeWeight(2);
  line(mx, my - 12, mx, my - 18);
  noStroke();
  fill(255, 90, 90);
  circle(mx, my - 18, 6);
  fill(230);
  circle(mx, my, Z * 0.7);
  fill(80, 170, 230);
  rect(mx - 10, my + 3, 20, 5, 2);
  fill(30);
  circle(mx - 6 + blick.ds * 3, my - 4 + blick.dz * 3, 6);
  circle(mx + 6 + blick.ds * 3, my - 4 + blick.dz * 3, 6);
}
```

`key >= "1" && key <= "4"` vergleicht Texte. Das klappt hier, weil die Ziffern in der Zeichentabelle der Reihe nach stehen. Andere Tasten wie `"ArrowLeft"` fallen nicht in diesen Bereich: Sie beginnen mit einem Buchstaben, und Buchstaben stehen in der Zeichentabelle erst hinter den Ziffern.

## Übung

1. Baue ein eigenes, fünftes Level und hänge es an `LEVELS` an. Achte darauf, dass es gleich viele Kisten und Ziele hat und rundherum von Wänden umschlossen ist.
2. Erkenne festsitzende Kisten: Steht eine Kiste **nicht** auf einem Ziel und berührt sie zwei Wände über Eck, kann sie nie wieder bewegt werden. Färbe solche Kisten rot.
3. Speichere die Bestwerte dauerhaft: `storeItem("bestwerte-kisten", bestwerte)` nach jedem gelösten Level, `getItem` in `setup`. `storeItem` kann ganze Arrays speichern. Damit das erlaubt ist, hat die leere Zelle unten schon `--speichern` in der ersten Zeile. Zeige dann in der Anzeige oben, wie viele Level schon einmal gelöst wurden.
4. Bonus: Lass den Roboter und die Kisten weich von Feld zu Feld gleiten, statt zu springen. Tipp: Jedes Objekt bekommt zusätzlich eine Anzeigeposition, die in jedem Bild mit `lerp` ein Stück auf die echte Position zurückt.

```python
%%p5 480 440 --speichern
// Kopiere das fertige Spiel hierher und erweitere es.
function setup() {
  createCanvas(480, 440);
}

function draw() {
  background(25, 25, 35);
}
```
