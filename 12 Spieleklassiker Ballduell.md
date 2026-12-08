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

# 12 Spieleklassiker: Ballduell

Mit diesem Modul beginnt eine Reihe von Spieleklassikern. Jedes Modul baut ein bekanntes Spielprinzip Schritt für Schritt nach, so wie in Lektion 10. Den Anfang macht das älteste von ihnen: ein Tennisspiel für zwei Personen an einer Tastatur. Spiele dieser Art gab es schon Anfang der 1970er-Jahre in Spielhallen. Sie bestanden aus kaum mehr als zwei Strichen und einem Punkt.

## Lernziele

- Du fragst mit `keyIsDown` mehrere gedrückte Tasten gleichzeitig ab.
- Du lässt einen Ball an Wänden und Schlägern abprallen.
- Du berechnest einen Abprallwinkel aus der Trefferstelle.
- Du verhinderst, dass ein zu schneller Ball durch den Schläger rutscht.

```python
%load_ext p5magic
```

## Das Spielprinzip

Links und rechts steht je ein Schläger, in der Mitte fliegt ein Ball. Wer den Ball an seinem Schläger vorbeilässt, gibt dem anderen einen Punkt. Die Steuerung:

- linker Schläger: **W** (hoch) und **S** (runter)
- rechter Schläger: **Pfeil hoch** und **Pfeil runter**

Die Teile, die wir nacheinander bauen:

1. **Das Spielfeld** mit Mittellinie.
2. **Die Schläger**, beide gleichzeitig steuerbar.
3. **Der Ball**, der oben und unten abprallt.
4. **Treffer am Schläger.**
5. **Abprallwinkel und Tempo.**
6. **Alles zusammen** mit Punktestand.

## Teil 1: Das Spielfeld

Feste Werte, die sich während des Spiels nie ändern, speichern wir als Konstanten mit `const`. Großbuchstaben zeigen auf einen Blick, dass es Einstellungen sind. Wer das Spiel anpassen will, ändert nur diese Zeilen.

```python
%%p5 640 400
const SCHLAEGER_H = 80;
const SCHLAEGER_B = 10;

function setup() {
  createCanvas(640, 400);
}

function draw() {
  background(0);

  // gestrichelte Mittellinie: alle 20 Pixel ein 10 Pixel langer Strich
  stroke(255);
  strokeWeight(2);
  for (let y = 0; y < height; y += 20) {
    line(width / 2, y, width / 2, y + 10);
  }

  // die beiden Schläger, noch unbeweglich
  noStroke();
  fill(255);
  rect(20, height / 2 - SCHLAEGER_H / 2, SCHLAEGER_B, SCHLAEGER_H);
  rect(width - 30, height / 2 - SCHLAEGER_H / 2, SCHLAEGER_B, SCHLAEGER_H);
}
```

Der Ausdruck `height / 2 - SCHLAEGER_H / 2` setzt den Schläger senkrecht in die Mitte: Die Oberkante liegt eine halbe Schlägerhöhe über der Mitte der Leinwand.

## Teil 2: Die Schläger

`keyPressed()` meldet einen Tastendruck nur **einmal**. Für Schläger, die sich bewegen sollen, solange man eine Taste festhält, brauchen wir etwas anderes: `keyIsDown(taste)` ist in jedem Bild wahr, in dem die Taste gerade gedrückt ist. Und weil wir es für jede Taste einzeln fragen, können zwei Personen gleichzeitig spielen.

Buchstabentasten fragst du mit dem kleinen Buchstaben ab, also `keyIsDown("w")`. Für die Pfeiltasten gibt es die Konstanten `UP_ARROW` und `DOWN_ARROW`.

Klicke zuerst in die Leinwand, damit sie die Tasten bekommt. Dann probiere beide Schläger aus, auch gleichzeitig.

```python
%%p5 640 400
const SCHLAEGER_H = 80;
const SCHLAEGER_B = 10;
const TEMPO = 6;

let links, rechts;

function setup() {
  createCanvas(640, 400);
  links = { x: 20, y: height / 2 - SCHLAEGER_H / 2 };
  rechts = { x: width - 30, y: height / 2 - SCHLAEGER_H / 2 };
}

function draw() {
  background(0);

  if (keyIsDown("w")) links.y -= TEMPO;
  if (keyIsDown("s")) links.y += TEMPO;
  if (keyIsDown(UP_ARROW)) rechts.y -= TEMPO;
  if (keyIsDown(DOWN_ARROW)) rechts.y += TEMPO;

  // nicht über den Rand hinaus
  links.y = constrain(links.y, 0, height - SCHLAEGER_H);
  rechts.y = constrain(rechts.y, 0, height - SCHLAEGER_H);

  noStroke();
  fill(255);
  rect(links.x, links.y, SCHLAEGER_B, SCHLAEGER_H);
  rect(rechts.x, rechts.y, SCHLAEGER_B, SCHLAEGER_H);
}

// Ohne diese Zeile würden die Pfeiltasten zusätzlich die Notebook-Seite verschieben.
function keyPressed() {
  return false;
}
```

Zwei Dinge sind neu:

- `constrain` kennst du aus Lektion 10. Die Obergrenze ist hier `height - SCHLAEGER_H`, weil `y` die **Oberkante** des Schlägers ist.
- Gibt `keyPressed` den Wert `false` zurück, tut der Browser nach dem Tastendruck nichts weiter. Sonst würden die Pfeiltasten die Seite mit dem Notebook verschieben, während du spielst.

> **Tipp:** Ist die Feststelltaste an, liefert die Taste W ein großes „W“, und `keyIsDown("w")` bleibt falsch.

## Teil 3: Der Ball

Der Ball ist ein Objekt mit Position (`x`, `y`), Geschwindigkeit (`vx`, `vy`) und Radius `r`. In jedem Bild wird die Geschwindigkeit zur Position addiert. Trifft der Ball die Ober- oder Unterkante, kehrt sich `vy` um.

Fliegt er seitlich hinaus, startet die Funktion `neuerBall` einen neuen Ball in der Mitte. Ihr Parameter `richtung` ist `1` (nach rechts) oder `-1` (nach links).

```python
%%p5 640 400
let ball;

function setup() {
  createCanvas(640, 400);
  neuerBall(1);
}

function neuerBall(richtung) {
  ball = { x: width / 2, y: height / 2, vx: 5 * richtung, vy: random(-3, 3), r: 8 };
}

function draw() {
  background(0);

  ball.x += ball.vx;
  ball.y += ball.vy;

  // oben oder unten abprallen
  if (ball.y < ball.r || ball.y > height - ball.r) {
    ball.vy *= -1;
    ball.y = constrain(ball.y, ball.r, height - ball.r);
  }

  // seitlich hinaus: neuer Ball in die Gegenrichtung
  if (ball.x < 0) neuerBall(1);
  if (ball.x > width) neuerBall(-1);

  noStroke();
  fill(255);
  circle(ball.x, ball.y, ball.r * 2);
}
```

Warum steht nach dem Umkehren noch `constrain`? Ist der Ball schon ein Stück über den Rand hinaus, würde er im nächsten Bild wieder als „außerhalb“ gelten. Dann kehrt sich `vy` erneut um, und der Ball zittert am Rand entlang. Das Zurückschieben verhindert das.

## Teil 4: Treffer am Schläger

Jetzt kommen Ball und Schläger zusammen. Der Ball trifft einen Schläger, wenn sich die beiden waagerecht **und** senkrecht überlappen. Wir behandeln den Ball dafür wie ein Quadrat um seinen Mittelpunkt. Für ein schnelles Spiel ist diese Näherung genau genug.

<!-- #region -->
```javascript
const trifft =
  ball.x + ball.r > s.x && ball.x - ball.r < s.x + SCHLAEGER_B &&   // waagerecht
  ball.y + ball.r > s.y && ball.y - ball.r < s.y + SCHLAEGER_H;     // senkrecht
```
<!-- #endregion -->

Bei einem Treffer kehrt sich `vx` um. Außerdem schieben wir den Ball vor den Schläger. Sonst steckt er im nächsten Bild noch im Schläger, wird erneut „getroffen“ und kehrt wieder um.

Mit der Schleife `for (const s of [links, rechts])` prüfen wir beide Schläger mit demselben Code. Den rechten Schläger kannst du hier mit den Pfeiltasten bewegen, der linke folgt der Maus. So kannst du allein testen.

```python
%%p5 640 400
const SCHLAEGER_H = 80;
const SCHLAEGER_B = 10;
const TEMPO = 6;

let ball, links, rechts;

function setup() {
  createCanvas(640, 400);
  links = { x: 20, y: 0 };
  rechts = { x: width - 30, y: height / 2 - SCHLAEGER_H / 2 };
  neuerBall(1);
}

function neuerBall(richtung) {
  ball = { x: width / 2, y: height / 2, vx: 5 * richtung, vy: random(-3, 3), r: 8 };
}

function draw() {
  background(0);

  links.y = constrain(mouseY - SCHLAEGER_H / 2, 0, height - SCHLAEGER_H);
  if (keyIsDown(UP_ARROW)) rechts.y -= TEMPO;
  if (keyIsDown(DOWN_ARROW)) rechts.y += TEMPO;
  rechts.y = constrain(rechts.y, 0, height - SCHLAEGER_H);

  ball.x += ball.vx;
  ball.y += ball.vy;
  if (ball.y < ball.r || ball.y > height - ball.r) {
    ball.vy *= -1;
    ball.y = constrain(ball.y, ball.r, height - ball.r);
  }

  for (const s of [links, rechts]) {
    const trifft =
      ball.x + ball.r > s.x && ball.x - ball.r < s.x + SCHLAEGER_B &&
      ball.y + ball.r > s.y && ball.y - ball.r < s.y + SCHLAEGER_H;
    if (trifft) {
      ball.vx *= -1;
      // Ball vor den Schläger schieben, sonst gibt es Mehrfachtreffer
      ball.x = s === links ? s.x + SCHLAEGER_B + ball.r : s.x - ball.r;
    }
  }

  if (ball.x < 0) neuerBall(1);
  if (ball.x > width) neuerBall(-1);

  noStroke();
  fill(255);
  rect(links.x, links.y, SCHLAEGER_B, SCHLAEGER_H);
  rect(rechts.x, rechts.y, SCHLAEGER_B, SCHLAEGER_H);
  circle(ball.x, ball.y, ball.r * 2);
}

function keyPressed() {
  return false;
}
```

`s === links ? … : …` ist eine Kurzform für `if`/`else`, die einen Wert liefert: Ist `s` der linke Schläger, kommt der Ball rechts neben ihn, sonst links davor.

## Teil 5: Abprallwinkel und Tempo

Bisher prallt der Ball immer im selben Winkel ab, das wird schnell langweilig. Bei echten Ballspielen entscheidet die Trefferstelle: Trifft der Ball den Schläger oben, fliegt er steiler nach oben weg, unten entsprechend nach unten.

Wir rechnen die Trefferstelle in eine Zahl zwischen `-1` (Oberkante) und `+1` (Unterkante) um:

<!-- #region -->
```javascript
const mitte = s.y + SCHLAEGER_H / 2;
const treffer = (ball.y - mitte) / (SCHLAEGER_H / 2);   // -1 … 0 … +1
ball.vy = treffer * 5;
```
<!-- #endregion -->

Damit das Spiel spannender wird, wird der Ball mit jedem Treffer 5 % schneller: `ball.vx *= -1.05`. Das hat einen Haken: Ist der Ball irgendwann schneller als der Schläger breit ist, springt er in einem einzigen Bild über den Schläger hinweg. Eine Obergrenze verhindert das:

<!-- #region -->
```javascript
ball.vx = constrain(ball.vx * -1.05, -MAX_TEMPO, MAX_TEMPO);
```
<!-- #endregion -->

Der Ball bewegt sich pro Bild höchstens `MAX_TEMPO` = 12 Pixel weit. Schläger und Ball zusammen sind 26 Pixel breit (`SCHLAEGER_B` plus Balldurchmesser), deshalb kann er nicht mehr durchrutschen.

Teste wieder mit Maus (links) und Pfeiltasten (rechts). Triff den Ball an verschiedenen Stellen des Schlägers.

```python
%%p5 640 400
const SCHLAEGER_H = 80;
const SCHLAEGER_B = 10;
const TEMPO = 6;
const MAX_TEMPO = 12;

let ball, links, rechts;

function setup() {
  createCanvas(640, 400);
  links = { x: 20, y: 0 };
  rechts = { x: width - 30, y: height / 2 - SCHLAEGER_H / 2 };
  neuerBall(1);
}

function neuerBall(richtung) {
  ball = { x: width / 2, y: height / 2, vx: 5 * richtung, vy: random(-3, 3), r: 8 };
}

function draw() {
  background(0);

  links.y = constrain(mouseY - SCHLAEGER_H / 2, 0, height - SCHLAEGER_H);
  if (keyIsDown(UP_ARROW)) rechts.y -= TEMPO;
  if (keyIsDown(DOWN_ARROW)) rechts.y += TEMPO;
  rechts.y = constrain(rechts.y, 0, height - SCHLAEGER_H);

  ball.x += ball.vx;
  ball.y += ball.vy;
  if (ball.y < ball.r || ball.y > height - ball.r) {
    ball.vy *= -1;
    ball.y = constrain(ball.y, ball.r, height - ball.r);
  }

  for (const s of [links, rechts]) {
    const trifft =
      ball.x + ball.r > s.x && ball.x - ball.r < s.x + SCHLAEGER_B &&
      ball.y + ball.r > s.y && ball.y - ball.r < s.y + SCHLAEGER_H;
    if (trifft) {
      ball.vx = constrain(ball.vx * -1.05, -MAX_TEMPO, MAX_TEMPO);
      const treffer = (ball.y - (s.y + SCHLAEGER_H / 2)) / (SCHLAEGER_H / 2);
      ball.vy = treffer * 5;
      ball.x = s === links ? s.x + SCHLAEGER_B + ball.r : s.x - ball.r;
    }
  }

  if (ball.x < 0) neuerBall(1);
  if (ball.x > width) neuerBall(-1);

  noStroke();
  fill(255);
  rect(links.x, links.y, SCHLAEGER_B, SCHLAEGER_H);
  rect(rechts.x, rechts.y, SCHLAEGER_B, SCHLAEGER_H);
  circle(ball.x, ball.y, ball.r * 2);

  fill(120);
  textSize(14);
  text("Tempo: " + abs(ball.vx).toFixed(1), 280, 20);
}

function keyPressed() {
  return false;
}
```

`toFixed(1)` rundet eine Zahl für die Anzeige auf eine Nachkommastelle. Beobachte, wie das Tempo mit jedem Treffer steigt und bei 12 stehen bleibt.

## Teil 6: Alles zusammen

Jetzt fehlen nur noch die Steuerung beider Schläger per Tastatur und der Punktestand. Fliegt der Ball links hinaus, bekommt die rechte Seite einen Punkt, und umgekehrt. Der neue Ball fliegt dann auf die Seite zu, die gerade gepunktet hat.

```python
%%p5 640 400
const SCHLAEGER_H = 80;
const SCHLAEGER_B = 10;
const TEMPO = 6;
const MAX_TEMPO = 12;

let ball, links, rechts;
let punkteL = 0;
let punkteR = 0;

function setup() {
  createCanvas(640, 400);
  links = { x: 20, y: height / 2 - SCHLAEGER_H / 2 };
  rechts = { x: width - 30, y: height / 2 - SCHLAEGER_H / 2 };
  neuerBall(1);
}

function neuerBall(richtung) {
  ball = { x: width / 2, y: height / 2, vx: 5 * richtung, vy: random(-3, 3), r: 8 };
}

function draw() {
  background(0);
  zeichneMittellinie();
  steuereSchlaeger();
  bewegeBall();
  pruefeSchlaeger();
  zaehlePunkte();
  zeichneAlles();
}

function zeichneMittellinie() {
  stroke(255);
  strokeWeight(2);
  for (let y = 0; y < height; y += 20) {
    line(width / 2, y, width / 2, y + 10);
  }
}

function steuereSchlaeger() {
  if (keyIsDown("w")) links.y -= TEMPO;
  if (keyIsDown("s")) links.y += TEMPO;
  if (keyIsDown(UP_ARROW)) rechts.y -= TEMPO;
  if (keyIsDown(DOWN_ARROW)) rechts.y += TEMPO;
  links.y = constrain(links.y, 0, height - SCHLAEGER_H);
  rechts.y = constrain(rechts.y, 0, height - SCHLAEGER_H);
}

function bewegeBall() {
  ball.x += ball.vx;
  ball.y += ball.vy;
  if (ball.y < ball.r || ball.y > height - ball.r) {
    ball.vy *= -1;
    ball.y = constrain(ball.y, ball.r, height - ball.r);
  }
}

function pruefeSchlaeger() {
  for (const s of [links, rechts]) {
    const trifft =
      ball.x + ball.r > s.x && ball.x - ball.r < s.x + SCHLAEGER_B &&
      ball.y + ball.r > s.y && ball.y - ball.r < s.y + SCHLAEGER_H;
    if (trifft) {
      ball.vx = constrain(ball.vx * -1.05, -MAX_TEMPO, MAX_TEMPO);
      const treffer = (ball.y - (s.y + SCHLAEGER_H / 2)) / (SCHLAEGER_H / 2);
      ball.vy = treffer * 5;
      ball.x = s === links ? s.x + SCHLAEGER_B + ball.r : s.x - ball.r;
    }
  }
}

function zaehlePunkte() {
  if (ball.x < 0) {
    punkteR++;
    neuerBall(1);
  }
  if (ball.x > width) {
    punkteL++;
    neuerBall(-1);
  }
}

function zeichneAlles() {
  noStroke();
  fill(255);
  rect(links.x, links.y, SCHLAEGER_B, SCHLAEGER_H);
  rect(rechts.x, rechts.y, SCHLAEGER_B, SCHLAEGER_H);
  circle(ball.x, ball.y, ball.r * 2);
  textSize(32);
  textAlign(CENTER, TOP);
  text(punkteL, width / 4, 20);
  text(punkteR, (3 * width) / 4, 20);
}

function keyPressed() {
  return false;
}
```

`draw` besteht jetzt nur noch aus sechs Aufrufen, jeder Schritt hat eine eigene Funktion. Sucht man einen Fehler beim Punktezählen, schaut man in `zaehlePunkte` und nirgends sonst. Das ist dieselbe Idee wie in Lektion 07: große Aufgaben in benannte Teile zerlegen.

## Übung

1. Das Spiel endet, sobald eine Seite 5 Punkte hat. Zeige an, wer gewonnen hat, und starte mit der Leertaste ein neues Spiel. Tipp: Eine Variable `vorbei` wie in Lektion 10.
2. Nach jedem Punkt wartet der neue Ball, bis jemand die Leertaste drückt.
3. Spiel gegen den Computer: Der rechte Schläger folgt dem Ball von selbst, aber höchstens mit `TEMPO` Pixeln pro Bild. So bleibt er schlagbar.
4. Bonus: Mit jedem Treffer wird der Schläger, der getroffen hat, ein wenig kürzer, bis zu einer Mindesthöhe.

```python
%%p5 640 400
// Kopiere das fertige Spiel hierher und erweitere es.
function setup() {
  createCanvas(640, 400);
}

function draw() {
  background(0);
}
```
