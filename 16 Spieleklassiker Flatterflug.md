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

# 16 Spieleklassiker: Flatterflug

Eine Hummel fliegt durch eine endlose Nachtlandschaft. Jeder Tastendruck ist ein Flügelschlag, der sie ein Stück nach oben bringt. Dazwischen zieht die Schwerkraft sie nach unten. Von rechts kommen Felssäulen, und die Hummel muss durch die Lücken dazwischen. Das Spiel kennt nur eine Taste und ist trotzdem schwer. Spiele nach diesem Prinzip gibt es seit den 1980er-Jahren, aber erst um 2014 wurden sie auf dem Handy berühmt.

## Lernziele

- Du simulierst die Schwerkraft mit Geschwindigkeit und Beschleunigung.
- Du drehst eine Figur passend zu ihrer Flugrichtung.
- Du erzeugst laufend neue Objekte und entfernst alte wieder aus dem Array.
- Du prüfst, ob ein Kreis ein Rechteck berührt.
- Du erzeugst mit Parallaxe den Eindruck von Tiefe.

```python
%load_ext p5magic
```

## Das Spielprinzip

Die **Leertaste** oder ein **Mausklick** löst einen Flügelschlag aus. Die Teile:

1. **Fallen und Flattern**: Schwerkraft und Flügelschlag.
2. **Die Hummel**: zeichnen, Flügel schlagen, zur Flugrichtung neigen.
3. **Säulen**: kommen von rechts und verschwinden links.
4. **Zusammenstoß**: Kreis trifft Rechteck.
5. **Punkte und Parallaxe**: zählen und Landschaft in Schichten.
6. **Alles zusammen**: mit Start, Absturz, Rekord und Neustart.

## Teil 1: Fallen und Flattern

Die Hummel hat nur eine Position `y` und eine Geschwindigkeit `vy`. In jedem Bild passieren zwei Dinge:

```
vy = vy + SCHWERKRAFT     // die Schwerkraft ändert die Geschwindigkeit
y  = y + vy               // die Geschwindigkeit ändert die Position
```

Die Schwerkraft ist also eine **Beschleunigung**: `vy` wächst in jedem Bild ein wenig, und die Hummel fällt immer schneller. Ein Flügelschlag **setzt** `vy` auf einen festen negativen Wert. Negativ heißt nach oben, denn `y` zählt von oben nach unten. Würden wir den Schub zu `vy` addieren, hätte ein Flügelschlag im schnellen Fall kaum Wirkung. Mit dem festen Wert wirkt jeder Schlag gleich stark, und das Spiel lässt sich besser steuern.

Die weißen Punkte zeigen die letzten 100 Positionen. Jeder Flügelschlag erzeugt einen Bogen, eine Parabel. Der rote Strich zeigt die Geschwindigkeit:

```python
%%p5 420 480
const SCHWERKRAFT = 0.4;
const SCHUB = -7;

let y, vy;
let spur = [];

function setup() {
  createCanvas(420, 480);
  y = height / 2;
  vy = 0;
}

function draw() {
  background(30, 40, 80);

  vy += SCHWERKRAFT; // Schwerkraft ändert die Geschwindigkeit
  y += vy;           // Geschwindigkeit ändert die Position

  // Boden und Decke
  if (y > height - 15) {
    y = height - 15;
    vy = 0;
  }
  if (y < 15) {
    y = 15;
    vy = 0;
  }

  // Spur: jeder ältere Punkt liegt 3 Pixel weiter links
  spur.push(y);
  if (spur.length > 100) spur.shift();
  noStroke();
  fill(255, 255, 255, 120);
  for (let i = 0; i < spur.length; i++) {
    circle(300 - (spur.length - 1 - i) * 3, spur[i], 4);
  }

  fill(255, 200, 40);
  circle(300, y, 30);

  // Geschwindigkeit als Strich
  stroke(255, 80, 80);
  strokeWeight(3);
  line(335, y, 335, y + vy * 6);

  noStroke();
  fill(255);
  textSize(14);
  text("vy = " + vy.toFixed(1), 10, 22);
  text("Leertaste oder Klick = Flügelschlag", 10, 44);
}

function flattern() {
  vy = SCHUB;
}

function keyPressed() {
  if (key === " ") {
    flattern();
    return false; // die Seite soll nicht scrollen
  }
}

function mousePressed() {
  flattern();
}
```

Probiere andere Werte für `SCHWERKRAFT` und `SCHUB`. Mit `0.2` schwebt die Hummel wie auf dem Mond, mit `0.8` fällt sie wie ein Stein.

## Teil 2: Die Hummel

Wir zeichnen die Hummel um den Punkt (0, 0) herum und schieben sie dann mit `translate` an ihren Platz, wie in Lektion 03. Der Körper ist eine gelbe Ellipse mit zwei schmalen schwarzen Ellipsen als Streifen. Dazu kommen der Kopf mit Auge und Fühler sowie ein kleiner Stachel.

Zwei Bewegungen machen die Figur lebendig:

- **Die Flügel schlagen.** Ihr Winkel ist `sin(frameCount * 0.9) * 0.6` und pendelt schnell hin und her.
- **Die Hummel neigt sich.** Steigt sie, zeigt die Nase nach oben. Fällt sie, kippt die Nase nach unten. Den Winkel berechnen wir aus der Geschwindigkeit: `vy * 0.07`. Mit `constrain` begrenzen wir ihn, damit sie sich nicht überschlägt.

Unten rechts stehen drei Hummeln mit fester Geschwindigkeit zum Vergleich:

```python
%%p5 420 480
const SCHWERKRAFT = 0.4;
const SCHUB = -7;

let y, vy;

function setup() {
  createCanvas(420, 480);
  y = height / 2;
  vy = 0;
}

function draw() {
  background(30, 40, 80);

  vy += SCHWERKRAFT;
  y += vy;
  if (y > height - 140) {
    y = height - 140;
    vy = 0;
  }
  if (y < 15) {
    y = 15;
    vy = 0;
  }

  zeichneHummel(120, y, vy);

  // Vergleich: steigt, schwebt, fällt
  fill(255);
  noStroke();
  textSize(13);
  textAlign(CENTER);
  const beispiele = [[-7, "steigt"], [0, "schwebt"], [10, "fällt"]];
  for (let i = 0; i < beispiele.length; i++) {
    const x = 200 + i * 80;
    zeichneHummel(x, height - 60, beispiele[i][0]);
    fill(255);
    text(beispiele[i][1] + "\nvy = " + beispiele[i][0], x, height - 28);
  }
  textAlign(LEFT);
}

function zeichneHummel(x, y, vy) {
  push();
  translate(x, y);
  rotate(constrain(vy * 0.07, -0.5, 1.2));
  noStroke();

  // Flügel: schlagen schnell hin und her
  const schlag = sin(frameCount * 0.9) * 0.6;
  fill(220, 240, 255, 170);
  push();
  translate(-4, -10);
  rotate(-0.3 + schlag);
  ellipse(0, -9, 12, 20);
  pop();
  push();
  translate(2, -10);
  rotate(0.2 + schlag);
  ellipse(0, -9, 12, 20);
  pop();

  // Stachel
  fill(30);
  triangle(-16, -3, -16, 3, -23, 0);

  // Körper mit Streifen
  fill(255, 200, 40);
  ellipse(0, 0, 34, 26);
  fill(30);
  ellipse(-4, 0, 6, 24);
  ellipse(6, 0, 6, 22);

  // Kopf, Auge, Fühler
  circle(16, 0, 14);
  fill(255);
  circle(18, -2, 6);
  fill(0);
  circle(19, -2, 3);
  stroke(30);
  strokeWeight(2);
  line(18, -6, 24, -14);
  pop();
}

function keyPressed() {
  if (key === " ") {
    vy = SCHUB;
    return false;
  }
}

function mousePressed() {
  vy = SCHUB;
}
```

Die Reihenfolge der Zeichenbefehle ist wichtig: Was zuerst gezeichnet wird, liegt hinten. Deshalb kommen die Flügel vor dem Körper.

## Teil 3: Säulen

Die Hummel selbst fliegt gar nicht nach rechts. Sie bleibt bei `x = 120`, und die Welt zieht an ihr vorbei. Jede Säule ist ein Objekt mit:

- `x`: der linken Kante; sie wird in jedem Bild um `TEMPO` kleiner,
- `mitte`: der Höhe der Lücke, zufällig gewählt,
- `luecke`: der Größe der Lücke.

Alle `ABSTAND` Bilder kommt rechts eine neue Säule ins Array. Säulen, die links ganz hinausgewandert sind, entfernen wir mit `splice`. Sonst würde das Array immer weiter wachsen. Die Anzeige oben links beweist es: Es sind nie mehr als fünf Säulen gleichzeitig im Array.

Beim Entfernen laufen wir das Array **rückwärts** durch. Liefe die Schleife vorwärts und wir entfernten das Element `i`, rückte das nächste Element auf den Platz `i` nach. Mit `i++` würden wir es dann überspringen.

```python
%%p5 420 480
const TEMPO = 2.5;
const ABSTAND = 100; // Bilder zwischen zwei Säulen

let saeulen = [];

class Saeule {
  constructor() {
    this.x = width;
    this.b = 60;
    this.luecke = 140;
    this.mitte = random(110, height - 110);
  }

  bewegen() {
    this.x -= TEMPO;
  }

  istWeg() {
    return this.x + this.b < 0;
  }

  zeichnen() {
    const oben = this.mitte - this.luecke / 2;
    const unten = this.mitte + this.luecke / 2;
    noStroke();
    fill(105, 85, 130);
    rect(this.x, -10, this.b, oben + 10, 0, 0, 10, 10);
    rect(this.x, unten, this.b, height - unten + 10, 10, 10, 0, 0);
    // hellere Kante, damit die Säule rund wirkt
    fill(140, 120, 170);
    rect(this.x + 8, -10, 8, oben + 4, 4);
    rect(this.x + 8, unten + 6, 8, height - unten, 4);
  }
}

function setup() {
  createCanvas(420, 480);
}

function draw() {
  background(30, 40, 80);

  if (frameCount % ABSTAND === 1) {
    saeulen.push(new Saeule());
  }

  // rückwärts, damit splice keine Säule überspringt
  for (let i = saeulen.length - 1; i >= 0; i--) {
    saeulen[i].bewegen();
    if (saeulen[i].istWeg()) {
      saeulen.splice(i, 1);
    }
  }

  for (const s of saeulen) {
    s.zeichnen();
  }

  fill(255);
  textSize(14);
  text("Säulen im Array: " + saeulen.length, 10, 22);
}
```

`frameCount % ABSTAND === 1` ist im Bild 1, 101, 201 … wahr. Der Rest `%` aus Lektion 06 ist hier ein einfacher Taktgeber.

## Teil 4: Zusammenstoß

Eine Säule besteht aus zwei Rechtecken, eins oben und eins unten. Die Hummel behandeln wir als Kreis. Ob ein Kreis ein Rechteck berührt, prüfen wir in zwei Schritten:

1. Wir suchen den Punkt im Rechteck, der dem Kreismittelpunkt am nächsten liegt. Dazu begrenzen wir die Mitte mit `constrain` auf das Rechteck, getrennt für x und y.
2. Ist dieser Punkt näher als der Radius, berühren sich Kreis und Rechteck.

Der Kreis ist mit 12 Pixeln Radius etwas kleiner als die gezeichnete Hummel. Das ist Absicht: Streift ein Flügel die Säule, zählt das nicht. So fühlt sich das Spiel fair an.

Hier folgt die Hummel der Maus. Die gelben Linien zeigen zu den nächsten Punkten. Berührt die Hummel eine Säule, färbt sich der Himmel rot:

```python
%%p5 420 480
const TEMPO = 1.5;
const ABSTAND = 140;
const R = 12; // Radius für den Zusammenstoß

let saeulen = [];

class Saeule {
  constructor() {
    this.x = width;
    this.b = 60;
    this.luecke = 140;
    this.mitte = random(110, height - 110);
  }

  bewegen() {
    this.x -= TEMPO;
  }

  istWeg() {
    return this.x + this.b < 0;
  }

  // die beiden Rechtecke der Säule
  rechtecke() {
    const oben = this.mitte - this.luecke / 2;
    const unten = this.mitte + this.luecke / 2;
    return [
      { x: this.x, y: -10, b: this.b, h: oben + 10 },
      { x: this.x, y: unten, b: this.b, h: height - unten + 10 },
    ];
  }

  zeichnen() {
    noStroke();
    fill(105, 85, 130);
    for (const r of this.rechtecke()) {
      rect(r.x, r.y, r.b, r.h, 10);
    }
  }
}

function naechsterPunkt(kx, ky, r) {
  return {
    x: constrain(kx, r.x, r.x + r.b),
    y: constrain(ky, r.y, r.y + r.h),
  };
}

function kreisTrifftRechteck(kx, ky, kr, r) {
  const p = naechsterPunkt(kx, ky, r);
  return dist(kx, ky, p.x, p.y) < kr;
}

function setup() {
  createCanvas(420, 480);
}

function draw() {
  const hx = constrain(mouseX, 0, width);
  const hy = constrain(mouseY, 0, height);

  if (frameCount % ABSTAND === 1) saeulen.push(new Saeule());
  for (let i = saeulen.length - 1; i >= 0; i--) {
    saeulen[i].bewegen();
    if (saeulen[i].istWeg()) saeulen.splice(i, 1);
  }

  // Prüfen, ob irgendein Rechteck getroffen ist
  let getroffen = false;
  for (const s of saeulen) {
    for (const r of s.rechtecke()) {
      if (kreisTrifftRechteck(hx, hy, R, r)) getroffen = true;
    }
  }

  background(getroffen ? color(120, 30, 40) : color(30, 40, 80));
  for (const s of saeulen) s.zeichnen();

  // Linien zu den nächsten Punkten
  stroke(255, 220, 0);
  strokeWeight(1);
  for (const s of saeulen) {
    for (const r of s.rechtecke()) {
      const p = naechsterPunkt(hx, hy, r);
      line(hx, hy, p.x, p.y);
      circle(p.x, p.y, 5);
    }
  }

  // die Hummel als Kreis
  noStroke();
  fill(255, 200, 40);
  circle(hx, hy, R * 2);

  fill(255);
  textSize(14);
  text(getroffen ? "Getroffen!" : "Fahre mit der Maus durch die Lücken", 10, 22);
}
```

Statt die Rechtecke an zwei Stellen auszurechnen, liefert die Methode `rechtecke()` sie als Array. Zeichnen und Prüfen benutzen dieselben Zahlen. So können sie nicht auseinanderlaufen.

## Teil 5: Punkte und Parallaxe

**Punkte:** Jede Säule bekommt eine Markierung `gezaehlt`. Ist ihre rechte Kante links an der Hummel vorbei und wurde sie noch nicht gezählt, gibt es einen Punkt. Ohne die Markierung zählten wir dieselbe Säule in jedem folgenden Bild erneut.

**Parallaxe:** Schaust du aus dem Zugfenster, rasen die Pfähle am Gleis vorbei, die Hügel ziehen langsam, und der Mond scheint stillzustehen. Was weit weg ist, bewegt sich langsamer. Diesen Effekt bauen wir mit Schichten nach. Die Variable `strecke` zählt, wie weit die Welt schon gelaufen ist. Jede Schicht verschiebt sich um `strecke` mal einen eigenen Faktor:

| Schicht | Faktor |
|---|---|
| Sterne | 0 (stehen still) |
| ferne Berge | 0,2 |
| nahe Hügel | 0,5 |
| Säulen und Boden | 1 |

Die Umrisse der Berge und Hügel kommen aus `noise`, wie in Lektion 11. Damit beide Schichten verschieden aussehen, bekommt jede einen eigenen zweiten Wert für `noise`.

Die Hummel fliegt hier schon, kann aber noch nicht abstürzen:

```python
%%p5 420 480
const SCHWERKRAFT = 0.4;
const SCHUB = -7;
const TEMPO = 2.5;
const ABSTAND = 100;
const BODEN = 40;
const HUMMEL_X = 120;

let y = 200;
let vy = 0;
let saeulen = [];
let punkte = 0;
let strecke = 0;
let sterne = [];

class Saeule {
  constructor() {
    this.x = width;
    this.b = 60;
    this.luecke = 140;
    this.mitte = random(100, height - BODEN - 100);
    this.gezaehlt = false;
  }

  bewegen() {
    this.x -= TEMPO;
  }

  zeichnen() {
    const oben = this.mitte - this.luecke / 2;
    const unten = this.mitte + this.luecke / 2;
    noStroke();
    fill(105, 85, 130);
    rect(this.x, -10, this.b, oben + 10, 0, 0, 10, 10);
    rect(this.x, unten, this.b, height - unten, 10, 10, 0, 0);
    fill(140, 120, 170);
    rect(this.x + 8, -10, 8, oben + 4, 4);
    rect(this.x + 8, unten + 6, 8, height - unten, 4);
  }
}

function setup() {
  createCanvas(420, 480);
  for (let i = 0; i < 60; i++) {
    sterne.push({ x: random(width), y: random(height * 0.6), d: random(1, 3) });
  }
}

function draw() {
  strecke += TEMPO;

  // Hummel, noch ohne Absturz
  vy += SCHWERKRAFT;
  y += vy;
  if (y > height - BODEN - 12) {
    y = height - BODEN - 12;
    vy = 0;
  }

  // Säulen
  if (frameCount % ABSTAND === 1) saeulen.push(new Saeule());
  for (let i = saeulen.length - 1; i >= 0; i--) {
    const s = saeulen[i];
    s.bewegen();
    if (!s.gezaehlt && s.x + s.b < HUMMEL_X) {
      punkte++;
      s.gezaehlt = true;
    }
    if (s.x + s.b < 0) saeulen.splice(i, 1);
  }

  // Zeichnen von hinten nach vorn
  background(25, 30, 70);
  noStroke();
  fill(255);
  for (const st of sterne) circle(st.x, st.y, st.d);
  huegel(strecke * 0.2, 1, 220, color(55, 50, 100));
  huegel(strecke * 0.5, 2, 130, color(75, 65, 115));
  for (const s of saeulen) s.zeichnen();
  boden(strecke);
  fill(255, 200, 40);
  circle(HUMMEL_X, y, 28);

  fill(255);
  textSize(32);
  textAlign(CENTER);
  text(punkte, width / 2, 50);
  textAlign(LEFT);
}

function huegel(versatz, ebene, hoehe, farbe) {
  fill(farbe);
  beginShape();
  vertex(0, height);
  for (let x = 0; x <= width; x += 10) {
    const n = noise((x + versatz) * 0.006, ebene * 10);
    vertex(x, height - BODEN - n * hoehe);
  }
  vertex(width, height);
  endShape(CLOSE);
}

function boden(versatz) {
  fill(40, 90, 60);
  rect(0, height - BODEN, width, BODEN);
  // Grasbüschel wandern mit, alle 24 Pixel eins
  fill(60, 130, 80);
  for (let x = -(versatz % 24); x < width; x += 24) {
    triangle(x, height - BODEN, x + 6, height - BODEN - 8, x + 12, height - BODEN);
  }
}

function keyPressed() {
  if (key === " ") {
    vy = SCHUB;
    return false;
  }
}

function mousePressed() {
  vy = SCHUB;
}
```

Beim Boden genügt ein Trick: Die Grasbüschel wiederholen sich alle 24 Pixel. Also verschieben wir sie nur um `versatz % 24`, und der Boden scheint endlos weiterzulaufen.

## Teil 6: Alles zusammen

Jetzt kommen alle Teile zusammen, dazu drei Spielzustände:

| Zustand | Bedeutung | Flügelschlag bewirkt |
|---|---|---|
| `"bereit"` | Hummel schwebt auf der Stelle | Spiel startet |
| `"fliegt"` | das eigentliche Spiel | Flügelschlag |
| `"vorbei"` | Hummel stürzt ab oder liegt am Boden | nach kurzer Pause: Neustart |

Die kurze Pause nach dem Absturz verhindert, dass ein letzter hektischer Tastendruck sofort ein neues Spiel startet. Der Boden ist jetzt auch tödlich. Der beste Punktestand bleibt in `rekord` erhalten, bis die Seite neu geladen wird.

```python
%%p5 420 480
const SCHWERKRAFT = 0.4;
const SCHUB = -7;
const TEMPO = 2.5;
const ABSTAND = 100;
const BODEN = 40;
const HUMMEL_X = 120;
const R = 12;

let hummel, saeulen, punkte, zustand;
let strecke, bisZurNaechsten, absturzZeit;
let rekord = 0;
let sterne = [];

class Saeule {
  constructor() {
    this.x = width;
    this.b = 60;
    this.luecke = 140;
    this.mitte = random(100, height - BODEN - 100);
    this.gezaehlt = false;
  }

  bewegen() {
    this.x -= TEMPO;
  }

  rechtecke() {
    const oben = this.mitte - this.luecke / 2;
    const unten = this.mitte + this.luecke / 2;
    return [
      { x: this.x, y: -10, b: this.b, h: oben + 10 },
      { x: this.x, y: unten, b: this.b, h: height - unten },
    ];
  }

  zeichnen() {
    const [o, u] = this.rechtecke();
    noStroke();
    fill(105, 85, 130);
    rect(o.x, o.y, o.b, o.h, 0, 0, 10, 10);
    rect(u.x, u.y, u.b, u.h, 10, 10, 0, 0);
    fill(140, 120, 170);
    rect(o.x + 8, o.y, 8, o.h - 6, 4);
    rect(u.x + 8, u.y + 6, 8, u.h, 4);
  }
}

function setup() {
  createCanvas(420, 480);
  for (let i = 0; i < 60; i++) {
    sterne.push({ x: random(width), y: random(height * 0.6), d: random(1, 3) });
  }
  neustart();
}

function neustart() {
  hummel = { y: height / 2 - 40, vy: 0 };
  saeulen = [];
  punkte = 0;
  strecke = 0;
  bisZurNaechsten = 60;
  zustand = "bereit";
}

function flattern() {
  if (zustand === "bereit") zustand = "fliegt";
  if (zustand === "fliegt") {
    hummel.vy = SCHUB;
  } else if (zustand === "vorbei" && millis() - absturzZeit > 600) {
    neustart();
  }
}

function keyPressed() {
  if (key === " " || key === "ArrowUp") {
    flattern();
    return false;
  }
}

function mousePressed() {
  flattern();
}

function draw() {
  if (zustand === "bereit") {
    strecke += TEMPO;
    hummel.y = height / 2 - 40 + sin(frameCount * 0.08) * 8;
  } else if (zustand === "fliegt") {
    strecke += TEMPO;
    fallen();
    saeulenBewegen();
    if (getroffen()) absturz();
  } else if (zustand === "vorbei") {
    fallen(); // die Hummel trudelt zu Boden
  }
  zeichneAlles();
}

function fallen() {
  hummel.vy += SCHWERKRAFT;
  hummel.y += hummel.vy;
  if (hummel.y < R) {
    hummel.y = R;
    hummel.vy = 0;
  }
  if (hummel.y > height - BODEN - R) {
    hummel.y = height - BODEN - R;
    hummel.vy = 0;
  }
}

function saeulenBewegen() {
  bisZurNaechsten--;
  if (bisZurNaechsten <= 0) {
    saeulen.push(new Saeule());
    bisZurNaechsten = ABSTAND;
  }
  for (let i = saeulen.length - 1; i >= 0; i--) {
    const s = saeulen[i];
    s.bewegen();
    if (!s.gezaehlt && s.x + s.b < HUMMEL_X - R) {
      punkte++;
      s.gezaehlt = true;
    }
    if (s.x + s.b < 0) saeulen.splice(i, 1);
  }
}

function kreisTrifftRechteck(kx, ky, kr, r) {
  const nx = constrain(kx, r.x, r.x + r.b);
  const ny = constrain(ky, r.y, r.y + r.h);
  return dist(kx, ky, nx, ny) < kr;
}

function getroffen() {
  if (hummel.y >= height - BODEN - R) return true; // Boden
  for (const s of saeulen) {
    for (const r of s.rechtecke()) {
      if (kreisTrifftRechteck(HUMMEL_X, hummel.y, R, r)) return true;
    }
  }
  return false;
}

function absturz() {
  zustand = "vorbei";
  absturzZeit = millis();
  rekord = max(rekord, punkte);
}

function zeichneAlles() {
  background(25, 30, 70);
  noStroke();
  fill(255);
  for (const st of sterne) circle(st.x, st.y, st.d);
  huegel(strecke * 0.2, 1, 220, color(55, 50, 100));
  huegel(strecke * 0.5, 2, 130, color(75, 65, 115));
  for (const s of saeulen) s.zeichnen();
  boden(strecke);
  zeichneHummel(HUMMEL_X, hummel.y, hummel.vy);

  fill(255);
  textAlign(CENTER, CENTER);
  if (zustand === "bereit") {
    textSize(20);
    text("Leertaste oder Klick\nzum Losfliegen", width / 2, 140);
  } else {
    textSize(36);
    text(punkte, width / 2, 50);
  }
  if (zustand === "vorbei") {
    fill(0, 0, 0, 150);
    rect(60, 150, width - 120, 140, 12);
    fill(255);
    textSize(26);
    text("Abgestürzt!", width / 2, 185);
    textSize(16);
    text("Punkte: " + punkte + "    Rekord: " + rekord, width / 2, 225);
    text("Leertaste = Neustart", width / 2, 260);
  }
  textAlign(LEFT, BASELINE);
}

function huegel(versatz, ebene, hoehe, farbe) {
  fill(farbe);
  beginShape();
  vertex(0, height);
  for (let x = 0; x <= width; x += 10) {
    const n = noise((x + versatz) * 0.006, ebene * 10);
    vertex(x, height - BODEN - n * hoehe);
  }
  vertex(width, height);
  endShape(CLOSE);
}

function boden(versatz) {
  fill(40, 90, 60);
  rect(0, height - BODEN, width, BODEN);
  fill(60, 130, 80);
  for (let x = -(versatz % 24); x < width; x += 24) {
    triangle(x, height - BODEN, x + 6, height - BODEN - 8, x + 12, height - BODEN);
  }
}

function zeichneHummel(x, y, vy) {
  push();
  translate(x, y);
  rotate(constrain(vy * 0.07, -0.5, 1.2));
  noStroke();
  const schlag = zustand === "vorbei" ? 0 : sin(frameCount * 0.9) * 0.6;
  fill(220, 240, 255, 170);
  push();
  translate(-4, -10);
  rotate(-0.3 + schlag);
  ellipse(0, -9, 12, 20);
  pop();
  push();
  translate(2, -10);
  rotate(0.2 + schlag);
  ellipse(0, -9, 12, 20);
  pop();
  fill(30);
  triangle(-16, -3, -16, 3, -23, 0);
  fill(255, 200, 40);
  ellipse(0, 0, 34, 26);
  fill(30);
  ellipse(-4, 0, 6, 24);
  ellipse(6, 0, 6, 22);
  circle(16, 0, 14);
  fill(255);
  circle(18, -2, 6);
  fill(0);
  circle(19, -2, 3);
  stroke(30);
  strokeWeight(2);
  line(18, -6, 24, -14);
  pop();
}
```

Nach dem Absturz hören die Flügel auf zu schlagen: `zeichneHummel` fragt den Zustand ab und setzt den Schlagwinkel dann auf 0.

## Übung

1. Speichere den Rekord dauerhaft, sodass er auch das Neuladen der Seite übersteht. Die leere Zelle unten hat dafür schon `--speichern` in der ersten Zeile. Nach jedem Absturz merkt sich `storeItem("rekord-flatterflug", rekord)` den Wert, und in `setup` holt `getItem("rekord-flatterflug")` ihn zurück. Beim allerersten Start liefert `getItem` noch `null`, dann soll der Rekord 0 sein.
2. Mache das Spiel mit der Zeit schwerer: Mit jedem Punkt wird die Lücke 2 Pixel kleiner, aber nie kleiner als 100.
3. Lass die Säulen langsam auf und ab wandern. Tipp: Merke dir in jeder Säule einen Startwert für `mitte` und addiere `sin(frameCount * 0.03) * 30`.
4. Bonus: Lege in manche Lücken eine Blüte. Fliegt die Hummel hindurch, gibt es 5 Extrapunkte. Für die Prüfung genügt `dist` zwischen Hummel und Blüte.

```python
%%p5 420 480 --speichern
// Kopiere das fertige Spiel hierher und erweitere es.
function setup() {
  createCanvas(420, 480);
}

function draw() {
  background(25, 30, 70);
}
```
