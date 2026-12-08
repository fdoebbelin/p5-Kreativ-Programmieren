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

# 13 Spieleklassiker: Schlange

Eine Schlange kriecht über ein Spielfeld aus Kästchen, frisst Futter und wird dabei immer länger. Stößt sie an die Wand oder an sich selbst, ist das Spiel vorbei. Das Prinzip stammt aus Spielhallen der 1970er-Jahre. Bekannt wurde es Ende der 1990er-Jahre, als es auf Millionen Handys vorinstalliert war.

## Lernziele

- Du rechnest zwischen Rasterkästchen und Pixeln um.
- Du benutzt ein Array als Warteschlange: vorne anfügen, hinten entfernen.
- Du speicherst Positionen und Richtungen als Vektoren.
- Du steuerst das Spieltempo mit `frameRate`.
- Du verhinderst, dass zwei schnelle Tastendrücke die Schlange in sich selbst lenken.

```python
%load_ext p5magic
```

## Das Spielprinzip

Gesteuert wird mit den **Pfeiltasten**. Die Schlange bewegt sich nicht frei, sondern springt in jedem Schritt genau ein Kästchen weiter. Die Teile:

1. **Das Raster**: Kästchen statt Pixel.
2. **Die Schlange** als Liste von Kästchen.
3. **Die Bewegung**: vorne ein Kästchen dazu, hinten eines weg.
4. **Die Steuerung** mit den Pfeiltasten.
5. **Futter und Wachsen.**
6. **Alles zusammen** mit Zusammenstößen und Neustart.

## Teil 1: Das Raster

Die Leinwand ist 400 × 400 Pixel groß. Teilen wir sie in Kästchen von 20 Pixeln, entsteht ein Raster aus 20 × 20 Kästchen. Ab jetzt rechnen wir in **Kästchen**, nicht in Pixeln:

- Pixel → Kästchen: `floor(pixel / ZELLE)` – `floor` rundet ab.
- Kästchen → Pixel: `kaestchen * ZELLE` ergibt die linke bzw. obere Kante.

Fahre mit der Maus über das Raster:

```python
%%p5 400 400
const ZELLE = 20;

function setup() {
  createCanvas(400, 400);
}

function draw() {
  background(20);

  // Rasterlinien
  stroke(50);
  for (let i = 0; i <= width / ZELLE; i++) {
    line(i * ZELLE, 0, i * ZELLE, height);
    line(0, i * ZELLE, width, i * ZELLE);
  }

  // Kästchen unter der Maus
  const spalte = floor(mouseX / ZELLE);
  const zeile = floor(mouseY / ZELLE);
  noStroke();
  fill(60, 200, 60);
  rect(spalte * ZELLE, zeile * ZELLE, ZELLE, ZELLE);

  fill(255);
  textSize(16);
  text("Spalte " + spalte + ", Zeile " + zeile, 8, 20);
}
```

## Teil 2: Die Schlange

Eine Position im Raster besteht aus zwei Zahlen. p5.js hat dafür einen eigenen Datentyp, den **Vektor**. `createVector(10, 10)` erzeugt einen Vektor mit `x = 10` und `y = 10`. Gegenüber einem Objekt `{ x: 10, y: 10 }` hat ein Vektor nützliche Methoden, die wir gleich brauchen:

| Methode | Wirkung |
|---|---|
| `v.copy()` | liefert eine unabhängige Kopie |
| `v.add(w)` | addiert `w` zu `v` (verändert `v`) |
| `v.equals(w)` | wahr, wenn beide dieselben Werte haben |

Die Schlange ist ein Array von Vektoren, eines pro Kästchen. Das erste Element ist der Kopf.

```python
%%p5 400 400
const ZELLE = 20;

let schlange;

function setup() {
  createCanvas(400, 400);
  schlange = [createVector(10, 10), createVector(9, 10), createVector(8, 10)];
}

function draw() {
  background(20);
  noStroke();
  schlange.forEach((teil, i) => {
    fill(i === 0 ? color(120, 255, 120) : color(60, 200, 60));
    rect(teil.x * ZELLE + 1, teil.y * ZELLE + 1, ZELLE - 2, ZELLE - 2);
  });
}
```

`forEach` ruft die Funktion in den Klammern für jedes Element auf. Sie bekommt das Element (`teil`) und seine Nummer (`i`). Den Kopf (`i === 0`) färben wir heller. Das `+ 1` und `- 2` lässt einen Pixel Rand um jedes Kästchen, so sieht man die einzelnen Glieder.

## Teil 3: Die Bewegung

Wie bewegt man eine Schlange aus vielen Gliedern? Man muss nicht jedes Glied verschieben. Es genügt, **vorne einen neuen Kopf anzufügen und hinten das letzte Glied zu entfernen**. Alle Glieder dazwischen bleiben, wo sie sind, und trotzdem kriecht die Schlange ein Kästchen weiter.

Arrays haben dafür zwei Methoden:

- `schlange.unshift(kopf)` fügt am **Anfang** ein Element ein.
- `schlange.pop()` entfernt das **letzte** Element.

Der neue Kopf ist eine Kopie des alten, um die Richtung verschoben: `schlange[0].copy().add(richtung)`. Das `copy()` ist wichtig. Ohne es würde `add` den alten Kopf selbst verändern.

Das Tempo bestimmt `frameRate(10)`: `draw` läuft nur noch zehnmal pro Sekunde, also macht die Schlange zehn Schritte pro Sekunde.

```python
%%p5 400 400
const ZELLE = 20;

let schlange, richtung;

function setup() {
  createCanvas(400, 400);
  frameRate(10);
  neustart();
}

function neustart() {
  schlange = [createVector(3, 10), createVector(2, 10), createVector(1, 10)];
  richtung = createVector(1, 0); // nach rechts
}

function draw() {
  background(20);

  const kopf = schlange[0].copy().add(richtung);
  schlange.unshift(kopf);
  schlange.pop();

  if (kopf.x >= width / ZELLE) neustart(); // rechts hinaus: von vorn

  noStroke();
  schlange.forEach((teil, i) => {
    fill(i === 0 ? color(120, 255, 120) : color(60, 200, 60));
    rect(teil.x * ZELLE + 1, teil.y * ZELLE + 1, ZELLE - 2, ZELLE - 2);
  });
}
```

Ändere `frameRate(10)` auf `frameRate(3)` oder `frameRate(30)`, dann siehst du die Wirkung.

## Teil 4: Die Steuerung

Die Richtung ist ebenfalls ein Vektor: `(1, 0)` heißt nach rechts, `(0, -1)` nach oben (die y-Achse zeigt nach unten). In `keyPressed` setzen wir sie je nach Taste. Die Variable `key` enthält dabei den Namen der Taste, bei den Pfeiltasten `"ArrowUp"`, `"ArrowDown"`, `"ArrowLeft"` und `"ArrowRight"`.

Zwei Feinheiten machen die Steuerung erst angenehm:

1. **Keine Kehrtwende.** Fährt die Schlange nach rechts, würde sie mit „links“ sofort in sich selbst fahren. Deshalb sind nur Drehungen um 90° erlaubt: Nach oben oder unten geht es nur, wenn sie gerade waagerecht fährt (`richtung.y === 0`), und umgekehrt.
2. **Tastendruck merken.** Die Schlange macht nur zehn Schritte pro Sekunde. Drückt man zwischen zwei Schritten schnell „hoch“ und dann „links“, hätte man mit einer einzigen Variable die Kehrtwende-Sperre ausgetrickst. Deshalb schreibt `keyPressed` in `naechsteRichtung`. Geprüft wird gegen `richtung`, die tatsächliche Fahrtrichtung, und erst im nächsten Schritt wird übernommen.

Klicke in die Leinwand und steuere. Noch kann die Schlange nicht sterben: Wer am Rand hinausfährt, kommt auf der anderen Seite wieder herein.

```python
%%p5 400 400
const ZELLE = 20;

let schlange, richtung, naechsteRichtung;

function setup() {
  createCanvas(400, 400);
  frameRate(10);
  schlange = [createVector(10, 10), createVector(9, 10), createVector(8, 10)];
  richtung = createVector(1, 0);
  naechsteRichtung = richtung.copy();
}

function keyPressed() {
  if (key === "ArrowUp" && richtung.y === 0) naechsteRichtung = createVector(0, -1);
  if (key === "ArrowDown" && richtung.y === 0) naechsteRichtung = createVector(0, 1);
  if (key === "ArrowLeft" && richtung.x === 0) naechsteRichtung = createVector(-1, 0);
  if (key === "ArrowRight" && richtung.x === 0) naechsteRichtung = createVector(1, 0);
  return false; // Pfeiltasten sollen nicht die Seite verschieben
}

function draw() {
  background(20);

  richtung = naechsteRichtung;
  const kopf = schlange[0].copy().add(richtung);
  // am Rand auf die andere Seite (Modulo, siehe Lektion 11)
  kopf.x = (kopf.x + width / ZELLE) % (width / ZELLE);
  kopf.y = (kopf.y + height / ZELLE) % (height / ZELLE);
  schlange.unshift(kopf);
  schlange.pop();

  noStroke();
  schlange.forEach((teil, i) => {
    fill(i === 0 ? color(120, 255, 120) : color(60, 200, 60));
    rect(teil.x * ZELLE + 1, teil.y * ZELLE + 1, ZELLE - 2, ZELLE - 2);
  });
}
```

Warum `(kopf.x + 20) % 20` und nicht einfach `kopf.x % 20`? Fährt die Schlange links hinaus, ist `kopf.x` gleich `-1`. In JavaScript ist `-1 % 20` aber `-1`, nicht `19`. Das Addieren der Breite macht den Wert vorher positiv.

## Teil 5: Futter und Wachsen

Das Futter liegt in einem zufälligen Kästchen, aber nie auf der Schlange. Dafür eignet sich eine Schleife, die **erst** etwas tut und **dann** die Bedingung prüft: `do { … } while (bedingung)`. Sie wählt so lange neue Zufallskästchen, bis eines frei ist.

<!-- #region -->
```javascript
do {
  futter = createVector(floor(random(width / ZELLE)), floor(random(height / ZELLE)));
} while (schlange.some((teil) => teil.equals(futter)));
```
<!-- #endregion -->

`schlange.some(…)` ist wahr, wenn **mindestens ein** Glied die Bedingung erfüllt, hier: auf dem Futter liegt.

Und das Wachsen? Erstaunlich einfach: Frisst die Schlange, lassen wir in diesem Schritt das `pop()` weg. Vorne kommt ein Glied dazu, hinten verschwindet keines, also ist sie ein Glied länger.

```python
%%p5 400 400
const ZELLE = 20;

let schlange, richtung, naechsteRichtung, futter;

function setup() {
  createCanvas(400, 400);
  frameRate(10);
  schlange = [createVector(10, 10), createVector(9, 10), createVector(8, 10)];
  richtung = createVector(1, 0);
  naechsteRichtung = richtung.copy();
  neuesFutter();
}

function neuesFutter() {
  do {
    futter = createVector(floor(random(width / ZELLE)), floor(random(height / ZELLE)));
  } while (schlange.some((teil) => teil.equals(futter)));
}

function keyPressed() {
  if (key === "ArrowUp" && richtung.y === 0) naechsteRichtung = createVector(0, -1);
  if (key === "ArrowDown" && richtung.y === 0) naechsteRichtung = createVector(0, 1);
  if (key === "ArrowLeft" && richtung.x === 0) naechsteRichtung = createVector(-1, 0);
  if (key === "ArrowRight" && richtung.x === 0) naechsteRichtung = createVector(1, 0);
  return false;
}

function draw() {
  background(20);

  richtung = naechsteRichtung;
  const kopf = schlange[0].copy().add(richtung);
  kopf.x = (kopf.x + width / ZELLE) % (width / ZELLE);
  kopf.y = (kopf.y + height / ZELLE) % (height / ZELLE);
  schlange.unshift(kopf);

  if (kopf.equals(futter)) {
    neuesFutter(); // kein pop(): die Schlange wächst
  } else {
    schlange.pop();
  }

  noStroke();
  fill(220, 50, 50);
  rect(futter.x * ZELLE, futter.y * ZELLE, ZELLE, ZELLE);
  schlange.forEach((teil, i) => {
    fill(i === 0 ? color(120, 255, 120) : color(60, 200, 60));
    rect(teil.x * ZELLE + 1, teil.y * ZELLE + 1, ZELLE - 2, ZELLE - 2);
  });

  fill(255);
  textSize(16);
  textAlign(LEFT, TOP);
  text("Länge: " + schlange.length, 8, 8);
}
```

## Teil 6: Alles zusammen

Jetzt wird es ernst. Der Rand ist wieder eine Wand, und die Schlange darf sich nicht selbst beißen. Vor jedem Schritt prüfen wir, ob der neue Kopf außerhalb liegt oder auf einem Glied der Schlange. Eine Feinheit dabei: Das **letzte** Glied zählt nicht mit, wenn die Schlange nicht frisst. Es rückt ja im selben Schritt weiter. Ohne diese Ausnahme stirbt die Schlange, wenn sie ihrem eigenen Schwanz knapp hinterherfährt.

<!-- #region -->
```javascript
const koerper = frisst ? schlange : schlange.slice(0, -1);
```
<!-- #endregion -->

`slice(0, -1)` liefert eine Kopie des Arrays ohne das letzte Element.

Nach einem Zusammenstoß ist `spielVorbei` wahr. Die Schlange bleibt stehen, und die **Leertaste** (`key === " "`) startet ein neues Spiel.

```python
%%p5 400 400
const ZELLE = 20;

let schlange, richtung, naechsteRichtung, futter;
let spielVorbei = false;

function setup() {
  createCanvas(400, 400);
  frameRate(10);
  neustart();
}

function neustart() {
  schlange = [createVector(10, 10), createVector(9, 10), createVector(8, 10)];
  richtung = createVector(1, 0);
  naechsteRichtung = richtung.copy();
  neuesFutter();
  spielVorbei = false;
}

function neuesFutter() {
  do {
    futter = createVector(floor(random(width / ZELLE)), floor(random(height / ZELLE)));
  } while (schlange.some((teil) => teil.equals(futter)));
}

function keyPressed() {
  if (spielVorbei && key === " ") neustart();
  if (key === "ArrowUp" && richtung.y === 0) naechsteRichtung = createVector(0, -1);
  if (key === "ArrowDown" && richtung.y === 0) naechsteRichtung = createVector(0, 1);
  if (key === "ArrowLeft" && richtung.x === 0) naechsteRichtung = createVector(-1, 0);
  if (key === "ArrowRight" && richtung.x === 0) naechsteRichtung = createVector(1, 0);
  return false;
}

function draw() {
  background(20);
  if (!spielVorbei) schritt();
  zeichne();
}

function schritt() {
  richtung = naechsteRichtung;
  const kopf = schlange[0].copy().add(richtung);
  const frisst = kopf.equals(futter);

  const koerper = frisst ? schlange : schlange.slice(0, -1);
  const ausserhalb =
    kopf.x < 0 || kopf.y < 0 || kopf.x >= width / ZELLE || kopf.y >= height / ZELLE;
  if (ausserhalb || koerper.some((teil) => teil.equals(kopf))) {
    spielVorbei = true;
    return;
  }

  schlange.unshift(kopf);
  if (frisst) neuesFutter();
  else schlange.pop();
}

function zeichne() {
  noStroke();
  fill(220, 50, 50);
  rect(futter.x * ZELLE, futter.y * ZELLE, ZELLE, ZELLE);
  schlange.forEach((teil, i) => {
    fill(i === 0 ? color(120, 255, 120) : color(60, 200, 60));
    rect(teil.x * ZELLE + 1, teil.y * ZELLE + 1, ZELLE - 2, ZELLE - 2);
  });

  fill(255);
  textSize(16);
  textAlign(LEFT, TOP);
  text("Länge: " + schlange.length, 8, 8);

  if (spielVorbei) {
    textAlign(CENTER, CENTER);
    textSize(28);
    text("Spiel vorbei\nLeertaste = Neustart", width / 2, height / 2);
  }
}
```

`return` in `schritt` beendet die Funktion sofort. Nach einem Zusammenstoß wird die Schlange also nicht mehr verlängert. Das `\n` im Text ist ein Zeilenumbruch.

## Übung

1. Die Schlange wird mit jedem Futter schneller. Tipp: `frameRate(10 + schlange.length / 3)` nach dem Fressen.
2. Ändere das Spiel so, dass die Wände durchlässig sind wie in Teil 4. Nur Selbstbisse beenden das Spiel.
3. Merke dir die größte erreichte Länge über mehrere Spiele und zeige sie an.
4. Bonus: Lege beim Start ein paar Hindernis-Kästchen auf das Feld. Sie sind tödlich, und das Futter darf nicht auf ihnen landen.

```python
%%p5 400 400
// Kopiere das fertige Spiel hierher und erweitere es.
function setup() {
  createCanvas(400, 400);
}

function draw() {
  background(20);
}
```
