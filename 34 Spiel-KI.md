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

# 34 Spiel-KI

Kann ein Computer ein Spiel so spielen, dass er nie verliert? Bei kleinen Spielen ja. Er muss nur alle möglichen Spielverläufe durchdenken und den besten Zug wählen. Das Verfahren dafür heißt **Minimax**. Es steckt in Schachprogrammen genauso wie in Vier gewinnt. Wir bauen es am einfachsten Beispiel: Tic-Tac-Toe, Drei gewinnt auf einem 3×3-Feld.

## Lernziele

- Du speicherst einen Spielstand in einem Array und prüfst ihn auf Gewinner.
- Du schreibst einen Computergegner, der zufällig zieht.
- Du verstehst Minimax als rekursives Durchdenken aller Spielverläufe.
- Du bevorzugst schnelle Siege, indem du die Suchtiefe in die Bewertung einbeziehst.
- Du sparst mit Alpha-Beta-Beschneidung Rechenarbeit, ohne das Ergebnis zu ändern.

```python
%load_ext p5magic
```

## Teil 1: Das Spielfeld

Das Spielfeld hat 9 Felder. Wir speichern es als Array mit 9 Einträgen: `""` für leer, `"X"` oder `"O"`. Feld `i` liegt in Spalte `i % 3` und Zeile `floor(i / 3)`, wie bei den Labyrinthen in Modul 33.

Ein Klick setzt das Zeichen des Spielers, der am Zug ist. Danach ist der andere dran. Noch prüft niemand, ob jemand gewonnen hat.

```python
%%p5 360 400
const FELD = 120;
let brett = ["", "", "", "", "", "", "", "", ""];
let amZug = "X";

function setup() {
  createCanvas(360, 400);
}

function zeichenMalen(zeichen, s, z) {
  const x = s * FELD + FELD / 2;
  const y = z * FELD + FELD / 2;
  strokeWeight(8);
  noFill();
  if (zeichen === "X") {
    stroke(40, 90, 200);
    line(x - 35, y - 35, x + 35, y + 35);
    line(x + 35, y - 35, x - 35, y + 35);
  } else if (zeichen === "O") {
    stroke(220, 120, 0);
    circle(x, y, 75);
  }
}

function mousePressed() {
  const s = floor(mouseX / FELD);
  const z = floor(mouseY / FELD);
  if (s < 0 || s > 2 || z < 0 || z > 2) return;
  const i = s + z * 3;
  if (brett[i] === "") {
    brett[i] = amZug;
    amZug = amZug === "X" ? "O" : "X";
  }
}

function draw() {
  background(250);
  stroke(30);
  strokeWeight(4);
  for (let k = 1; k < 3; k++) {
    line(k * FELD, 10, k * FELD, 350);
    line(10, k * FELD, 350, k * FELD);
  }
  for (let i = 0; i < 9; i++) zeichenMalen(brett[i], i % 3, floor(i / 3));

  noStroke();
  fill(0);
  textSize(18);
  text("Am Zug: " + amZug, 10, 385);
}
```

## Teil 2: Wer hat gewonnen?

Gewinnen kann man auf 8 Linien: 3 Zeilen, 3 Spalten und 2 Diagonalen. Wir schreiben sie als Liste von Feldnummern auf. Für jede Linie prüfen wir, ob alle drei Felder dasselbe Zeichen tragen und nicht leer sind.

Die Funktion `gewinner` liefert `"X"`, `"O"`, `"unentschieden"` (alle Felder voll, keiner hat gewonnen) oder `null`, wenn das Spiel noch läuft. Diese Funktion brauchen wir später auch für die KI.

```python
%%p5 360 400
const FELD = 120;
const LINIEN = [
  [0, 1, 2], [3, 4, 5], [6, 7, 8],   // Zeilen
  [0, 3, 6], [1, 4, 7], [2, 5, 8],   // Spalten
  [0, 4, 8], [2, 4, 6],              // Diagonalen
];
let brett, amZug;

function gewinner(b) {
  for (const [a, c, d] of LINIEN) {
    if (b[a] !== "" && b[a] === b[c] && b[a] === b[d]) return b[a];
  }
  if (b.every((f) => f !== "")) return "unentschieden";
  return null;
}

function gewinnLinie(b) {
  return LINIEN.find(([a, c, d]) => b[a] !== "" && b[a] === b[c] && b[a] === b[d]);
}

function neuesSpiel() {
  brett = ["", "", "", "", "", "", "", "", ""];
  amZug = "X";
}

function setup() {
  createCanvas(360, 400);
  neuesSpiel();
}

function zeichenMalen(zeichen, s, z) {
  const x = s * FELD + FELD / 2;
  const y = z * FELD + FELD / 2;
  strokeWeight(8);
  noFill();
  if (zeichen === "X") {
    stroke(40, 90, 200);
    line(x - 35, y - 35, x + 35, y + 35);
    line(x + 35, y - 35, x - 35, y + 35);
  } else if (zeichen === "O") {
    stroke(220, 120, 0);
    circle(x, y, 75);
  }
}

function mousePressed() {
  if (gewinner(brett) !== null) {
    neuesSpiel();
    return;
  }
  const s = floor(mouseX / FELD);
  const z = floor(mouseY / FELD);
  if (s < 0 || s > 2 || z < 0 || z > 2) return;
  const i = s + z * 3;
  if (brett[i] === "") {
    brett[i] = amZug;
    amZug = amZug === "X" ? "O" : "X";
  }
}

function draw() {
  background(250);
  stroke(30);
  strokeWeight(4);
  for (let k = 1; k < 3; k++) {
    line(k * FELD, 10, k * FELD, 350);
    line(10, k * FELD, 350, k * FELD);
  }
  for (let i = 0; i < 9; i++) zeichenMalen(brett[i], i % 3, floor(i / 3));

  const linie = gewinnLinie(brett);
  if (linie) {
    const m = (i) => [(i % 3) * FELD + FELD / 2, floor(i / 3) * FELD + FELD / 2];
    const [x1, y1] = m(linie[0]);
    const [x2, y2] = m(linie[2]);
    stroke(220, 40, 40);
    strokeWeight(6);
    line(x1, y1, x2, y2);
  }

  noStroke();
  fill(0);
  textSize(18);
  const g = gewinner(brett);
  if (g === null) text("Am Zug: " + amZug, 10, 385);
  else if (g === "unentschieden") text("Unentschieden! Klick: neues Spiel", 10, 385);
  else text(g + " gewinnt! Klick: neues Spiel", 10, 385);
}
```

Drei Array-Methoden machen den Code kurz: `every` prüft, ob eine Bedingung für **alle** Einträge gilt. `find` liefert den **ersten** Eintrag, für den sie gilt, oder `undefined`. Und `for (const [a, c, d] of LINIEN)` packt jede Linie direkt in drei Variablen aus.

## Teil 3: Ein zufälliger Gegner

Der einfachste Computergegner sucht sich ein beliebiges freies Feld aus. Du spielst `X` und beginnst, der Computer antwortet als `O`. Damit sein Zug nicht im selben Augenblick erscheint, wartet er etwa eine halbe Sekunde. Dafür merken wir uns das Bild, in dem er ziehen darf.

```python
%%p5 360 400
const FELD = 120;
const LINIEN = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 3, 6], [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6]];
let brett, amZug, zugBild;

function gewinner(b) {
  for (const [a, c, d] of LINIEN) {
    if (b[a] !== "" && b[a] === b[c] && b[a] === b[d]) return b[a];
  }
  if (b.every((f) => f !== "")) return "unentschieden";
  return null;
}

function freieFelder(b) {
  const frei = [];
  for (let i = 0; i < 9; i++) if (b[i] === "") frei.push(i);
  return frei;
}

function neuesSpiel() {
  brett = ["", "", "", "", "", "", "", "", ""];
  amZug = "X";
}

function setup() {
  createCanvas(360, 400);
  neuesSpiel();
}

function zeichenMalen(zeichen, s, z) {
  const x = s * FELD + FELD / 2;
  const y = z * FELD + FELD / 2;
  strokeWeight(8);
  noFill();
  if (zeichen === "X") {
    stroke(40, 90, 200);
    line(x - 35, y - 35, x + 35, y + 35);
    line(x + 35, y - 35, x - 35, y + 35);
  } else if (zeichen === "O") {
    stroke(220, 120, 0);
    circle(x, y, 75);
  }
}

function mousePressed() {
  if (gewinner(brett) !== null) {
    neuesSpiel();
    return;
  }
  if (amZug !== "X") return;
  const s = floor(mouseX / FELD);
  const z = floor(mouseY / FELD);
  if (s < 0 || s > 2 || z < 0 || z > 2) return;
  const i = s + z * 3;
  if (brett[i] === "") {
    brett[i] = "X";
    amZug = "O";
    zugBild = frameCount + 30;
  }
}

function draw() {
  if (amZug === "O" && gewinner(brett) === null && frameCount >= zugBild) {
    brett[random(freieFelder(brett))] = "O";
    amZug = "X";
  }

  background(250);
  stroke(30);
  strokeWeight(4);
  for (let k = 1; k < 3; k++) {
    line(k * FELD, 10, k * FELD, 350);
    line(10, k * FELD, 350, k * FELD);
  }
  for (let i = 0; i < 9; i++) zeichenMalen(brett[i], i % 3, floor(i / 3));

  noStroke();
  fill(0);
  textSize(18);
  const g = gewinner(brett);
  if (g === null) text(amZug === "X" ? "Du bist dran (X)" : "Computer denkt …", 10, 385);
  else if (g === "unentschieden") text("Unentschieden! Klick: neues Spiel", 10, 385);
  else text((g === "X" ? "Du gewinnst" : "Computer gewinnt") + "! Klick: neues Spiel", 10, 385);
}
```

Gegen diesen Gegner gewinnt man fast immer. Er sieht nicht einmal, wenn er mit einem Zug gewinnen könnte.

## Teil 4: Minimax – alles durchdenken

Wie denkt ein perfekter Spieler? Er probiert in Gedanken jeden möglichen Zug aus. Für jeden überlegt er, was der Gegner darauf antworten würde, und zwar die für ihn selbst **schlechteste** Antwort, denn der Gegner spielt ja auch gut. Darauf überlegt er wieder seinen besten Zug, und so weiter bis zum Spielende.

Dazu bewerten wir jedes Spielende aus Sicht von `O` (dem Computer): **+1** für einen Sieg von `O`, **−1** für einen Sieg von `X`, **0** für ein Unentschieden. Dann gilt:

- Ist `O` am Zug, wählt er den Zug mit der **größten** Bewertung (Maximum).
- Ist `X` am Zug, wählt er den Zug mit der **kleinsten** Bewertung (Minimum).

Daher der Name Minimax. Als rekursive Funktion:

<!-- #region -->
```javascript
function minimax(b, spieler) {
  const g = gewinner(b);
  if (g === "O") return 1;
  if (g === "X") return -1;
  if (g === "unentschieden") return 0;

  const werte = [];
  for (const i of freieFelder(b)) {
    b[i] = spieler;                                  // Zug ausprobieren
    werte.push(minimax(b, spieler === "O" ? "X" : "O"));
    b[i] = "";                                       // Zug zurücknehmen
  }
  return spieler === "O" ? max(werte) : min(werte);
}
```
<!-- #endregion -->

Das Beispiel zeigt eine Stellung, in der `O` am Zug ist. In jedes freie Feld schreibt Minimax die Bewertung des Zuges dorthin. Klicke auf die Stellungen unten, um andere Beispiele zu sehen.

```python
%%p5 420 480
const FELD = 120;
const LINIEN = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 3, 6], [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6]];
const STELLUNGEN = [
  ["X", "", "", "", "O", "", "", "", "X"],
  ["X", "X", "", "", "O", "", "", "", ""],
  ["X", "O", "X", "", "", "", "", "", ""],
  ["O", "X", "", "", "X", "", "", "", ""],
];
let nr = 0;
let stellungen = 0;

function gewinner(b) {
  for (const [a, c, d] of LINIEN) {
    if (b[a] !== "" && b[a] === b[c] && b[a] === b[d]) return b[a];
  }
  if (b.every((f) => f !== "")) return "unentschieden";
  return null;
}

function freieFelder(b) {
  const frei = [];
  for (let i = 0; i < 9; i++) if (b[i] === "") frei.push(i);
  return frei;
}

function minimax(b, spieler) {
  stellungen++;
  const g = gewinner(b);
  if (g === "O") return 1;
  if (g === "X") return -1;
  if (g === "unentschieden") return 0;

  const werte = [];
  for (const i of freieFelder(b)) {
    b[i] = spieler;
    werte.push(minimax(b, spieler === "O" ? "X" : "O"));
    b[i] = "";
  }
  return spieler === "O" ? max(werte) : min(werte);
}

function setup() {
  createCanvas(420, 480);
  textAlign(CENTER, CENTER);
}

function mousePressed() {
  nr = (nr + 1) % STELLUNGEN.length;
}

function draw() {
  background(250);
  const b = [...STELLUNGEN[nr]];
  stellungen = 0;
  const bewertung = [];
  for (const i of freieFelder(b)) {
    b[i] = "O";
    bewertung[i] = minimax(b, "X");
    b[i] = "";
  }
  const bester = max(bewertung.filter((w) => w !== undefined));

  translate(30, 20);
  stroke(30);
  strokeWeight(4);
  for (let k = 1; k < 3; k++) {
    line(k * FELD, 0, k * FELD, 360);
    line(0, k * FELD, 360, k * FELD);
  }
  for (let i = 0; i < 9; i++) {
    const x = (i % 3) * FELD + FELD / 2;
    const y = floor(i / 3) * FELD + FELD / 2;
    noStroke();
    textSize(60);
    if (b[i] === "X") { fill(40, 90, 200); text("X", x, y); }
    if (b[i] === "O") { fill(220, 120, 0); text("O", x, y); }
    if (b[i] === "") {
      textSize(34);
      const w = bewertung[i];
      fill(w === bester ? color(30, 150, 60) : color(170));
      text((w > 0 ? "+" : "") + w, x, y);
    }
  }
  resetMatrix();
  fill(0);
  textSize(15);
  text("O ist am Zug. Grün: die besten Züge.", width / 2, 405);
  text(stellungen + " Stellungen durchgerechnet. Klick: andere Stellung", width / 2, 430);
}
```

In der ersten Stellung muss `O` an den Rand ziehen, eine Ecke würde verlieren. Das übersehen viele Menschen. Die zweite Stellung zeigt: Nur ein Zug verhindert die Niederlage. Und `[...STELLUNGEN[nr]]` kopiert das Array, damit das Ausprobieren das Original nicht verändert.

## Teil 5: Schnell gewinnen, schneller rechnen

Minimax aus Teil 4 hat zwei Schwächen.

**Erstens** ist ihm egal, **wann** er gewinnt. Ein Sieg in einem Zug und ein Sieg in fünf Zügen sind beide +1. Das kann dazu führen, dass er einen sicheren Sieg vertrödelt. Die Lösung: Die Bewertung hängt von der Tiefe ab. Ein Sieg ist `10 − tiefe` wert, eine Niederlage `tiefe − 10`. Frühe Siege sind dann mehr wert, späte Niederlagen weniger schlimm.

**Zweitens** rechnet er alles durch, auch wo es sich nicht lohnt. Hat `O` schon einen Zug gefunden, der +1 sichert, und stellt beim nächsten Zug fest, dass `X` darauf mit einem Sieg antworten kann, braucht er die übrigen Antworten von `X` nicht mehr anzuschauen. Dieser Zug ist so oder so schlechter. Diese Abkürzung heißt **Alpha-Beta-Beschneidung**. Dabei werden zwei Grenzen mitgeführt:

- `alpha`: das Beste, was `O` anderswo schon sicher hat,
- `beta`: das Beste, was `X` anderswo schon sicher hat.

Sobald `alpha >= beta` gilt, kann man die Schleife abbrechen. Das Ergebnis ist exakt dasselbe, nur schneller.

Das Beispiel rechnet für das leere Brett beide Varianten und zeigt die Zahl der Stellungen. Ein Klick wechselt die Startstellung.

```python
%%p5 520 300
const LINIEN = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 3, 6], [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6]];
const STARTS = [
  ["", "", "", "", "", "", "", "", ""],
  ["X", "", "", "", "", "", "", "", ""],
  ["", "", "", "", "X", "", "", "", ""],
];
let nr = 0;
let zaehler = 0;
let ergebnisse;

function gewinner(b) {
  for (const [a, c, d] of LINIEN) {
    if (b[a] !== "" && b[a] === b[c] && b[a] === b[d]) return b[a];
  }
  if (b.every((f) => f !== "")) return "unentschieden";
  return null;
}

function freieFelder(b) {
  const frei = [];
  for (let i = 0; i < 9; i++) if (b[i] === "") frei.push(i);
  return frei;
}

function bewerten(g, tiefe) {
  if (g === "O") return 10 - tiefe;
  if (g === "X") return tiefe - 10;
  return 0;
}

function minimax(b, spieler, tiefe) {
  zaehler++;
  const g = gewinner(b);
  if (g !== null) return bewerten(g, tiefe);
  let bester = spieler === "O" ? -Infinity : Infinity;
  for (const i of freieFelder(b)) {
    b[i] = spieler;
    const w = minimax(b, spieler === "O" ? "X" : "O", tiefe + 1);
    b[i] = "";
    bester = spieler === "O" ? max(bester, w) : min(bester, w);
  }
  return bester;
}

function alphabeta(b, spieler, tiefe, alpha, beta) {
  zaehler++;
  const g = gewinner(b);
  if (g !== null) return bewerten(g, tiefe);
  let bester = spieler === "O" ? -Infinity : Infinity;
  for (const i of freieFelder(b)) {
    b[i] = spieler;
    const w = alphabeta(b, spieler === "O" ? "X" : "O", tiefe + 1, alpha, beta);
    b[i] = "";
    if (spieler === "O") {
      bester = max(bester, w);
      alpha = max(alpha, w);
    } else {
      bester = min(bester, w);
      beta = min(beta, w);
    }
    if (alpha >= beta) break; // der Rest kann nichts mehr ändern
  }
  return bester;
}

function rechnen() {
  const start = STARTS[nr];
  const amZug = start.includes("X") ? "O" : "X";
  zaehler = 0;
  let t = millis();
  const w1 = minimax([...start], amZug, 0);
  const z1 = zaehler;
  const t1 = millis() - t;
  zaehler = 0;
  t = millis();
  const w2 = alphabeta([...start], amZug, 0, -Infinity, Infinity);
  const z2 = zaehler;
  const t2 = millis() - t;
  ergebnisse = { amZug, w1, z1, t1, w2, z2, t2 };
}

function setup() {
  createCanvas(520, 300);
  rechnen();
}

function mousePressed() {
  nr = (nr + 1) % STARTS.length;
  rechnen();
}

function draw() {
  background(250);
  const e = ergebnisse;
  const start = STARTS[nr];

  // kleines Brett
  stroke(30);
  strokeWeight(2);
  for (let k = 1; k < 3; k++) {
    line(20 + k * 40, 40, 20 + k * 40, 160);
    line(20, 40 + k * 40, 140, 40 + k * 40);
  }
  noStroke();
  textAlign(CENTER, CENTER);
  textSize(26);
  for (let i = 0; i < 9; i++) {
    fill(start[i] === "X" ? color(40, 90, 200) : color(220, 120, 0));
    text(start[i], 40 + (i % 3) * 40, 60 + floor(i / 3) * 40);
  }

  textAlign(LEFT, BASELINE);
  textSize(15);
  fill(0);
  text("Am Zug: " + e.amZug + "   Bewertung (aus Sicht von O): " + e.w1, 170, 55);
  text("Minimax:     " + e.z1 + " Stellungen, " + e.t1.toFixed(0) + " ms", 170, 95);
  text("Alpha-Beta:  " + e.z2 + " Stellungen, " + e.t2.toFixed(0) + " ms", 170, 125);
  text("Ergebnis gleich: " + (e.w1 === e.w2 ? "ja" : "nein"), 170, 155);

  // Balken
  const maxZ = e.z1;
  fill(40, 90, 200);
  rect(20, 200, map(e.z1, 0, maxZ, 0, 480), 25);
  fill(30, 150, 60);
  rect(20, 240, map(e.z2, 0, maxZ, 0, 480), 25);
  fill(0);
  text("Klick: andere Startstellung", 20, 290);
}
```

Auf dem leeren Brett untersucht Minimax über eine halbe Million Stellungen, Alpha-Beta nur einen Bruchteil davon. Die Bewertung 0 bedeutet übrigens: Wenn beide perfekt spielen, endet Tic-Tac-Toe immer unentschieden.

## Teil 6: Tic-Tac-Toe gegen den Computer

Im Projekt kommt alles zusammen. Du spielst gegen den Computer und wählst mit den Tasten `1`, `2` und `3` die Spielstärke:

1. **Leicht:** Der Computer zieht zufällig.
2. **Mittel:** Er spielt meistens den besten Zug, aber in einem Drittel der Fälle einen zufälligen.
3. **Unschlagbar:** Er spielt immer den besten Zug mit Alpha-Beta.

Wer beginnt, wechselt von Spiel zu Spiel. Eine Anzeige zählt Siege, Niederlagen und Unentschieden. Gewinnt der Computer, markiert eine Linie seinen Sieg.

```python
%%p5 360 470
const FELD = 120;
const LINIEN = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 3, 6], [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6]];
const STUFEN = ["", "leicht", "mittel", "unschlagbar"];
let brett, amZug, zugBild;
let stufe = 3;
let mensch = "X";
let computer = "O";
let beginnt = "X";
let stand = { gewonnen: 0, verloren: 0, unentschieden: 0 };
let gezaehlt = false;

function gewinner(b) {
  for (const [a, c, d] of LINIEN) {
    if (b[a] !== "" && b[a] === b[c] && b[a] === b[d]) return b[a];
  }
  if (b.every((f) => f !== "")) return "unentschieden";
  return null;
}

function gewinnLinie(b) {
  return LINIEN.find(([a, c, d]) => b[a] !== "" && b[a] === b[c] && b[a] === b[d]);
}

function freieFelder(b) {
  const frei = [];
  for (let i = 0; i < 9; i++) if (b[i] === "") frei.push(i);
  return frei;
}

// Bewertung aus Sicht des Computers
function alphabeta(b, spieler, tiefe, alpha, beta) {
  const g = gewinner(b);
  if (g === computer) return 10 - tiefe;
  if (g === mensch) return tiefe - 10;
  if (g === "unentschieden") return 0;
  const istComputer = spieler === computer;
  let bester = istComputer ? -Infinity : Infinity;
  for (const i of freieFelder(b)) {
    b[i] = spieler;
    const w = alphabeta(b, istComputer ? mensch : computer, tiefe + 1, alpha, beta);
    b[i] = "";
    if (istComputer) {
      bester = max(bester, w);
      alpha = max(alpha, w);
    } else {
      bester = min(bester, w);
      beta = min(beta, w);
    }
    if (alpha >= beta) break;
  }
  return bester;
}

function besterZug(b) {
  let bestWert = -Infinity;
  let besteZuege = [];
  for (const i of freieFelder(b)) {
    b[i] = computer;
    const w = alphabeta(b, mensch, 1, -Infinity, Infinity);
    b[i] = "";
    if (w > bestWert) {
      bestWert = w;
      besteZuege = [i];
    } else if (w === bestWert) {
      besteZuege.push(i);
    }
  }
  return random(besteZuege); // bei gleich guten Zügen etwas Abwechslung
}

function computerZug() {
  const frei = freieFelder(brett);
  let zug;
  if (stufe === 1) zug = random(frei);
  else if (stufe === 2 && random() < 1 / 3) zug = random(frei);
  else zug = besterZug(brett);
  brett[zug] = computer;
  amZug = mensch;
}

function neuesSpiel() {
  brett = ["", "", "", "", "", "", "", "", ""];
  amZug = beginnt;
  zugBild = frameCount + 30;
  gezaehlt = false;
}

function setup() {
  createCanvas(360, 470);
  neuesSpiel();
}

function keyPressed() {
  if (key === "1" || key === "2" || key === "3") stufe = Number(key);
}

function mousePressed() {
  if (gewinner(brett) !== null) {
    beginnt = beginnt === "X" ? "O" : "X";
    neuesSpiel();
    return;
  }
  if (amZug !== mensch) return;
  const s = floor(mouseX / FELD);
  const z = floor(mouseY / FELD);
  if (s < 0 || s > 2 || z < 0 || z > 2) return;
  const i = s + z * 3;
  if (brett[i] === "") {
    brett[i] = mensch;
    amZug = computer;
    zugBild = frameCount + 30;
  }
}

function zeichenMalen(zeichen, s, z) {
  const x = s * FELD + FELD / 2;
  const y = z * FELD + FELD / 2;
  strokeWeight(8);
  noFill();
  if (zeichen === "X") {
    stroke(40, 90, 200);
    line(x - 35, y - 35, x + 35, y + 35);
    line(x + 35, y - 35, x - 35, y + 35);
  } else if (zeichen === "O") {
    stroke(220, 120, 0);
    circle(x, y, 75);
  }
}

function draw() {
  const g = gewinner(brett);
  if (g === null && amZug === computer && frameCount >= zugBild) computerZug();
  if (g !== null && !gezaehlt) {
    if (g === mensch) stand.gewonnen++;
    else if (g === computer) stand.verloren++;
    else stand.unentschieden++;
    gezaehlt = true;
  }

  background(250);
  stroke(30);
  strokeWeight(4);
  for (let k = 1; k < 3; k++) {
    line(k * FELD, 10, k * FELD, 350);
    line(10, k * FELD, 350, k * FELD);
  }
  for (let i = 0; i < 9; i++) zeichenMalen(brett[i], i % 3, floor(i / 3));

  const linie = gewinnLinie(brett);
  if (linie) {
    const m = (i) => [(i % 3) * FELD + FELD / 2, floor(i / 3) * FELD + FELD / 2];
    const [x1, y1] = m(linie[0]);
    const [x2, y2] = m(linie[2]);
    stroke(220, 40, 40);
    strokeWeight(6);
    line(x1, y1, x2, y2);
  }

  noStroke();
  fill(0);
  textSize(17);
  let meldung;
  if (g === null) meldung = amZug === mensch ? "Du bist dran (X)" : "Computer denkt …";
  else if (g === "unentschieden") meldung = "Unentschieden!";
  else meldung = g === mensch ? "Du gewinnst!" : "Der Computer gewinnt!";
  if (g !== null) meldung += "  Klick: nächstes Spiel";
  text(meldung, 10, 385);
  textSize(14);
  text("Stärke: " + STUFEN[stufe] + "  (Tasten 1, 2, 3)", 10, 415);
  text("Siege: " + stand.gewonnen + "   Niederlagen: " + stand.verloren +
       "   Unentschieden: " + stand.unentschieden, 10, 440);
  text("Es beginnt: " + (beginnt === mensch ? "du" : "der Computer"), 10, 462);
}
```

Probiere es aus: Auf der Stufe „unschlagbar“ wirst du nie gewinnen. Das Beste, was du erreichen kannst, ist ein Unentschieden.

## Übung

1. Lass in Teil 3 den zufälligen Gegner wenigstens einen Gewinnzug erkennen: Gibt es ein Feld, mit dem er sofort gewinnt, nimmt er das.
2. Zeige in Teil 6 auf der Stufe „unschlagbar“ vor jedem Computerzug kurz die Bewertungen aller freien Felder an, wie in Teil 4.
3. Lass in Teil 6 zwei Computer gegeneinander spielen, beide unschlagbar. Wie gehen die Spiele aus?
4. Bonus: Baue Minimax für Vier gewinnt (7 Spalten, 6 Zeilen). Das Spiel ist zu groß, um es ganz durchzurechnen. Begrenze die Suchtiefe auf etwa 5 und bewerte unfertige Stellungen, zum Beispiel nach der Zahl der offenen Dreierreihen.

```python
%%p5 360 470
function setup() {
  createCanvas(360, 470);
}

function draw() {
  background(250);
}
```
