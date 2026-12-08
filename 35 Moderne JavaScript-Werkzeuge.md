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

# 35 Moderne JavaScript-Werkzeuge

In den letzten Modulen sind dir einige Schreibweisen begegnet, die nicht in den Grundlektionen vorkamen: `(n) => …`, `filter`, `[...brett]`, `const [a, b] = …`. Sie gehören zum modernen JavaScript und machen Programme kürzer und oft verständlicher. Dieses Modul stellt sie gesammelt vor. Am Ende baust du damit eine kleine Datenvisualisierung.

## Lernziele

- Du schreibst kurze Funktionen als Pfeilfunktionen.
- Du verwandelst Arrays mit `map`, wählst mit `filter` aus und fasst mit `reduce` zusammen.
- Du sortierst Arrays mit einer eigenen Vergleichsfunktion.
- Du nutzt Spread-Syntax, Destrukturierung, Vorlagen-Strings und Standardwerte.
- Du kombinierst diese Werkzeuge zu Ketten, die Daten Schritt für Schritt aufbereiten.

```python
%load_ext p5magic
```

## Teil 1: Pfeilfunktionen und `map`

Eine Funktion, die nur einen Wert berechnet, lässt sich sehr kurz schreiben:

<!-- #region -->
```javascript
function doppelt(x) { return x * 2; }   // klassisch
const doppelt = (x) => x * 2;           // Pfeilfunktion
```
<!-- #endregion -->

Links vom Pfeil `=>` stehen die Parameter, rechts das Ergebnis. Braucht die Funktion mehrere Zeilen, kommen geschweifte Klammern und ein `return` dazu.

Pfeilfunktionen sind besonders praktisch zusammen mit **`map`**. `map` wendet eine Funktion auf jedes Element eines Arrays an und liefert ein **neues** Array mit den Ergebnissen. Das alte bleibt unverändert.

Im Beispiel wird aus einem Array von Zahlen erst ein Array von Durchmessern, dann ein Array von Farben. Die Maus verändert den Faktor, mit dem die Werte umgerechnet werden.

```python
%%p5 600 300
const werte = [3, 7, 2, 9, 5, 1, 8, 4];

function setup() {
  createCanvas(600, 300);
  colorMode(HSB);
}

function draw() {
  background(0, 0, 98);
  const faktor = map(mouseX, 0, width, 4, 14, true);

  const durchmesser = werte.map((w) => w * faktor);
  const farben = werte.map((w) => color(w * 30, 70, 90));

  noStroke();
  for (let i = 0; i < werte.length; i++) {
    fill(farben[i]);
    circle(45 + i * 72, height / 2, durchmesser[i]);
    fill(0);
    textAlign(CENTER);
    text(werte[i], 45 + i * 72, height - 20);
  }
  textAlign(LEFT);
  text("Durchmesser: " + durchmesser.map((d) => d.toFixed(0)).join(", "), 10, 20);
}
```

`join(", ")` fügt die Einträge eines Arrays zu einem Text zusammen, mit `", "` dazwischen.

## Teil 2: `filter`, `find`, `some` und `every`

**`filter`** behält nur die Elemente, für die eine Bedingung `true` ergibt, und liefert sie als neues Array. Damit wird das Aufräumen eines Partikelsystems (Modul 23) zu einer einzigen Zeile, ganz ohne rückwärts laufende Schleife:

<!-- #region -->
```javascript
teilchen = teilchen.filter((t) => t.leben > 0);
```
<!-- #endregion -->

Drei Verwandte prüfen ebenfalls eine Bedingung:

- `find` liefert das **erste** passende Element (oder `undefined`),
- `some` prüft, ob **mindestens eines** passt,
- `every` prüft, ob **alle** passen.

Im Beispiel steigen Blasen auf. Abgelaufene werden mit `filter` entfernt. Blasen in der Nähe der Maus werden hervorgehoben, ebenfalls mit `filter`. Die Anzeige oben nutzt `find`, `some` und `every`.

```python
%%p5 600 400
let blasen = [];

function setup() {
  createCanvas(600, 400);
}

function draw() {
  background(225, 240, 250);
  if (frameCount % 4 === 0) {
    blasen.push({ x: random(width), y: height + 20, r: random(8, 30), leben: 255 });
  }

  for (const b of blasen) {
    b.y -= 60 / b.r;
    b.x += random(-1, 1);
    b.leben -= 1.2;
  }
  blasen = blasen.filter((b) => b.leben > 0 && b.y > -40);

  const nahe = blasen.filter((b) => dist(b.x, b.y, mouseX, mouseY) < 80);

  stroke(40, 90, 200);
  for (const b of blasen) {
    fill(255, nahe.includes(b) ? 220 : 60);
    circle(b.x, b.y, b.r * 2);
  }

  const riesig = blasen.find((b) => b.r > 28);
  noStroke();
  fill(0);
  text("Blasen: " + blasen.length + "   in Mausnähe: " + nahe.length, 10, 20);
  text("Gibt es eine riesige Blase? " + (blasen.some((b) => b.r > 28) ? "ja, bei x = " + riesig.x.toFixed(0) : "nein"), 10, 40);
  text("Sind alle Blasen in der oberen Hälfte? " + (blasen.every((b) => b.y < height / 2) ? "ja" : "nein"), 10, 60);
}
```

`nahe.includes(b)` prüft, ob die Blase `b` im Array `nahe` steckt.

## Teil 3: Alles zusammenfassen mit `reduce`

**`reduce`** läuft durch ein Array und fasst alle Elemente zu **einem** Wert zusammen. Es bekommt eine Funktion mit zwei Parametern: dem bisherigen Zwischenergebnis und dem aktuellen Element. Dazu einen Startwert.

<!-- #region -->
```javascript
const summe = zahlen.reduce((bisher, z) => bisher + z, 0);
const groesste = zahlen.reduce((bisher, z) => max(bisher, z), -Infinity);
```
<!-- #endregion -->

Mit `map`, `filter` und `reduce` lassen sich viele Fragen an Daten in einer **Kette** beantworten. Jedes Glied liefert ein Array für das nächste:

<!-- #region -->
```javascript
const flaecheGrosser = kreise
  .filter((k) => k.r > 20)          // nur die großen
  .map((k) => PI * k.r * k.r)        // ihre Flächen
  .reduce((s, f) => s + f, 0);       // aufsummiert
```
<!-- #endregion -->

Klicke, um Kreise hinzuzufügen. Die Statistik rechts wird in jedem Bild mit solchen Ketten neu berechnet.

```python
%%p5 600 400
let kreise = [];

function setup() {
  createCanvas(600, 400);
  for (let i = 0; i < 12; i++) neuerKreis(random(20, 380), random(20, 380));
}

function neuerKreis(x, y) {
  kreise.push({ x, y, r: random(5, 40), rot: random() < 0.4 });
}

function mousePressed() {
  if (mouseX < 400) neuerKreis(mouseX, mouseY);
}

function draw() {
  background(250);
  noStroke();
  for (const k of kreise) {
    fill(k.rot ? color(220, 70, 60, 180) : color(40, 90, 200, 180));
    circle(k.x, k.y, k.r * 2);
  }

  const anzahl = kreise.length;
  const summeR = kreise.reduce((s, k) => s + k.r, 0);
  const groesster = kreise.reduce((b, k) => max(b, k.r), 0);
  const roteAnzahl = kreise.filter((k) => k.rot).length;
  const flaecheGross = kreise
    .filter((k) => k.r > 20)
    .map((k) => PI * k.r * k.r)
    .reduce((s, f) => s + f, 0);

  fill(240);
  rect(400, 0, 200, height);
  fill(0);
  textSize(14);
  const zeilen = [
    `Kreise: ${anzahl}`,
    `davon rot: ${roteAnzahl}`,
    `mittlerer Radius: ${(summeR / anzahl).toFixed(1)}`,
    `größter Radius: ${groesster.toFixed(1)}`,
    `Fläche aller großen`,
    `Kreise (r > 20): ${flaecheGross.toFixed(0)}`,
  ];
  zeilen.forEach((z, i) => text(z, 412, 30 + i * 24));
  text("Klick: neuer Kreis", 412, height - 15);
}
```

Hier sind drei weitere Neuheiten versteckt:

- `{ x, y, r: … }` ist die Kurzschreibweise für `{ x: x, y: y, r: … }`. Heißt die Variable so wie die Eigenschaft, genügt der Name.
- Text in **Backticks** `` `…` `` ist ein **Vorlagen-String** (*template literal*). Alles in `${ }` wird ausgerechnet und eingesetzt. Das ist übersichtlicher als viele `+`.
- `forEach` ruft eine Funktion für jedes Element auf und übergibt als zweiten Wert die Position `i`.

## Teil 4: Sortieren

**`sort`** bringt ein Array in eine Reihenfolge. Für Zahlen braucht es eine **Vergleichsfunktion** `(a, b) => …`. Ist ihr Ergebnis negativ, kommt `a` vor `b`, ist es positiv, kommt `b` vor `a`:

<!-- #region -->
```javascript
zahlen.sort((a, b) => a - b);   // aufsteigend
zahlen.sort((a, b) => b - a);   // absteigend
```
<!-- #endregion -->

Ohne Vergleichsfunktion sortiert JavaScript alles als Text, dann kommt `10` vor `9`. Und Achtung: `sort` verändert das Array selbst. Soll das Original erhalten bleiben, sortiert man eine Kopie: `[...zahlen].sort(…)`.

Die drei Punkte `...` heißen **Spread-Syntax**. Sie packen ein Array aus, als stünden seine Elemente einzeln da. So entsteht mit `[...a]` eine Kopie, mit `[...a, ...b]` eine Verbindung zweier Arrays und mit `max(...zahlen)` das Maximum.

Im Beispiel liegen Säulen nebeneinander. Die Tasten wählen die Reihenfolge: `1` ursprünglich, `2` aufsteigend, `3` absteigend, `4` nach Abstand zur Maus. Die Säulen gleiten zu ihrem neuen Platz.

```python
%%p5 600 400
const original = [];
let reihenfolge = "ursprünglich";

function setup() {
  createCanvas(600, 400);
  for (let i = 0; i < 20; i++) {
    original.push({ wert: floor(random(10, 100)), x: 20 + i * 28, farbton: i * 18 });
  }
  colorMode(HSB);
}

function keyPressed() {
  if (key === "1") reihenfolge = "ursprünglich";
  if (key === "2") reihenfolge = "aufsteigend";
  if (key === "3") reihenfolge = "absteigend";
  if (key === "4") reihenfolge = "Abstand zur Maus";
}

function sortiert() {
  const kopie = [...original];
  if (reihenfolge === "aufsteigend") kopie.sort((a, b) => a.wert - b.wert);
  if (reihenfolge === "absteigend") kopie.sort((a, b) => b.wert - a.wert);
  if (reihenfolge === "Abstand zur Maus") {
    kopie.sort((a, b) => abs(a.x - mouseX) - abs(b.x - mouseX));
  }
  return kopie;
}

function draw() {
  background(0, 0, 98);
  const liste = sortiert();
  liste.forEach((saeule, platz) => {
    const ziel = 20 + platz * 28;
    saeule.x = lerp(saeule.x, ziel, 0.15); // sanft zum Ziel gleiten
  });

  noStroke();
  for (const s of original) {
    fill(s.farbton, 60, 90);
    rect(s.x, height - 40 - s.wert * 3, 22, s.wert * 3);
    fill(0);
    textAlign(CENTER);
    text(s.wert, s.x + 11, height - 22);
  }

  const werte = original.map((s) => s.wert);
  textAlign(LEFT);
  text(`Reihenfolge: ${reihenfolge}   (Tasten 1–4)`, 10, 20);
  text(`kleinster Wert: ${min(...werte)}   größter Wert: ${max(...werte)}`, 10, 40);
}
```

`lerp(a, b, 0.15)` liefert einen Wert, der 15 % des Weges von `a` nach `b` liegt. In jedem Bild ein Stück, so entsteht eine weiche Bewegung, die zum Ziel hin langsamer wird. Bei „Abstand zur Maus“ ändert sich die Reihenfolge laufend, während du die Maus bewegst.

## Teil 5: Auspacken und Standardwerte

Die **Destrukturierung** ist das Gegenstück zur Spread-Syntax: Sie packt Arrays und Objekte in einzelne Variablen aus.

<!-- #region -->
```javascript
const [erstes, zweites] = [10, 20, 30];        // erstes = 10, zweites = 20
const [kopf, ...rest] = [10, 20, 30];          // kopf = 10, rest = [20, 30]
const { x, y } = punkt;                         // x = punkt.x, y = punkt.y
const { name, farbe = "grau" } = figur;        // farbe ist "grau", falls figur keine hat
[a, b] = [b, a];                                // zwei Variablen tauschen
```
<!-- #endregion -->

Auch Funktionen können ihre Parameter auspacken und **Standardwerte** haben. Das ist praktisch für Funktionen mit vielen Einstellungen: Man übergibt ein Objekt und nennt nur, was vom Standard abweicht.

<!-- #region -->
```javascript
function stern({ x, y, zacken = 5, radius = 40, farbe = "gold" }) { … }
stern({ x: 100, y: 100 });                      // alles andere Standard
stern({ x: 200, y: 100, zacken: 8, farbe: "tomato" });
```
<!-- #endregion -->

Die Reihenfolge der Angaben spielt dann keine Rolle mehr, und der Aufruf erklärt sich selbst. Dazu kommt der Operator `?.` (*optional chaining*): `figur?.farbe` liefert `undefined`, statt einen Fehler zu werfen, falls `figur` gar nicht existiert.

```python
%%p5 600 300
function stern({ x, y, zacken = 5, radius = 40, innen = 0.45, farbe = "gold", drehung = 0 }) {
  push();
  translate(x, y);
  rotate(drehung);
  fill(farbe);
  stroke(60);
  beginShape();
  for (let i = 0; i < zacken * 2; i++) {
    const r = i % 2 === 0 ? radius : radius * innen;
    const w = (i * PI) / zacken - HALF_PI;
    vertex(r * cos(w), r * sin(w));
  }
  endShape(CLOSE);
  pop();
}

const sterne = [
  { x: 80, y: 150 },
  { x: 200, y: 150, zacken: 8, farbe: "tomato" },
  { x: 320, y: 150, zacken: 3, radius: 55, innen: 0.3, farbe: "skyblue" },
  { x: 450, y: 150, zacken: 12, innen: 0.8, farbe: "plum" },
  { x: 550, y: 150, radius: 25 },
];

function setup() {
  createCanvas(600, 300);
}

function draw() {
  background(250);
  for (const s of sterne) {
    const naheMaus = dist(s.x, s.y, mouseX, mouseY) < 60;
    // Spread bei Objekten: alle Angaben übernehmen, drehung ergänzen
    stern({ ...s, drehung: naheMaus ? frameCount * 0.05 : 0 });
  }

  const [erster, ...uebrige] = sterne;
  const { zacken = 5 } = erster;
  noStroke();
  fill(0);
  text(`Der erste Stern hat ${zacken} Zacken, ${uebrige.length} weitere folgen.`, 10, 20);
  text("Fahre mit der Maus über einen Stern.", 10, height - 15);
}
```

`{ ...s, drehung: … }` ist Spread bei Objekten: Alle Eigenschaften von `s` werden übernommen, `drehung` kommt dazu oder wird überschrieben. Das Original `s` bleibt unverändert.

## Teil 6: Eine Wetterstation

Im Projekt bereitest du Daten auf und stellst sie dar, wie es Datenjournalistinnen und Datenjournalisten tun. Die Daten sind ein Jahr Wetteraufzeichnungen einer erfundenen Wetterstation: für jeden Tag Temperatur und Regenmenge. Sie werden mit `noise` erzeugt, damit sie realistisch schwanken. Ein fester `noiseSeed` sorgt dafür, dass es immer dieselben Daten sind.

Das Programm beantwortet daraus Fragen, jede mit einer Kette aus `map`, `filter`, `reduce` und `sort`:

- Wie warm war es im Mittel in jedem Monat?
- Welches waren die fünf heißesten Tage?
- An wie vielen Tagen hat es geregnet?

Die Taste `t` zeigt die Temperaturen als Linie, `r` die Regenmengen als Säulen. Fährst du mit der Maus über das Diagramm, erscheinen die Werte des Tages darunter.

```python
%%p5 700 500
const MONATE = ["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"];
const TAGE_PRO_MONAT = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
let tage = [];
let ansicht = "t";

function datenErzeugen() {
  noiseSeed(7);
  randomSeed(7);
  let nr = 0;
  TAGE_PRO_MONAT.forEach((anzahl, monat) => {
    for (let tag = 1; tag <= anzahl; tag++) {
      const jahreszeit = -cos((nr / 365) * TWO_PI);           // −1 im Januar, +1 im Juli
      const temperatur = 10 + jahreszeit * 10 + (noise(nr * 0.08) - 0.5) * 16;
      const regenNeigung = noise(nr * 0.15 + 100);
      const regen = regenNeigung > 0.55 ? (regenNeigung - 0.55) * 60 * random(0.5, 1.5) : 0;
      tage.push({ nr, monat, tag, temperatur, regen });
      nr++;
    }
  });
}

function setup() {
  createCanvas(700, 500);
  datenErzeugen();
}

function keyPressed() {
  if (key === "t" || key === "r") ansicht = key;
}

function draw() {
  background(250);
  const links = 50, rechts = width - 20, oben = 40, unten = 280;
  const x = (nr) => map(nr, 0, tage.length - 1, links, rechts);

  // --- Fragen an die Daten ---
  const monatsMittel = MONATE.map((_, m) => {
    const imMonat = tage.filter((t) => t.monat === m);
    return imMonat.reduce((s, t) => s + t.temperatur, 0) / imMonat.length;
  });
  const heisseste = [...tage].sort((a, b) => b.temperatur - a.temperatur).slice(0, 5);
  const regentage = tage.filter((t) => t.regen > 0).length;
  const regenSumme = tage.reduce((s, t) => s + t.regen, 0);
  const temperaturen = tage.map((t) => t.temperatur);
  const tMin = min(...temperaturen);
  const tMax = max(...temperaturen);

  // --- Diagramm ---
  stroke(220);
  for (let m = 0; m < 12; m++) {
    const erster = tage.find((t) => t.monat === m);
    line(x(erster.nr), oben, x(erster.nr), unten);
    noStroke();
    fill(120);
    text(MONATE[m], x(erster.nr) + 4, unten + 15);
    stroke(220);
  }

  if (ansicht === "t") {
    const y = (t) => map(t, -10, 35, unten, oben);
    stroke(200);
    line(links, y(0), rechts, y(0)); // Nulllinie
    noFill();
    stroke(220, 90, 50);
    strokeWeight(1.5);
    beginShape();
    for (const t of tage) vertex(x(t.nr), y(t.temperatur));
    endShape();
    strokeWeight(1);
    // Monatsmittel als Stufen
    stroke(40, 90, 200);
    strokeWeight(3);
    for (let m = 0; m < 12; m++) {
      const imMonat = tage.filter((t) => t.monat === m);
      line(x(imMonat[0].nr), y(monatsMittel[m]), x(imMonat[imMonat.length - 1].nr), y(monatsMittel[m]));
    }
    strokeWeight(1);
    noStroke();
    fill(0);
    for (const t of [-10, 0, 10, 20, 30]) text(t + "°", 15, y(t) + 4);
    // die heißesten Tage markieren
    fill(220, 90, 50);
    for (const t of heisseste) circle(x(t.nr), y(t.temperatur), 8);
  } else {
    const y = (r) => map(r, 0, 20, unten, oben);
    noStroke();
    fill(40, 120, 200);
    for (const t of tage.filter((t) => t.regen > 0)) {
      rect(x(t.nr) - 0.8, y(t.regen), 1.6, unten - y(t.regen));
    }
    fill(0);
    for (const r of [0, 5, 10, 15, 20]) text(r + " mm", 5, y(r) + 4);
  }

  // --- Maus über dem Diagramm ---
  if (mouseX >= links && mouseX <= rechts && mouseY >= oben && mouseY <= unten) {
    const nr = round(map(mouseX, links, rechts, 0, tage.length - 1));
    const { tag, monat, temperatur, regen } = tage[nr];
    stroke(0, 80);
    line(x(nr), oben, x(nr), unten);
    noStroke();
    fill(0);
    text(`${tag}. ${MONATE[monat]}: ${temperatur.toFixed(1)} °C, ${regen.toFixed(1)} mm Regen`, links, unten + 40);
  }

  // --- Antworten ---
  fill(0);
  textSize(13);
  const spalte1 = 50, spalte2 = 380;
  text("Monatsmittel (°C):", spalte1, 350);
  MONATE.forEach((name, m) => {
    text(`${name}: ${monatsMittel[m].toFixed(1)}`, spalte1 + (m % 4) * 80, 372 + floor(m / 4) * 20);
  });
  text("Die fünf heißesten Tage:", spalte2, 350);
  heisseste.forEach(({ tag, monat, temperatur }, i) => {
    text(`${i + 1}. ${tag}. ${MONATE[monat]}: ${temperatur.toFixed(1)} °C`, spalte2, 372 + i * 18);
  });
  text(`Regentage: ${regentage} von ${tage.length}, zusammen ${regenSumme.toFixed(0)} mm`, spalte1, 450);
  text(`Spanne: ${tMin.toFixed(1)} °C bis ${tMax.toFixed(1)} °C`, spalte1, 470);
  textSize(12);
  text("Taste t: Temperatur   Taste r: Regen", spalte1, 20);
}
```

Einige Stellen lohnen einen zweiten Blick:

- `MONATE.map((_, m) => …)` braucht nur die Position `m`, nicht den Monatsnamen. Ein Unterstrich als Parametername zeigt: Dieser Wert wird nicht benutzt.
- `[...tage].sort(…).slice(0, 5)` kopiert, sortiert und schneidet die ersten fünf ab. Ohne die Kopie wäre `tage` danach umsortiert, und die Linie im Diagramm würde wild hin- und herspringen.
- `heisseste.forEach(({ tag, monat, temperatur }, i) => …)` packt jedes Objekt schon in der Parameterliste aus.

## Übung

1. Schreibe in Teil 1 eine Kette, die aus `werte` nur die geraden Zahlen nimmt, sie quadriert und aufsummiert.
2. Ersetze im Partikelsystem aus Modul 23, Teil 2, die rückwärts laufende Schleife durch `forEach` und `filter`.
3. Ergänze die Wetterstation um die Frage „Welcher Monat war am regenreichsten?“ und markiere ihn im Diagramm.
4. Bonus: Zähle in der Wetterstation die längste Hitzeperiode, also die meisten aufeinanderfolgenden Tage über 25 °C. Tipp: `reduce` kann als Zwischenergebnis auch ein Objekt mitführen, zum Beispiel `{ aktuell: 0, laengste: 0 }`.

```python
%%p5 700 500
function setup() {
  createCanvas(700, 500);
}

function draw() {
  background(250);
}
```
