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

# 18 Spieleklassiker: Blockregen

Von oben fallen Steine aus je vier Kästchen in einen schmalen Schacht. Du schiebst sie nach links und rechts und drehst sie, bis sie gut liegen. Ist eine Reihe lückenlos gefüllt, löst sie sich auf, und alles darüber rutscht nach. Wächst der Stapel bis oben, ist das Spiel vorbei. Das Prinzip entstand Mitte der 1980er-Jahre und gehört zu den meistgespielten Spielideen überhaupt. Unser Nachbau heißt Blockregen und hat eigene Farben und Regeln für die Punkte.

## Lernziele

- Du speicherst ein Spielfeld als Array von Zeilen.
- Du beschreibst Formen als kleine Arrays aus Nullen und Einsen.
- Du prüfst vor jeder Bewegung, ob sie erlaubt ist.
- Du drehst eine Form, indem du ihr Array umbaust.
- Du löschst volle Zeilen mit `splice` und `unshift`.

```python
%load_ext p5magic
```

## Das Spielprinzip

**Pfeil links** und **Pfeil rechts** schieben den Stein, **Pfeil hoch** dreht ihn, **Pfeil runter** lässt ihn schneller fallen, und die **Leertaste** lässt ihn sofort ganz hinunterfallen. Die Teile:

1. **Das Spielfeld** als Array von Zeilen.
2. **Die sieben Formen** als kleine Arrays.
3. **Bewegen und prüfen**: Der Stein fällt und stößt an.
4. **Drehen**, auch dicht an der Wand.
5. **Landen und Reihen löschen.**
6. **Alles zusammen** mit Vorschau, Schattenstein, Punkten, Stufen und Neustart.

## Teil 1: Das Spielfeld

Der Schacht hat 10 Spalten und 20 Zeilen zu je 24 Pixeln. Daneben bleibt Platz für Anzeigen. Jedes Kästchen speichert eine Zahl:

- `0` heißt leer.
- `1` bis `7` heißt besetzt. Die Zahl wählt die Farbe aus dem Array `FARBEN`.

Anders als bei der Minensuche in Modul 17 ist `feld` hier ein **Array von Zeilen**: `feld[z][s]` ist Zeile `z`, Spalte `s`. Das hat einen Grund: In Teil 5 löschen wir ganze Zeilen. Ist jede Zeile ein eigenes Array, entfernen wir sie mit einem einzigen Befehl.

Ein Klick färbt ein Kästchen oder leert es wieder. Rechts siehst du die Zahlen der Zeile unter der Maus:

```python
%%p5 400 480
const SPALTEN = 10;
const ZEILEN = 20;
const Z = 24;

let feld = [];
let FARBEN;

function setup() {
  createCanvas(400, 480);
  FARBEN = [null, color(80, 200, 230), color(250, 210, 70), color(190, 110, 230),
    color(110, 210, 120), color(240, 100, 110), color(90, 130, 240), color(250, 150, 60)];
  for (let z = 0; z < ZEILEN; z++) {
    feld.push(new Array(SPALTEN).fill(0));
  }
}

function draw() {
  background(30, 32, 50);
  fill(18, 20, 36);
  noStroke();
  rect(0, 0, SPALTEN * Z, ZEILEN * Z);

  for (let z = 0; z < ZEILEN; z++) {
    for (let s = 0; s < SPALTEN; s++) {
      if (feld[z][s] !== 0) zeichneBlock(s * Z, z * Z, Z, FARBEN[feld[z][s]]);
    }
  }

  // die Zeile unter der Maus als Zahlen
  const mz = floor(mouseY / Z);
  fill(255);
  textSize(14);
  if (mz >= 0 && mz < ZEILEN) {
    text("feld[" + mz + "] =", 252, 30);
    textSize(13);
    text(feld[mz].join(" "), 252, 52);
    noFill();
    stroke(255, 255, 255, 120);
    rect(0, mz * Z, SPALTEN * Z, Z);
  }
}

function zeichneBlock(x, y, g, farbe) {
  noStroke();
  fill(farbe);
  rect(x + 1, y + 1, g - 2, g - 2, g / 4);
  fill(255, 255, 255, 70); // Glanzlicht
  rect(x + g * 0.2, y + g * 0.18, g * 0.6, g * 0.2, g / 10);
}

function mousePressed() {
  const s = floor(mouseX / Z);
  const z = floor(mouseY / Z);
  if (s >= 0 && s < SPALTEN && z >= 0 && z < ZEILEN) {
    feld[z][s] = feld[z][s] === 0 ? floor(random(1, 8)) : 0;
  }
}
```

`new Array(SPALTEN).fill(0)` erzeugt ein Array mit 10 Plätzen und füllt alle mit 0. `join(" ")` setzt die Werte eines Arrays mit Leerzeichen zu einem Text zusammen.

## Teil 2: Die sieben Formen

Aus vier Kästchen lassen sich genau sieben verschiedene Formen legen, die zusammenhängen. Jede Form ist ein kleines Array von Zeilen. Eine `1` heißt Kästchen, eine `0` heißt Lücke:

```
[[1, 1, 1, 1]]        I – vier in einer Reihe

[[1, 1],              O – Quadrat
 [1, 1]]

[[0, 1, 0],           T
 [1, 1, 1]]
```

Gezeichnet wird eine Form mit zwei verschachtelten Schleifen. Für jede `1` zeichnen wir ein Kästchen an der Stelle (Formposition + Position in der Form). Die Formen haben verschieden viele Zeilen und Spalten. Deshalb fragen wir mit `form.length` und `form[z].length` nach.

Eine zufällige Form folgt der Maus, ein Klick wählt die nächste. Rechts stehen alle sieben:

```python
%%p5 400 480
const SPALTEN = 10;
const ZEILEN = 20;
const Z = 24;

const FORMEN = [
  [[1, 1, 1, 1]],          // I
  [[1, 1], [1, 1]],        // O
  [[0, 1, 0], [1, 1, 1]],  // T
  [[0, 1, 1], [1, 1, 0]],  // S
  [[1, 1, 0], [0, 1, 1]],  // Z
  [[1, 0, 0], [1, 1, 1]],  // J
  [[0, 0, 1], [1, 1, 1]],  // L
];
const NAMEN = ["I", "O", "T", "S", "Z", "J", "L"];

let FARBEN;
let nummer = 0;

function setup() {
  createCanvas(400, 480);
  FARBEN = [null, color(80, 200, 230), color(250, 210, 70), color(190, 110, 230),
    color(110, 210, 120), color(240, 100, 110), color(90, 130, 240), color(250, 150, 60)];
}

function draw() {
  background(30, 32, 50);
  noStroke();
  fill(18, 20, 36);
  rect(0, 0, SPALTEN * Z, ZEILEN * Z);

  // die gewählte Form folgt der Maus, auf Kästchen eingerastet
  const s = floor(mouseX / Z);
  const z = floor(mouseY / Z);
  zeichneForm(FORMEN[nummer], s * Z, z * Z, Z, FARBEN[nummer + 1]);

  // alle sieben Formen klein am Rand
  for (let i = 0; i < FORMEN.length; i++) {
    const y = 20 + i * 64;
    zeichneForm(FORMEN[i], 270, y, 14, FARBEN[i + 1]);
    fill(i === nummer ? 255 : 150);
    textSize(16);
    text(NAMEN[i], 350, y + 18);
  }
}

function zeichneForm(form, x, y, g, farbe) {
  for (let z = 0; z < form.length; z++) {
    for (let s = 0; s < form[z].length; s++) {
      if (form[z][s] === 1) zeichneBlock(x + s * g, y + z * g, g, farbe);
    }
  }
}

function zeichneBlock(x, y, g, farbe) {
  noStroke();
  fill(farbe);
  rect(x + 1, y + 1, g - 2, g - 2, g / 4);
  fill(255, 255, 255, 70);
  rect(x + g * 0.2, y + g * 0.18, g * 0.6, g * 0.2, g / 10);
}

function mousePressed() {
  nummer = (nummer + 1) % FORMEN.length;
}
```

Die Farbe einer Form ist `FARBEN[nummer + 1]`. Die `+ 1` ist nötig, weil `0` für leere Kästchen reserviert ist.

## Teil 3: Bewegen und prüfen

Der fallende Stein ist ein Objekt mit Form, Position und Farbnummer: `{ form, x, y, farbe }`. Dabei sind `x` und `y` Kästchen, keine Pixel.

Bevor sich der Stein bewegt, fragen wir: **Würde er an der neuen Stelle passen?** Die Funktion `passt(form, x, y)` geht dazu alle Kästchen der Form durch. Sie antwortet `false`, sobald eines davon

- links oder rechts aus dem Schacht ragt,
- unter dem Boden liegt oder
- auf einem besetzten Kästchen landet.

Für jede Bewegung probieren wir die neue Position erst mit `passt` aus und übernehmen sie nur, wenn die Antwort `true` ist. Dieses Muster heißt »erst prüfen, dann bewegen«, und alle weiteren Teile benutzen es.

Das Fallen steuern wir mit der Uhr: Alle 500 Millisekunden rutscht der Stein eine Zeile tiefer. Mit `millis()` merken wir uns, wann er zuletzt gefallen ist. Das ist unabhängig davon, wie viele Bilder pro Sekunde der Rechner schafft. Kann der Stein nicht weiter fallen, verschwindet er vorerst einfach, und oben erscheint ein neuer. Liegen bleibt er erst in Teil 5. Die grauen Kästchen unten sind Hindernisse zum Ausprobieren:

```python
%%p5 400 480
const SPALTEN = 10;
const ZEILEN = 20;
const Z = 24;
const FORMEN = [
  [[1, 1, 1, 1]], [[1, 1], [1, 1]], [[0, 1, 0], [1, 1, 1]], [[0, 1, 1], [1, 1, 0]],
  [[1, 1, 0], [0, 1, 1]], [[1, 0, 0], [1, 1, 1]], [[0, 0, 1], [1, 1, 1]],
];

let FARBEN;
let feld = [];
let stein;
let letzterFall = 0;

function setup() {
  createCanvas(400, 480);
  FARBEN = [null, color(80, 200, 230), color(250, 210, 70), color(190, 110, 230),
    color(110, 210, 120), color(240, 100, 110), color(90, 130, 240), color(250, 150, 60),
    color(110, 110, 130)];
  for (let z = 0; z < ZEILEN; z++) {
    feld.push(new Array(SPALTEN).fill(0));
  }
  // Hindernisse in den unteren drei Zeilen
  for (let z = ZEILEN - 3; z < ZEILEN; z++) {
    for (let s = 0; s < SPALTEN; s++) {
      if (random() < 0.4) feld[z][s] = 8;
    }
  }
  stein = neuerStein();
}

function neuerStein() {
  const i = floor(random(FORMEN.length));
  const form = FORMEN[i];
  return { form: form, x: floor((SPALTEN - form[0].length) / 2), y: 0, farbe: i + 1 };
}

function passt(form, x, y) {
  for (let z = 0; z < form.length; z++) {
    for (let s = 0; s < form[z].length; s++) {
      if (form[z][s] === 0) continue;
      const fs = x + s;
      const fz = y + z;
      if (fs < 0 || fs >= SPALTEN || fz >= ZEILEN) return false; // Wand oder Boden
      if (fz >= 0 && feld[fz][fs] !== 0) return false;           // besetzt
    }
  }
  return true;
}

function draw() {
  if (millis() - letzterFall > 500) {
    if (passt(stein.form, stein.x, stein.y + 1)) {
      stein.y++;
    } else {
      stein = neuerStein(); // vorerst: einfach neu beginnen
    }
    letzterFall = millis();
  }

  background(30, 32, 50);
  noStroke();
  fill(18, 20, 36);
  rect(0, 0, SPALTEN * Z, ZEILEN * Z);
  for (let z = 0; z < ZEILEN; z++) {
    for (let s = 0; s < SPALTEN; s++) {
      if (feld[z][s] !== 0) zeichneBlock(s * Z, z * Z, Z, FARBEN[feld[z][s]]);
    }
  }
  zeichneForm(stein.form, stein.x * Z, stein.y * Z, Z, FARBEN[stein.farbe]);

  fill(255);
  textSize(14);
  text("Stein bei x = " + stein.x + ", y = " + stein.y, 252, 30);
  text("passt nach links: " + passt(stein.form, stein.x - 1, stein.y), 252, 60);
  text("passt nach rechts: " + passt(stein.form, stein.x + 1, stein.y), 252, 80);
  text("passt nach unten: " + passt(stein.form, stein.x, stein.y + 1), 252, 100);
}

function keyPressed() {
  if (key === "ArrowLeft" && passt(stein.form, stein.x - 1, stein.y)) stein.x--;
  if (key === "ArrowRight" && passt(stein.form, stein.x + 1, stein.y)) stein.x++;
  if (key === "ArrowDown" && passt(stein.form, stein.x, stein.y + 1)) stein.y++;
  if (key.startsWith("Arrow")) return false; // die Seite soll nicht scrollen
}

function zeichneForm(form, x, y, g, farbe) {
  for (let z = 0; z < form.length; z++) {
    for (let s = 0; s < form[z].length; s++) {
      if (form[z][s] === 1) zeichneBlock(x + s * g, y + z * g, g, farbe);
    }
  }
}

function zeichneBlock(x, y, g, farbe) {
  noStroke();
  fill(farbe);
  rect(x + 1, y + 1, g - 2, g - 2, g / 4);
  fill(255, 255, 255, 70);
  rect(x + g * 0.2, y + g * 0.18, g * 0.6, g * 0.2, g / 10);
}
```

In `passt` prüfen wir `fz >= 0`, bevor wir in `feld` nachsehen. So darf ein Stein auch teilweise über dem Schacht schweben. Das brauchen wir, wenn ein frisch gedrehter Stein oben hinausragt.

## Teil 4: Drehen

Drehen heißt: Aus den **Spalten** der alten Form werden die **Zeilen** der neuen. Für eine Drehung im Uhrzeigersinn lesen wir jede Spalte von unten nach oben:

```
alt:  [0, 1, 0]        neu:  [1, 0]
      [1, 1, 1]              [1, 1]
                             [1, 0]
```

Die erste Spalte der alten Form ist `0, 1` von oben nach unten. Von unten gelesen ergibt sie `1, 0`, und das ist die erste Zeile der neuen Form. In JavaScript passt das in eine Zeile:

<!-- #region -->
```javascript
function drehe(form) {
  return form[0].map((_, s) => form.map((zeile) => zeile[s]).reverse());
}
```
<!-- #endregion -->

- `form[0].map((_, s) => …)` läuft einmal für jede Spalte `s`. Der Unterstrich `_` steht für einen Wert, den wir nicht brauchen.
- `form.map((zeile) => zeile[s])` sammelt aus jeder Zeile den Wert in Spalte `s`, also die ganze Spalte.
- `.reverse()` dreht die Reihenfolge um.

`drehe` verändert die alte Form nicht, sondern baut eine neue. Das ist wichtig, denn die Formen in `FORMEN` sollen unverändert bleiben.

Weil `drehe` die Form um ihre linke obere Ecke dreht, würde ein waagerechtes I beim Drehen nach links springen. Deshalb verschieben wir den Stein um die halbe Änderung seiner Breite. Das I wird von 4 auf 1 Kästchen schmaler und rückt deshalb um 1 nach rechts. `Math.trunc` schneidet dabei die Nachkommastellen ab, und zwar auch bei negativen Zahlen in Richtung 0. So pendelt ein Stein beim mehrfachen Drehen hin und her, statt langsam nach links zu wandern.

Steht der Stein dicht an der Wand, passt die gedrehte Form oft nicht. Dann probieren wir, sie ein Kästchen nach links oder rechts zu schieben, danach zwei. Erst wenn nichts davon passt, unterbleibt die Drehung. Dieser **Wandstoß** fühlt sich für Spielende ganz natürlich an.

Rechts siehst du die aktuelle Form und daneben ihre gedrehte Fassung:

```python
%%p5 400 480
const SPALTEN = 10;
const ZEILEN = 20;
const Z = 24;
const FORMEN = [
  [[1, 1, 1, 1]], [[1, 1], [1, 1]], [[0, 1, 0], [1, 1, 1]], [[0, 1, 1], [1, 1, 0]],
  [[1, 1, 0], [0, 1, 1]], [[1, 0, 0], [1, 1, 1]], [[0, 0, 1], [1, 1, 1]],
];

let FARBEN;
let feld = [];
let stein;
let letzterFall = 0;

function setup() {
  createCanvas(400, 480);
  FARBEN = [null, color(80, 200, 230), color(250, 210, 70), color(190, 110, 230),
    color(110, 210, 120), color(240, 100, 110), color(90, 130, 240), color(250, 150, 60)];
  for (let z = 0; z < ZEILEN; z++) {
    feld.push(new Array(SPALTEN).fill(0));
  }
  stein = neuerStein();
}

function neuerStein() {
  const i = floor(random(FORMEN.length));
  const form = FORMEN[i];
  return { form: form, x: floor((SPALTEN - form[0].length) / 2), y: 0, farbe: i + 1 };
}

function passt(form, x, y) {
  for (let z = 0; z < form.length; z++) {
    for (let s = 0; s < form[z].length; s++) {
      if (form[z][s] === 0) continue;
      const fs = x + s;
      const fz = y + z;
      if (fs < 0 || fs >= SPALTEN || fz >= ZEILEN) return false;
      if (fz >= 0 && feld[fz][fs] !== 0) return false;
    }
  }
  return true;
}

function drehe(form) {
  return form[0].map((_, s) => form.map((zeile) => zeile[s]).reverse());
}

function drehen() {
  const neu = drehe(stein.form);
  // um die Mitte drehen: halbe Breitenänderung ausgleichen
  const mitte = Math.trunc((stein.form[0].length - neu[0].length) / 2);
  for (const schub of [0, -1, 1, -2, 2]) { // Wandstoß
    if (passt(neu, stein.x + mitte + schub, stein.y)) {
      stein.form = neu;
      stein.x += mitte + schub;
      return;
    }
  }
}

function draw() {
  if (millis() - letzterFall > 700) {
    if (passt(stein.form, stein.x, stein.y + 1)) stein.y++;
    else stein = neuerStein();
    letzterFall = millis();
  }

  background(30, 32, 50);
  noStroke();
  fill(18, 20, 36);
  rect(0, 0, SPALTEN * Z, ZEILEN * Z);
  zeichneForm(stein.form, stein.x * Z, stein.y * Z, Z, FARBEN[stein.farbe]);

  fill(255);
  textSize(14);
  text("jetzt", 255, 30);
  text("gedreht", 325, 30);
  zeichneForm(stein.form, 255, 45, 14, FARBEN[stein.farbe]);
  zeichneForm(drehe(stein.form), 325, 45, 14, FARBEN[stein.farbe]);
  fill(255);
  text("Pfeil hoch = drehen", 255, 140);
}

function keyPressed() {
  if (key === "ArrowLeft" && passt(stein.form, stein.x - 1, stein.y)) stein.x--;
  if (key === "ArrowRight" && passt(stein.form, stein.x + 1, stein.y)) stein.x++;
  if (key === "ArrowDown" && passt(stein.form, stein.x, stein.y + 1)) stein.y++;
  if (key === "ArrowUp") drehen();
  if (key.startsWith("Arrow")) return false;
}

function zeichneForm(form, x, y, g, farbe) {
  for (let z = 0; z < form.length; z++) {
    for (let s = 0; s < form[z].length; s++) {
      if (form[z][s] === 1) zeichneBlock(x + s * g, y + z * g, g, farbe);
    }
  }
}

function zeichneBlock(x, y, g, farbe) {
  noStroke();
  fill(farbe);
  rect(x + 1, y + 1, g - 2, g - 2, g / 4);
  fill(255, 255, 255, 70);
  rect(x + g * 0.2, y + g * 0.18, g * 0.6, g * 0.2, g / 10);
}
```

Schiebe das lange I ganz an den rechten Rand und drehe es. Ohne Wandstoß würde es dort hängen bleiben.

## Teil 5: Landen und Reihen löschen

Kann der Stein nicht weiter fallen, **landet** er. Das geschieht in drei Schritten:

1. **Festsetzen:** Seine Kästchen werden ins `feld` geschrieben, mit seiner Farbnummer. Ab jetzt ist er Teil des Stapels.
2. **Volle Reihen löschen:** Eine Reihe ist voll, wenn jeder Wert ungleich 0 ist. Das prüft `feld[z].every((wert) => wert !== 0)`. Eine volle Reihe entfernen wir mit `splice(z, 1)`. Dann legen wir mit `unshift` oben eine leere Reihe an, damit das Feld wieder 20 Zeilen hat. Alles darüber ist dadurch automatisch eine Zeile nach unten gerutscht.
3. **Neuer Stein** oben.

Beim Löschen gibt es eine Falle: Wir laufen von unten nach oben durch die Zeilen. Wird Zeile `z` gelöscht, rutscht die Zeile darüber auf den Platz `z`. Diese Zeile muss auch geprüft werden, denn sie könnte ebenfalls voll sein. Deshalb zählen wir nach dem Löschen `z` wieder um eins hoch, und die Schleife prüft denselben Platz noch einmal.

Damit du schnell Reihen löschen kannst, sind die unteren vier Reihen schon fast voll. Nur Spalte 4 ist frei:

```python
%%p5 400 480
const SPALTEN = 10;
const ZEILEN = 20;
const Z = 24;
const FORMEN = [
  [[1, 1, 1, 1]], [[1, 1], [1, 1]], [[0, 1, 0], [1, 1, 1]], [[0, 1, 1], [1, 1, 0]],
  [[1, 1, 0], [0, 1, 1]], [[1, 0, 0], [1, 1, 1]], [[0, 0, 1], [1, 1, 1]],
];

let FARBEN;
let feld = [];
let stein;
let letzterFall = 0;
let geloescht = 0;

function setup() {
  createCanvas(400, 480);
  FARBEN = [null, color(80, 200, 230), color(250, 210, 70), color(190, 110, 230),
    color(110, 210, 120), color(240, 100, 110), color(90, 130, 240), color(250, 150, 60),
    color(110, 110, 130)];
  vorbereiten();
  stein = neuerStein();
}

function vorbereiten() {
  feld = [];
  for (let z = 0; z < ZEILEN; z++) {
    feld.push(new Array(SPALTEN).fill(0));
  }
  // vier fast volle Reihen, nur Spalte 4 bleibt frei
  for (let z = ZEILEN - 4; z < ZEILEN; z++) {
    for (let s = 0; s < SPALTEN; s++) {
      if (s !== 4) feld[z][s] = 8;
    }
  }
}

function neuerStein() {
  const i = floor(random(FORMEN.length));
  const form = FORMEN[i];
  return { form: form, x: floor((SPALTEN - form[0].length) / 2), y: 0, farbe: i + 1 };
}

function passt(form, x, y) {
  for (let z = 0; z < form.length; z++) {
    for (let s = 0; s < form[z].length; s++) {
      if (form[z][s] === 0) continue;
      const fs = x + s;
      const fz = y + z;
      if (fs < 0 || fs >= SPALTEN || fz >= ZEILEN) return false;
      if (fz >= 0 && feld[fz][fs] !== 0) return false;
    }
  }
  return true;
}

function drehe(form) {
  return form[0].map((_, s) => form.map((zeile) => zeile[s]).reverse());
}

function drehen() {
  const neu = drehe(stein.form);
  // um die Mitte drehen: halbe Breitenänderung ausgleichen
  const mitte = Math.trunc((stein.form[0].length - neu[0].length) / 2);
  for (const schub of [0, -1, 1, -2, 2]) {
    if (passt(neu, stein.x + mitte + schub, stein.y)) {
      stein.form = neu;
      stein.x += mitte + schub;
      return;
    }
  }
}

function festsetzen() {
  for (let z = 0; z < stein.form.length; z++) {
    for (let s = 0; s < stein.form[z].length; s++) {
      if (stein.form[z][s] === 1 && stein.y + z >= 0) {
        feld[stein.y + z][stein.x + s] = stein.farbe;
      }
    }
  }
}

function reihenLoeschen() {
  let anzahl = 0;
  for (let z = ZEILEN - 1; z >= 0; z--) {
    if (feld[z].every((wert) => wert !== 0)) {
      feld.splice(z, 1);                         // volle Reihe heraus
      feld.unshift(new Array(SPALTEN).fill(0));  // leere Reihe oben hinein
      anzahl++;
      z++; // denselben Platz noch einmal prüfen
    }
  }
  return anzahl;
}

function landen() {
  festsetzen();
  geloescht += reihenLoeschen();
  stein = neuerStein();
  if (!passt(stein.form, stein.x, stein.y)) vorbereiten(); // Stapel bis oben: neu anfangen
}

function draw() {
  if (millis() - letzterFall > 600) {
    if (passt(stein.form, stein.x, stein.y + 1)) stein.y++;
    else landen();
    letzterFall = millis();
  }

  background(30, 32, 50);
  noStroke();
  fill(18, 20, 36);
  rect(0, 0, SPALTEN * Z, ZEILEN * Z);
  for (let z = 0; z < ZEILEN; z++) {
    for (let s = 0; s < SPALTEN; s++) {
      if (feld[z][s] !== 0) zeichneBlock(s * Z, z * Z, Z, FARBEN[feld[z][s]]);
    }
  }
  zeichneForm(stein.form, stein.x * Z, stein.y * Z, Z, FARBEN[stein.farbe]);

  fill(255);
  textSize(16);
  text("Reihen gelöscht: " + geloescht, 252, 30);
}

function keyPressed() {
  if (key === "ArrowLeft" && passt(stein.form, stein.x - 1, stein.y)) stein.x--;
  if (key === "ArrowRight" && passt(stein.form, stein.x + 1, stein.y)) stein.x++;
  if (key === "ArrowDown" && passt(stein.form, stein.x, stein.y + 1)) stein.y++;
  if (key === "ArrowUp") drehen();
  if (key.startsWith("Arrow")) return false;
}

function zeichneForm(form, x, y, g, farbe) {
  for (let z = 0; z < form.length; z++) {
    for (let s = 0; s < form[z].length; s++) {
      if (form[z][s] === 1) zeichneBlock(x + s * g, y + z * g, g, farbe);
    }
  }
}

function zeichneBlock(x, y, g, farbe) {
  noStroke();
  fill(farbe);
  rect(x + 1, y + 1, g - 2, g - 2, g / 4);
  fill(255, 255, 255, 70);
  rect(x + g * 0.2, y + g * 0.18, g * 0.6, g * 0.2, g / 10);
}
```

Probiere es aus: Ein senkrechtes I in Spalte 4 löscht alle vier Reihen auf einmal. Ein anderer Stein füllt die Lücke nur teilweise. Er löscht weniger Reihen und bleibt mit seinem Rest auf dem Stapel liegen.

## Teil 6: Alles zusammen

Das fertige Spiel bekommt noch:

- **Vorschau:** Rechts steht schon der nächste Stein. So kannst du vorausplanen. Dafür gibt es eine zweite Variable `naechster`.
- **Fallenlassen:** Die Leertaste schiebt den Stein mit einer `while`-Schleife so lange nach unten, wie er passt. Danach landet er sofort.
- **Schattenstein:** Ein blasser Umriss zeigt, wo der Stein landen würde. Seine Position wird mit derselben `while`-Schleife berechnet, aber ohne den Stein wirklich zu bewegen.
- **Schneller fallen:** Solange Pfeil runter gedrückt ist, fällt der Stein alle 40 Millisekunden. Das fragen wir in `draw` mit `keyIsDown` ab.
- **Punkte und Stufen:** Mehrere Reihen auf einmal bringen deutlich mehr Punkte. Nach je 8 gelöschten Reihen steigt die Stufe, und die Steine fallen schneller.

| Reihen auf einmal | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Punkte (mal Stufe) | 10 | 30 | 60 | 100 |

- **Spielende:** Passt ein neuer Stein nicht mehr in den Schacht, ist das Spiel vorbei. Die Leertaste startet ein neues.

```python
%%p5 400 480
const SPALTEN = 10;
const ZEILEN = 20;
const Z = 24;
const FORMEN = [
  [[1, 1, 1, 1]], [[1, 1], [1, 1]], [[0, 1, 0], [1, 1, 1]], [[0, 1, 1], [1, 1, 0]],
  [[1, 1, 0], [0, 1, 1]], [[1, 0, 0], [1, 1, 1]], [[0, 0, 1], [1, 1, 1]],
];
const PUNKTE = [0, 10, 30, 60, 100];

let FARBEN;
let feld, stein, naechster;
let punkte, reihen, stufe, zustand, letzterFall;

function setup() {
  createCanvas(400, 480);
  FARBEN = [null, color(80, 200, 230), color(250, 210, 70), color(190, 110, 230),
    color(110, 210, 120), color(240, 100, 110), color(90, 130, 240), color(250, 150, 60)];
  neustart();
}

function neustart() {
  feld = [];
  for (let z = 0; z < ZEILEN; z++) {
    feld.push(new Array(SPALTEN).fill(0));
  }
  punkte = 0;
  reihen = 0;
  stufe = 1;
  zustand = "laeuft";
  naechster = neuerStein();
  naechsterStein();
  letzterFall = millis();
}

function neuerStein() {
  const i = floor(random(FORMEN.length));
  const form = FORMEN[i];
  return { form: form, x: floor((SPALTEN - form[0].length) / 2), y: 0, farbe: i + 1 };
}

function naechsterStein() {
  stein = naechster;
  naechster = neuerStein();
  if (!passt(stein.form, stein.x, stein.y)) zustand = "vorbei";
}

function passt(form, x, y) {
  for (let z = 0; z < form.length; z++) {
    for (let s = 0; s < form[z].length; s++) {
      if (form[z][s] === 0) continue;
      const fs = x + s;
      const fz = y + z;
      if (fs < 0 || fs >= SPALTEN || fz >= ZEILEN) return false;
      if (fz >= 0 && feld[fz][fs] !== 0) return false;
    }
  }
  return true;
}

function drehe(form) {
  return form[0].map((_, s) => form.map((zeile) => zeile[s]).reverse());
}

function drehen() {
  const neu = drehe(stein.form);
  // um die Mitte drehen: halbe Breitenänderung ausgleichen
  const mitte = Math.trunc((stein.form[0].length - neu[0].length) / 2);
  for (const schub of [0, -1, 1, -2, 2]) {
    if (passt(neu, stein.x + mitte + schub, stein.y)) {
      stein.form = neu;
      stein.x += mitte + schub;
      return;
    }
  }
}

function landeplatz() {
  let y = stein.y;
  while (passt(stein.form, stein.x, y + 1)) y++;
  return y;
}

function festsetzen() {
  for (let z = 0; z < stein.form.length; z++) {
    for (let s = 0; s < stein.form[z].length; s++) {
      if (stein.form[z][s] === 1 && stein.y + z >= 0) {
        feld[stein.y + z][stein.x + s] = stein.farbe;
      }
    }
  }
}

function reihenLoeschen() {
  let anzahl = 0;
  for (let z = ZEILEN - 1; z >= 0; z--) {
    if (feld[z].every((wert) => wert !== 0)) {
      feld.splice(z, 1);
      feld.unshift(new Array(SPALTEN).fill(0));
      anzahl++;
      z++;
    }
  }
  return anzahl;
}

function landen() {
  festsetzen();
  const n = reihenLoeschen();
  reihen += n;
  punkte += PUNKTE[n] * stufe;
  stufe = 1 + floor(reihen / 8);
  naechsterStein();
  letzterFall = millis();
}

function fallzeit() {
  return max(100, 650 - (stufe - 1) * 60);
}

function draw() {
  if (zustand === "laeuft") {
    const warten = keyIsDown(DOWN_ARROW) ? 40 : fallzeit();
    if (millis() - letzterFall > warten) {
      if (passt(stein.form, stein.x, stein.y + 1)) stein.y++;
      else landen();
      letzterFall = millis();
    }
  }
  zeichneAlles();
}

function keyPressed() {
  if (zustand === "vorbei") {
    if (key === " ") {
      neustart();
      return false;
    }
    return;
  }
  if (key === "ArrowLeft" && passt(stein.form, stein.x - 1, stein.y)) stein.x--;
  if (key === "ArrowRight" && passt(stein.form, stein.x + 1, stein.y)) stein.x++;
  if (key === "ArrowUp") drehen();
  if (key === " ") {
    stein.y = landeplatz();
    landen();
  }
  if (key.startsWith("Arrow") || key === " ") return false;
}

function zeichneAlles() {
  background(30, 32, 50);
  noStroke();
  fill(18, 20, 36);
  rect(0, 0, SPALTEN * Z, ZEILEN * Z);

  // feine Punkte als Raster
  fill(40, 44, 70);
  for (let z = 1; z < ZEILEN; z++) {
    for (let s = 1; s < SPALTEN; s++) circle(s * Z, z * Z, 2);
  }

  for (let z = 0; z < ZEILEN; z++) {
    for (let s = 0; s < SPALTEN; s++) {
      if (feld[z][s] !== 0) zeichneBlock(s * Z, z * Z, Z, FARBEN[feld[z][s]]);
    }
  }

  if (zustand === "laeuft") {
    // Schattenstein: nur ein Umriss
    const f = FARBEN[stein.farbe];
    const farbe = color(red(f), green(f), blue(f), 110); // neue, blasse Farbe
    const ly = landeplatz();
    for (let z = 0; z < stein.form.length; z++) {
      for (let s = 0; s < stein.form[z].length; s++) {
        if (stein.form[z][s] === 1) {
          noFill();
          stroke(farbe);
          strokeWeight(2);
          rect((stein.x + s) * Z + 3, (ly + z) * Z + 3, Z - 6, Z - 6, 5);
        }
      }
    }
    zeichneForm(stein.form, stein.x * Z, stein.y * Z, Z, FARBEN[stein.farbe]);
  }

  // Anzeigen rechts
  noStroke();
  fill(255);
  textSize(15);
  text("Nächster", 260, 30);
  zeichneForm(naechster.form, 262, 45, 20, FARBEN[naechster.farbe]);
  fill(255); // zeichneBlock hat die Füllfarbe verändert
  text("Punkte", 260, 140);
  text("Reihen", 260, 200);
  text("Stufe", 260, 260);
  textSize(24);
  text(punkte, 260, 168);
  text(reihen, 260, 228);
  text(stufe, 260, 288);
  textSize(12);
  fill(170);
  text("← → schieben\n↑ drehen\n↓ schneller\nLeertaste fallen lassen", 260, 400);

  if (zustand === "vorbei") {
    fill(0, 0, 0, 180);
    rect(10, 180, SPALTEN * Z - 20, 110, 10);
    fill(255);
    textAlign(CENTER, CENTER);
    textSize(24);
    text("Spiel vorbei", SPALTEN * Z / 2, 215);
    textSize(14);
    text("Leertaste = Neustart", SPALTEN * Z / 2, 255);
    textAlign(LEFT, BASELINE);
  }
}

function zeichneForm(form, x, y, g, farbe) {
  for (let z = 0; z < form.length; z++) {
    for (let s = 0; s < form[z].length; s++) {
      if (form[z][s] === 1) zeichneBlock(x + s * g, y + z * g, g, farbe);
    }
  }
}

function zeichneBlock(x, y, g, farbe) {
  noStroke();
  fill(farbe);
  rect(x + 1, y + 1, g - 2, g - 2, g / 4);
  fill(255, 255, 255, 70);
  rect(x + g * 0.2, y + g * 0.18, g * 0.6, g * 0.2, g / 10);
}
```

Für den Schattenstein bauen wir aus Rot, Grün und Blau der Steinfarbe eine **neue** Farbe mit Deckkraft 110. Bequemer wäre `FARBEN[…].setAlpha(110)`, doch das verändert die Farbe im Array selbst. Danach wäre auch der echte Stein blass, und mit ihm alle Kästchen dieser Farbe im Stapel. Vorsicht: Auch `color(FARBEN[…])` liefert in p5.js 2 keine Kopie, sondern dasselbe Farbobjekt. Das ist wieder der Unterschied zwischen Kopie und Verweis, den Modul 19 genauer erklärt.

## Übung

1. Füge eine Pause ein: Die Taste **P** hält das Spiel an und setzt es wieder fort. Tipp: ein weiterer Zustand `"pause"`.
2. Halten statt Tippen: Hältst du Pfeil links oder rechts gedrückt, soll der Stein nach einer kurzen Verzögerung von selbst weiterwandern. Tipp: `keyIsDown` in `draw` und eine Zeitmessung wie beim Fallen.
3. Gerechter Zufall: Lege alle sieben Formen in einen „Beutel“, mische ihn mit `shuffle` und ziehe der Reihe nach. Erst wenn der Beutel leer ist, wird neu gemischt. So muss niemand ewig auf das I warten.
4. Bonus: Lass gelöschte Reihen kurz aufblitzen, bevor sie verschwinden. Tipp: Merke dir die vollen Reihen und eine Startzeit und lösche sie erst nach 200 Millisekunden. In dieser Zeit fällt kein neuer Stein.

```python
%%p5 400 480
// Kopiere das fertige Spiel hierher und erweitere es.
function setup() {
  createCanvas(400, 480);
}

function draw() {
  background(30, 32, 50);
}
```
