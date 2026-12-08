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

# 30 Zelluläre Automaten

Mit diesem Modul beginnt der Block **Emergenz und Algorithmen**. Beim Schwarm in Modul 24 hast du gesehen, wie aus einfachen Regeln für einzelne Boids ein komplexes Ganzes entsteht. Zelluläre Automaten treiben diese Idee auf die Spitze. Es gibt nur ein Raster aus Zellen, jede ist entweder an oder aus, und eine Regel legt fest, wie sich jede Zelle abhängig von ihren Nachbarn verändert. Daraus entstehen Muster, die aussehen wie Schneckenhäuser, Lebewesen oder rieselnder Sand.

## Lernziele

- Du berechnest eine neue Generation aus der alten, ohne die alte dabei zu verändern.
- Du liest eine Regel aus den Bits einer Zahl.
- Du zählst die Nachbarn einer Zelle in einem zweidimensionalen Array, auch über den Rand hinweg.
- Du programmierst John Conways Spiel des Lebens.
- Du simulierst fallenden Sand, indem du das Raster von unten nach oben durchläufst.

```python
%load_ext p5magic
```

## Teil 1: Eine Reihe von Zellen

Der einfachste zelluläre Automat ist eine einzige Reihe von Zellen. Jede ist 0 (aus) oder 1 (an). Am Anfang ist nur die mittlere Zelle an. In jedem Schritt entsteht eine **neue Generation**: Für jede Zelle schaut man sie selbst und ihre beiden Nachbarn an und bestimmt daraus ihren neuen Wert.

Zeichnet man jede Generation eine Zeile tiefer, entsteht ein Bild der ganzen Geschichte. Die Regel hier lautet: Eine Zelle wird an, wenn **genau einer** ihrer beiden Nachbarn an ist. Das ergibt ein berühmtes Dreiecksmuster, das Sierpiński-Dreieck.

Wichtig ist das neue Array `naechste`. Würden wir die Zellen direkt in `zellen` überschreiben, sähe die nächste Zelle schon den neuen Wert ihres linken Nachbarn und nicht mehr den alten.

```python
%%p5 600 300
const GROESSE = 4;
let zellen = [];
let generation = 0;

function setup() {
  createCanvas(600, 300);
  background(250);
  for (let i = 0; i < width / GROESSE; i++) zellen[i] = 0;
  zellen[floor(zellen.length / 2)] = 1;
}

function draw() {
  noStroke();
  fill(40, 90, 200);
  for (let i = 0; i < zellen.length; i++) {
    if (zellen[i] === 1) rect(i * GROESSE, generation * GROESSE, GROESSE, GROESSE);
  }

  const naechste = [];
  for (let i = 0; i < zellen.length; i++) {
    const links = zellen[(i - 1 + zellen.length) % zellen.length];
    const rechts = zellen[(i + 1) % zellen.length];
    naechste[i] = (links + rechts === 1) ? 1 : 0;
  }
  zellen = naechste;

  generation++;
  if (generation * GROESSE >= height) noLoop();
}
```

Die Nachbarn am Rand holen wir mit `%` von der anderen Seite (Lektion 11). Die Reihe ist also zu einem Ring geschlossen.

## Teil 2: 256 Regeln

Eine Zelle und ihre zwei Nachbarn können in 8 Kombinationen vorkommen, von `111` bis `000`. Eine Regel muss nur sagen, was bei jeder dieser 8 Kombinationen herauskommt: 0 oder 1. Diese 8 Antworten hintereinander geschrieben sind eine Binärzahl zwischen 0 und 255. Der Mathematiker Stephen Wolfram hat die Regeln so durchnummeriert.

Die Regel aus Teil 1 ist **Regel 90**: binär `01011010`. Liest man die Nachbarschaft selbst als Binärzahl (`links·4 + mitte·2 + rechts`), erhält man eine Zahl von 0 bis 7. Sie sagt, welches Bit der Regelnummer zuständig ist:

<!-- #region -->
```javascript
const index = links * 4 + mitte * 2 + rechts;   // 0 bis 7
const neu = (regel >> index) & 1;                // Bit Nummer index der Regel
```
<!-- #endregion -->

`>>` schiebt die Bits nach rechts, `& 1` behält nur das letzte. So kann ein einziges Programm alle 256 Regeln. Klicke, um die nächste interessante Regel zu sehen. Regel 30 ist so unvorhersehbar, dass sie als Zufallsgenerator verwendet wurde. Von Regel 110 ist bewiesen, dass man mit ihr jede Berechnung durchführen kann, die ein Computer kann.

```python
%%p5 600 400
const GROESSE = 3;
const REGELN = [90, 30, 110, 184, 73, 150];
let nr = 0;
let zellen, generation;

function neuStarten() {
  zellen = [];
  for (let i = 0; i < width / GROESSE; i++) zellen[i] = 0;
  zellen[floor(zellen.length / 2)] = 1;
  if (REGELN[nr] === 184) {
    for (let i = 0; i < zellen.length; i++) zellen[i] = random() < 0.5 ? 1 : 0;
  }
  generation = 0;
  background(250);
}

function setup() {
  createCanvas(600, 400);
  neuStarten();
}

function mousePressed() {
  nr = (nr + 1) % REGELN.length;
  neuStarten();
}

function naechsteGeneration(regel) {
  const n = zellen.length;
  const naechste = [];
  for (let i = 0; i < n; i++) {
    const links = zellen[(i - 1 + n) % n];
    const mitte = zellen[i];
    const rechts = zellen[(i + 1) % n];
    const index = links * 4 + mitte * 2 + rechts;
    naechste[i] = (regel >> index) & 1;
  }
  zellen = naechste;
}

function draw() {
  const regel = REGELN[nr];
  // pro Bild mehrere Generationen, damit es schneller geht
  for (let schritt = 0; schritt < 3 && generation * GROESSE < height; schritt++) {
    noStroke();
    fill(30);
    for (let i = 0; i < zellen.length; i++) {
      if (zellen[i] === 1) rect(i * GROESSE, generation * GROESSE, GROESSE, GROESSE);
    }
    naechsteGeneration(regel);
    generation++;
  }

  fill(255, 230);
  rect(0, 0, 230, 26);
  fill(0);
  text("Regel " + regel + " = " + regel.toString(2).padStart(8, "0") + "   (Klick: weiter)", 8, 18);
}
```

`regel.toString(2)` schreibt eine Zahl im Zweiersystem, `padStart(8, "0")` füllt sie vorne mit Nullen auf acht Stellen auf. Regel 184 startet mit einer zufälligen Reihe. Sie beschreibt übrigens einen Verkehrsfluss: Jede 1 ist ein Auto, das nach rechts fährt, wenn vor ihm frei ist.

## Teil 3: Das Spiel des Lebens

1970 erfand der Mathematiker John Conway einen zweidimensionalen Automaten, der bis heute fasziniert. Jede Zelle in einem Raster lebt (1) oder ist tot (0). Sie hat acht Nachbarn: oben, unten, links, rechts und die vier Diagonalen. Für die nächste Generation gelten nur drei Regeln:

- Eine lebende Zelle mit **zwei oder drei** lebenden Nachbarn überlebt.
- Eine tote Zelle mit **genau drei** lebenden Nachbarn wird geboren.
- Alle anderen Zellen sind in der nächsten Generation tot (an Einsamkeit oder Überbevölkerung).

Das Raster ist ein zweidimensionales Array wie in Lektion 11. Zum Zählen der Nachbarn laufen zwei Schleifen von −1 bis +1 um die Zelle herum. Die Zelle selbst wird danach wieder abgezogen.

```python
%%p5 600 400
const GROESSE = 10;
let spalten, zeilen;
let raster;

function leeresRaster() {
  const r = [];
  for (let s = 0; s < spalten; s++) {
    r[s] = [];
    for (let z = 0; z < zeilen; z++) r[s][z] = 0;
  }
  return r;
}

function setup() {
  createCanvas(600, 400);
  frameRate(10);
  spalten = width / GROESSE;
  zeilen = height / GROESSE;
  raster = leeresRaster();
  for (let s = 1; s < spalten - 1; s++) {
    for (let z = 1; z < zeilen - 1; z++) {
      raster[s][z] = random() < 0.3 ? 1 : 0;
    }
  }
}

function nachbarn(s, z) {
  let summe = 0;
  for (let ds = -1; ds <= 1; ds++) {
    for (let dz = -1; dz <= 1; dz++) {
      summe += raster[s + ds][z + dz];
    }
  }
  return summe - raster[s][z];
}

function draw() {
  background(250);
  noStroke();
  fill(30);
  for (let s = 0; s < spalten; s++) {
    for (let z = 0; z < zeilen; z++) {
      if (raster[s][z] === 1) rect(s * GROESSE, z * GROESSE, GROESSE - 1, GROESSE - 1);
    }
  }

  const naechstes = leeresRaster();
  // der Rand bleibt tot, damit s ± 1 und z ± 1 immer im Raster liegen
  for (let s = 1; s < spalten - 1; s++) {
    for (let z = 1; z < zeilen - 1; z++) {
      const n = nachbarn(s, z);
      const lebt = raster[s][z] === 1;
      if (lebt && (n === 2 || n === 3)) naechstes[s][z] = 1;
      else if (!lebt && n === 3) naechstes[s][z] = 1;
      else naechstes[s][z] = 0;
    }
  }
  raster = naechstes;
}
```

Nach kurzem Gewimmel bleiben stabile Blöcke, blinkende Dreierstriche und manchmal ein kleiner **Gleiter**, der schräg über das Feld wandert, bis er am Rand zerschellt.

## Teil 4: Ein Ring ohne Rand und Zeichnen mit der Maus

Der tote Rand aus Teil 3 stört: Gleiter zerschellen daran. Besser ist es, das Raster wie in Teil 1 zu schließen. Wer rechts hinausläuft, kommt links wieder herein, und unten hängt mit oben zusammen. Mathematisch ist das ein **Torus**, die Form eines Rettungsrings.

<!-- #region -->
```javascript
const ns = (s + ds + spalten) % spalten;
const nz = (z + dz + zeilen) % zeilen;
```
<!-- #endregion -->

Außerdem kannst du jetzt eingreifen. Mit gedrückter Maustaste erweckst du Zellen zum Leben. Die Leertaste hält die Simulation an und lässt sie weiterlaufen, `g` setzt einen Gleiter an die Mausposition, `c` leert das Feld.

```python
%%p5 600 400
const GROESSE = 10;
let spalten, zeilen;
let raster;
let laeuft = true;

function leeresRaster() {
  const r = [];
  for (let s = 0; s < spalten; s++) {
    r[s] = [];
    for (let z = 0; z < zeilen; z++) r[s][z] = 0;
  }
  return r;
}

function setup() {
  createCanvas(600, 400);
  frameRate(12);
  spalten = width / GROESSE;
  zeilen = height / GROESSE;
  raster = leeresRaster();
  gleiterSetzen(5, 5);
  gleiterSetzen(20, 10);
  gleiterSetzen(40, 25);
}

function setzen(s, z) {
  raster[(s + spalten) % spalten][(z + zeilen) % zeilen] = 1;
}

function gleiterSetzen(s, z) {
  setzen(s + 1, z);
  setzen(s + 2, z + 1);
  setzen(s, z + 2);
  setzen(s + 1, z + 2);
  setzen(s + 2, z + 2);
}

function nachbarn(s, z) {
  let summe = 0;
  for (let ds = -1; ds <= 1; ds++) {
    for (let dz = -1; dz <= 1; dz++) {
      if (ds === 0 && dz === 0) continue;
      summe += raster[(s + ds + spalten) % spalten][(z + dz + zeilen) % zeilen];
    }
  }
  return summe;
}

function schritt() {
  const naechstes = leeresRaster();
  for (let s = 0; s < spalten; s++) {
    for (let z = 0; z < zeilen; z++) {
      const n = nachbarn(s, z);
      const lebt = raster[s][z] === 1;
      naechstes[s][z] = (n === 3 || (lebt && n === 2)) ? 1 : 0;
    }
  }
  raster = naechstes;
}

function keyPressed() {
  if (key === " ") laeuft = !laeuft;
  if (key === "g") gleiterSetzen(floor(mouseX / GROESSE), floor(mouseY / GROESSE));
  if (key === "c") raster = leeresRaster();
  return false;
}

function draw() {
  if (mouseIsPressed && mouseX >= 0 && mouseX < width && mouseY >= 0 && mouseY < height) {
    setzen(floor(mouseX / GROESSE), floor(mouseY / GROESSE));
  }
  if (laeuft) schritt();

  background(250);
  noStroke();
  fill(laeuft ? 30 : color(220, 120, 0));
  for (let s = 0; s < spalten; s++) {
    for (let z = 0; z < zeilen; z++) {
      if (raster[s][z] === 1) rect(s * GROESSE, z * GROESSE, GROESSE - 1, GROESSE - 1);
    }
  }
  fill(0);
  text(laeuft ? "Leertaste: Pause" : "Pause – mit der Maus zeichnen, Leertaste: weiter", 8, height - 8);
}
```

Die Regel steht jetzt in einer Zeile: `n === 3 || (lebt && n === 2)`. Überlege, warum das genau dasselbe bedeutet wie die drei Regeln aus Teil 3.

## Teil 5: Zellen mit Gedächtnis

Zellen dürfen sich mehr merken als nur „an“ oder „aus“. Speichern wir statt 1 das **Alter** einer Zelle (wie viele Generationen sie schon lebt), können wir junge und alte Zellen verschieden färben. Die Regeln bleiben gleich: Für das Zählen der Nachbarn zählt nur, ob das Alter größer als 0 ist.

So sieht man auf einen Blick, wo sich etwas bewegt (helle, junge Zellen) und wo stabile Strukturen stehen (dunkle, alte Zellen). Ein Klick würfelt das Feld neu.

```python
%%p5 600 400
const GROESSE = 6;
let spalten, zeilen;
let alter;

function neuesRaster(zufall) {
  const r = [];
  for (let s = 0; s < spalten; s++) {
    r[s] = [];
    for (let z = 0; z < zeilen; z++) r[s][z] = zufall && random() < 0.25 ? 1 : 0;
  }
  return r;
}

function setup() {
  createCanvas(600, 400);
  colorMode(HSB);
  spalten = width / GROESSE;
  zeilen = height / GROESSE;
  alter = neuesRaster(true);
}

function mousePressed() {
  alter = neuesRaster(true);
}

function lebt(s, z) {
  return alter[(s + spalten) % spalten][(z + zeilen) % zeilen] > 0 ? 1 : 0;
}

function draw() {
  const naechstes = neuesRaster(false);
  for (let s = 0; s < spalten; s++) {
    for (let z = 0; z < zeilen; z++) {
      let n = 0;
      for (let ds = -1; ds <= 1; ds++) {
        for (let dz = -1; dz <= 1; dz++) {
          if (ds !== 0 || dz !== 0) n += lebt(s + ds, z + dz);
        }
      }
      if (alter[s][z] > 0 && (n === 2 || n === 3)) naechstes[s][z] = alter[s][z] + 1;
      else if (alter[s][z] === 0 && n === 3) naechstes[s][z] = 1;
    }
  }
  alter = naechstes;

  background(240, 30, 10);
  noStroke();
  for (let s = 0; s < spalten; s++) {
    for (let z = 0; z < zeilen; z++) {
      const a = alter[s][z];
      if (a > 0) {
        fill(map(min(a, 40), 1, 40, 60, 260), 70, map(min(a, 40), 1, 40, 100, 60));
        rect(s * GROESSE, z * GROESSE, GROESSE, GROESSE);
      }
    }
  }
}
```

## Teil 6: Fallender Sand

Zum Abschluss ein Automat, der keine Mathematik-Kuriosität ist, sondern eine Spielmechanik: **fallender Sand**. Jedes Sandkorn ist eine Zelle. In jedem Schritt prüft es:

1. Ist die Zelle **direkt darunter** frei? Dann fällt es dorthin.
2. Sonst: Ist **schräg unten links oder rechts** frei? Dann rutscht es dorthin. Die Seite wird ausgelost, damit keine Schräglage entsteht.
3. Sonst bleibt es liegen.

Das Raster speichert für jedes Korn seinen Farbton, 0 heißt leer. Diesmal arbeiten wir mit nur einem Raster, laufen aber **von unten nach oben**. So wird jedes Korn höchstens einmal pro Schritt bewegt: Ein Korn, das nach unten gefallen ist, liegt in einer Zeile, die schon erledigt ist.

Halte die Maustaste gedrückt, um Sand zu streuen. Der Farbton wandert langsam weiter, sodass bunte Schichten entstehen. Die Taste `c` leert die Sandkiste.

```python
%%p5 500 500
const GROESSE = 5;
let spalten, zeilen;
let sand;
let farbton = 1;

function setup() {
  createCanvas(500, 500);
  colorMode(HSB);
  spalten = width / GROESSE;
  zeilen = height / GROESSE;
  sand = leer();
}

function leer() {
  const r = [];
  for (let s = 0; s < spalten; s++) {
    r[s] = [];
    for (let z = 0; z < zeilen; z++) r[s][z] = 0;
  }
  return r;
}

function istFrei(s, z) {
  return s >= 0 && s < spalten && z < zeilen && sand[s][z] === 0;
}

function streuen() {
  const ms = floor(mouseX / GROESSE);
  const mz = floor(mouseY / GROESSE);
  for (let i = 0; i < 6; i++) {
    const s = ms + floor(random(-3, 4));
    const z = mz + floor(random(-3, 4));
    if (s >= 0 && s < spalten && z >= 0 && z < zeilen && sand[s][z] === 0) {
      sand[s][z] = farbton;
    }
  }
  farbton = (farbton % 360) + 0.5;
}

function schritt() {
  for (let z = zeilen - 2; z >= 0; z--) {
    // Richtung der Zeile abwechseln, sonst driftet der Sand zur Seite
    const linksNachRechts = random() < 0.5;
    for (let i = 0; i < spalten; i++) {
      const s = linksNachRechts ? i : spalten - 1 - i;
      const korn = sand[s][z];
      if (korn === 0) continue;

      const seite = random() < 0.5 ? -1 : 1;
      if (istFrei(s, z + 1)) {
        sand[s][z + 1] = korn;
        sand[s][z] = 0;
      } else if (istFrei(s + seite, z + 1)) {
        sand[s + seite][z + 1] = korn;
        sand[s][z] = 0;
      } else if (istFrei(s - seite, z + 1)) {
        sand[s - seite][z + 1] = korn;
        sand[s][z] = 0;
      }
    }
  }
}

function keyPressed() {
  if (key === "c") sand = leer();
}

function draw() {
  if (mouseIsPressed) streuen();
  schritt();

  background(0, 0, 12);
  noStroke();
  let koerner = 0;
  for (let s = 0; s < spalten; s++) {
    for (let z = 0; z < zeilen; z++) {
      if (sand[s][z] > 0) {
        fill(sand[s][z], 60, 95);
        rect(s * GROESSE, z * GROESSE, GROESSE, GROESSE);
        koerner++;
      }
    }
  }
  fill(0, 0, 100);
  text("Maus gedrückt halten: Sand streuen   c: leeren   Körner: " + koerner, 8, 18);
}
```

Mit derselben Idee bauen Spiele wie *Noita* ganze Welten aus Sand, Wasser, Lava und Gas. Wasser zum Beispiel ist Sand mit einer vierten Regel: Wenn es nicht nach unten kann, fließt es zur Seite.

## Übung

1. Probiere in Teil 2 eigene Regelnummern aus. Welche Regeln ergeben Muster, welche bleiben leer, welche füllen alles?
2. Ergänze Teil 4 um einen Zähler für die Generationen und die Zahl der lebenden Zellen. Wie entwickelt sich die Bevölkerung bei einem zufälligen Start?
3. Gib dem Sand in Teil 6 eine zweite Stoffart: Steine, die mit der rechten Maustaste (oder mit gedrückter Taste `s`) gesetzt werden und sich nie bewegen. Speichere sie zum Beispiel als −1.
4. Bonus: Füge Wasser hinzu. Ein Wasserteilchen fällt wie Sand, kann aber auch waagrecht nach links oder rechts fließen, wenn unten alles belegt ist.

```python
%%p5 500 500
function setup() {
  createCanvas(500, 500);
}

function draw() {
  background(250);
}
```
