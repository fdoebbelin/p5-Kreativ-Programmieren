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

# 14 Spieleklassiker: Mauerbrecher

Oben steht eine bunte Mauer aus Steinen, unten ein Schläger. Ein Ball prallt hin und her, und jeder Stein, den er trifft, verschwindet. Fällt der Ball unten hinaus, kostet das ein Leben. Das Prinzip entstand Mitte der 1970er-Jahre als Ein-Personen-Variante der Tennisspiele aus Modul 12.

## Lernziele

- Du baust mit zwei verschachtelten Schleifen eine Mauer aus Objekten.
- Du erkennst genau, ob ein Kreis ein Rechteck berührt.
- Du entscheidest, ob der Ball einen Stein von oben oder von der Seite trifft.
- Du lenkst den Ball mit `sin` und `cos` in einen Winkel.
- Du steuerst den Ablauf mit Spielzuständen.

```python
%load_ext p5magic
```

## Das Spielprinzip

Der Schläger folgt der **Maus**, ein **Klick** startet den Ball. Die Teile:

1. **Die Mauer** aus vielen Steinen.
2. **Schläger und Ball**, mit Wartezustand vor dem Start.
3. **Kreis trifft Rechteck**: die genaue Berührungsprüfung.
4. **Abprallen am Schläger** im richtigen Winkel.
5. **Steine abräumen.**
6. **Alles zusammen** mit Punkten, Leben, Sieg und Niederlage.

## Teil 1: Die Mauer

Die Mauer hat 6 Reihen mit je 10 Steinen. Jeder Stein ist ein Objekt mit Position, Größe und Farbe, alle zusammen liegen in einem Array. Zwei verschachtelte Schleifen erzeugen sie: Die äußere zählt die Reihen, die innere die Spalten (vergleiche das Raster in Lektion 06).

Für die Farben benutzen wir einen anderen Farbraum. Mit `colorMode(HSB)` gibst du eine Farbe nicht als Rot-, Grün- und Blauanteil an, sondern als

- **Farbton** von 0 bis 360 (0 = Rot, 120 = Grün, 240 = Blau, wie auf einem Farbkreis),
- **Sättigung** von 0 bis 100 (0 = grau, 100 = kräftig),
- **Helligkeit** von 0 bis 100.

So bekommt jede Reihe mit einer einzigen Zahl ihre eigene Farbe.

```python
%%p5 600 450
const SPALTEN = 10;
const REIHEN = 6;
const STEIN_H = 20;

let steine = [];

function setup() {
  createCanvas(600, 450);
  const steinB = width / SPALTEN;
  for (let r = 0; r < REIHEN; r++) {
    for (let s = 0; s < SPALTEN; s++) {
      steine.push({
        x: s * steinB,
        y: 50 + r * STEIN_H,
        b: steinB,
        h: STEIN_H,
        farbton: r * 45, // jede Reihe 45° weiter auf dem Farbkreis
      });
    }
  }
}

function draw() {
  colorMode(RGB);
  background(15);
  noStroke();
  colorMode(HSB);
  for (const s of steine) {
    fill(s.farbton, 80, 95);
    rect(s.x + 1, s.y + 1, s.b - 2, s.h - 2, 3);
  }
}
```

`rect` mit einem fünften Wert rundet die Ecken ab. Wie bei der Schlange lässt `+ 1` / `- 2` eine Fuge zwischen den Steinen.

## Teil 2: Schläger und Ball

Der Ball soll nicht sofort losfliegen, sondern auf dem Schläger liegen, bis man klickt. Das Spiel hat also verschiedene **Zustände**, und je nach Zustand verhält es sich anders. Wir speichern den Zustand als Text in einer Variable:

| Zustand | Bedeutung |
|---|---|
| `"warten"` | Ball liegt auf dem Schläger, Klick startet |
| `"laeuft"` | Ball fliegt |

Später kommen noch `"verloren"` und `"gewonnen"` dazu.

Beim Abprallen an den Wänden steckt eine Falle. Die naheliegende Lösung `if (ball.x < ball.r) ball.vx *= -1` kehrt die Richtung jedes Mal um, wenn der Ball über dem Rand steht. Steckt er nach einem Schritt noch drin, dreht er im nächsten Bild wieder um und klebt zitternd an der Wand. Sicherer ist es, die Richtung festzulegen: An der linken Wand muss `vx` positiv werden, an der rechten negativ. Dafür gibt es `abs`, den Betrag einer Zahl.

```python
%%p5 600 450
let schlaeger, ball, zustand;

function setup() {
  createCanvas(600, 450);
  schlaeger = { b: 90, h: 12, y: height - 30 };
  ball = { x: 0, y: 0, vx: 0, vy: 0, r: 7 };
  zustand = "warten";
}

function mousePressed() {
  if (zustand === "warten") {
    ball.vx = random([-4, 4]); // zufällig nach links oder rechts
    ball.vy = -5;
    zustand = "laeuft";
  }
}

function draw() {
  background(15);
  const sx = constrain(mouseX - schlaeger.b / 2, 0, width - schlaeger.b);

  if (zustand === "warten") {
    ball.x = sx + schlaeger.b / 2; // Ball liegt mittig auf dem Schläger
    ball.y = schlaeger.y - ball.r;
  } else if (zustand === "laeuft") {
    ball.x += ball.vx;
    ball.y += ball.vy;
    if (ball.x < ball.r) ball.vx = abs(ball.vx);
    if (ball.x > width - ball.r) ball.vx = -abs(ball.vx);
    if (ball.y < ball.r) ball.vy = abs(ball.vy);
    if (ball.y > height + ball.r) zustand = "warten"; // unten hinaus
  }

  noStroke();
  fill(230);
  rect(sx, schlaeger.y, schlaeger.b, schlaeger.h, 4);
  circle(ball.x, ball.y, ball.r * 2);
}
```

`random([-4, 4])` wählt zufällig ein Element aus einem Array. Noch prallt der Ball nicht am Schläger ab, er fällt durch. Dafür brauchen wir zuerst eine bessere Berührungsprüfung.

## Teil 3: Kreis trifft Rechteck

In Modul 12 haben wir den Ball wie ein Quadrat behandelt. Für die Steine ist das zu ungenau, ein Ball würde einen Stein schon „treffen“, wenn er schräg an der Ecke vorbeifliegt. Die genaue Prüfung beruht auf einer einfachen Idee:

1. Suche den Punkt **im Rechteck**, der dem Kreismittelpunkt am nächsten liegt.
2. Ist dieser Punkt näher am Mittelpunkt als der Radius, berühren sich die beiden.

Den nächsten Punkt findet wieder `constrain`: Man klemmt die Koordinaten des Kreismittelpunkts in die Grenzen des Rechtecks.

Probiere es aus: Der Kreis hängt an der Maus, der gelbe Punkt ist der nächste Punkt im Rechteck. Führe den Kreis besonders an den Ecken entlang.

```python
%%p5 600 300
const stein = { x: 220, y: 110, b: 160, h: 60 };

function naechsterPunkt(k, r) {
  return {
    x: constrain(k.x, r.x, r.x + r.b),
    y: constrain(k.y, r.y, r.y + r.h),
  };
}

function kollidiert(k, r) {
  const p = naechsterPunkt(k, r);
  return dist(k.x, k.y, p.x, p.y) < k.r;
}

function setup() {
  createCanvas(600, 300);
}

function draw() {
  background(15);
  const kreis = { x: mouseX, y: mouseY, r: 30 };
  const p = naechsterPunkt(kreis, stein);

  noStroke();
  fill(kollidiert(kreis, stein) ? color(230, 80, 80) : color(80, 140, 230));
  rect(stein.x, stein.y, stein.b, stein.h);

  noFill();
  stroke(255);
  circle(kreis.x, kreis.y, kreis.r * 2);
  stroke(255, 220, 0);
  line(kreis.x, kreis.y, p.x, p.y);
  noStroke();
  fill(255, 220, 0);
  circle(p.x, p.y, 8);
}
```

Liegt der Kreismittelpunkt im Rechteck, ist der nächste Punkt der Mittelpunkt selbst, der Abstand ist 0. Liegt er seitlich daneben, wird nur eine Koordinate geklemmt. Bei einer Ecke werden beide geklemmt. Diese eine Funktion deckt also alle Fälle ab.

## Teil 4: Abprallen am Schläger

Wie in Modul 12 soll die Trefferstelle den Winkel bestimmen. Diesmal machen wir es genauer: Das **Tempo** des Balls bleibt immer gleich, nur seine **Richtung** ändert sich.

- `treffer` läuft von `-1` (linker Rand) über `0` (Mitte) bis `+1` (rechter Rand).
- Daraus wird ein Winkel von bis zu 60° zur Senkrechten: `winkel = treffer * radians(60)`. `radians` rechnet Grad ins Bogenmaß um, das `sin` und `cos` erwarten.
- Das Tempo ist die Länge des Geschwindigkeitspfeils, nach Pythagoras `sqrt(vx² + vy²)`. In JavaScript schreibt man `vx ** 2` für „hoch 2“.
- Mit `sin` und `cos` (Lektion 11) zerlegen wir Tempo und Winkel wieder in `vx` und `vy`.

<!-- #region -->
```javascript
const treffer = (ball.x - (sx + schlaeger.b / 2)) / (schlaeger.b / 2);
const tempo = sqrt(ball.vx ** 2 + ball.vy ** 2);
const winkel = treffer * radians(60);
ball.vx = tempo * sin(winkel);
ball.vy = -tempo * cos(winkel);   // minus: nach oben
```
<!-- #endregion -->

Geprüft wird nur, solange der Ball **nach unten** fliegt (`ball.vy > 0`). Sonst könnte er nach dem Abprallen, noch im Schläger steckend, ein zweites Mal abprallen.

```python
%%p5 600 450
let schlaeger, ball, zustand;

function setup() {
  createCanvas(600, 450);
  schlaeger = { b: 90, h: 12, y: height - 30 };
  ball = { x: 0, y: 0, vx: 0, vy: 0, r: 7 };
  zustand = "warten";
}

function kollidiert(k, r) {
  const nx = constrain(k.x, r.x, r.x + r.b);
  const ny = constrain(k.y, r.y, r.y + r.h);
  return dist(k.x, k.y, nx, ny) < k.r;
}

function mousePressed() {
  if (zustand === "warten") {
    ball.vx = random([-4, 4]);
    ball.vy = -5;
    zustand = "laeuft";
  }
}

function draw() {
  background(15);
  const sx = constrain(mouseX - schlaeger.b / 2, 0, width - schlaeger.b);

  if (zustand === "warten") {
    ball.x = sx + schlaeger.b / 2;
    ball.y = schlaeger.y - ball.r;
  } else if (zustand === "laeuft") {
    ball.x += ball.vx;
    ball.y += ball.vy;
    if (ball.x < ball.r) ball.vx = abs(ball.vx);
    if (ball.x > width - ball.r) ball.vx = -abs(ball.vx);
    if (ball.y < ball.r) ball.vy = abs(ball.vy);

    const sRect = { x: sx, y: schlaeger.y, b: schlaeger.b, h: schlaeger.h };
    if (ball.vy > 0 && kollidiert(ball, sRect)) {
      const treffer = (ball.x - (sx + schlaeger.b / 2)) / (schlaeger.b / 2);
      const tempo = sqrt(ball.vx ** 2 + ball.vy ** 2);
      const winkel = treffer * radians(60);
      ball.vx = tempo * sin(winkel);
      ball.vy = -tempo * cos(winkel);
    }

    if (ball.y > height + ball.r) zustand = "warten";
  }

  noStroke();
  fill(230);
  rect(sx, schlaeger.y, schlaeger.b, schlaeger.h, 4);
  circle(ball.x, ball.y, ball.r * 2);
}
```

## Teil 5: Steine abräumen

Trifft der Ball einen Stein, verschwindet der Stein, und der Ball prallt ab. Doch in welche Richtung? Kommt der Ball von unten oder oben, kehrt sich `vy` um. Trifft er den Stein an der **Seite**, muss sich dagegen `vx` umkehren.

Der nächste Punkt aus Teil 3 verrät, welcher Fall vorliegt. Liegt seine y-Koordinate **echt zwischen** Ober- und Unterkante des Steins, hat der Ball die Seite getroffen. Sonst traf er Ober- oder Unterkante (oder eine Ecke).

Beim Entfernen aus dem Array laufen wir **rückwärts**, wie in Lektion 09. Mit `break` hören wir nach dem ersten Treffer auf: Pro Bild räumt der Ball höchstens einen Stein ab, sonst würde er bei zwei Steinen gleichzeitig zweimal umkehren und einfach weiterfliegen.

Klicke, um den Ball zu starten. In diesem Teil fällt er unten nicht hinaus, sondern prallt ab, damit du in Ruhe zusehen kannst.

```python
%%p5 600 450
const SPALTEN = 10;
const REIHEN = 6;
const STEIN_H = 20;

let ball, steine;

function setup() {
  createCanvas(600, 450);
  ball = { x: width / 2, y: height - 40, vx: 3, vy: -5, r: 7 };
  steine = [];
  const steinB = width / SPALTEN;
  for (let r = 0; r < REIHEN; r++) {
    for (let s = 0; s < SPALTEN; s++) {
      steine.push({ x: s * steinB, y: 50 + r * STEIN_H, b: steinB, h: STEIN_H, farbton: r * 45 });
    }
  }
  noLoop(); // wartet auf den Klick
}

function mousePressed() {
  loop();
}

function naechsterPunkt(k, r) {
  return { x: constrain(k.x, r.x, r.x + r.b), y: constrain(k.y, r.y, r.y + r.h) };
}

function draw() {
  colorMode(RGB);
  background(15);

  ball.x += ball.vx;
  ball.y += ball.vy;
  if (ball.x < ball.r) ball.vx = abs(ball.vx);
  if (ball.x > width - ball.r) ball.vx = -abs(ball.vx);
  if (ball.y < ball.r) ball.vy = abs(ball.vy);
  if (ball.y > height - ball.r) ball.vy = -abs(ball.vy); // nur in diesem Teil

  for (let i = steine.length - 1; i >= 0; i--) {
    const s = steine[i];
    const p = naechsterPunkt(ball, s);
    if (dist(ball.x, ball.y, p.x, p.y) < ball.r) {
      if (p.y > s.y && p.y < s.y + s.h) ball.vx *= -1; // Seite
      else ball.vy *= -1;                               // oben/unten
      steine.splice(i, 1);
      break;
    }
  }

  noStroke();
  colorMode(HSB);
  for (const s of steine) {
    fill(s.farbton, 80, 95);
    rect(s.x + 1, s.y + 1, s.b - 2, s.h - 2, 3);
  }
  colorMode(RGB);
  fill(230);
  circle(ball.x, ball.y, ball.r * 2);
}
```

`noLoop()` hält die Bildschleife an, `loop()` startet sie wieder. So steht das Bild still, bis du klickst.

## Teil 6: Alles zusammen

Jetzt verbinden wir alles und ergänzen Punkte, Leben und zwei weitere Zustände:

| Zustand | Bedeutung | Klick bewirkt |
|---|---|---|
| `"warten"` | Ball liegt auf dem Schläger | Ball startet |
| `"laeuft"` | Ball fliegt | nichts |
| `"verloren"` | keine Leben mehr | neues Spiel |
| `"gewonnen"` | alle Steine abgeräumt | neues Spiel |

Fällt der Ball hinaus, gibt es ein Leben weniger. Solange noch Leben übrig sind, geht es zurück in `"warten"`.

```python
%%p5 600 450
const SPALTEN = 10;
const REIHEN = 6;
const STEIN_H = 20;

let schlaeger, ball, steine;
let leben, punkte, zustand;

function setup() {
  createCanvas(600, 450);
  neustart();
}

function neustart() {
  schlaeger = { b: 90, h: 12, y: height - 30 };
  leben = 3;
  punkte = 0;
  steine = [];
  const steinB = width / SPALTEN;
  for (let r = 0; r < REIHEN; r++) {
    for (let s = 0; s < SPALTEN; s++) {
      steine.push({ x: s * steinB, y: 50 + r * STEIN_H, b: steinB, h: STEIN_H, farbton: r * 45 });
    }
  }
  ballZuruecksetzen();
}

function ballZuruecksetzen() {
  ball = { x: 0, y: 0, vx: 0, vy: 0, r: 7 };
  zustand = "warten";
}

function mousePressed() {
  if (zustand === "warten") {
    ball.vx = random([-4, 4]);
    ball.vy = -5;
    zustand = "laeuft";
  } else if (zustand === "verloren" || zustand === "gewonnen") {
    neustart();
  }
}

function naechsterPunkt(k, r) {
  return { x: constrain(k.x, r.x, r.x + r.b), y: constrain(k.y, r.y, r.y + r.h) };
}

function kollidiert(k, r) {
  const p = naechsterPunkt(k, r);
  return dist(k.x, k.y, p.x, p.y) < k.r;
}

function draw() {
  colorMode(RGB);
  background(15);
  const sx = constrain(mouseX - schlaeger.b / 2, 0, width - schlaeger.b);

  if (zustand === "warten") {
    ball.x = sx + schlaeger.b / 2;
    ball.y = schlaeger.y - ball.r;
  } else if (zustand === "laeuft") {
    bewegeBall(sx);
  }

  zeichne(sx);
}

function bewegeBall(sx) {
  ball.x += ball.vx;
  ball.y += ball.vy;

  // Wände
  if (ball.x < ball.r) ball.vx = abs(ball.vx);
  if (ball.x > width - ball.r) ball.vx = -abs(ball.vx);
  if (ball.y < ball.r) ball.vy = abs(ball.vy);

  // Schläger
  const sRect = { x: sx, y: schlaeger.y, b: schlaeger.b, h: schlaeger.h };
  if (ball.vy > 0 && kollidiert(ball, sRect)) {
    const treffer = (ball.x - (sx + schlaeger.b / 2)) / (schlaeger.b / 2);
    const tempo = sqrt(ball.vx ** 2 + ball.vy ** 2);
    const winkel = treffer * radians(60);
    ball.vx = tempo * sin(winkel);
    ball.vy = -tempo * cos(winkel);
  }

  // Steine
  for (let i = steine.length - 1; i >= 0; i--) {
    const s = steine[i];
    if (kollidiert(ball, s)) {
      const p = naechsterPunkt(ball, s);
      if (p.y > s.y && p.y < s.y + s.h) ball.vx *= -1;
      else ball.vy *= -1;
      steine.splice(i, 1);
      punkte += 10;
      break;
    }
  }

  // unten hinaus
  if (ball.y > height + ball.r) {
    leben--;
    if (leben > 0) ballZuruecksetzen();
    else zustand = "verloren";
  }
  if (steine.length === 0) zustand = "gewonnen";
}

function zeichne(sx) {
  noStroke();
  colorMode(HSB);
  for (const s of steine) {
    fill(s.farbton, 80, 95);
    rect(s.x + 1, s.y + 1, s.b - 2, s.h - 2, 3);
  }
  colorMode(RGB);
  fill(230);
  rect(sx, schlaeger.y, schlaeger.b, schlaeger.h, 4);
  if (zustand !== "verloren") circle(ball.x, ball.y, ball.r * 2);

  textSize(16);
  textAlign(LEFT, TOP);
  text("Punkte: " + punkte, 10, 12);
  textAlign(RIGHT, TOP);
  text("Leben: " + leben, width - 10, 12);

  textAlign(CENTER, CENTER);
  textSize(26);
  if (zustand === "warten") text("Klick zum Starten", width / 2, height / 2 + 60);
  if (zustand === "verloren") text("Verloren – Klick für Neustart", width / 2, height / 2 + 60);
  if (zustand === "gewonnen") text("Gewonnen! – Klick für Neustart", width / 2, height / 2 + 60);
}
```

Am Anfang von `draw` steht `colorMode(RGB)`. Das ist nötig, weil `zeichne` zwischendurch auf `HSB` umschaltet. Ohne das Zurückschalten würde `background(15)` im nächsten Bild als HSB-Farbe gelesen.

## Übung

1. Die oberen Reihen sind mehr wert: 60 Punkte für die oberste, 10 für die unterste. Tipp: Speichere die Reihe `r` im Stein-Objekt.
2. Jeder Stein der obersten Reihe braucht zwei Treffer. Nach dem ersten wird er dunkler.
3. Der Ball wird mit jedem zehnten abgeräumten Stein etwas schneller.
4. Bonus: Ein abgeräumter Stein lässt manchmal ein Extra fallen. Wer es mit dem Schläger fängt, bekommt für 10 Sekunden einen breiteren Schläger.

```python
%%p5 600 450
// Kopiere das fertige Spiel hierher und erweitere es.
function setup() {
  createCanvas(600, 450);
}

function draw() {
  background(15);
}
```
