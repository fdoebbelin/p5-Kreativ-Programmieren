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

# 52 Klang

Bisher waren deine Sketches stumm. In diesem Modul erzeugst du Töne, formst ihren Klang, spielst Tonleitern, machst Schall sichtbar, hörst mit dem Mikrofon zu und baust am Ende einen Sequenzer, der Melodien in einer Schleife spielt. Dafür gibt es die Bibliothek **p5.sound**. Jede Zelle lädt sie mit der Option `--mit sound` hinter `%%p5`.

> **Ton an:** Browser spielen erst Klänge ab, wenn du einmal in die Seite geklickt oder eine Taste gedrückt hast. So kann keine Webseite ungefragt losdröhnen. Klicke deshalb zuerst in die Leinwand. Stelle die Lautstärke deines Geräts vorher eher leise.

## Lernziele

- Du weißt, was Frequenz und Lautstärke eines Tons sind, und erzeugst Töne mit einem Oszillator.
- Du kennst die vier Grundwellenformen und formst Töne mit einer Hüllkurve (ADSR).
- Du rechnest Notennummern in Frequenzen um und baust eine spielbare Tastatur.
- Du zerlegst Klänge mit der Fourier-Analyse (FFT) in ihre Frequenzen.
- Du misst den Pegel des Mikrofons.
- Du programmierst einen Schrittsequenzer.

```python
%load_ext p5magic
```

## Teil 1: Ein Ton entsteht

Schall ist ein schnelles Hin und Her des Luftdrucks. Wie oft das pro Sekunde geschieht, ist die **Frequenz**, gemessen in Hertz (Hz). Je höher die Frequenz, desto höher klingt der Ton. Der Kammerton A, nach dem Orchester stimmen, hat 440 Hz. Menschen hören etwa von 20 Hz bis 16 000 Hz. Wie weit der Druck ausschlägt, ist die **Lautstärke** (Amplitude).

Ein **Oszillator** erzeugt eine solche Schwingung. `new p5.Oscillator(440)` legt einen an, `start()` startet ihn, `freq()` ändert die Frequenz und `amp()` die Lautstärke von 0 bis 1. Die zweite Zahl bei `freq` und `amp` ist eine Übergangszeit in Sekunden, damit Änderungen nicht knacken.

Halte die Maustaste gedrückt und bewege die Maus: links tief, rechts hoch, oben laut, unten leise. Die Kurve zeigt die Schwingung, gestaucht auf die Breite der Leinwand.

```python
%%p5 600 300 --mit sound
let osc;
let spielt = false;

function setup() {
  createCanvas(600, 300);
  osc = new p5.Oscillator(440);
  osc.amp(0);
}

function frequenz() {
  // Jede Bildschirmhälfte verzehnfacht die Frequenz: 100 Hz bis 1000 Hz.
  return 100 * pow(10, constrain(mouseX / width, 0, 1));
}

function lautstaerke() {
  return map(mouseY, height, 0, 0, 0.8, true);
}

function draw() {
  background(25, 30, 45);
  const f = frequenz();
  const a = spielt ? lautstaerke() : 0;
  if (spielt) {
    osc.freq(f, 0.05);
    osc.amp(a, 0.05);
  }

  // 5 Millisekunden Schwingung über die ganze Breite
  noFill();
  stroke(120, 220, 255);
  strokeWeight(2);
  beginShape();
  for (let x = 0; x < width; x++) {
    const t = map(x, 0, width, 0, 0.005);
    vertex(x, height / 2 - sin(TWO_PI * f * t) * a * 140);
  }
  endShape();

  noStroke();
  fill(255);
  textSize(15);
  text(`Frequenz: ${f.toFixed(0)} Hz   Lautstärke: ${a.toFixed(2)}`, 12, 24);
  text(spielt ? "" : "Maustaste gedrückt halten", 12, height - 12);
}

function mousePressed() {
  if (!osc.started) osc.start();
  spielt = true;
}

function mouseReleased() {
  spielt = false;
  osc.amp(0, 0.1);
}
```

Die Kurve zeigt immer fünf Tausendstelsekunden. Bei 100 Hz passt in diese Zeit eine halbe Schwingung, bei 1000 Hz sind es fünf. Die Frequenz wird nicht gleichmäßig, sondern mit `pow(10, ...)` verteilt. Unser Gehör empfindet nämlich nicht gleiche Abstände in Hertz als gleich groß, sondern gleiche **Verhältnisse**: Von 100 zu 200 Hz klingt es genauso weit wie von 400 zu 800 Hz. Doppelte Frequenz heißt eine **Oktave** höher.

## Teil 2: Wellenform und Hüllkurve

Eine Geige und eine Flöte können denselben Ton spielen und klingen trotzdem verschieden. Das liegt an zwei Dingen.

Erstens an der **Wellenform**. Ein Oszillator kennt vier: `sine` (Sinus, weich und rein), `triangle` (Dreieck, etwas heller), `sawtooth` (Sägezahn, scharf und schnarrend) und `square` (Rechteck, hohl wie alte Spielkonsolen). Mit `setType()` wechselst du sie.

Zweitens daran, wie sich die Lautstärke eines Tons über die Zeit verändert, der **Hüllkurve**. Fast alle Synthesizer beschreiben sie mit vier Werten, kurz **ADSR**:

- **A**ttack: Zeit, bis der Ton nach dem Anschlag am lautesten ist
- **D**ecay: Zeit, in der er danach auf den Haltepegel absinkt
- **S**ustain: Haltepegel, solange die Taste gedrückt bleibt (0 bis 1)
- **R**elease: Zeit, bis er nach dem Loslassen verklungen ist

`new p5.Envelope(a, d, s, r)` legt eine Hüllkurve an. Damit der Oszillator nur noch durch sie hindurch zu hören ist, wird er mit `disconnect()` vom Lautsprecher getrennt und mit `connect()` an die Hüllkurve angeschlossen. `triggerAttack()` schlägt den Ton an, `triggerRelease()` lässt ihn los.

Wellenform mit den Tasten 1 bis 4, Hüllkurve mit q, w, e und r. Halte die Maustaste gedrückt, um den Ton zu hören. Der Punkt auf der Hüllkurve zeigt, wo der Ton gerade ist.

```python
%%p5 600 360 --mit sound
const WELLEN = ["sine", "triangle", "sawtooth", "square"];
const HUELLEN = {
  q: { name: "Klavier", a: 0.005, d: 0.6, s: 0.15, r: 0.8 },
  w: { name: "Orgel", a: 0.01, d: 0.01, s: 1.0, r: 0.05 },
  e: { name: "Streicher", a: 0.5, d: 0.2, s: 0.8, r: 0.7 },
  r: { name: "Zupfen", a: 0.002, d: 0.15, s: 0.0, r: 0.1 },
};
let osc, huelle;
let welle = 0;
let art = "q";
let angeschlagen = null;  // Zeitpunkt des Anschlags
let losgelassen = null;   // Zeitpunkt des Loslassens

function setup() {
  createCanvas(600, 360);
  osc = new p5.Oscillator(262);
  osc.amp(0.5);
  huelle = new p5.Envelope();
  osc.disconnect();
  osc.connect(huelle);
  huelleSetzen();
}

function huelleSetzen() {
  const h = HUELLEN[art];
  huelle.setADSR(h.a, h.d, h.s, h.r);
}

function welleBei(t) {  // t von 0 bis 1 = eine Schwingung
  const form = WELLEN[welle];
  if (form === "sine") return sin(TWO_PI * t);
  if (form === "triangle") return 1 - 4 * abs(((t + 0.25) % 1) - 0.5);
  if (form === "sawtooth") return 2 * (t % 1) - 1;
  return (t % 1) < 0.5 ? 1 : -1;
}

// Lautstärke der Hüllkurve t Sekunden nach dem Anschlag, solange gedrückt
function pegelGehalten(t, h) {
  if (t < h.a) return t / h.a;
  if (t < h.a + h.d) return lerp(1, h.s, (t - h.a) / h.d);
  return h.s;
}

function draw() {
  background(30, 25, 40);
  const h = HUELLEN[art];

  // Wellenform: zwei Schwingungen
  stroke(255, 200, 80);
  strokeWeight(2);
  noFill();
  beginShape();
  for (let x = 0; x < 260; x++) {
    vertex(20 + x, 110 - welleBei((x / 260) * 2) * 60);
  }
  endShape();

  // Hüllkurve: Haltezeit wird mit 0,5 Sekunden gezeichnet
  const skala = 300 / (h.a + h.d + 0.5 + h.r);
  const x0 = 290;
  const y0 = 170;
  stroke(120, 220, 255);
  beginShape();
  vertex(x0, y0);
  vertex(x0 + h.a * skala, y0 - 120);
  vertex(x0 + (h.a + h.d) * skala, y0 - 120 * h.s);
  vertex(x0 + (h.a + h.d + 0.5) * skala, y0 - 120 * h.s);
  vertex(x0 + (h.a + h.d + 0.5 + h.r) * skala, y0);
  endShape();

  if (angeschlagen !== null) {
    const t = (millis() - angeschlagen) / 1000;
    let xt;
    if (losgelassen === null) {
      xt = min(t, h.a + h.d + 0.5);
    } else {
      xt = h.a + h.d + 0.5 + (t - (losgelassen - angeschlagen) / 1000);
    }
    const p = losgelassen === null ? pegelGehalten(t, h) : pegelNachLoslassen(t, h);
    noStroke();
    fill(255);
    circle(x0 + min(xt, h.a + h.d + 0.5 + h.r) * skala, y0 - 120 * p, 12);
  }

  noStroke();
  fill(255);
  textSize(15);
  text(`Wellenform (1–4): ${WELLEN[welle]}`, 20, 210);
  text(`Hüllkurve (q, w, e, r): ${h.name}`, 20, 235);
  text(`Attack ${h.a} s   Decay ${h.d} s   Sustain ${h.s}   Release ${h.r} s`, 20, 260);
  text("Maustaste gedrückt halten zum Spielen", 20, 330);
}

// Nach dem Loslassen sinkt der Pegel in der Release-Zeit auf 0
function pegelNachLoslassen(t, h) {
  const gehalten = (losgelassen - angeschlagen) / 1000;
  const start = pegelGehalten(gehalten, h);
  return max(0, start * (1 - (t - gehalten) / h.r));
}

function mousePressed() {
  if (!osc.started) osc.start();
  huelle.triggerAttack();
  angeschlagen = millis();
  losgelassen = null;
}

function mouseReleased() {
  huelle.triggerRelease();
  losgelassen = millis();
}

function keyPressed() {
  if (key >= "1" && key <= "4") {
    welle = int(key) - 1;
    osc.setType(WELLEN[welle]);
  }
  if (key in HUELLEN) {
    art = key;
    huelleSetzen();
  }
}
```

Spiele dieselbe Wellenform mit „Klavier“ und mit „Streicher“: Allein die Hüllkurve verwandelt einen harten Anschlag in einen weich anschwellenden Ton. Die Zeichnung der Hüllkurve nimmt für die Haltephase immer eine halbe Sekunde an. In Wirklichkeit dauert sie, so lange du drückst.

## Teil 3: Tonleiter und Tastatur

Eine Klaviertastatur teilt jede Oktave in zwölf gleiche Schritte, die **Halbtöne**. Weil eine Oktave die Frequenz verdoppelt, ist jeder Halbton um den Faktor 2^(1/12) ≈ 1,0595 höher als der vorige. In der Musiktechnik haben die Töne Nummern, die **MIDI-Nummern**: Das mittlere C ist 60, der Kammerton A ist 69. Daraus folgt die Formel

```
frequenz = 440 * 2 ** ((nummer - 69) / 12)
```

Der Sketch baut damit eine Tastatur über eine Oktave. Spielen kannst du mit der Maus oder mit der Computertastatur: Die Reihe **a s d f g h j k** sind die weißen Tasten, **w e t z u** darüber die schwarzen (auf englischen Tastaturen geht statt z auch y). Jede Taste hat ihren eigenen Oszillator und ihre eigene Hüllkurve, deshalb kannst du auch Akkorde greifen.

Die Oszillatoren werden schon in `setup` gestartet, bleiben aber stumm, bis du klickst oder eine Taste drückst. Dann schaltet `userStartAudio()` den Ton frei.

```python
%%p5 600 260 --mit sound
const TASTEN = [
  { taste: "a", nummer: 60, name: "C" },
  { taste: "w", nummer: 61, name: "Cis" },
  { taste: "s", nummer: 62, name: "D" },
  { taste: "e", nummer: 63, name: "Dis" },
  { taste: "d", nummer: 64, name: "E" },
  { taste: "f", nummer: 65, name: "F" },
  { taste: "t", nummer: 66, name: "Fis" },
  { taste: "g", nummer: 67, name: "G" },
  { taste: "z", nummer: 68, name: "Gis" },
  { taste: "h", nummer: 69, name: "A" },
  { taste: "u", nummer: 70, name: "Ais" },
  { taste: "j", nummer: 71, name: "H" },
  { taste: "k", nummer: 72, name: "C" },
];

function frequenzVon(nummer) {
  return 440 * 2 ** ((nummer - 69) / 12);
}

function setup() {
  createCanvas(600, 260);
  let weiss = 0;
  for (const t of TASTEN) {
    t.schwarz = [1, 3, 6, 8, 10].includes(t.nummer % 12);
    if (t.schwarz) {
      t.x = 40 + weiss * 65 - 20;
      t.w = 40;
      t.h = 110;
    } else {
      t.x = 40 + weiss * 65;
      t.w = 63;
      t.h = 180;
      weiss++;
    }
    t.osc = new p5.Oscillator(frequenzVon(t.nummer), "triangle");
    t.osc.amp(0.25);
    t.huelle = new p5.Envelope(0.01, 0.4, 0.4, 0.6);
    t.osc.disconnect();
    t.osc.connect(t.huelle);
    t.osc.start();
    t.gedrueckt = false;
  }
}

function anschlagen(t) {
  userStartAudio();
  if (t.gedrueckt) return;
  t.gedrueckt = true;
  t.huelle.triggerAttack();
}

function loslassen(t) {
  if (!t.gedrueckt) return;
  t.gedrueckt = false;
  t.huelle.triggerRelease();
}

function tasteZeichnen(t) {
  stroke(40);
  if (t.schwarz) fill(t.gedrueckt ? color(90, 160, 255) : 20);
  else fill(t.gedrueckt ? color(150, 200, 255) : 250);
  rect(t.x, 40, t.w, t.h, 0, 0, 5, 5);
  noStroke();
  fill(t.schwarz ? 220 : 60);
  textAlign(CENTER);
  textSize(12);
  text(t.taste, t.x + t.w / 2, 40 + t.h - 28);
  text(t.name, t.x + t.w / 2, 40 + t.h - 12);
}

function draw() {
  background(60, 70, 90);
  for (const t of TASTEN) if (!t.schwarz) tasteZeichnen(t);
  for (const t of TASTEN) if (t.schwarz) tasteZeichnen(t);

  const gespielt = TASTEN.filter((t) => t.gedrueckt);
  fill(255);
  textAlign(LEFT);
  textSize(14);
  const anzeige = gespielt.map((t) => `${t.name} = ${frequenzVon(t.nummer).toFixed(1)} Hz`).join("   ");
  text(anzeige || "Spiele mit der Maus oder mit a s d f g h j k", 40, 250);
}

function tasteUnterMaus() {
  // Schwarze Tasten liegen oben, deshalb zuerst prüfen
  const reihenfolge = [...TASTEN.filter((t) => t.schwarz), ...TASTEN.filter((t) => !t.schwarz)];
  return reihenfolge.find((t) => mouseX > t.x && mouseX < t.x + t.w && mouseY > 40 && mouseY < 40 + t.h);
}

let mausTaste = null;

function mousePressed() {
  mausTaste = tasteUnterMaus();
  if (mausTaste) anschlagen(mausTaste);
}

function mouseReleased() {
  if (mausTaste) loslassen(mausTaste);
  mausTaste = null;
}

// Bei mehreren gleichzeitig gedrückten Tasten enthält die Variable key nur
// die zuletzt gedrückte. Welche Taste genau gemeint ist, steht im Ereignis.
function tasteZuEreignis(ereignis) {
  const name = ereignis.key.toLowerCase();
  return TASTEN.find((t) => t.taste === (name === "y" ? "z" : name));
}

function keyPressed(ereignis) {
  const t = tasteZuEreignis(ereignis);
  if (t) anschlagen(t);
}

function keyReleased(ereignis) {
  const t = tasteZuEreignis(ereignis);
  if (t) loslassen(t);
}
```

p5.js übergibt `keyPressed` und `keyReleased` das Tastaturereignis des Browsers. Sein Feld `key` sagt genau, welche Taste gedrückt oder losgelassen wurde. Die Variable `key` reicht hier nicht, denn sie merkt sich nur die zuletzt gedrückte Taste: Lässt du bei einem Akkord die erste Taste los, stünde in `key` noch die dritte.

Drücke a, d und g gleichzeitig: Das ist ein C-Dur-Akkord (C, E, G). Ihre Frequenzen stehen fast im Verhältnis 4 : 5 : 6, darum klingen sie zusammen so ruhig. Spiele dann a und w zusammen: zwei Töne, nur einen Halbton auseinander. Sie reiben sich hörbar.

## Teil 4: Klang sichtbar machen

Ein Klang besteht fast nie aus nur einer Frequenz. Eine Sägezahnwelle mit 220 Hz enthält auch 440, 660, 880 Hz und so weiter, die **Obertöne**. Wie stark jeder davon ist, bestimmt den Klangcharakter. Die **Fourier-Analyse** zerlegt ein Signal in diese Bestandteile. Ihre schnelle Rechenform heißt **FFT** (Fast Fourier Transform), und p5.sound bringt sie als `p5.FFT` mit.

`fft.analyze()` liefert ein Array: Jeder Eintrag steht für einen schmalen Frequenzbereich und sagt, wie stark er gerade vertreten ist. `fft.waveform()` liefert dagegen die Schwingung selbst, also den Verlauf des Drucks der letzten Augenblicke.

Mit den Tasten 1 bis 3 wählst du die Quelle: einen Akkord aus drei Sinustönen, eine Sägezahnwelle oder **Rauschen**. Rauschen enthält alle Frequenzen zugleich, wie das Rauschen eines Wasserfalls. Es läuft hier durch einen **Tiefpass-Filter**, der nur Frequenzen unterhalb einer Grenze durchlässt. Die Maus von links nach rechts verschiebt diese Grenze. Taste 0 schaltet alles stumm.

```python
%%p5 600 400 --mit sound
const NAMEN = ["stumm", "Akkord C–E–G", "Sägezahn 220 Hz", "Rauschen mit Tiefpass"];
let fft, akkord, saege, rauschen, filter;
let quelle = 0;

function setup() {
  createCanvas(600, 400);
  fft = new p5.FFT(1024);

  akkord = [261.6, 329.6, 392.0].map((f) => {
    const o = new p5.Oscillator(f);
    o.amp(0);
    o.connect(fft);
    o.start();
    return o;
  });

  saege = new p5.Oscillator(220, "sawtooth");
  saege.amp(0);
  saege.connect(fft);
  saege.start();

  rauschen = new p5.Noise("white");
  filter = new p5.LowPass();
  rauschen.disconnect();
  rauschen.connect(filter);
  filter.connect(fft);
  rauschen.amp(0);
  rauschen.start();
}

function quelleWaehlen(nr) {
  quelle = nr;
  for (const o of akkord) o.amp(nr === 1 ? 0.2 : 0, 0.1);
  saege.amp(nr === 2 ? 0.3 : 0, 0.1);
  rauschen.amp(nr === 3 ? 0.4 : 0, 0.1);
}

function draw() {
  background(20, 24, 35);
  const grenze = 100 * pow(100, constrain(mouseX / width, 0, 1));  // 100 Hz bis 10 kHz
  filter.freq(grenze);

  // Spektrum: Balken in Dezibel, nur bis 5 kHz
  const spektrum = fft.analyze();
  const nyquist = getAudioContext().sampleRate / 2;  // höchste messbare Frequenz
  const bis = floor(spektrum.length * 5000 / nyquist);
  noStroke();
  for (let i = 0; i < bis; i++) {
    const db = 20 * Math.log10(spektrum[i] + 1e-6);   // 1e-6 verhindert log(0)
    const h = map(db, -90, 0, 0, 230, true);
    fill(lerpColor(color(80, 180, 255), color(255, 90, 180), i / bis));
    rect(map(i, 0, bis, 0, width), 260 - h, width / bis + 1, h);
  }

  // Grenze des Filters markieren
  if (quelle === 3) {
    stroke(255, 120, 120);
    const gx = map(grenze, 0, 5000, 0, width);
    line(gx, 20, gx, 260);
  }

  // Wellenform
  const welle = fft.waveform();
  stroke(255);
  noFill();
  beginShape();
  for (let i = 0; i < welle.length; i += 2) {
    vertex(map(i, 0, welle.length, 0, width), 330 - welle[i] * 60);
  }
  endShape();

  noStroke();
  fill(255);
  textSize(14);
  text(`Quelle (0–3): ${NAMEN[quelle]}`, 10, 20);
  if (quelle === 3) text(`Tiefpass bis ${grenze.toFixed(0)} Hz`, 10, 40);
  text("0 Hz", 4, 276);
  text("5000 Hz", width - 60, 276);
}

function keyPressed() {
  if (key >= "0" && key <= "3") {
    userStartAudio();
    quelleWaehlen(int(key));
  }
}

function mousePressed() {
  userStartAudio();
}
```

Beim Akkord siehst du drei schmale Spitzen, eine für jeden Ton. Beim Sägezahn steht eine ganze Reihe von Spitzen in gleichen Abständen: die Obertöne bei 220, 440, 660 Hz und so weiter, nach rechts schwächer werdend. Beim Rauschen ist das Spektrum eine breite Fläche, und der Filter schneidet sie an der roten Linie ab. Je weiter du ihn schließt, desto dumpfer klingt es, wie Geräusche durch eine Wand.

Die Höhe der Balken ist in **Dezibel** (dB) aufgetragen, einem Maß, das wie unser Gehör mit Verhältnissen rechnet. 20 dB weniger bedeutet ein Zehntel der Amplitude. Ohne diese Umrechnung wären leise Obertöne neben dem Grundton gar nicht zu sehen.

## Teil 5: Das Mikrofon

`p5.AudioIn` liest das Mikrofon, `p5.Amplitude` misst seinen **Pegel**, also wie laut es gerade ist. Wie die Kamera in Modul 50 braucht das Mikrofon eine Erlaubnis. Die Zelle hat deshalb zusätzlich die Option `--mikrofon`, und der Browser fragt nach, sobald du in die Leinwand klickst. p5.sound meldet unter der Leinwand „mic open“, wenn es geklappt hat, und „mic not open“, wenn nicht.

Der Sketch zeichnet den Pegel als laufende Kurve und zählt dein **Klatschen**. Ein Klatscher ist ein Moment, in dem der Pegel über die gestrichelte Schwelle springt. Damit ein einziger Klatscher nicht mehrfach zählt, muss der Pegel zwischendurch wieder deutlich unter die Schwelle fallen. Mit den Pfeiltasten hoch und runter verschiebst du die Schwelle.

```python
%%p5 600 300 --mit sound --mikrofon
let mic, messer;
let verlauf = [];
let schwelle = 0.15;
let klatscher = 0;
let ueberSchwelle = false;
let laeuft = false;

function setup() {
  createCanvas(600, 300);
  mic = new p5.AudioIn();
  messer = new p5.Amplitude();
  // Das Mikrofon soll nicht aus dem Lautsprecher schallen, nur zum Messer
  mic.disconnect();
  mic.connect(messer);
}

function draw() {
  background(25);
  const pegel = messer.getLevel();
  verlauf.push(pegel);
  if (verlauf.length > width) verlauf.shift();

  if (pegel > schwelle && !ueberSchwelle) {
    klatscher++;
    ueberSchwelle = true;
  } else if (pegel < schwelle * 0.5) {
    ueberSchwelle = false;
  }

  const y = (wert) => map(wert, 0, 0.5, height - 30, 40, true);

  noFill();
  stroke(100, 220, 140);
  beginShape();
  verlauf.forEach((wert, x) => vertex(x, y(wert)));
  endShape();

  stroke(255, 120, 100);
  drawingContext.setLineDash([6, 6]);
  line(0, y(schwelle), width, y(schwelle));
  drawingContext.setLineDash([]);

  noStroke();
  fill(ueberSchwelle ? color(255, 120, 100) : color(80));
  circle(width - 50, 60, 50);
  fill(255);
  textSize(15);
  text(laeuft ? `Pegel: ${pegel.toFixed(3)}   Klatscher: ${klatscher}   Schwelle (↑↓): ${schwelle.toFixed(2)}`
              : "Klicke, um das Mikrofon einzuschalten", 10, 24);
}

function mousePressed() {
  if (!laeuft) {
    mic.start();
    laeuft = true;
  }
}

function keyPressed() {
  if (keyCode === UP_ARROW) schwelle = min(0.5, schwelle + 0.02);
  if (keyCode === DOWN_ARROW) schwelle = max(0.02, schwelle - 0.02);
  if (keyCode === UP_ARROW || keyCode === DOWN_ARROW) return false;
}
```

Sprich, summe, klatsche: Sprache erzeugt eine bewegte, hügelige Kurve, ein Klatscher eine schmale, hohe Spitze. Genau an diesem Unterschied erkennt der Zähler das Klatschen. Ein Pegel von 1 wäre der lauteste Wert, den das Mikrofon überhaupt liefern kann. Normale Sprache liegt meist weit darunter.

Ohne die Zeile `mic.disconnect()` würde p5.sound das Mikrofon direkt auf den Lautsprecher legen. Mit offenen Lautsprechern entsteht dann leicht eine **Rückkopplung**, das bekannte Pfeifen auf Bühnen.

## Teil 6: Abschlussprojekt – Schrittsequenzer

Ein **Sequenzer** spielt eine Folge von Tönen immer wieder ab. Er ist ein Raster: Die 16 Spalten sind Zeitschritte, die 8 Zeilen sind Töne. Eine Abspielmarke läuft von links nach rechts, und jede eingeschaltete Zelle in ihrer Spalte erklingt. So entstehen in Musikprogrammen Melodien und Schlagzeugrhythmen.

Die acht Töne stammen aus der **Pentatonik**, einer Tonleiter mit nur fünf Tönen pro Oktave (C, D, E, G, A). Sie enthält keine Halbtonschritte, deshalb klingt jede Kombination angenehm. Probier einfach drauflos.

Das Tempo wird in **BPM** angegeben, Schlägen pro Minute. Jeder Schlag hat vier Schritte, ein Schritt dauert also `60000 / bpm / 4` Millisekunden. `draw` prüft in jedem Bild mit `millis()`, ob der nächste Schritt fällig ist. Beim neuen Schritt lässt der Sequenzer erst alle Töne des vorigen los und schlägt dann die neuen an.

Bedienung:

- **Klick** auf eine Zelle schaltet sie ein oder aus
- **Leertaste** startet und stoppt
- **Pfeil hoch / runter** ändert das Tempo
- **z** erzeugt ein Zufallsmuster, **c** löscht alles
- **1** bis **4** wählt die Wellenform

```python
%%p5 640 420 --mit sound
const SCHRITTE = 16;
const TOENE = [84, 81, 79, 76, 74, 72, 69, 67];  // von oben nach unten: C6 bis G4
const WELLEN = ["triangle", "sine", "square", "sawtooth"];
const ZELLE = 36;
const LINKS = 30;
const OBEN = 40;

let raster = [];
let stimmen = [];
let schritt = -1;
let naechsterSchritt = 0;
let laeuft = false;
let bpm = 110;
let welle = 0;
let funken = [];

function frequenzVon(nummer) {
  return 440 * 2 ** ((nummer - 69) / 12);
}

function setup() {
  createCanvas(640, 420);
  colorMode(HSB);
  for (let z = 0; z < TOENE.length; z++) {
    raster.push(new Array(SCHRITTE).fill(false));
    const osc = new p5.Oscillator(frequenzVon(TOENE[z]), WELLEN[welle]);
    osc.amp(0.18);
    const huelle = new p5.Envelope(0.005, 0.15, 0.25, 0.25);
    osc.disconnect();
    osc.connect(huelle);
    osc.start();
    stimmen.push({ osc, huelle, klingt: false });
  }
  // Eine kleine Melodie zum Start
  [[0, 5], [2, 4], [4, 3], [6, 2], [8, 5], [10, 1], [12, 3], [14, 0]].forEach(([s, z]) => (raster[z][s] = true));
}

function schrittSpielen() {
  schritt = (schritt + 1) % SCHRITTE;
  for (let z = 0; z < TOENE.length; z++) {
    const stimme = stimmen[z];
    if (stimme.klingt) {
      stimme.huelle.triggerRelease();
      stimme.klingt = false;
    }
    if (raster[z][schritt]) {
      stimme.huelle.triggerAttack();
      stimme.klingt = true;
      for (let i = 0; i < 6; i++) {
        funken.push({
          x: LINKS + schritt * ZELLE + ZELLE / 2,
          y: OBEN + z * ZELLE + ZELLE / 2,
          vx: random(-2, 2),
          vy: random(-2, 2),
          farbe: map(z, 0, TOENE.length, 0, 300),
          leben: 1,
        });
      }
    }
  }
}

function draw() {
  background(230, 30, 12);

  if (laeuft && millis() >= naechsterSchritt) {
    schrittSpielen();
    naechsterSchritt += 60000 / bpm / 4;
    // Nach einer langen Pause (etwa im Hintergrund) nicht alle Schritte nachholen
    if (naechsterSchritt < millis()) naechsterSchritt = millis() + 60000 / bpm / 4;
  }

  // Raster
  for (let z = 0; z < TOENE.length; z++) {
    for (let s = 0; s < SCHRITTE; s++) {
      const x = LINKS + s * ZELLE;
      const y = OBEN + z * ZELLE;
      const an = raster[z][s];
      const aktuell = s === schritt && laeuft;
      stroke(230, 20, 30);
      if (an) fill(map(z, 0, TOENE.length, 0, 300), 70, aktuell ? 100 : 80);
      else fill(230, 20, s % 4 === 0 ? 28 : 20);
      rect(x + 2, y + 2, ZELLE - 4, ZELLE - 4, 5);
    }
  }

  // Abspielmarke
  if (laeuft) {
    noFill();
    stroke(0, 0, 100);
    strokeWeight(2);
    rect(LINKS + schritt * ZELLE, OBEN, ZELLE, TOENE.length * ZELLE, 6);
    strokeWeight(1);
  }

  // Funken
  noStroke();
  for (const f of funken) {
    f.x += f.vx;
    f.y += f.vy;
    f.leben -= 0.03;
    fill(f.farbe, 60, 100, f.leben);
    circle(f.x, f.y, 6 * f.leben + 2);
  }
  funken = funken.filter((f) => f.leben > 0);

  fill(0, 0, 100);
  textSize(14);
  const zustand = laeuft ? "läuft" : "gestoppt (Leertaste)";
  text(`${bpm} BPM (↑↓)   Welle (1–4): ${WELLEN[welle]}   ${zustand}   z: Zufall   c: löschen`, LINKS, height - 52);
}

function mousePressed() {
  userStartAudio();
  const s = floor((mouseX - LINKS) / ZELLE);
  const z = floor((mouseY - OBEN) / ZELLE);
  if (s >= 0 && s < SCHRITTE && z >= 0 && z < TOENE.length) {
    raster[z][s] = !raster[z][s];
  }
}

function keyPressed() {
  userStartAudio();
  if (key === " ") {
    laeuft = !laeuft;
    if (laeuft) {
      schritt = -1;
      naechsterSchritt = millis();
    } else {
      for (const stimme of stimmen) {
        if (stimme.klingt) stimme.huelle.triggerRelease();
        stimme.klingt = false;
      }
    }
  }
  if (keyCode === UP_ARROW) bpm = min(200, bpm + 5);
  if (keyCode === DOWN_ARROW) bpm = max(50, bpm - 5);
  if (key === "c") raster = raster.map((reihe) => reihe.map(() => false));
  if (key === "z") raster = raster.map((reihe) => reihe.map(() => random() < 0.12));
  if (key >= "1" && key <= "4") {
    welle = int(key) - 1;
    for (const stimme of stimmen) stimme.osc.setType(WELLEN[welle]);
  }
  if ([" ", "ArrowUp", "ArrowDown"].includes(key)) return false;
}
```

Starte mit der Leertaste und höre der Startmelodie zu. Schalte dann Zellen dazu. Ein paar Ideen: Setze in die unterste Zeile alle vier Schritte einen Ton, das gibt einen gleichmäßigen Grundschlag. Lege zwei Töne in dieselbe Spalte für einen Zweiklang. Drücke z ein paarmal, bis dir ein Zufallsmuster gefällt, und verändere es dann von Hand.

`naechsterSchritt` wird nicht auf `millis()` gesetzt, sondern um die Schrittdauer weitergezählt. So gleichen sich kleine Verspätungen einzelner Bilder aus, und der Takt bleibt im Mittel genau. Ganz exakt wird ein Sequenzer in `draw` trotzdem nicht, denn `draw` läuft nur etwa 60-mal pro Sekunde. Ein Schritt kann sich also um bis zu 17 Millisekunden verspäten. Professionelle Musikprogramme planen ihre Töne deshalb im Voraus auf die Millisekunde genau.

## Übung

1. Ändere Teil 1 so, dass die Frequenz nicht stufenlos ist, sondern auf die nächste Note der C-Dur-Tonleiter springt (MIDI 60, 62, 64, 65, 67, 69, 71, 72). Nutze die Formel aus Teil 3.
2. Erweitere die Tastatur in Teil 3 um eine zweite Oktave. Tipp: Mit den Tasten Pfeil links und Pfeil rechts könnte man auch die ganze Tastatur um eine Oktave (12 Nummern) verschieben.
3. Male in Teil 4 statt Balken einen Kreis, dessen Radius sich nach dem Spektrum richtet: Jeder Frequenzbereich bekommt einen Winkel, seine Stärke bestimmt den Abstand zur Mitte.
4. Bonus: Gib dem Sequenzer aus Teil 6 eine neunte Zeile für ein Schlagzeug. Rauschen (`p5.Noise`) mit einer sehr kurzen Hüllkurve (Attack 0.001, Decay 0.05, Sustain 0, Release 0.05) klingt wie eine Hi-Hat.

```python
%%p5 600 300 --mit sound
let osc;

function setup() {
  createCanvas(600, 300);
  osc = new p5.Oscillator(440);
}

function draw() {
  background(30);
}

function mousePressed() {
  osc.start();
}

function mouseReleased() {
  osc.stop();
}
```
