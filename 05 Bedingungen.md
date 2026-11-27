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

# 05 Bedingungen

Ein Programm, das immer dasselbe tut, ist langweilig. Mit Bedingungen trifft es Entscheidungen: Ist die Maus links oder rechts? Hat der Ball den Rand erreicht?

## Lernziele

- Du formulierst Vergleiche, die `true` oder `false` ergeben.
- Du verzweigst mit `if`, `else if` und `else`.
- Du verknüpfst Bedingungen mit `&&` und `||`.
- Du lässt einen Ball an den Rändern abprallen.

```python
%load_ext p5magic
```

## Wahr oder falsch

Ein Vergleich ergibt einen **Wahrheitswert** (*Boolean*): `true` oder `false`.

| Operator | Bedeutung |
|---|---|
| `>` `<` | größer, kleiner |
| `>=` `<=` | größer oder gleich, kleiner oder gleich |
| `===` | gleich |
| `!==` | ungleich |

JavaScript kennt auch `==` und `!=`. Diese wandeln Werte vor dem Vergleich um, sodass etwa `5 == "5"` wahr ist. Bleib bei `===` und `!==`, dann gibt es keine Überraschungen.

## if, else if, else

<!-- #region -->
```javascript
if (bedingung) {
  // läuft, wenn die Bedingung wahr ist
} else if (andereBedingung) {
  // läuft, wenn die erste falsch und diese wahr ist
} else {
  // läuft, wenn keine zutrifft
}
```
<!-- #endregion -->

Die Bedingungen werden von oben nach unten geprüft; nur der **erste** passende Block läuft.

```python
%%p5 400 200
function setup() {
  createCanvas(400, 200);
  textAlign(CENTER, CENTER);
  textSize(24);
}

function draw() {
  if (mouseX < width / 3) {
    background(255, 120, 120);
    text("links", width / 2, height / 2);
  } else if (mouseX < 2 * width / 3) {
    background(120, 255, 120);
    text("Mitte", width / 2, height / 2);
  } else {
    background(120, 120, 255);
    text("rechts", width / 2, height / 2);
  }
}
```

## Ein Beispiel ohne Grafik: Noten

Bedingungen sind nicht auf Bilder beschränkt. Diese Funktion wandelt Prozentpunkte in eine Schulnote um. Funktionen mit `return` lernst du in Lektion 07 genauer kennen.

```python
%%p5 400 140
function note(punkte) {
  if (punkte >= 92) {
    return "sehr gut";
  } else if (punkte >= 81) {
    return "gut";
  } else if (punkte >= 67) {
    return "befriedigend";
  } else if (punkte >= 50) {
    return "ausreichend";
  } else {
    return "nicht bestanden";
  }
}

function setup() {
  noCanvas();
  for (const p of [97, 85, 70, 51, 20]) {
    print(p, "Punkte:", note(p));
  }
}
```

Was passiert, wenn du die Reihenfolge der Bedingungen umdrehst und mit `>= 50` beginnst?

## Logische Verknüpfungen

- `&&` (und): beide Bedingungen müssen wahr sein.
- `||` (oder): mindestens eine muss wahr sein.
- `!` (nicht): kehrt einen Wahrheitswert um.

Damit lässt sich prüfen, ob die Maus über einem Rechteck schwebt – ein sogenannter *Rollover*:

```python
%%p5 400 300
const feld = { x: 120, y: 90, b: 160, h: 120 };

function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(240);

  const drueber =
    mouseX > feld.x && mouseX < feld.x + feld.b &&
    mouseY > feld.y && mouseY < feld.y + feld.h;

  if (drueber && mouseIsPressed) {
    fill(255, 80, 0);
  } else if (drueber) {
    fill(255, 180, 0);
  } else {
    fill(200);
  }
  rect(feld.x, feld.y, feld.b, feld.h);
}
```

Der Vergleich ist in einer eigenen Variable `drueber` gespeichert. Das macht die Bedingungen darunter lesbarer.

## Boolesche Variablen als Schalter

Eine Variable, die `true` oder `false` speichert, merkt sich einen Zustand – etwa, ob das Licht an ist. Mit `!` wird daraus ein Schalter:

```python
%%p5 400 200
let lichtAn = false;

function setup() {
  createCanvas(400, 200);
}

function draw() {
  if (lichtAn) {
    background(255, 240, 150);
  } else {
    background(30);
  }
  fill(lichtAn ? 0 : 255);
  text("Klick schaltet das Licht", 20, 30);
}

function mousePressed() {
  lichtAn = !lichtAn;
}
```

`bedingung ? a : b` ist eine Kurzform für „wenn ja, dann `a`, sonst `b`“.

## Der springende Ball

Ein Ball bewegt sich, indem in jedem Bild seine Geschwindigkeit zur Position addiert wird. Erreicht er einen Rand, kehrt sich die Geschwindigkeit um. Mit einer kleinen **Schwerkraft**, die die y-Geschwindigkeit in jedem Bild etwas erhöht, wird daraus ein Wurf.

```python
%%p5 400 300
let x = 50;
let y = 50;
let vx = 3;
let vy = 0;
const schwerkraft = 0.3;
const d = 30;

function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(240, 240, 255, 80);   // halbdurchsichtig: zieht eine Spur

  x = x + vx;
  y = y + vy;
  vy = vy + schwerkraft;

  if (x > width - d / 2 || x < d / 2) {
    vx = -vx;
  }
  if (y > height - d / 2) {
    y = height - d / 2;
    vy = -vy * 0.9;                // jeder Aufprall kostet etwas Energie
  }

  fill(255, 60, 60);
  noStroke();
  circle(x, y, d);
}

function mousePressed() {
  x = mouseX;
  y = mouseY;
  vy = 0;
}
```

Klicke irgendwo hin, um den Ball neu fallen zu lassen.

## Übung

1. Ändere den springenden Ball so, dass er bei jedem Abprall an der Seitenwand eine neue Zufallsfarbe bekommt. Tipp: Speichere die Farbe in Variablen.
2. Baue drei nebeneinanderliegende Rollover-Felder. Jedes leuchtet in einer anderen Farbe auf.
3. Bonus: Der Ball soll nach dem Ausrollen liegen bleiben, statt endlos zu zittern. Setze `vy` auf 0, wenn er sehr langsam ist.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(240);
}
```
