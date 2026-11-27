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

# 10 Ein Spiel bauen

Du kennst jetzt alle Bausteine: Variablen, Bedingungen, Schleifen, Funktionen, Klassen und Arrays. Diese Lektion zeigt, wie man aus einer Idee ein fertiges Programm macht – ohne alles auf einmal schreiben zu müssen.

## Lernziele

- Du zerlegst eine Spielidee in einzelne Teile.
- Du entwickelst und testest jedes Teil für sich.
- Du fügst die Teile zu einem Ganzen zusammen.
- Du gehst bei Fehlern systematisch vor.

```python
%load_ext p5magic
```

## Von der Idee zu den Teilen

Die Idee: **Äpfel fallen vom Baum, ein Korb am unteren Rand fängt sie auf.** Für jeden gefangenen Apfel gibt es einen Punkt, für jeden verpassten verliert man ein Leben. Nach drei verpassten Äpfeln ist das Spiel vorbei.

Statt sofort loszuschreiben, zerlegen wir das Spiel in Teile, die sich jeweils allein bauen und prüfen lassen:

1. **Der Korb** folgt der Maus am unteren Rand.
2. **Die Berührung:** Erkennen, ob ein Apfel den Korb trifft.
3. **Der Takt:** In festen Abständen fällt ein neuer Apfel.
4. **Die Äpfel** fallen, viele gleichzeitig.
5. **Das Zusammensetzen** mit Punkten, Leben und Spielende.

Dieses Vorgehen heißt **schrittweise Entwicklung**: kleine Schritte, jeder sofort ausprobiert. Läuft etwas schief, liegt der Fehler fast immer im zuletzt geschriebenen Stück.

## Teil 1: Der Korb

```python
%%p5 400 300
class Korb {
  constructor() {
    this.b = 80;
    this.h = 20;
    this.y = height - 30;
    this.x = width / 2;
  }

  folgen(zielX) {
    this.x = constrain(zielX, this.b / 2, width - this.b / 2);
  }

  zeichnen() {
    rectMode(CENTER);
    fill(160, 100, 40);
    rect(this.x, this.y, this.b, this.h, 6);
  }
}

let korb;

function setup() {
  createCanvas(400, 300);
  korb = new Korb();
}

function draw() {
  background(200, 230, 255);
  korb.folgen(mouseX);
  korb.zeichnen();
}
```

`constrain(wert, min, max)` hält einen Wert innerhalb einer Grenze. So rutscht der Korb nie über den Rand.

## Teil 2: Die Berührung

Ein Apfel ist ein Kreis, der Korb ein Rechteck. Für ein einfaches Spiel genügt eine Näherung: Der Apfel trifft, wenn sein Mittelpunkt waagerecht über dem Korb liegt und senkrecht nah genug an dessen Oberkante ist. Wir testen das zuerst mit einem Kreis, der an der Maus hängt:

```python
%%p5 400 300
const korb = { x: 200, y: 250, b: 80, h: 20 };

function trifft(apfel, korb) {
  const waagerecht = abs(apfel.x - korb.x) < korb.b / 2;
  const senkrecht = abs(apfel.y - korb.y) < korb.h / 2 + apfel.d / 2;
  return waagerecht && senkrecht;
}

function setup() {
  createCanvas(400, 300);
  rectMode(CENTER);
}

function draw() {
  background(240);
  const apfel = { x: mouseX, y: mouseY, d: 24 };

  fill(160, 100, 40);
  rect(korb.x, korb.y, korb.b, korb.h);

  fill(trifft(apfel, korb) ? color(0, 200, 0) : color(220, 30, 30));
  circle(apfel.x, apfel.y, apfel.d);
}
```

Fahre mit dem Apfel über den Korb: Er wird grün, sobald die Funktion eine Berührung erkennt.

## Teil 3: Der Takt

`millis()` gibt an, wie viele Millisekunden seit dem Start vergangen sind. Ein Taktgeber merkt sich, wann er zuletzt ausgelöst hat, und meldet sich wieder, wenn genug Zeit verstrichen ist.

```python
%%p5 400 200
class Takt {
  constructor(abstandMs) {
    this.abstand = abstandMs;
    this.letzter = millis();
  }

  istFaellig() {
    if (millis() - this.letzter >= this.abstand) {
      this.letzter = millis();
      return true;
    }
    return false;
  }
}

let takt;
let schlaege = 0;

function setup() {
  createCanvas(400, 200);
  takt = new Takt(1000);
  textAlign(CENTER, CENTER);
  textSize(40);
}

function draw() {
  background(250);
  if (takt.istFaellig()) {
    schlaege++;
  }
  fill(0);
  text(schlaege + " s", width / 2, height / 2);
}
```

Warum nicht einfach `frameCount` verwenden? Weil die Bildrate schwankt: Auf einem langsamen Rechner liefe das Spiel sonst langsamer. `millis()` misst echte Zeit.

## Teil 4: Die Äpfel

Hier kommt das Muster aus Lektion 09 wieder: eine Klasse und ein Array.

```python
%%p5 400 300
class Apfel {
  constructor() {
    this.x = random(20, width - 20);
    this.y = -20;
    this.d = 24;
    this.vy = random(2, 4);
  }

  fallen() {
    this.y += this.vy;
  }

  istUnten() {
    return this.y > height + this.d;
  }

  zeichnen() {
    noStroke();
    fill(220, 30, 30);
    circle(this.x, this.y, this.d);
    fill(60, 140, 40);
    ellipse(this.x + 4, this.y - this.d / 2, 8, 5);
  }
}

let aepfel = [];

function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(200, 230, 255);
  if (frameCount % 30 === 0) {
    aepfel.push(new Apfel());
  }
  for (const a of aepfel) {
    a.fallen();
    a.zeichnen();
  }
  aepfel = aepfel.filter((a) => !a.istUnten());
}
```

## Teil 5: Alles zusammen

Jetzt werden die geprüften Teile kombiniert. Neu sind nur noch Punkte, Leben und ein Zustand `vorbei`, der das Spiel anhält. Mit jedem Punkt fallen die Äpfel etwas schneller.

```python
%%p5 400 400
class Korb {
  constructor() {
    this.b = 80;
    this.h = 20;
    this.y = height - 30;
    this.x = width / 2;
  }
  folgen(zielX) {
    this.x = constrain(zielX, this.b / 2, width - this.b / 2);
  }
  zeichnen() {
    rectMode(CENTER);
    fill(160, 100, 40);
    rect(this.x, this.y, this.b, this.h, 6);
  }
}

class Apfel {
  constructor(tempo) {
    this.x = random(20, width - 20);
    this.y = -20;
    this.d = 24;
    this.vy = tempo;
    this.erledigt = false;
  }
  fallen() {
    this.y += this.vy;
  }
  istUnten() {
    return this.y > height + this.d;
  }
  zeichnen() {
    noStroke();
    fill(220, 30, 30);
    circle(this.x, this.y, this.d);
    fill(60, 140, 40);
    ellipse(this.x + 4, this.y - this.d / 2, 8, 5);
  }
}

class Takt {
  constructor(abstandMs) {
    this.abstand = abstandMs;
    this.letzter = millis();
  }
  istFaellig() {
    if (millis() - this.letzter >= this.abstand) {
      this.letzter = millis();
      return true;
    }
    return false;
  }
}

function trifft(apfel, korb) {
  return abs(apfel.x - korb.x) < korb.b / 2 &&
         abs(apfel.y - korb.y) < korb.h / 2 + apfel.d / 2;
}

let korb;
let takt;
let aepfel;
let punkte;
let leben;
let vorbei;

function setup() {
  createCanvas(400, 400);
  neuesSpiel();
}

function neuesSpiel() {
  korb = new Korb();
  takt = new Takt(900);
  aepfel = [];
  punkte = 0;
  leben = 3;
  vorbei = false;
}

function draw() {
  background(200, 230, 255);

  if (vorbei) {
    zeigeEnde();
    return;
  }

  if (takt.istFaellig()) {
    aepfel.push(new Apfel(2 + punkte * 0.15));
  }

  korb.folgen(mouseX);
  for (const a of aepfel) {
    a.fallen();
    if (trifft(a, korb)) {
      punkte++;
      a.erledigt = true;
    } else if (a.istUnten()) {
      leben--;
      a.erledigt = true;
    }
  }
  aepfel = aepfel.filter((a) => !a.erledigt);
  if (leben <= 0) vorbei = true;

  for (const a of aepfel) a.zeichnen();
  korb.zeichnen();
  zeigeStand();
}

function zeigeStand() {
  fill(0);
  textAlign(LEFT, TOP);
  textSize(16);
  text("Punkte: " + punkte + "   Leben: " + leben, 10, 10);
}

function zeigeEnde() {
  fill(0);
  textAlign(CENTER, CENTER);
  textSize(32);
  text("Vorbei! " + punkte + " Punkte", width / 2, height / 2 - 20);
  textSize(16);
  text("Klicken für ein neues Spiel", width / 2, height / 2 + 20);
}

function mousePressed() {
  if (vorbei) neuesSpiel();
}
```

Beachte, wie kurz `draw` trotz allem bleibt: Jedes Teil steckt in seiner Klasse oder Funktion. Die Variable `erledigt` vermeidet, dass ein Apfel im selben Bild zuerst als gefangen und dann noch als verpasst zählt.

## Wenn etwas nicht funktioniert

Fehler gehören zum Programmieren. Ein paar Gewohnheiten helfen, sie schneller zu finden:

- **Fehlermeldung lesen.** Die rote Zeile unter der Leinwand nennt fast immer den Namen, an dem es hakt – oft ein Tippfehler.
- **Mit `print` nachsehen.** Was steht wirklich in der Variable? Vermutungen sind oft falsch, Ausgaben nie.
- **Vereinfachen.** Kommentiere Teile aus (`//`), bis der Fehler verschwindet. Das zuletzt auskommentierte Stück enthält ihn.
- **Erklären.** Erkläre jemandem – notfalls einer Gummiente – Zeile für Zeile, was dein Code tut. Oft fällt der Fehler beim Sprechen auf.
- **Pause machen.** Nach zehn Minuten Abstand ist ein Fehler, den man eine Stunde gesucht hat, manchmal sofort sichtbar.

## Übung

Erweitere das Spiel – jeweils als eigenen kleinen Schritt, der für sich getestet wird:

1. Ab und zu fällt ein goldener Apfel, der drei Punkte bringt.
2. Faule Äpfel (braun) dürfen nicht gefangen werden: Sie kosten ein Leben.
3. Der höchste Punktestand bleibt über mehrere Spiele erhalten und wird angezeigt.
4. Bonus: Der Korb lässt sich auch mit den Pfeiltasten steuern. Tipp: `keyIsDown(LEFT_ARROW)` ist wahr, solange die linke Pfeiltaste gedrückt ist.

```python
%%p5 400 400
// Kopiere das fertige Spiel hierher und erweitere es.
function setup() {
  createCanvas(400, 400);
}

function draw() {
  background(200, 230, 255);
}
```
