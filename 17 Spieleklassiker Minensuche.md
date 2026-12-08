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

# 17 Spieleklassiker: Minensuche

Unter einer Wiese aus Kästchen liegen Minen versteckt. Klickst du ein Kästchen an, deckst du es auf. Liegt dort eine Mine, ist das Spiel verloren. Sonst zeigt eine Zahl, wie viele Minen in den acht Nachbarkästchen liegen. Aus diesen Zahlen schließt du, wo es sicher ist und wo du eine Fahne setzen musst. Das Prinzip stammt aus den 1980er-Jahren und war später auf fast jedem Büro-Computer vorinstalliert. Es ist ein reines Denkspiel: Wer klug schließt, muss selten raten.

## Lernziele

- Du speicherst ein Spielfeld in einem zweidimensionalen Array.
- Du verteilst eine feste Anzahl Minen zufällig, ohne Doppelte.
- Du zählst die Nachbarn eines Kästchens mit zwei verschachtelten Schleifen.
- Du deckst leere Bereiche mit einer rekursiven Flutfüllung auf.
- Du unterscheidest linke und rechte Maustaste.

```python
%load_ext p5magic
```

## Das Spielprinzip

Ein **Klick** deckt ein Kästchen auf, ein **Rechtsklick** (oder **Umschalt + Klick**) setzt eine Fahne. Die Teile:

1. **Das Spielfeld** als zweidimensionales Array.
2. **Minen verteilen**: genau 20 Stück, zufällig.
3. **Nachbarn zählen**: die Zahlen in den Kästchen.
4. **Aufdecken mit Flutfüllung**: leere Bereiche öffnen sich von selbst.
5. **Fahnen**: mit der rechten Maustaste.
6. **Alles zusammen**: sicherer erster Klick, Sieg, Niederlage, Zeit und Neustart.

## Teil 1: Das Spielfeld

Das Feld hat 12 × 12 Kästchen zu je 30 Pixeln. Oben lassen wir 40 Pixel frei für eine Anzeigeleiste. Jedes Kästchen ist ein Objekt mit vier Eigenschaften:

| Eigenschaft | Bedeutung |
|---|---|
| `mine` | liegt hier eine Mine? |
| `offen` | ist das Kästchen aufgedeckt? |
| `fahne` | steht hier eine Fahne? |
| `nachbarn` | wie viele Minen liegen rundherum? |

Alle Kästchen speichern wir in einem **zweidimensionalen Array**: `feld` ist ein Array von Spalten, und jede Spalte ist ein Array von Kästchen. `feld[3][5]` ist das Kästchen in Spalte 3, Zeile 5. Zum Anlegen brauchen wir zwei verschachtelte Schleifen.

Mit der Maus rechnen wir wie in Modul 13 von Pixeln in Kästchen um. Dabei ziehen wir die Leiste oben ab. Ein Klick öffnet ein Kästchen oder schließt es wieder:

```python
%%p5 360 400
const SPALTEN = 12;
const ZEILEN = 12;
const Z = 30;     // Kästchengröße in Pixeln
const OBEN = 40;  // Höhe der Anzeigeleiste

let feld = [];

function setup() {
  createCanvas(360, 400);
  for (let s = 0; s < SPALTEN; s++) {
    feld[s] = [];
    for (let z = 0; z < ZEILEN; z++) {
      feld[s][z] = { mine: false, offen: false, fahne: false, nachbarn: 0 };
    }
  }
}

function innerhalb(s, z) {
  return s >= 0 && s < SPALTEN && z >= 0 && z < ZEILEN;
}

function draw() {
  background(40);
  const ms = floor(mouseX / Z);
  const mz = floor((mouseY - OBEN) / Z);

  for (let s = 0; s < SPALTEN; s++) {
    for (let z = 0; z < ZEILEN; z++) {
      zeichneZelle(s, z, s === ms && z === mz);
    }
  }

  noStroke();
  fill(255);
  textSize(16);
  textAlign(LEFT, CENTER);
  if (innerhalb(ms, mz)) {
    text("feld[" + ms + "][" + mz + "]", 10, OBEN / 2);
  } else {
    text("außerhalb des Feldes", 10, OBEN / 2);
  }
}

function zeichneZelle(s, z, unterMaus) {
  const x = s * Z;
  const y = OBEN + z * Z;
  const zelle = feld[s][z];
  if (zelle.offen) {
    stroke(200, 185, 145);
    fill(230, 215, 175);
    rect(x, y, Z, Z);
  } else {
    noStroke();
    fill(unterMaus ? color(115, 195, 115) : color(80, 160, 90));
    rect(x + 1, y + 1, Z - 2, Z - 2, 5);
    fill(255, 255, 255, 50); // Glanzstreifen
    rect(x + 5, y + 4, Z - 10, 4, 2);
  }
}

function mousePressed() {
  const s = floor(mouseX / Z);
  const z = floor((mouseY - OBEN) / Z);
  if (innerhalb(s, z)) {
    feld[s][z].offen = !feld[s][z].offen;
  }
}
```

Die Funktion `innerhalb` wird uns oft helfen. Sie schützt vor Zugriffen wie `feld[12][3]`. Dieses Element gibt es nicht, und der Versuch, darauf `.offen` zu lesen, wäre ein Fehler.

## Teil 2: Minen verteilen

Wir wollen **genau** 20 Minen. Mit `random() < 0.14` für jedes Kästchen kämen mal 15, mal 25 heraus. Deshalb ziehen wir so lange zufällige Kästchen, bis 20 Minen liegen. Liegt auf einem gezogenen Kästchen schon eine Mine, zählt der Versuch nicht, und wir ziehen neu. Dafür passt eine `while`-Schleife: Sie läuft, solange die Bedingung stimmt, egal wie viele Versuche es braucht.

Hier sind alle Kästchen offen, damit du die Minen siehst. Ein Klick verteilt sie neu, und die Anzeige zählt nach:

```python
%%p5 360 400
const SPALTEN = 12;
const ZEILEN = 12;
const Z = 30;
const OBEN = 40;
const MINEN = 20;

let feld = [];

function setup() {
  createCanvas(360, 400);
  minenVerteilen();
}

function leeresFeld() {
  feld = [];
  for (let s = 0; s < SPALTEN; s++) {
    feld[s] = [];
    for (let z = 0; z < ZEILEN; z++) {
      feld[s][z] = { mine: false, offen: true, fahne: false, nachbarn: 0 };
    }
  }
}

function minenVerteilen() {
  leeresFeld();
  let gelegt = 0;
  while (gelegt < MINEN) {
    const s = floor(random(SPALTEN));
    const z = floor(random(ZEILEN));
    if (!feld[s][z].mine) {
      feld[s][z].mine = true;
      gelegt++;
    }
  }
}

function draw() {
  background(40);
  let gezaehlt = 0;
  for (let s = 0; s < SPALTEN; s++) {
    for (let z = 0; z < ZEILEN; z++) {
      zeichneZelle(s, z);
      if (feld[s][z].mine) gezaehlt++;
    }
  }
  noStroke();
  fill(255);
  textSize(16);
  textAlign(LEFT, CENTER);
  text("Minen gezählt: " + gezaehlt + "   (Klick = neu verteilen)", 10, OBEN / 2);
}

function zeichneZelle(s, z) {
  const x = s * Z;
  const y = OBEN + z * Z;
  stroke(200, 185, 145);
  fill(230, 215, 175);
  rect(x, y, Z, Z);
  if (feld[s][z].mine) zeichneMine(x + Z / 2, y + Z / 2);
}

function zeichneMine(x, y) {
  stroke(30);
  strokeWeight(2);
  for (let i = 0; i < 4; i++) {
    const w = i * PI / 4;
    line(x - cos(w) * 10, y - sin(w) * 10, x + cos(w) * 10, y + sin(w) * 10);
  }
  noStroke();
  fill(30);
  circle(x, y, 14);
  fill(255, 255, 255, 150);
  circle(x - 3, y - 3, 4);
  strokeWeight(1);
}

function mousePressed() {
  minenVerteilen();
}
```

Die Stacheln der Mine sind vier Linien durch die Mitte, jede um 45° (`PI / 4`) gegen die vorige gedreht. Die Punkte berechnen wir mit `cos` und `sin` wie in Lektion 11.

## Teil 3: Nachbarn zählen

Jedes Kästchen hat bis zu acht Nachbarn. Ihre Spalten liegen zwischen `s - 1` und `s + 1`, ihre Zeilen zwischen `z - 1` und `z + 1`. Zwei Schleifen über die Verschiebungen `ds` und `dz` von −1 bis 1 erreichen alle neun Kästchen dieses 3 × 3-Blocks. Am Rand fallen einige Nachbarn weg, und genau dafür brauchen wir wieder `innerhalb`.

Das Kästchen selbst liegt auch im Block (`ds = 0`, `dz = 0`). Das stört nicht: Ist es selbst eine Mine, zeigen wir ohnehin keine Zahl an.

Wir berechnen die Zahlen einmal nach dem Verteilen und speichern sie in `nachbarn`. So muss `draw` nicht in jedem Bild neu zählen. Jede Zahl bekommt eine eigene Farbe, damit man sie schneller erkennt. Fahre über das Feld, und der Rahmen zeigt den Block, der gezählt wurde:

```python
%%p5 360 400
const SPALTEN = 12;
const ZEILEN = 12;
const Z = 30;
const OBEN = 40;
const MINEN = 20;

let feld = [];
let FARBEN;

function setup() {
  createCanvas(360, 400);
  FARBEN = [null, color(40, 90, 200), color(30, 130, 60), color(200, 50, 50),
    color(110, 40, 160), color(150, 70, 20), color(20, 130, 140), color(40), color(110)];
  neuesFeld();
}

function innerhalb(s, z) {
  return s >= 0 && s < SPALTEN && z >= 0 && z < ZEILEN;
}

function neuesFeld() {
  feld = [];
  for (let s = 0; s < SPALTEN; s++) {
    feld[s] = [];
    for (let z = 0; z < ZEILEN; z++) {
      feld[s][z] = { mine: false, offen: true, fahne: false, nachbarn: 0 };
    }
  }
  let gelegt = 0;
  while (gelegt < MINEN) {
    const s = floor(random(SPALTEN));
    const z = floor(random(ZEILEN));
    if (!feld[s][z].mine) {
      feld[s][z].mine = true;
      gelegt++;
    }
  }
  for (let s = 0; s < SPALTEN; s++) {
    for (let z = 0; z < ZEILEN; z++) {
      feld[s][z].nachbarn = zaehleNachbarn(s, z);
    }
  }
}

function zaehleNachbarn(s, z) {
  let anzahl = 0;
  for (let ds = -1; ds <= 1; ds++) {
    for (let dz = -1; dz <= 1; dz++) {
      const ns = s + ds;
      const nz = z + dz;
      if (innerhalb(ns, nz) && feld[ns][nz].mine) anzahl++;
    }
  }
  return anzahl;
}

function draw() {
  background(40);
  for (let s = 0; s < SPALTEN; s++) {
    for (let z = 0; z < ZEILEN; z++) {
      zeichneZelle(s, z);
    }
  }

  // 3 × 3-Block unter der Maus
  const ms = floor(mouseX / Z);
  const mz = floor((mouseY - OBEN) / Z);
  if (innerhalb(ms, mz)) {
    noFill();
    stroke(255, 0, 150);
    strokeWeight(3);
    rect((ms - 1) * Z, OBEN + (mz - 1) * Z, 3 * Z, 3 * Z);
    strokeWeight(1);
  }

  noStroke();
  fill(255);
  textSize(16);
  textAlign(LEFT, CENTER);
  text("Klick = neues Feld", 10, OBEN / 2);
}

function zeichneZelle(s, z) {
  const x = s * Z;
  const y = OBEN + z * Z;
  const zelle = feld[s][z];
  stroke(200, 185, 145);
  fill(230, 215, 175);
  rect(x, y, Z, Z);
  if (zelle.mine) {
    zeichneMine(x + Z / 2, y + Z / 2);
  } else if (zelle.nachbarn > 0) {
    noStroke();
    fill(FARBEN[zelle.nachbarn]);
    textSize(18);
    textStyle(BOLD);
    textAlign(CENTER, CENTER);
    text(zelle.nachbarn, x + Z / 2, y + Z / 2 + 1);
    textStyle(NORMAL);
  }
}

function zeichneMine(x, y) {
  stroke(30);
  strokeWeight(2);
  for (let i = 0; i < 4; i++) {
    const w = i * PI / 4;
    line(x - cos(w) * 10, y - sin(w) * 10, x + cos(w) * 10, y + sin(w) * 10);
  }
  noStroke();
  fill(30);
  circle(x, y, 14);
  fill(255, 255, 255, 150);
  circle(x - 3, y - 3, 4);
  strokeWeight(1);
}

function mousePressed() {
  neuesFeld();
}
```

Die Farben stehen in einem Array, dessen Platz 0 leer bleibt (`null`). So passt der Index direkt zur Zahl: `FARBEN[3]` ist die Farbe für die 3. Die Farben legen wir erst in `setup` an, weil `color` vorher noch nicht verfügbar ist.

## Teil 4: Aufdecken mit Flutfüllung

Jetzt sind die Kästchen zugedeckt. Klickst du auf ein Kästchen mit einer Zahl, öffnet sich nur dieses eine. Klickst du auf ein Kästchen mit der Zahl 0, kann rundherum keine Mine liegen. Also dürfen wir alle acht Nachbarn gefahrlos aufdecken. Ist einer davon wieder eine 0, decken wir auch dessen Nachbarn auf, und so weiter. Der leere Bereich läuft aus wie Wasser, daher der Name **Flutfüllung**.

Am einfachsten schreibt man das **rekursiv**, wie die Bäume in Lektion 11. Die Funktion `aufdecken` ruft sich selbst auf:

```
aufdecken(s, z):
  außerhalb, schon offen oder Fahne?  → sofort aufhören
  Kästchen öffnen
  ist es eine 0?  → aufdecken für alle 8 Nachbarn
```

Warum endet das? Jeder Aufruf öffnet ein Kästchen, und ein offenes Kästchen beendet jeden späteren Aufruf sofort. Weil es nur 144 Kästchen gibt, ist irgendwann Schluss. Ohne die Prüfung auf `offen` würden sich zwei leere Nachbarn endlos gegenseitig aufrufen.

Klicke dich durch das Feld. Die Anzeige zählt, wie oft `aufdecken` beim letzten Klick aufgerufen wurde. Minen haben hier noch keine Folgen. Taste **N** erzeugt ein neues Feld:

```python
%%p5 360 400
const SPALTEN = 12;
const ZEILEN = 12;
const Z = 30;
const OBEN = 40;
const MINEN = 20;

let feld = [];
let FARBEN;
let aufrufe = 0;

function setup() {
  createCanvas(360, 400);
  FARBEN = [null, color(40, 90, 200), color(30, 130, 60), color(200, 50, 50),
    color(110, 40, 160), color(150, 70, 20), color(20, 130, 140), color(40), color(110)];
  neuesFeld();
}

function innerhalb(s, z) {
  return s >= 0 && s < SPALTEN && z >= 0 && z < ZEILEN;
}

function neuesFeld() {
  feld = [];
  for (let s = 0; s < SPALTEN; s++) {
    feld[s] = [];
    for (let z = 0; z < ZEILEN; z++) {
      feld[s][z] = { mine: false, offen: false, fahne: false, nachbarn: 0 };
    }
  }
  let gelegt = 0;
  while (gelegt < MINEN) {
    const s = floor(random(SPALTEN));
    const z = floor(random(ZEILEN));
    if (!feld[s][z].mine) {
      feld[s][z].mine = true;
      gelegt++;
    }
  }
  for (let s = 0; s < SPALTEN; s++) {
    for (let z = 0; z < ZEILEN; z++) {
      feld[s][z].nachbarn = zaehleNachbarn(s, z);
    }
  }
}

function zaehleNachbarn(s, z) {
  let anzahl = 0;
  for (let ds = -1; ds <= 1; ds++) {
    for (let dz = -1; dz <= 1; dz++) {
      if (innerhalb(s + ds, z + dz) && feld[s + ds][z + dz].mine) anzahl++;
    }
  }
  return anzahl;
}

function aufdecken(s, z) {
  if (!innerhalb(s, z)) return;
  const zelle = feld[s][z];
  if (zelle.offen || zelle.fahne) return;
  zelle.offen = true;
  aufrufe++;
  if (zelle.nachbarn === 0 && !zelle.mine) {
    for (let ds = -1; ds <= 1; ds++) {
      for (let dz = -1; dz <= 1; dz++) {
        aufdecken(s + ds, z + dz); // die Funktion ruft sich selbst auf
      }
    }
  }
}

function mousePressed() {
  const s = floor(mouseX / Z);
  const z = floor((mouseY - OBEN) / Z);
  if (innerhalb(s, z)) {
    aufrufe = 0;
    aufdecken(s, z);
  }
}

function keyPressed() {
  if (key === "n") neuesFeld();
}

function draw() {
  background(40);
  for (let s = 0; s < SPALTEN; s++) {
    for (let z = 0; z < ZEILEN; z++) {
      zeichneZelle(s, z);
    }
  }
  noStroke();
  fill(255);
  textSize(16);
  textAlign(LEFT, CENTER);
  text("Kästchen beim letzten Klick geöffnet: " + aufrufe, 10, OBEN / 2);
}

function zeichneZelle(s, z) {
  const x = s * Z;
  const y = OBEN + z * Z;
  const zelle = feld[s][z];
  if (!zelle.offen) {
    noStroke();
    fill(80, 160, 90);
    rect(x + 1, y + 1, Z - 2, Z - 2, 5);
    fill(255, 255, 255, 50);
    rect(x + 5, y + 4, Z - 10, 4, 2);
    return;
  }
  stroke(200, 185, 145);
  fill(230, 215, 175);
  rect(x, y, Z, Z);
  if (zelle.mine) {
    zeichneMine(x + Z / 2, y + Z / 2);
  } else if (zelle.nachbarn > 0) {
    noStroke();
    fill(FARBEN[zelle.nachbarn]);
    textSize(18);
    textStyle(BOLD);
    textAlign(CENTER, CENTER);
    text(zelle.nachbarn, x + Z / 2, y + Z / 2 + 1);
    textStyle(NORMAL);
  }
}

function zeichneMine(x, y) {
  stroke(30);
  strokeWeight(2);
  for (let i = 0; i < 4; i++) {
    const w = i * PI / 4;
    line(x - cos(w) * 10, y - sin(w) * 10, x + cos(w) * 10, y + sin(w) * 10);
  }
  noStroke();
  fill(30);
  circle(x, y, 14);
  fill(255, 255, 255, 150);
  circle(x - 3, y - 3, 4);
  strokeWeight(1);
}
```

Ein Kästchen mit Zahl wird geöffnet, ruft aber keine Nachbarn auf. Deshalb hat jeder aufgedeckte leere Bereich einen Rand aus Zahlen.

## Teil 5: Fahnen

Wo du sicher eine Mine vermutest, setzt du eine Fahne. Ein Kästchen mit Fahne lässt sich nicht aus Versehen aufdecken, denn `aufdecken` hört dort sofort auf.

In p5.js 2 ist `mouseButton` ein Objekt mit drei Wahrheitswerten: `mouseButton.left`, `mouseButton.right` und `mouseButton.center`. Ein Rechtsklick öffnet im Browser aber normalerweise ein Kontextmenü. Das schalten wir für die Leinwand ab:

<!-- #region -->
```javascript
const leinwand = createCanvas(360, 400);
leinwand.elt.addEventListener("contextmenu", (e) => e.preventDefault());
```
<!-- #endregion -->

`leinwand.elt` ist das HTML-Element der Leinwand. `preventDefault()` verhindert, was der Browser sonst tun würde, hier das Menü. Für Laptops ohne rechte Taste zählt auch **Umschalt + Klick** als Fahne: `keyIsDown(SHIFT)`.

Die Anzeige oben rechnet aus, wie viele Minen noch ohne Fahne sind. Sie kann auch negativ werden, wenn du zu viele Fahnen setzt:

```python
%%p5 360 400
const SPALTEN = 12;
const ZEILEN = 12;
const Z = 30;
const OBEN = 40;
const MINEN = 20;

let feld = [];
let FARBEN;

function setup() {
  const leinwand = createCanvas(360, 400);
  leinwand.elt.addEventListener("contextmenu", (e) => e.preventDefault());
  FARBEN = [null, color(40, 90, 200), color(30, 130, 60), color(200, 50, 50),
    color(110, 40, 160), color(150, 70, 20), color(20, 130, 140), color(40), color(110)];
  neuesFeld();
}

function innerhalb(s, z) {
  return s >= 0 && s < SPALTEN && z >= 0 && z < ZEILEN;
}

function neuesFeld() {
  feld = [];
  for (let s = 0; s < SPALTEN; s++) {
    feld[s] = [];
    for (let z = 0; z < ZEILEN; z++) {
      feld[s][z] = { mine: false, offen: false, fahne: false, nachbarn: 0 };
    }
  }
  let gelegt = 0;
  while (gelegt < MINEN) {
    const s = floor(random(SPALTEN));
    const z = floor(random(ZEILEN));
    if (!feld[s][z].mine) {
      feld[s][z].mine = true;
      gelegt++;
    }
  }
  for (let s = 0; s < SPALTEN; s++) {
    for (let z = 0; z < ZEILEN; z++) {
      feld[s][z].nachbarn = zaehleNachbarn(s, z);
    }
  }
}

function zaehleNachbarn(s, z) {
  let anzahl = 0;
  for (let ds = -1; ds <= 1; ds++) {
    for (let dz = -1; dz <= 1; dz++) {
      if (innerhalb(s + ds, z + dz) && feld[s + ds][z + dz].mine) anzahl++;
    }
  }
  return anzahl;
}

function aufdecken(s, z) {
  if (!innerhalb(s, z)) return;
  const zelle = feld[s][z];
  if (zelle.offen || zelle.fahne) return;
  zelle.offen = true;
  if (zelle.nachbarn === 0 && !zelle.mine) {
    for (let ds = -1; ds <= 1; ds++) {
      for (let dz = -1; dz <= 1; dz++) {
        aufdecken(s + ds, z + dz);
      }
    }
  }
}

function zaehleFahnen() {
  let anzahl = 0;
  for (const spalte of feld) {
    for (const zelle of spalte) {
      if (zelle.fahne) anzahl++;
    }
  }
  return anzahl;
}

function mousePressed() {
  const s = floor(mouseX / Z);
  const z = floor((mouseY - OBEN) / Z);
  if (!innerhalb(s, z)) return;
  const zelle = feld[s][z];
  if (mouseButton.right || keyIsDown(SHIFT)) {
    if (!zelle.offen) zelle.fahne = !zelle.fahne;
  } else {
    aufdecken(s, z);
  }
}

function keyPressed() {
  if (key === "n") neuesFeld();
}

function draw() {
  background(40);
  for (let s = 0; s < SPALTEN; s++) {
    for (let z = 0; z < ZEILEN; z++) {
      zeichneZelle(s, z);
    }
  }
  noStroke();
  fill(255);
  textSize(16);
  textAlign(LEFT, CENTER);
  text("Minen übrig: " + (MINEN - zaehleFahnen()), 10, OBEN / 2);
  textAlign(RIGHT, CENTER);
  text("Rechtsklick = Fahne", width - 10, OBEN / 2);
}

function zeichneZelle(s, z) {
  const x = s * Z;
  const y = OBEN + z * Z;
  const zelle = feld[s][z];
  if (!zelle.offen) {
    noStroke();
    fill(80, 160, 90);
    rect(x + 1, y + 1, Z - 2, Z - 2, 5);
    fill(255, 255, 255, 50);
    rect(x + 5, y + 4, Z - 10, 4, 2);
    if (zelle.fahne) zeichneFahne(x, y);
    return;
  }
  stroke(200, 185, 145);
  fill(230, 215, 175);
  rect(x, y, Z, Z);
  if (zelle.mine) {
    zeichneMine(x + Z / 2, y + Z / 2);
  } else if (zelle.nachbarn > 0) {
    noStroke();
    fill(FARBEN[zelle.nachbarn]);
    textSize(18);
    textStyle(BOLD);
    textAlign(CENTER, CENTER);
    text(zelle.nachbarn, x + Z / 2, y + Z / 2 + 1);
    textStyle(NORMAL);
  }
}

function zeichneFahne(x, y) {
  stroke(50);
  strokeWeight(2);
  line(x + 11, y + 7, x + 11, y + 24); // Stange
  line(x + 7, y + 24, x + 19, y + 24); // Fuß
  noStroke();
  fill(230, 50, 50);
  triangle(x + 12, y + 7, x + 23, y + 11, x + 12, y + 16);
  strokeWeight(1);
}

function zeichneMine(x, y) {
  stroke(30);
  strokeWeight(2);
  for (let i = 0; i < 4; i++) {
    const w = i * PI / 4;
    line(x - cos(w) * 10, y - sin(w) * 10, x + cos(w) * 10, y + sin(w) * 10);
  }
  noStroke();
  fill(30);
  circle(x, y, 14);
  fill(255, 255, 255, 150);
  circle(x - 3, y - 3, 4);
  strokeWeight(1);
}
```

`zaehleFahnen` läuft mit zwei `for … of`-Schleifen durch das Feld. Die äußere liefert die Spalten, die innere die Kästchen darin. Brauchen wir die Nummern `s` und `z` nicht, ist das kürzer als zwei Zählschleifen.

## Teil 6: Alles zusammen

Für das fertige Spiel fehlen noch vier Dinge. Unter dem Feld kommt außerdem eine Zeile mit Hinweisen dazu, deshalb ist die Leinwand 30 Pixel höher:

- **Ein sicherer erster Klick.** Es wäre unfair, gleich beim ersten Klick zu verlieren. Deshalb verteilen wir die Minen erst **nach** dem ersten Klick. Das angeklickte Kästchen und seine Nachbarn bleiben dabei frei. So ist das erste Kästchen eine 0, und es öffnet sich gleich ein ganzer Bereich.
- **Niederlage.** Wird eine Mine aufgedeckt, zeigen wir alle Minen. Die getroffene liegt auf rotem Grund, und falsch gesetzte Fahnen werden durchgestrichen.
- **Sieg.** Sind alle Kästchen ohne Mine offen, ist das Spiel gewonnen. Fahnen sind dafür nicht nötig. Zur Belohnung setzt das Spiel sie automatisch.
- **Zeit.** Sie läuft ab dem ersten Klick. Wir merken uns dazu `millis()` beim Start und bei Spielende.

| Zustand | Bedeutung | Klick bewirkt |
|---|---|---|
| `"bereit"` | noch keine Minen verteilt | Minen verteilen, aufdecken |
| `"laeuft"` | das eigentliche Spiel | aufdecken oder Fahne |
| `"verloren"`, `"gewonnen"` | Spiel vorbei | neues Spiel |

```python
%%p5 360 430
const SPALTEN = 12;
const ZEILEN = 12;
const Z = 30;
const OBEN = 40;
const MINEN = 20;

let feld, zustand, startZeit, endZeit, getroffen;
let FARBEN;

function setup() {
  const leinwand = createCanvas(360, 430);
  leinwand.elt.addEventListener("contextmenu", (e) => e.preventDefault());
  FARBEN = [null, color(40, 90, 200), color(30, 130, 60), color(200, 50, 50),
    color(110, 40, 160), color(150, 70, 20), color(20, 130, 140), color(40), color(110)];
  neustart();
}

function neustart() {
  feld = [];
  for (let s = 0; s < SPALTEN; s++) {
    feld[s] = [];
    for (let z = 0; z < ZEILEN; z++) {
      feld[s][z] = { mine: false, offen: false, fahne: false, nachbarn: 0 };
    }
  }
  zustand = "bereit";
  getroffen = null;
}

function innerhalb(s, z) {
  return s >= 0 && s < SPALTEN && z >= 0 && z < ZEILEN;
}

// Minen verteilen, aber nicht auf (freiS, freiZ) und seine Nachbarn
function minenVerteilen(freiS, freiZ) {
  let gelegt = 0;
  while (gelegt < MINEN) {
    const s = floor(random(SPALTEN));
    const z = floor(random(ZEILEN));
    const nahe = abs(s - freiS) <= 1 && abs(z - freiZ) <= 1;
    if (!feld[s][z].mine && !nahe) {
      feld[s][z].mine = true;
      gelegt++;
    }
  }
  for (let s = 0; s < SPALTEN; s++) {
    for (let z = 0; z < ZEILEN; z++) {
      feld[s][z].nachbarn = zaehleNachbarn(s, z);
    }
  }
}

function zaehleNachbarn(s, z) {
  let anzahl = 0;
  for (let ds = -1; ds <= 1; ds++) {
    for (let dz = -1; dz <= 1; dz++) {
      if (innerhalb(s + ds, z + dz) && feld[s + ds][z + dz].mine) anzahl++;
    }
  }
  return anzahl;
}

function aufdecken(s, z) {
  if (!innerhalb(s, z)) return;
  const zelle = feld[s][z];
  if (zelle.offen || zelle.fahne) return;
  zelle.offen = true;
  if (zelle.mine) {
    getroffen = zelle;
    spielEnde("verloren");
    return;
  }
  if (zelle.nachbarn === 0) {
    for (let ds = -1; ds <= 1; ds++) {
      for (let dz = -1; dz <= 1; dz++) {
        aufdecken(s + ds, z + dz);
      }
    }
  }
}

function zaehle(bedingung) {
  let anzahl = 0;
  for (const spalte of feld) {
    for (const zelle of spalte) {
      if (bedingung(zelle)) anzahl++;
    }
  }
  return anzahl;
}

function spielEnde(ergebnis) {
  zustand = ergebnis;
  endZeit = millis();
  for (const spalte of feld) {
    for (const zelle of spalte) {
      if (ergebnis === "gewonnen" && zelle.mine) zelle.fahne = true;
      if (ergebnis === "verloren" && zelle.mine && !zelle.fahne) zelle.offen = true;
    }
  }
}

function mousePressed() {
  if (zustand === "verloren" || zustand === "gewonnen") {
    neustart();
    return;
  }
  const s = floor(mouseX / Z);
  const z = floor((mouseY - OBEN) / Z);
  if (!innerhalb(s, z)) return;
  const zelle = feld[s][z];

  if (mouseButton.right || keyIsDown(SHIFT)) {
    if (!zelle.offen && zustand === "laeuft") zelle.fahne = !zelle.fahne;
    return;
  }

  if (zustand === "bereit") {
    minenVerteilen(s, z);
    zustand = "laeuft";
    startZeit = millis();
  }
  aufdecken(s, z);

  const offen = zaehle((k) => k.offen);
  if (zustand === "laeuft" && offen === SPALTEN * ZEILEN - MINEN) {
    spielEnde("gewonnen");
  }
}

function keyPressed() {
  if (key === "n") neustart();
}

function draw() {
  background(40);
  for (let s = 0; s < SPALTEN; s++) {
    for (let z = 0; z < ZEILEN; z++) {
      zeichneZelle(s, z);
    }
  }
  zeichneLeiste();
}

function zeichneLeiste() {
  let sekunden = 0;
  if (zustand === "laeuft") sekunden = floor((millis() - startZeit) / 1000);
  if (zustand === "verloren" || zustand === "gewonnen") {
    sekunden = floor((endZeit - startZeit) / 1000);
  }

  noStroke();
  fill(255);
  textSize(16);
  textAlign(LEFT, CENTER);
  text("Minen: " + (MINEN - zaehle((k) => k.fahne)), 10, OBEN / 2);
  textAlign(RIGHT, CENTER);
  text("Zeit: " + sekunden, width - 10, OBEN / 2);

  textAlign(CENTER, CENTER);
  if (zustand === "bereit") text("Klick ins Feld", width / 2, OBEN / 2);
  if (zustand === "gewonnen") {
    fill(120, 230, 120);
    text("Gewonnen!", width / 2, OBEN / 2);
  }
  if (zustand === "verloren") {
    fill(255, 120, 120);
    text("Bumm!", width / 2, OBEN / 2);
  }
  // Hinweiszeile unter dem Feld
  fill(170);
  textSize(13);
  if (zustand === "gewonnen" || zustand === "verloren") {
    text("Klick = neues Spiel", width / 2, height - 15);
  } else {
    text("Klick = aufdecken · Rechtsklick = Fahne · N = neu", width / 2, height - 15);
  }
}

function zeichneZelle(s, z) {
  const x = s * Z;
  const y = OBEN + z * Z;
  const zelle = feld[s][z];
  if (!zelle.offen) {
    noStroke();
    const unterMaus = zustand !== "verloren" && zustand !== "gewonnen" &&
      floor(mouseX / Z) === s && floor((mouseY - OBEN) / Z) === z;
    fill(unterMaus ? color(115, 195, 115) : color(80, 160, 90));
    rect(x + 1, y + 1, Z - 2, Z - 2, 5);
    fill(255, 255, 255, 50);
    rect(x + 5, y + 4, Z - 10, 4, 2);
    if (zelle.fahne) {
      zeichneFahne(x, y);
      // falsche Fahne nach der Niederlage durchstreichen
      if (zustand === "verloren" && !zelle.mine) {
        stroke(200, 0, 0);
        strokeWeight(3);
        line(x + 5, y + 5, x + Z - 5, y + Z - 5);
        line(x + Z - 5, y + 5, x + 5, y + Z - 5);
        strokeWeight(1);
      }
    }
    return;
  }
  stroke(200, 185, 145);
  fill(zelle === getroffen ? color(230, 60, 60) : color(230, 215, 175));
  rect(x, y, Z, Z);
  if (zelle.mine) {
    zeichneMine(x + Z / 2, y + Z / 2);
  } else if (zelle.nachbarn > 0) {
    noStroke();
    fill(FARBEN[zelle.nachbarn]);
    textSize(18);
    textStyle(BOLD);
    textAlign(CENTER, CENTER);
    text(zelle.nachbarn, x + Z / 2, y + Z / 2 + 1);
    textStyle(NORMAL);
  }
}

function zeichneFahne(x, y) {
  stroke(50);
  strokeWeight(2);
  line(x + 11, y + 7, x + 11, y + 24);
  line(x + 7, y + 24, x + 19, y + 24);
  noStroke();
  fill(230, 50, 50);
  triangle(x + 12, y + 7, x + 23, y + 11, x + 12, y + 16);
  strokeWeight(1);
}

function zeichneMine(x, y) {
  stroke(30);
  strokeWeight(2);
  for (let i = 0; i < 4; i++) {
    const w = i * PI / 4;
    line(x - cos(w) * 10, y - sin(w) * 10, x + cos(w) * 10, y + sin(w) * 10);
  }
  noStroke();
  fill(30);
  circle(x, y, 14);
  fill(255, 255, 255, 150);
  circle(x - 3, y - 3, 4);
  strokeWeight(1);
}
```

Die Funktion `zaehle` bekommt eine **Funktion als Argument**: `zaehle((k) => k.fahne)` zählt die Fahnen, `zaehle((k) => k.offen)` die offenen Kästchen. So brauchen wir nur eine Zählfunktion statt zwei fast gleicher.

## Übung

1. Baue drei Schwierigkeitsstufen ein: Die Tasten **1**, **2** und **3** starten ein Spiel mit 10, 20 oder 35 Minen.
2. Mache das Feld größer, zum Beispiel 20 × 14 Kästchen. Was musst du außer `SPALTEN` und `ZEILEN` noch anpassen?
3. Merke dir die beste Zeit für einen Sieg und zeige sie in der Leiste an. Mit `storeItem` und `getItem` übersteht sie sogar das Neuladen der Seite. Dafür hat die leere Zelle unten schon `--speichern` in der ersten Zeile.
4. Bonus: Ein Doppelklick (`doubleClicked`) auf eine offene Zahl deckt alle Nachbarn ohne Fahne auf, wenn rundherum genau so viele Fahnen stehen, wie die Zahl angibt. Erfahrene Spielerinnen und Spieler sparen damit viele Klicks.

```python
%%p5 360 430 --speichern
// Kopiere das fertige Spiel hierher und erweitere es.
function setup() {
  createCanvas(360, 430);
}

function draw() {
  background(40);
}
```
