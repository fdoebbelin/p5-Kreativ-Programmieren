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

# 40 Genetische Algorithmen

Mit diesem Modul beginnt der Block **Evolution und Lernen**. Bisher hast du jedes Verhalten selbst programmiert: Du hast festgelegt, wie ein Agent lenkt oder wie die KI einen Zug bewertet. Jetzt drehen wir das um. Wir beschreiben nur, **was gut ist**, und lassen den Computer selbst herausfinden, **wie** man es erreicht. Das Vorbild ist die Natur: Evolution durch Vererbung, Mutation und Auslese. Programme, die so arbeiten, heißen **genetische Algorithmen**.

## Lernziele

- Du verstehst, warum reines Raten bei großen Suchräumen scheitert.
- Du speicherst eine Lösung als Erbgut (DNA) und bewertest sie mit einer Fitnessfunktion.
- Du programmierst Auswahl, Kreuzung und Mutation.
- Du beobachtest, wie Populationsgröße, Mutationsrate und Auslesedruck die Evolution beeinflussen.
- Du lässt Raketen lernen, ein Ziel zu treffen und einem Hindernis auszuweichen.

```python
%load_ext p5magic
```

## Teil 1: Raten reicht nicht

Ein altes Gedankenexperiment: Ein Affe tippt zufällig auf einer Schreibmaschine. Schreibt er irgendwann ein Gedicht? Rein mathematisch ja, aber es dauert unvorstellbar lange.

Probieren wir es mit einem kurzen Wort: `katze`. Die Schreibmaschine hat 26 Buchstaben und ein Leerzeichen, also 27 Tasten. Die Wahrscheinlichkeit, `katze` zufällig zu treffen, ist 1 zu 27⁵, also etwa 1 zu 14 Millionen. Der Computer tippt hier 2000 Versuche pro Bild. Die Anzeige zeigt den besten Versuch bisher, gemessen an der Zahl der richtigen Buchstaben an der richtigen Stelle.

```python
%%p5 600 250
const ZIEL = "katze";
const ZEICHEN = "abcdefghijklmnopqrstuvwxyz ".split(""); // Array der 27 Tasten
let versuche = 0;
let bester = "";
let besteTreffer = -1;

function zufallsWort(laenge) {
  let w = "";
  for (let i = 0; i < laenge; i++) w += random(ZEICHEN);
  return w;
}

function treffer(wort) {
  let n = 0;
  for (let i = 0; i < ZIEL.length; i++) if (wort[i] === ZIEL[i]) n++;
  return n;
}

function setup() {
  createCanvas(600, 250);
  textFont("monospace");
}

function draw() {
  let letztes;
  for (let k = 0; k < 2000 && besteTreffer < ZIEL.length; k++) {
    letztes = zufallsWort(ZIEL.length);
    versuche++;
    const t = treffer(letztes);
    if (t > besteTreffer) {
      besteTreffer = t;
      bester = letztes;
    }
  }

  background(250);
  fill(0);
  textSize(16);
  text("Ziel:            " + ZIEL, 20, 40);
  text("letzter Versuch: " + (letztes ?? bester), 20, 70);
  text("bester Versuch:  " + bester + "  (" + besteTreffer + " von " + ZIEL.length + " richtig)", 20, 100);
  text("Versuche:        " + versuche.toLocaleString("de-DE"), 20, 130);
  textSize(13);
  text("Bei 2000 Versuchen pro Bild dauert es im Mittel mindestens zwei Minuten.", 20, 180);
  text("Für den Satz „programmieren macht spass“ bräuchte es länger, als das Universum alt ist.", 20, 200);
}
```

Das Problem ist der **Suchraum**: Mit jedem weiteren Buchstaben wird er 27-mal größer. Raten nützt nichts. Wir brauchen ein Verfahren, das gute Versuche **weiterentwickelt**.

## Teil 2: Erbgut, Fitness, Kreuzung und Mutation

Die Evolution braucht drei Zutaten:

1. **Vererbung:** Lebewesen geben Eigenschaften an ihre Kinder weiter. Bei uns ist das Erbgut, die **DNA**, ein Array von Buchstaben.
2. **Variation:** Kinder sind nicht genau wie ihre Eltern. Sie mischen das Erbgut beider Eltern (**Kreuzung**), und gelegentlich verändert sich ein Gen zufällig (**Mutation**).
3. **Auslese:** Wer besser an die Umwelt angepasst ist, hat mehr Nachkommen. Wie gut jemand angepasst ist, misst die **Fitnessfunktion**. Hier ist es der Anteil richtiger Buchstaben.

Die Klasse `DNA` bündelt diese Fähigkeiten. Bei der Kreuzung wählen wir eine zufällige Mitte: Davor kommen die Gene vom ersten Elternteil, danach vom zweiten.

<!-- #region -->
```javascript
kreuzen(partner) {
  const kind = new DNA(this.gene.length);
  const mitte = floor(random(this.gene.length));
  for (let i = 0; i < this.gene.length; i++) {
    kind.gene[i] = i < mitte ? this.gene[i] : partner.gene[i];
  }
  return kind;
}
```
<!-- #endregion -->

Das Beispiel zeigt zwei Eltern, ihr Kind nach der Kreuzung und nach der Mutation. Die Farben verraten, von wem jedes Gen stammt. Klicke für ein neues Kind.

```python
%%p5 600 300
const ZIEL = "programmieren macht spass";
const ZEICHEN = "abcdefghijklmnopqrstuvwxyz ";

class DNA {
  constructor(laenge) {
    this.gene = [];
    for (let i = 0; i < laenge; i++) this.gene[i] = random(ZEICHEN.split(""));
  }

  fitness() {
    let n = 0;
    for (let i = 0; i < ZIEL.length; i++) if (this.gene[i] === ZIEL[i]) n++;
    return n / ZIEL.length;
  }

  kreuzen(partner) {
    const kind = new DNA(this.gene.length);
    this.mitte = floor(random(this.gene.length));
    for (let i = 0; i < this.gene.length; i++) {
      kind.gene[i] = i < this.mitte ? this.gene[i] : partner.gene[i];
    }
    return kind;
  }

  mutieren(rate) {
    const veraendert = [];
    for (let i = 0; i < this.gene.length; i++) {
      if (random() < rate) {
        this.gene[i] = random(ZEICHEN.split(""));
        veraendert.push(i);
      }
    }
    return veraendert;
  }
}

let mutter, vater, kind, mutiert, mitte;

function neu() {
  mutter = new DNA(ZIEL.length);
  vater = new DNA(ZIEL.length);
  kind = mutter.kreuzen(vater);
  mitte = mutter.mitte;
  mutiert = new DNA(ZIEL.length);
  mutiert.gene = [...kind.gene];
  mutiert.veraendert = mutiert.mutieren(0.1);
}

function setup() {
  createCanvas(600, 300);
  textFont("monospace");
  neu();
}

function mousePressed() {
  neu();
}

function zeile(titel, dna, y, farbe) {
  fill(0);
  textSize(14);
  text(titel, 20, y);
  textSize(18);
  for (let i = 0; i < dna.gene.length; i++) {
    fill(farbe(i));
    text(dna.gene[i] === " " ? "·" : dna.gene[i], 150 + i * 16, y);
  }
  fill(0);
  textSize(13);
  text((dna.fitness() * 100).toFixed(0) + " %", 560, y);
}

function draw() {
  background(250);
  const blau = color(40, 90, 200);
  const orange = color(220, 120, 0);
  zeile("Ziel", { gene: ZIEL.split(""), fitness: () => 1 }, 50, () => color(0));
  zeile("Mutter", mutter, 100, () => blau);
  zeile("Vater", vater, 130, () => orange);
  zeile("Kind", kind, 180, (i) => (i < mitte ? blau : orange));
  zeile("nach Mutation", mutiert, 230, (i) => (mutiert.veraendert.includes(i) ? color(220, 40, 40) : i < mitte ? blau : orange));
  fill(0);
  textSize(12);
  text("Kreuzung bei Stelle " + mitte + ", rot: mutierte Gene. Klick: neue Eltern", 20, 280);
}
```

Zufällige Eltern sind natürlich schlecht, ihre Fitness liegt meist unter 10 %. Erst die Auslese über viele Generationen macht den Unterschied.

## Teil 3: Eine Population entwickelt sich

Jetzt setzen wir alles zusammen. Eine **Population** von 200 zufälligen Wörtern durchläuft Generation für Generation diese Schritte:

1. **Bewerten:** Für jedes Wort die Fitness berechnen.
2. **Auswählen:** Eltern zufällig auswählen, wobei fitte Wörter häufiger drankommen.
3. **Vermehren:** Je zwei Eltern kreuzen und das Kind mutieren. So entsteht eine komplett neue Population.

Für das Auswählen gibt es einen einfachen Trick, die **Zurückweisungsmethode**: Man wählt einen zufälligen Kandidaten und würfelt eine Zahl zwischen 0 und der höchsten Fitness. Ist die Fitness des Kandidaten größer als die gewürfelte Zahl, ist er gewählt. Sonst versucht man es mit einem neuen Kandidaten. So kommt ein doppelt so fittes Wort doppelt so oft zum Zug.

<!-- #region -->
```javascript
function auswaehlen(population, maxFitness) {
  while (true) {
    const kandidat = random(population);
    if (random(maxFitness) < kandidat.fitness()) return kandidat;
  }
}
```
<!-- #endregion -->

```python
%%p5 600 450
const ZIEL = "programmieren macht spass";
const ZEICHEN = "abcdefghijklmnopqrstuvwxyz ";
const GROESSE = 200;
const MUTATION = 0.01;

class DNA {
  constructor() {
    this.gene = [];
    for (let i = 0; i < ZIEL.length; i++) this.gene[i] = random(ZEICHEN.split(""));
  }

  berechneFitness() {
    let n = 0;
    for (let i = 0; i < ZIEL.length; i++) if (this.gene[i] === ZIEL[i]) n++;
    this.fitness = n / ZIEL.length;
  }

  kreuzen(partner) {
    const kind = new DNA();
    const mitte = floor(random(ZIEL.length));
    for (let i = 0; i < ZIEL.length; i++) kind.gene[i] = i < mitte ? this.gene[i] : partner.gene[i];
    return kind;
  }

  mutieren() {
    for (let i = 0; i < this.gene.length; i++) {
      if (random() < MUTATION) this.gene[i] = random(ZEICHEN.split(""));
    }
  }

  text() {
    return this.gene.join("");
  }
}

let population = [];
let generation = 0;
let fertig = false;

function auswaehlen(maxFitness) {
  while (true) {
    const kandidat = random(population);
    if (random(maxFitness) < kandidat.fitness) return kandidat;
  }
}

function setup() {
  createCanvas(600, 450);
  textFont("monospace");
  for (let i = 0; i < GROESSE; i++) population.push(new DNA());
}

function draw() {
  for (const d of population) d.berechneFitness();
  const sortiert = [...population].sort((a, b) => b.fitness - a.fitness);
  const beste = sortiert[0];
  if (beste.fitness === 1) fertig = true;

  background(250);
  fill(0);
  textSize(20);
  text(beste.text(), 20, 45);
  textSize(14);
  const mittel = population.reduce((s, d) => s + d.fitness, 0) / GROESSE;
  text("Generation: " + generation, 20, 80);
  text("beste Fitness: " + (beste.fitness * 100).toFixed(0) + " %", 20, 100);
  text("mittlere Fitness: " + (mittel * 100).toFixed(1) + " %", 20, 120);
  text("Populationsgröße: " + GROESSE + ", Mutationsrate: " + MUTATION * 100 + " %", 20, 140);
  textSize(12);
  fill(120);
  for (let i = 0; i < 14; i++) text(sortiert[i].text(), 20, 180 + i * 18);

  if (fertig) {
    fill(30, 150, 60);
    textSize(16);
    text("Ziel erreicht!", 400, 45);
    noLoop();
    return;
  }

  // nächste Generation
  const maxFitness = max(beste.fitness, 0.001);
  const neu = [];
  for (let i = 0; i < GROESSE; i++) {
    const kind = auswaehlen(maxFitness).kreuzen(auswaehlen(maxFitness));
    kind.mutieren();
    neu.push(kind);
  }
  population = neu;
  generation++;
}
```

Wo der Affe länger als das Universum bräuchte, findet der genetische Algorithmus den Satz meist nach einigen hundert Generationen, selten nach mehr als tausend. Das Geheimnis: Gute Teillösungen bleiben erhalten und werden kombiniert, statt jedes Mal von vorn zu beginnen.

## Teil 4: An den Stellschrauben drehen

Ein genetischer Algorithmus hat Stellschrauben, deren Wirkung man ausprobieren muss. Die zwei wichtigsten:

- **Populationsgröße:** Eine große Population enthält mehr Vielfalt, braucht aber mehr Rechenzeit pro Generation.
- **Mutationsrate:** Ohne Mutation können verlorene Buchstaben nie wieder auftauchen. Zu viel Mutation zerstört dagegen gute Lösungen, bevor sie sich durchsetzen.

Das Beispiel lässt mehrere Einstellungen gleichzeitig gegeneinander antreten und zeichnet für jede die beste Fitness pro Generation als Kurve. Ein Klick startet einen neuen Wettlauf.

```python
%%p5 600 400
const ZIEL = "programmieren macht spass";
const ZEICHEN = "abcdefghijklmnopqrstuvwxyz ".split("");
const EINSTELLUNGEN = [
  { groesse: 200, mutation: 0, farbe: [150, 150, 150] },
  { groesse: 200, mutation: 0.01, farbe: [40, 90, 200] },
  { groesse: 200, mutation: 0.1, farbe: [220, 120, 0] },
  { groesse: 50, mutation: 0.01, farbe: [30, 150, 60] },
];
const MAX_GEN = 400;
let laeufe;

function zufallsGene() {
  return ZIEL.split("").map(() => random(ZEICHEN));
}

function fitness(gene) {
  let n = 0;
  for (let i = 0; i < ZIEL.length; i++) if (gene[i] === ZIEL[i]) n++;
  return n / ZIEL.length;
}

function generation(lauf) {
  const pop = lauf.population;
  const fit = pop.map(fitness);
  const maxF = max(max(fit), 0.001);
  const waehlen = () => {
    while (true) {
      const i = floor(random(pop.length));
      if (random(maxF) < fit[i]) return pop[i];
    }
  };
  lauf.verlauf.push(max(fit));
  lauf.population = pop.map(() => {
    const a = waehlen();
    const b = waehlen();
    const mitte = floor(random(ZIEL.length));
    return a.map((g, i) => {
      const gen = i < mitte ? g : b[i];
      return random() < lauf.mutation ? random(ZEICHEN) : gen;
    });
  });
}

function starten() {
  laeufe = EINSTELLUNGEN.map((e) => ({
    ...e,
    population: Array.from({ length: e.groesse }, zufallsGene),
    verlauf: [],
  }));
}

function setup() {
  createCanvas(600, 400);
  starten();
}

function mousePressed() {
  starten();
}

function draw() {
  for (let k = 0; k < 4; k++) {
    for (const l of laeufe) {
      if (l.verlauf.length < MAX_GEN && l.verlauf[l.verlauf.length - 1] !== 1) generation(l);
    }
  }

  background(250);
  const x = (g) => map(g, 0, MAX_GEN, 50, width - 20);
  const y = (f) => map(f, 0, 1, height - 40, 20);
  stroke(220);
  for (const f of [0, 0.25, 0.5, 0.75, 1]) line(50, y(f), width - 20, y(f));
  noStroke();
  fill(0);
  textSize(11);
  for (const f of [0, 0.5, 1]) text(f * 100 + " %", 10, y(f) + 4);
  text("Generation", width - 80, height - 20);

  laeufe.forEach((l, nr) => {
    noFill();
    stroke(...l.farbe);
    strokeWeight(2);
    beginShape();
    l.verlauf.forEach((f, g) => vertex(x(g), y(f)));
    endShape();
    noStroke();
    fill(...l.farbe);
    const fertig = l.verlauf[l.verlauf.length - 1] === 1 ? " – fertig nach " + l.verlauf.length : "";
    text(`Größe ${l.groesse}, Mutation ${l.mutation * 100} %${fertig}`, 60, height - 120 + nr * 16);
  });
}
```

Typisch ist: Ohne Mutation (grau) bleibt die Kurve stecken, sobald die Vielfalt aufgebraucht ist. Mit 10 % Mutation (orange) steigt sie schnell an, erreicht das Ziel aber nur mit Glück, weil ständig richtige Buchstaben zerstört werden. Eine kleine Population (grün) braucht viel länger. Da Zufall im Spiel ist, sieht jeder Lauf etwas anders aus.

## Teil 5: Auslesedruck

Wie stark bevorzugt die Auswahl die Besten? Mit der Fitness als Anteil richtiger Buchstaben ist ein Wort mit 60 % nur wenig besser als eines mit 55 %. Die Auswahl macht kaum einen Unterschied, und die Evolution kommt gegen Ende nur langsam voran.

Man kann den **Auslesedruck** erhöhen, indem man die Fitness vor der Auswahl umformt, zum Beispiel quadriert oder exponentiell macht:

<!-- #region -->
```javascript
fitness = anteil;              // linear
fitness = anteil * anteil;     // quadratisch: Unterschiede werden größer
fitness = pow(2, anteil * 20); // exponentiell: jeder richtige Buchstabe verdoppelt
```
<!-- #endregion -->

Zu viel Druck hat aber auch einen Preis: Dann vermehren sich nur noch wenige Spitzenreiter, die Population wird einförmig und bleibt bei einer Zwischenlösung hängen. Das Beispiel vergleicht die drei Varianten in je 20 Läufen und zeigt, wie viele Generationen sie im Mittel bis zum Ziel brauchen. Die Rechnung dauert einen Moment.

```python
%%p5 600 300
const ZIEL = "programmieren macht spass";
const ZEICHEN = "abcdefghijklmnopqrstuvwxyz ".split("");
const FORMEN = [
  { name: "linear", f: (a) => a, farbe: [150, 150, 150] },
  { name: "quadratisch", f: (a) => a * a, farbe: [40, 90, 200] },
  { name: "exponentiell", f: (a) => pow(2, a * 20), farbe: [220, 120, 0] },
];
let ergebnisse = FORMEN.map(() => []);
let form = 0;

function anteil(gene) {
  let n = 0;
  for (let i = 0; i < ZIEL.length; i++) if (gene[i] === ZIEL[i]) n++;
  return n / ZIEL.length;
}

function lauf(umformen) {
  let pop = Array.from({ length: 150 }, () => ZIEL.split("").map(() => random(ZEICHEN)));
  for (let gen = 1; gen <= 1500; gen++) {
    const anteile = pop.map(anteil);
    if (anteile.includes(1)) return gen;
    const fit = anteile.map(umformen);
    const maxF = max(fit) || 1;
    const waehlen = () => {
      while (true) {
        const i = floor(random(pop.length));
        if (random(maxF) < fit[i]) return pop[i];
      }
    };
    pop = pop.map(() => {
      const a = waehlen();
      const b = waehlen();
      const mitte = floor(random(ZIEL.length));
      return a.map((g, i) => (random() < 0.01 ? random(ZEICHEN) : i < mitte ? g : b[i]));
    });
  }
  return 1500; // nicht geschafft
}

function setup() {
  createCanvas(600, 300);
}

function draw() {
  // ein Lauf pro Bild, damit die Seite bedienbar bleibt
  if (form < FORMEN.length) {
    ergebnisse[form].push(lauf(FORMEN[form].f));
    if (ergebnisse[form].length === 20) form++;
  }

  background(250);
  fill(0);
  textSize(14);
  text("Generationen bis zum Ziel (je 20 Läufe, Population 150, Mutation 1 %)", 20, 30);
  FORMEN.forEach((fo, k) => {
    const werte = ergebnisse[k];
    const y = 80 + k * 70;
    fill(...fo.farbe);
    noStroke();
    for (const w of werte) circle(map(w, 0, 1500, 140, 580), y, 8);
    fill(0);
    text(fo.name, 20, y + 5);
    if (werte.length > 0) {
      const mittel = werte.reduce((s, w) => s + w, 0) / werte.length;
      text(`Mittel: ${mittel.toFixed(0)}  (${werte.length} Läufe)`, 140, y + 30);
    }
  });
  fill(120);
  textSize(11);
  text("0", 136, 280);
  text("1500 (nicht geschafft)", 500, 280);
}
```

Die quadratische und die exponentielle Variante sind hier deutlich schneller als die lineare. Bei anderen Aufgaben kann zu hoher Druck aber schaden. Welche Form am besten passt, ist Erfahrungssache und wird ausprobiert.

## Teil 6: Kluge Raketen

Im Projekt lernen Raketen, ein Ziel zu treffen. Das Erbgut einer Rakete ist diesmal kein Wort, sondern ein **Flugplan**: ein Array aus 300 kleinen Kraftvektoren, einer für jedes Bild ihres Lebens. Im ersten Bild wird die erste Kraft angewandt, im zweiten die zweite und so weiter. Die Physik kennst du aus Modul 21.

Am Anfang sind die Flugpläne zufällig, und die Raketen torkeln wild herum. Nach 300 Bildern endet eine Generation, und jede Rakete wird bewertet:

- Je näher sie dem Ziel gekommen ist, desto höher die Fitness: `1 / abstand`, quadriert für mehr Auslesedruck.
- Wer das Ziel trifft, bekommt die zehnfache Fitness, und zwar umso mehr, je schneller er war.
- Wer gegen das Hindernis oder den Rand fliegt, bleibt stehen und bekommt nur ein Zehntel.

Kreuzung und Mutation funktionieren wie bei den Wörtern, nur mit Vektoren statt Buchstaben. Ein mutiertes Gen wird durch einen neuen zufälligen Vektor ersetzt.

Mit der Maus kannst du das Hindernis an eine neue Stelle ziehen. Die Taste `s` schaltet den Schnelldurchlauf ein, der zehn Bilder auf einmal berechnet.

```python
%%p5 600 500
const LEBENSDAUER = 300;
const ANZAHL = 80;
const MUTATION = 0.01;
const KRAFT = 0.25;
let raketen = [];
let bild = 0;
let generation = 1;
let ziel;
let hindernis = { x: 200, y: 230, b: 200, h: 16 };
let ziehen = false;
let schnell = false;
let trefferVorher = 0;

class Rakete {
  constructor(gene) {
    this.pos = createVector(width / 2, height - 20);
    this.vel = createVector(0, 0);
    this.gene = gene ?? Array.from({ length: LEBENSDAUER }, () => p5.Vector.random2D().mult(KRAFT));
    this.getroffen = false;
    this.zerschellt = false;
    this.trefferBild = LEBENSDAUER;
  }

  bewegen(i) {
    if (this.getroffen || this.zerschellt) return;
    this.vel.add(this.gene[i]);
    this.vel.limit(5);
    this.pos.add(this.vel);

    if (dist(this.pos.x, this.pos.y, ziel.x, ziel.y) < 15) {
      this.getroffen = true;
      this.trefferBild = i;
      this.pos = ziel.copy();
    }
    const h = hindernis;
    if (this.pos.x > h.x && this.pos.x < h.x + h.b && this.pos.y > h.y && this.pos.y < h.y + h.h) {
      this.zerschellt = true;
    }
    if (this.pos.x < 0 || this.pos.x > width || this.pos.y < 0 || this.pos.y > height) {
      this.zerschellt = true;
    }
  }

  berechneFitness() {
    const d = max(dist(this.pos.x, this.pos.y, ziel.x, ziel.y), 1);
    this.fitness = pow(1 / d, 2);
    if (this.getroffen) this.fitness *= 10 * map(this.trefferBild, 0, LEBENSDAUER, 2, 1);
    if (this.zerschellt) this.fitness /= 10;
  }

  kreuzen(partner) {
    const mitte = floor(random(LEBENSDAUER));
    const gene = this.gene.map((g, i) => {
      if (random() < MUTATION) return p5.Vector.random2D().mult(KRAFT);
      return (i < mitte ? g : partner.gene[i]).copy();
    });
    return new Rakete(gene);
  }

  zeichnen() {
    push();
    translate(this.pos.x, this.pos.y);
    rotate(this.vel.heading());
    noStroke();
    if (this.getroffen) fill(30, 170, 60);
    else if (this.zerschellt) fill(150, 150, 150, 150);
    else fill(40, 90, 200, 180);
    triangle(10, 0, -6, -4, -6, 4);
    pop();
  }
}

function auswaehlen(maxF) {
  while (true) {
    const r = random(raketen);
    if (random(maxF) < r.fitness) return r;
  }
}

function neueGeneration() {
  for (const r of raketen) r.berechneFitness();
  trefferVorher = raketen.filter((r) => r.getroffen).length;
  const maxF = max(raketen.map((r) => r.fitness));
  raketen = raketen.map(() => auswaehlen(maxF).kreuzen(auswaehlen(maxF)));
  bild = 0;
  generation++;
}

function setup() {
  createCanvas(600, 500);
  ziel = createVector(width / 2, 60);
  for (let i = 0; i < ANZAHL; i++) raketen.push(new Rakete());
}

function mousePressed() {
  const h = hindernis;
  if (mouseX > h.x && mouseX < h.x + h.b && mouseY > h.y - 10 && mouseY < h.y + h.h + 10) ziehen = true;
}

function mouseDragged() {
  if (ziehen) {
    hindernis.x = constrain(mouseX - hindernis.b / 2, 0, width - hindernis.b);
    hindernis.y = constrain(mouseY - hindernis.h / 2, 100, height - 80);
  }
}

function mouseReleased() {
  ziehen = false;
}

function keyPressed() {
  if (key === "s") schnell = !schnell;
}

function draw() {
  const schritte = schnell ? 10 : 1;
  for (let k = 0; k < schritte; k++) {
    for (const r of raketen) r.bewegen(bild);
    bild++;
    if (bild >= LEBENSDAUER || raketen.every((r) => r.getroffen || r.zerschellt)) neueGeneration();
  }

  background(20, 25, 40);
  noStroke();
  fill(240, 200, 60);
  circle(ziel.x, ziel.y, 30);
  fill(200, 80, 80);
  rect(hindernis.x, hindernis.y, hindernis.b, hindernis.h, 4);
  for (const r of raketen) r.zeichnen();

  fill(255);
  textSize(13);
  text(`Generation ${generation}   Bild ${bild}/${LEBENSDAUER}   Treffer in der letzten Generation: ${trefferVorher}/${ANZAHL}`, 10, 20);
  text("Hindernis mit der Maus ziehen   s: Schnelldurchlauf " + (schnell ? "an" : "aus"), 10, height - 10);
}
```

Nach etwa 20 bis 40 Generationen findet die erste Rakete das Ziel, danach werden es schnell mehr. Ziehst du das Hindernis an eine andere Stelle, sinkt die Trefferzahl zuerst, und dann passt sich die Population an. Niemand hat den Raketen gesagt, wie sie fliegen sollen. Sie haben es durch Auslese gelernt.

## Übung

1. Ändere in Teil 3 die Mutationsrate auf 0 und auf 0.05. Wie viele Generationen braucht der Algorithmus jeweils?
2. Probiere in Teil 3 eine andere Kreuzung aus: Jedes Gen kommt zufällig, mit je 50 % Wahrscheinlichkeit, von der Mutter oder vom Vater.
3. Führe in Teil 6 **Elitismus** ein: Die beste Rakete jeder Generation wird unverändert in die nächste übernommen. Wird die Evolution dadurch stabiler?
4. Bonus: Baue in Teil 6 ein zweites Hindernis ein, sodass die Raketen einen Slalom fliegen müssen. Wie viele Generationen brauchen sie jetzt?

```python
%%p5 600 500
function setup() {
  createCanvas(600, 500);
}

function draw() {
  background(250);
}
```
