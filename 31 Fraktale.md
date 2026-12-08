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

# 31 Fraktale

Ein Farn besteht aus Wedeln, die wie kleine Farne aussehen. Eine Küstenlinie sieht aus der Nähe so zerklüftet aus wie aus der Ferne. Solche Formen, die sich in sich selbst wiederholen, heißen **Fraktale**. In Lektion 11 hast du mit einer rekursiven Funktion einen ersten Baum gezeichnet. Hier lernst du drei Werkzeuge kennen, mit denen sich Fraktale bauen lassen: die rekursive Funktion, die schrittweise Ersetzung von Linien und die **L-Systeme**, eine kleine Sprache zum Beschreiben von Pflanzen.

## Lernziele

- Du schreibst rekursive Funktionen mit einer sicheren Abbruchbedingung.
- Du verwendest `randomSeed`, damit Zufall in jedem Bild gleich ausfällt.
- Du baust die Koch-Kurve, indem du Linien schrittweise durch kleinere Linien ersetzt.
- Du erzeugst mit Ersetzungsregeln lange Zeichenketten und liest sie als Zeichenbefehle.
- Du nutzt `push` und `pop` als Stapel, um zu Verzweigungen zurückzukehren.

```python
%load_ext p5magic
```

## Teil 1: Kreise in Kreisen

Erinnerung an Lektion 11: Eine **rekursive** Funktion ruft sich selbst auf, jedes Mal mit kleineren Werten, bis eine **Abbruchbedingung** greift. Diese Funktion zeichnet einen Kreis und ruft sich danach für zwei halb so große Kreise links und rechts auf. Ein Klick fügt zwei weitere Kreise oben und unten hinzu.

Mit `maxTiefe` siehst du, wie das Bild Stufe für Stufe entsteht. Die Maus wählt, wie viele Stufen gezeichnet werden.

```python
%%p5 500 500
let vierfach = false;

function setup() {
  createCanvas(500, 500);
}

function mousePressed() {
  vierfach = !vierfach;
}

function kreis(x, y, d, tiefe, maxTiefe) {
  stroke(40, 90, 200);
  noFill();
  circle(x, y, d);
  if (tiefe < maxTiefe && d > 4) {
    kreis(x - d / 2, y, d / 2, tiefe + 1, maxTiefe);
    kreis(x + d / 2, y, d / 2, tiefe + 1, maxTiefe);
    if (vierfach) {
      kreis(x, y - d / 2, d / 2, tiefe + 1, maxTiefe);
      kreis(x, y + d / 2, d / 2, tiefe + 1, maxTiefe);
    }
  }
}

function draw() {
  background(250);
  const maxTiefe = floor(map(mouseX, 0, width, 0, 8, true));
  kreis(width / 2, height / 2, 250, 0, maxTiefe);
  noStroke();
  fill(0);
  text("Stufen: " + maxTiefe + "   (Maus waagrecht, Klick: zwei oder vier Kinder)", 8, 18);
}
```

Zähle mit: Bei zwei Kindern verdoppelt sich die Zahl der Kreise mit jeder Stufe. Nach 8 Stufen wären es schon 511 Kreise, bei vier Kindern sogar 87 381. Die Bedingung `d > 4` bremst das: Kreise, die kleiner als 4 Pixel wären, werden gar nicht erst zerlegt. Sie sorgt auch dafür, dass die Rekursion sicher endet, selbst wenn `maxTiefe` sehr groß wäre.

## Teil 2: Ein lebendiger Baum

Der Baum aus Lektion 11 ist perfekt symmetrisch. Echte Bäume sind es nicht. Wir lassen deshalb den Zufall Länge und Winkel jedes Astes etwas verändern. Dabei entsteht ein Problem: `draw` zeichnet den Baum 60-mal pro Sekunde neu, jedes Mal mit anderen Zufallszahlen, und der Baum flackert.

Die Lösung ist `randomSeed(zahl)`. Danach liefert `random` immer dieselbe Folge von Zahlen. Rufen wir es am Anfang jedes Bildes mit derselben Zahl auf, sieht der Baum jedes Mal gleich aus. Ein Klick wählt eine neue Zahl und damit einen neuen Baum.

Damit sich der Baum trotzdem bewegt, biegt ein Wind die Äste. Er kommt aus `noise` und ist deshalb sanft. Dünne Äste biegen sich stärker als dicke.

```python
%%p5 500 500
let samen = 1;

function setup() {
  createCanvas(500, 500);
}

function mousePressed() {
  samen = floor(random(10000));
}

function ast(laenge, dicke) {
  strokeWeight(dicke);
  stroke(70, 45, 25);
  line(0, 0, 0, -laenge);
  translate(0, -laenge);

  if (laenge < 10) {
    noStroke();
    fill(80, 160, 60, 160);
    circle(0, 0, 8);
    return;
  }

  const wind = (noise(frameCount * 0.01) - 0.5) * 0.5 / dicke;
  const anzahl = random() < 0.3 ? 3 : 2;
  for (let i = 0; i < anzahl; i++) {
    push();
    rotate(random(-0.6, 0.6) + wind);
    ast(laenge * random(0.6, 0.8), dicke * 0.7);
    pop();
  }
}

function draw() {
  background(225, 235, 245);
  randomSeed(samen);
  translate(width / 2, height);
  ast(120, 14);
  resetMatrix();
  noStroke();
  fill(0);
  text("Klick: neuer Baum", 8, 18);
}
```

Statt der Tiefe bestimmt hier die Länge das Ende: Ist ein Ast kürzer als 10, wird ein Blatt gezeichnet und die Funktion mit `return` sofort verlassen.

## Teil 3: Die Koch-Kurve

Eine ganz andere Art, Fraktale zu bauen: Man beginnt mit einer Linie und ersetzt sie durch vier kürzere Linien mit einer Zacke in der Mitte. Jede dieser vier Linien wird wieder ersetzt, und so weiter. Das ist die **Koch-Kurve**, die der Mathematiker Helge von Koch 1904 beschrieb.

Eine Linie von `a` nach `b` wird so zerlegt:

<!-- #region -->
```javascript
const v = p5.Vector.sub(b, a).div(3);       // ein Drittel der Linie
const p1 = p5.Vector.add(a, v);              // nach einem Drittel
const p3 = p5.Vector.add(p1, v);             // nach zwei Dritteln
const spitze = p5.Vector.add(p1, v.copy().rotate(-PI / 3));  // Zacke nach außen
// neue Linien: a→p1, p1→spitze, spitze→p3, p3→b
```
<!-- #endregion -->

Die Linien speichern wir als Paare von Vektoren in einem Array. Jeder Klick ersetzt alle Linien auf einmal. Beginnt man mit einem Dreieck, entsteht die **Koch-Schneeflocke**.

```python
%%p5 500 500
let linien = [];
let stufe = 0;

function zerlegen(a, b) {
  const v = p5.Vector.sub(b, a).div(3);
  const p1 = p5.Vector.add(a, v);
  const p3 = p5.Vector.add(p1, v);
  const spitze = p5.Vector.add(p1, v.copy().rotate(-PI / 3));
  return [[a, p1], [p1, spitze], [spitze, p3], [p3, b]];
}

function neuStarten() {
  const r = 190;
  const ecken = [];
  for (let i = 0; i < 3; i++) {
    const winkel = -HALF_PI + i * TWO_PI / 3;
    ecken.push(createVector(width / 2 + r * cos(winkel), height / 2 + 30 + r * sin(winkel)));
  }
  linien = [[ecken[0], ecken[1]], [ecken[1], ecken[2]], [ecken[2], ecken[0]]];
  stufe = 0;
}

function setup() {
  createCanvas(500, 500);
  neuStarten();
}

function mousePressed() {
  if (stufe >= 6) {
    neuStarten();
    return;
  }
  let neu = [];
  for (const [a, b] of linien) {
    neu = neu.concat(zerlegen(a, b));
  }
  linien = neu;
  stufe++;
}

function draw() {
  background(250);
  stroke(40, 90, 200);
  strokeWeight(1.5);
  for (const [a, b] of linien) line(a.x, a.y, b.x, b.y);
  noStroke();
  fill(0);
  text("Stufe " + stufe + ": " + linien.length + " Linien   (Klick: nächste Stufe)", 8, 18);
}
```

`for (const [a, b] of linien)` packt jedes Paar direkt in zwei Variablen aus. Diese Schreibweise heißt **Destrukturierung**, Modul 35 stellt sie genauer vor.

Bemerkenswert: Mit jeder Stufe wird der Umfang um ein Drittel länger. Nach unendlich vielen Stufen wäre er unendlich lang, obwohl die Flocke immer in denselben Kreis passt.

## Teil 4: L-Systeme – Pflanzen als Text

1968 suchte der Biologe Aristid Lindenmayer eine Sprache, um das Wachstum von Pflanzen zu beschreiben. Seine Idee: Eine Pflanze ist eine **Zeichenkette**, und Wachstum heißt, Buchstaben nach festen **Regeln** durch längere Ketten zu ersetzen. Man beginnt mit einem Startwort, dem **Axiom**.

Ein Beispiel mit Axiom `A` und den Regeln `A → AB` und `B → A`:

<!-- #region -->
```
Generation 0: A
Generation 1: AB
Generation 2: ABA
Generation 3: ABAAB
Generation 4: ABAABABA
```
<!-- #endregion -->

Die Regeln speichern wir in einem Objekt: `{ A: "AB", B: "A" }`. Für jeden Buchstaben schauen wir nach, ob es eine Regel gibt. Wenn nicht, bleibt er stehen. Zähle die Längen: 1, 2, 3, 5, 8, 13… Das sind die Fibonacci-Zahlen.

```python
%%p5 600 300
const axiom = "A";
const regeln = { A: "AB", B: "A" };
let woerter = [axiom];

function erzeugen(wort) {
  let neu = "";
  for (const zeichen of wort) {
    neu += regeln[zeichen] ?? zeichen;   // Regel oder Zeichen selbst
  }
  return neu;
}

function setup() {
  createCanvas(600, 300);
  for (let i = 0; i < 9; i++) woerter.push(erzeugen(woerter[woerter.length - 1]));
}

function draw() {
  background(250);
  textFont("monospace");
  textSize(14);
  for (let i = 0; i < woerter.length; i++) {
    const w = woerter[i];
    fill(0);
    text(i + ":", 8, 24 + i * 28);
    // jedes Zeichen als farbiges Kästchen
    for (let j = 0; j < w.length; j++) {
      fill(w[j] === "A" ? color(40, 90, 200) : color(220, 120, 0));
      noStroke();
      rect(40 + j * 6.5, 12 + i * 28, 5.5, 16);
    }
    fill(0);
    text(w.length, 40 + w.length * 6.5 + 8, 24 + i * 28);
  }
}
```

`regeln[zeichen] ?? zeichen` liest sich: „die Regel für dieses Zeichen, und falls es keine gibt (`undefined`), das Zeichen selbst“. Der Operator `??` heißt **Nullish Coalescing**.

## Teil 5: Die Schildkröte liest mit

Jetzt bekommen die Buchstaben eine Bedeutung als Zeichenbefehle. Stell dir eine Schildkröte vor, die einen Stift hinter sich herzieht:

| Zeichen | Bedeutung |
|---|---|
| `F` | ein Stück vorwärts gehen und dabei eine Linie zeichnen |
| `+` | nach rechts drehen |
| `-` | nach links drehen |
| `[` | Position und Richtung merken (`push`) |
| `]` | zur gemerkten Position zurückkehren (`pop`) |

Die eckigen Klammern sind der Trick für Verzweigungen. `push` und `pop` bilden einen **Stapel**: Was zuletzt gemerkt wurde, wird zuerst wiederhergestellt. So kann ein Ast abzweigen, und danach geht es am Stamm weiter.

Mit dem Axiom `F` und der Regel `F → FF+[+F-F-F]-[-F+F+F]` wächst ein Strauch. Jeder Klick lässt ihn eine Generation weiterwachsen.

```python
%%p5 500 500
const axiom = "F";
const regeln = { F: "FF+[+F-F-F]-[-F+F+F]" };
const winkel = 25;
let wort = axiom;
let generation = 0;
let laenge = 120;

function erzeugen(w) {
  let neu = "";
  for (const z of w) neu += regeln[z] ?? z;
  return neu;
}

function zeichnen(w) {
  for (const z of w) {
    if (z === "F") {
      line(0, 0, 0, -laenge);
      translate(0, -laenge);
    } else if (z === "+") {
      rotate(radians(winkel));
    } else if (z === "-") {
      rotate(-radians(winkel));
    } else if (z === "[") {
      push();
    } else if (z === "]") {
      pop();
    }
  }
}

function setup() {
  createCanvas(500, 500);
}

function mousePressed() {
  if (generation >= 4) {
    wort = axiom;
    generation = 0;
    laenge = 120;
  } else {
    wort = erzeugen(wort);
    generation++;
    laenge *= 0.5;
  }
}

function draw() {
  background(250);
  stroke(60, 110, 40, 200);
  strokeWeight(1.2);
  push();
  translate(width / 2, height);
  zeichnen(wort);
  pop();
  noStroke();
  fill(0);
  text("Generation " + generation + ", " + wort.length + " Zeichen   (Klick: wachsen)", 8, 18);
}
```

Die Länge halbiert sich mit jeder Generation, weil jedes `F` zu `FF` wird. So bleibt der Strauch gleich hoch und wird nur feiner.

## Teil 6: Ein Garten aus L-Systemen

Im Projekt stehen mehrere L-Systeme nebeneinander in einem kleinen Garten. Jede Pflanze ist ein Objekt der Klasse `Pflanze` mit eigenem Axiom, eigenen Regeln, eigenem Winkel und eigener Farbe. Zwei Ideen machen den Garten lebendig:

- **Wachstum:** Die Pflanze zeichnet nicht sofort ihr ganzes Wort, sondern nur die ersten `this.fortschritt` Zeichen. Dieser Wert steigt in jedem Bild. So sieht man die Pflanze wachsen, Ast für Ast. Bricht das Wort mitten in einer Verzweigung ab, fehlen noch einige `]`. Der Zähler `offen` merkt sich, wie viele `pop` deshalb am Ende nachzuholen sind.
- **Wind:** Jeder Drehwinkel bekommt einen kleinen Zuschlag aus `noise`. Weil er an jeder Verzweigung dazukommt, schwanken die Spitzen stärker als der Stamm.

Neben `F` gibt es ein zweites Zeichen `X`. Es wird nicht gezeichnet, steuert aber über seine Regel das Wachstum. Solche Hilfszeichen machen L-Systeme viel ausdrucksstärker. Ein Klick lässt den ganzen Garten neu wachsen.

```python
%%p5 700 450
class Pflanze {
  constructor(x, axiom, regeln, winkel, generationen, laenge, farbe) {
    this.x = x;
    this.winkel = radians(winkel);
    this.laenge = laenge;
    this.farbe = farbe;
    this.wort = axiom;
    for (let i = 0; i < generationen; i++) {
      let neu = "";
      for (const z of this.wort) neu += regeln[z] ?? z;
      this.wort = neu;
    }
    this.fortschritt = 0;
    this.tempo = this.wort.length / 240; // etwa vier Sekunden bis ausgewachsen
  }

  wachsen() {
    this.fortschritt = min(this.fortschritt + this.tempo, this.wort.length);
  }

  zeichnen() {
    const wind = (noise(this.x * 0.01, frameCount * 0.01) - 0.5) * 0.08;
    push();
    translate(this.x, height - 30);
    stroke(this.farbe);
    strokeWeight(1.3);
    let offen = 0; // wie viele [ noch nicht mit ] geschlossen sind
    for (let i = 0; i < this.fortschritt; i++) {
      const z = this.wort[i];
      if (z === "F") {
        line(0, 0, 0, -this.laenge);
        translate(0, -this.laenge);
      } else if (z === "+") {
        rotate(this.winkel + wind);
      } else if (z === "-") {
        rotate(-this.winkel + wind);
      } else if (z === "[") {
        push();
        offen++;
      } else if (z === "]") {
        pop();
        offen--;
      }
    }
    // mitten im Wachsen: offene Verzweigungen schließen
    for (let i = 0; i < offen; i++) pop();
    pop();
  }
}

let garten = [];

function pflanzen() {
  garten = [
    new Pflanze(110, "X", { X: "F+[[X]-X]-F[-FX]+X", F: "FF" }, 22, 5, 3.2, color(70, 140, 60)),
    new Pflanze(290, "F", { F: "F[+F]F[-F][F]" }, 20, 4, 6, color(120, 90, 40)),
    new Pflanze(450, "X", { X: "F[+X][-X]FX", F: "FF" }, 26, 5, 3.5, color(40, 120, 90)),
    new Pflanze(600, "F", { F: "FF-[-F+F+F]+[+F-F-F]" }, 22, 3, 7, color(90, 150, 40)),
  ];
}

function setup() {
  createCanvas(700, 450);
  pflanzen();
}

function mousePressed() {
  pflanzen();
}

function draw() {
  background(230, 240, 250);
  noStroke();
  fill(120, 95, 60);
  rect(0, height - 30, width, 30);
  for (const p of garten) {
    p.wachsen();
    p.zeichnen();
  }
  fill(0);
  text("Klick: neu wachsen lassen", 8, 18);
}
```

Die vier Regelsätze stammen aus dem Buch *The Algorithmic Beauty of Plants* von Przemysław Prusinkiewicz und Aristid Lindenmayer, das viele weitere enthält.

## Übung

1. Zeichne in Teil 1 statt Kreisen Quadrate, in deren vier Ecken jeweils ein halb so großes Quadrat sitzt.
2. Färbe in Teil 2 die Äste nach ihrer Dicke: dicke Äste braun, dünne grün. `lerpColor` aus der p5-Referenz hilft dabei.
3. Verändere die Koch-Kurve in Teil 3 so, dass die Zacke nach innen zeigt (`rotate(PI / 3)`). Was entsteht?
4. Bonus: Erfinde in Teil 6 eine eigene Pflanze. Ergänze ein Zeichen `L`, das ein kleines Blatt (einen grünen Kreis) zeichnet, und setze es in deinen Regeln an die Astspitzen.

```python
%%p5 700 450
function setup() {
  createCanvas(700, 450);
}

function draw() {
  background(250);
}
```
