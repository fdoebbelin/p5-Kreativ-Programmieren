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

# 04 Variablen

Ein Programm muss sich Dinge merken: wo ein Ball gerade ist, wie viele Punkte jemand hat, welche Farbe als Nächstes kommt. Dafür gibt es Variablen.

## Lernziele

- Du deklarierst Variablen mit `let` und `const` und änderst ihren Wert.
- Du unterscheidest eigene Variablen von Systemvariablen wie `width` oder `mouseX`.
- Du rechnest Werte mit `map` von einem Bereich in einen anderen um.
- Du bringst mit `random` Abwechslung in einen Sketch.

```python
%load_ext p5magic
```

## Was ist eine Variable?

Eine Variable ist ein **benannter Speicherplatz**. Du gibst ihr einen Namen, legst einen Wert hinein und kannst ihn später lesen oder ersetzen.

<!-- #region -->
```javascript
let x = 0;        // deklarieren und mit 0 belegen
x = x + 5;        // Wert lesen, 5 addieren, zurückschreiben
x += 5;           // Kurzform derselben Rechnung
const groesse = 50; // const: Wert ändert sich nie
```
<!-- #endregion -->

- `let` für Werte, die sich ändern.
- `const` für Werte, die gleich bleiben. Versuchst du, eine `const` neu zu belegen, meldet JavaScript einen Fehler.
- Namen beginnen mit einem Buchstaben, enthalten keine Leerzeichen und unterscheiden Groß- und Kleinschreibung: `ballX` und `ballx` sind zwei verschiedene Variablen.

## Wo eine Variable steht, entscheidet, wie lange sie lebt

Eine Variable, die **außerhalb** aller Funktionen steht, ist *global*: `setup` und `draw` sehen sie, und sie behält ihren Wert von Bild zu Bild. Genau das braucht eine Bewegung.

```python
%%p5 400 200
let ballX = 0;

function setup() {
  createCanvas(400, 200);
}

function draw() {
  background(240);
  fill(255, 0, 100);
  circle(ballX, 100, 40);
  ballX = ballX + 2;
}
```

Steht `let ballX = 0;` dagegen **innerhalb** von `draw`, wird die Variable in jedem Bild neu angelegt und wieder auf 0 gesetzt – der Ball rührt sich nicht. Probiere es aus, indem du die Zeile in `draw` verschiebst.

## Schritt für Schritt wie der Computer denken

Bevor du einen Sketch startest, lohnt es sich, ihn im Kopf durchzuspielen. Was steht nach drei Durchläufen von `draw` in den Variablen?

```python
%%p5 400 140
let a = 10;
let b = 3;

function setup() {
  createCanvas(400, 40);
  frameRate(2);   // nur zwei Bilder pro Sekunde, damit man mitlesen kann
}

function draw() {
  a = a + b;
  b = b * 2;
  print("Bild", frameCount, "→ a =", a, " b =", b);
  if (frameCount === 4) {
    noLoop();     // nach vier Bildern anhalten
  }
}
```

Schreibe deine Vermutung auf, bevor du die Zelle ausführst.

## Systemvariablen

Einige Variablen stellt p5.js selbst bereit und aktualisiert sie laufend. Du liest sie nur, du belegst sie nicht selbst.

| Variable | Bedeutung |
|---|---|
| `width`, `height` | Größe der Leinwand |
| `mouseX`, `mouseY` | aktuelle Mausposition |
| `pmouseX`, `pmouseY` | Mausposition im vorigen Bild |
| `mouseIsPressed` | `true`, solange eine Maustaste gedrückt ist |
| `key` | zuletzt gedrückte Taste |
| `frameCount` | Anzahl gezeichneter Bilder |

Wer `width` und `height` statt fester Zahlen verwendet, bekommt einen Sketch, der bei jeder Leinwandgröße funktioniert.

## Mehrere Werte bündeln: Objekte

Gehören mehrere Werte zusammen – etwa Position, Größe und Farbe eines Balls –, fasst ein **Objekt** sie unter einem Namen zusammen. Auf die einzelnen Werte greifst du mit einem Punkt zu.

```python
%%p5 400 200
const ball = {
  x: 50,
  y: 100,
  d: 40,
  tempo: 3,
};

function setup() {
  createCanvas(400, 200);
}

function draw() {
  background(240);
  fill(0, 150, 255);
  circle(ball.x, ball.y, ball.d);
  ball.x = ball.x + ball.tempo;
}
```

Obwohl `ball` eine `const` ist, darfst du `ball.x` ändern: `const` verhindert nur, dass `ball` auf ein anderes Objekt zeigt. In Lektion 08 wird aus dieser Idee eine eigene Klasse.

## map: Bereiche umrechnen

Oft passt ein Wert nicht zu dem, was du brauchst. `mouseX` läuft von 0 bis 400, eine Farbe aber von 0 bis 255. `map(wert, vonMin, vonMax, nachMin, nachMax)` rechnet um:

```python
%%p5 400 200
function setup() {
  createCanvas(400, 200);
}

function draw() {
  const rot = map(mouseX, 0, width, 0, 255);
  const groesse = map(mouseY, 0, height, 10, 180);
  background(rot, 50, 255 - rot);
  fill(255);
  circle(width / 2, height / 2, groesse);
}
```

## random: Abwechslung

`random(min, max)` liefert eine zufällige Kommazahl zwischen `min` und `max`. Mit `random(max)` beginnt der Bereich bei 0. Jeder Aufruf ergibt eine neue Zahl.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
  background(20);
  noStroke();
}

function draw() {
  fill(random(100, 255), random(50, 150), random(200, 255), 120);
  circle(random(width), random(height), random(5, 40));
}
```

## Übung

1. Lass einen Ball von links nach rechts rollen und dabei **wachsen**: Lege eine zweite Variable für den Durchmesser an.
2. Lass die Hintergrundfarbe mit `map` von `mouseY` abhängen.
3. Bonus: Setze den Ball wieder an den linken Rand, sobald du die Maus klickst (`mousePressed`).

```python
%%p5 400 200
let x = 0;

function setup() {
  createCanvas(400, 200);
}

function draw() {
  background(240);
  circle(x, 100, 30);
  x = x + 1;
}
```
