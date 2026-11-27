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

# 06 Schleifen

Zehn Linien zeichnen heißt zehnmal fast dieselbe Zeile schreiben. Hundert Linien – kaum jemand tippt das ab. Eine Schleife wiederholt Anweisungen so oft wie nötig.

## Lernziele

- Du wiederholst Anweisungen mit `while` und `for`.
- Du achtest auf eine Abbruchbedingung, damit die Schleife endet.
- Du weißt, wo eine Variable gültig ist.
- Du baust mit verschachtelten Schleifen ein Raster.

```python
%load_ext p5magic
```

## Von der Wiederholung zur Schleife

Diese Linien unterscheiden sich nur in ihrer x-Position, die jedes Mal um 20 wächst:

<!-- #region -->
```javascript
line(20, 50, 20, 250);
line(40, 50, 40, 250);
line(60, 50, 60, 250);
// ... und so weiter
```
<!-- #endregion -->

Eine Schleife drückt genau das aus: „Beginne bei 20, zeichne eine Linie, erhöhe um 20, wiederhole, solange x kleiner als 400 ist.“

## while

`while` wiederholt einen Block, **solange** eine Bedingung wahr ist.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
  background(255);
  stroke(0);

  let x = 20;
  while (x < width) {
    line(x, 50, x, 250);
    x = x + 20;
  }
}
```

## Die Abbruchbedingung

Jede Schleife braucht einen Weg, zu enden. Fehlt die Zeile `x = x + 20`, bleibt `x` immer 20, die Bedingung immer wahr – und die Schleife läuft ewig. Der Browser friert dann ein, und das Notebook zeigt nichts mehr an. Lade in diesem Fall die Seite neu und korrigiere die Schleife.

Ein guter Prüfstein vor dem Ausführen: Ändert sich in der Schleife etwas, das die Bedingung irgendwann falsch macht?

## for

Weil das Muster „Startwert, Bedingung, Schritt“ so häufig ist, gibt es eine Kurzform, die alle drei Teile in eine Zeile packt:

<!-- #region -->
```javascript
for (let x = 20; x < width; x += 20) {
  line(x, 50, x, 250);
}
```
<!-- #endregion -->

Ablauf: Zuerst läuft `let x = 20` einmal. Dann wird `x < width` geprüft; ist sie wahr, läuft der Block, danach `x += 20`, und es geht wieder zur Prüfung.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
  background(20);
  noStroke();

  for (let i = 0; i < 10; i++) {
    fill(255, i * 25, 100);
    circle(20 + i * 40, height / 2, 10 + i * 4);
  }
}
```

`i++` ist die Kurzform von `i = i + 1`. Der Zähler `i` dient hier gleich doppelt: als Position und als Farbwert.

## Gültigkeitsbereich

Eine Variable gilt in dem Block `{ ... }`, in dem sie mit `let` oder `const` angelegt wurde, und in allen Blöcken darin. Den Zähler `i` aus `for (let i = 0; ...)` gibt es nur innerhalb der Schleife.

```python
%%p5 400 140
let global = "überall sichtbar";

function setup() {
  noCanvas();
  const lokal = "nur in setup";
  for (let i = 0; i < 2; i++) {
    print(i, global, "/", lokal);
  }
  print("Nach der Schleife ist i:", typeof i);
}
```

`typeof i` ergibt `undefined`: Nach der Schleife existiert `i` nicht mehr.

## Schleifen in draw

Eine Schleife läuft **innerhalb eines einzigen Bildes** vollständig durch. Wer zeigen will, wie sich etwas langsam aufbaut, braucht keine Schleife, sondern `draw` selbst – das wiederholt sich ja ohnehin. Innerhalb von `draw` dient eine Schleife dazu, in jedem Bild viele Dinge zu zeichnen.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(255);
  for (let x = 0; x <= width; x += 20) {
    // Je näher die Linie an der Maus, desto dicker
    const abstand = abs(x - mouseX);
    strokeWeight(map(abstand, 0, width, 8, 1));
    line(x, 0, x, height);
  }
}
```

## Verschachtelte Schleifen: ein Raster

Steht eine Schleife in einer anderen, läuft die innere für **jeden** Durchlauf der äußeren komplett durch. So entsteht aus Zeilen und Spalten ein Raster.

```python
%%p5 400 400
const zelle = 40;

function setup() {
  createCanvas(400, 400);
}

function draw() {
  background(255);
  noStroke();
  for (let y = 0; y < height; y += zelle) {
    for (let x = 0; x < width; x += zelle) {
      const d = dist(x + zelle / 2, y + zelle / 2, mouseX, mouseY);
      fill(map(d, 0, 300, 0, 255), 120, 200);
      rect(x, y, zelle - 2, zelle - 2);
    }
  }
}
```

`dist(x1, y1, x2, y2)` berechnet den Abstand zwischen zwei Punkten.

## Übung

1. Zeichne ein Schachbrett mit 8 × 8 Feldern. Tipp: Ein Feld ist dunkel, wenn `(spalte + zeile) % 2 === 0` – das Zeichen `%` liefert den Rest einer Division.
2. Zeichne konzentrische Kreise mit einer `while`-Schleife, deren Durchmesser von 400 bis 0 schrumpft.
3. Bonus: Lass im Raster nur die Zellen in der Nähe der Maus aufleuchten.

```python
%%p5 400 400
function setup() {
  createCanvas(400, 400);
}

function draw() {
  background(255);
}
```
