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

# 53 Daten und `async`/`await`

Im Internet liegen unzählige Daten frei zugänglich: Wettervorhersagen, Erdbebenmeldungen, Fahrpläne, Statistiken. Programme holen sie von **Schnittstellen** (englisch API), die auf Anfrage Daten statt Webseiten liefern, meist im Format **JSON**. In diesem Modul lernst du JSON lesen, Dateien laden, mit Wartezeiten und Fehlern umgehen, echte Wetter- und Erdbebendaten abfragen und am Ende eine Weltkarte der Erdbeben des letzten Monats zeichnen.

## Lernziele

- Du kennst das JSON-Format und wandelst Text in Objekte um und zurück.
- Du lädst Dateien mit `await loadJSON()` und verstehst, was ein Promise ist.
- Du lässt einen Sketch weiterlaufen, während Daten laden, und fängst Fehler mit `try`/`catch` ab.
- Du fragst eine öffentliche Schnittstelle mit Parametern ab.
- Du wertest Datensätze mit `map`, `filter` und `reduce` aus.
- Du zeichnest Daten mit Längen- und Breitengraden auf eine Karte.

```python
%load_ext p5magic
```

## Teil 1: JSON – Daten als Text

JSON (JavaScript Object Notation) sieht fast genauso aus wie ein JavaScript-Objekt: geschweifte Klammern für Objekte, eckige für Arrays, Schlüssel und Werte durch Doppelpunkte getrennt. Ein paar Regeln sind strenger: Schlüssel und Texte stehen immer in doppelten Anführungszeichen, und es gibt keine Funktionen und keine Kommentare.

JSON ist **Text**. Erst `JSON.parse(text)` macht daraus ein Objekt, mit dem dein Programm rechnen kann. Umgekehrt verwandelt `JSON.stringify(objekt)` ein Objekt in Text, zum Beispiel um es zu speichern oder zu verschicken.

Der Sketch enthält eine Wettermessung als JSON-Text, so wie sie von einem Server kommen könnte. Er wandelt sie um und zeichnet daraus ein Thermometer, einen Windpfeil und Regenbalken. Mit der **Leertaste** schaltest du zwischen Bild und Rohdaten um.

```python
%%p5 520 340
const TEXT = `{
  "ort": "Hamburg",
  "zeit": "2026-03-14T15:00",
  "temperatur": 11.5,
  "wind": { "geschwindigkeit": 28, "richtung": 250 },
  "regen": [0, 0, 0.4, 1.2, 0.8, 0.1, 0, 0]
}`;

let messung;
let alsText = false;

function setup() {
  createCanvas(520, 340);
  messung = JSON.parse(TEXT);
  print("Ort:", messung.ort);
  print("Windrichtung:", messung.wind.richtung, "Grad");
  print("Regen in der dritten Stunde:", messung.regen[2], "mm");
  print("Wind als JSON:", JSON.stringify(messung.wind));
}

function draw() {
  background(235, 242, 250);
  fill(30);
  noStroke();

  if (alsText) {
    textFont("monospace");
    textSize(12);
    textLeading(15);
    text(JSON.stringify(messung, null, 2), 20, 25);
    return;
  }

  textFont("sans-serif");
  textSize(18);
  text(`${messung.ort}, ${messung.zeit.replace("T", " ")} Uhr`, 20, 32);

  // Thermometer: -10 bis 30 Grad
  const t = messung.temperatur;
  const h = map(t, -10, 30, 0, 180, true);
  fill(255);
  stroke(120);
  rect(40, 60, 24, 190, 12);
  noStroke();
  fill(220, 60, 50);
  rect(44, 246 - h, 16, h, 8);
  fill(30);
  textSize(16);
  text(`${t} °C`, 75, 250 - h);

  // Windpfeil: Die Richtung gibt an, woher der Wind kommt (250 = aus Westsüdwest)
  push();
  translate(250, 150);
  stroke(150);
  noFill();
  circle(0, 0, 140);
  noStroke();
  fill(30);
  textSize(13);
  textAlign(CENTER, CENTER);
  text("N", 0, -82);
  text("S", 0, 82);
  text("W", -82, 0);
  text("O", 82, 0);
  // Kompass: 0 Grad ist Norden (oben), im Uhrzeigersinn.
  // Der Pfeil zeigt dorthin, wohin der Wind weht.
  rotate(radians(messung.wind.richtung + 180));
  stroke(40, 90, 200);
  strokeWeight(4);
  line(0, 40, 0, -40);
  fill(40, 90, 200);
  noStroke();
  triangle(0, -55, -10, -35, 10, -35);
  pop();
  textAlign(CENTER);
  textSize(15);
  text(`${messung.wind.geschwindigkeit} km/h`, 250, 250);
  textAlign(LEFT);

  // Regen der nächsten Stunden
  const regen = messung.regen;
  for (let i = 0; i < regen.length; i++) {
    const bh = regen[i] * 80;
    fill(80, 140, 230);
    rect(370 + i * 17, 230 - bh, 13, bh);
  }
  fill(30);
  textSize(13);
  text("Regen pro Stunde (mm)", 370, 250);
  text("Leertaste: Rohdaten", 370, 300);
}

function keyPressed() {
  if (key === " ") {
    alsText = !alsText;
    return false;
  }
}
```

`JSON.stringify(messung, null, 2)` rückt den Text mit zwei Leerzeichen pro Ebene ein, damit er lesbar ist. Ohne die beiden zusätzlichen Werte stünde alles in einer langen Zeile, wie in der Ausgabe unter der Leinwand. Der Zugriff auf verschachtelte Daten folgt dem Aufbau: `messung.wind.richtung` ist die Richtung im Objekt `wind` im Objekt `messung`.

## Teil 2: Eine Datei laden

Daten stehen selten direkt im Programm, meist werden sie geladen. `loadJSON(adresse)` holt eine JSON-Datei und wandelt sie gleich in ein Objekt um. Wie `loadImage` in Modul 50 liefert die Funktion zunächst ein **Promise**, ein Versprechen. Ein Promise ist ein Platzhalter für einen Wert, der noch nicht da ist. Es kann drei Zustände haben: **ausstehend** (es wird noch geladen), **erfüllt** (der Wert ist da) oder **abgelehnt** (es ist ein Fehler passiert).

`await` vor einem Promise sagt: Warte hier, bis es erfüllt ist, und gib mir dann den Wert. `await` darf nur in einer Funktion stehen, die mit `async` beginnt. Solange eine `async`-Funktion wartet, blockiert sie nicht den Browser. Er kann in der Zwischenzeit andere Dinge erledigen.

> **Früher und heute:** In p5.js 1 gab es dafür die Funktion `preload()`, die vor `setup` alles geladen hat. p5.js 2 hat sie abgeschafft. Stattdessen schreibst du `async function setup()` und lädst mit `await`. In älteren Beispielen im Netz findest du noch `preload`.

Die Datei `planeten.json` liegt im Ordner `medien` dieses Kurses. Sie enthält die Planeten unseres Sonnensystems mit Daten der NASA. Fahre mit der Maus über einen Planeten, um seinen Steckbrief zu sehen. Mit **a** und **d** sortierst du nach Abstand zur Sonne oder nach Durchmesser.

```python
%%p5 640 330
const ADRESSE = "https://cdn.jsdelivr.net/gh/fdoebbelin/p5-Kreativ-Programmieren@main/medien/planeten.json";
let daten;
let planeten;

async function setup() {
  createCanvas(640, 330);
  daten = await loadJSON(ADRESSE);
  planeten = daten.planeten;
  print(`${planeten.length} Planeten geladen. Quelle: ${daten.quelle}`);
}

function draw() {
  background(10, 12, 30);
  const groesster = max(planeten.map((p) => p.durchmesser));
  let gewaehlt = null;

  for (let i = 0; i < planeten.length; i++) {
    const p = planeten[i];
    const x = 45 + i * 78;
    const d = map(p.durchmesser, 0, groesster, 0, 70);
    const ueber = dist(mouseX, mouseY, x, 90) < max(d / 2, 12);
    if (ueber) gewaehlt = p;
    noStroke();
    fill(p.farbe);
    circle(x, 90, max(d, 3));
    fill(ueber ? 255 : 170);
    textAlign(CENTER);
    textSize(13);
    text(p.name, x, 150);
  }

  textAlign(LEFT);
  fill(255);
  textSize(13);
  text("Größen im richtigen Verhältnis zueinander   a: nach Abstand   d: nach Durchmesser", 20, 20);

  if (gewaehlt) {
    const e = daten.einheiten;
    const zeilen = [
      gewaehlt.name,
      `Durchmesser: ${gewaehlt.durchmesser.toLocaleString("de-DE")} ${e.durchmesser}`,
      `Abstand: ${gewaehlt.abstand.toLocaleString("de-DE")} ${e.abstand}`,
      `Ein Jahr dauert ${gewaehlt.umlaufzeit.toLocaleString("de-DE")} Erdtage`,
      `Ein Tag dauert ${gewaehlt.tageslaenge.toLocaleString("de-DE")} Stunden`,
      `Temperatur: ${gewaehlt.temperatur} °C im Mittel`,
    ];
    fill(255);
    textSize(16);
    zeilen.forEach((z, i) => text(z, 30, 195 + i * 22));
  } else {
    fill(150);
    text("Fahre mit der Maus über einen Planeten.", 30, 195);
  }
}

function keyPressed() {
  if (key === "a") planeten.sort((p, q) => p.abstand - q.abstand);
  if (key === "d") planeten.sort((p, q) => p.durchmesser - q.durchmesser);
}
```

`toLocaleString("de-DE")` schreibt Zahlen so, wie man es im Deutschen gewohnt ist, mit Punkten als Tausendertrennzeichen und Komma vor den Nachkommastellen. Sieh dir die Tageslänge der Venus an: Ein Tag dort dauert länger als ihr ganzes Jahr.

## Teil 3: Weiterlaufen, während Daten laden

Mit `await` im Setup steht der Sketch still, bis alles geladen ist. Bei einem langsamen Netz sieht man dann nur eine leere Fläche. Besser ist es oft, das Laden in einer eigenen `async`-Funktion anzustoßen, **ohne** auf sie zu warten. `draw` läuft sofort los und zeigt einen Ladekreis, bis die Daten da sind. Eine Variable `zustand` merkt sich, ob noch geladen wird, ob alles fertig ist oder ob ein Fehler passiert ist.

Drei Werkzeuge kommen dazu:

- **`try`/`catch`:** Wird ein Promise abgelehnt, etwa weil eine Datei fehlt, wirft `await` einen Fehler. Ohne Vorkehrung würde der Sketch abbrechen. Steht das `await` in einem `try`-Block, springt das Programm stattdessen in den `catch`-Block und kann reagieren.
- **`Promise.all([...])`:** Startet mehrere Ladevorgänge gleichzeitig und wartet, bis alle fertig sind. Das geht schneller, als nacheinander zu laden.
- **`new Promise(...)`:** Damit kannst du selbst ein Promise bauen. Die Funktion `pause` hier ist nach `ms` Millisekunden erfüllt. Der Sketch wartet mit ihr absichtlich eine knappe Sekunde, damit du den Ladekreis überhaupt siehst.

Drücke **n**, um neu zu laden, und **f**, um eine Datei anzufordern, die es nicht gibt.

```python
%%p5 500 330
const ORDNER = "https://cdn.jsdelivr.net/gh/fdoebbelin/p5-Kreativ-Programmieren@main/medien/";
let zustand = "lädt";
let bild, daten, fehlertext, dauer;

function setup() {
  createCanvas(500, 330);
  laden("katze.jpg");   // ohne await: draw läuft sofort los
}

function pause(ms) {
  return new Promise((erfuellen) => setTimeout(erfuellen, ms));
}

async function laden(bildname) {
  zustand = "lädt";
  const start = millis();
  try {
    await pause(800);
    [bild, daten] = await Promise.all([
      loadImage(ORDNER + bildname),
      loadJSON(ORDNER + "planeten.json"),
    ]);
    dauer = millis() - start;
    zustand = "fertig";
  } catch (fehler) {
    fehlertext = fehler.message || "unbekannter Fehler";
    zustand = "fehler";
  }
}

function draw() {
  background(240);
  fill(30);
  noStroke();
  textSize(15);

  if (zustand === "lädt") {
    push();
    translate(width / 2, height / 2 - 20);
    noFill();
    stroke(60, 120, 220);
    strokeWeight(6);
    rotate(frameCount * 0.1);
    arc(0, 0, 60, 60, 0, PI * 1.5);
    pop();
    textAlign(CENTER);
    text("Daten werden geladen …", width / 2, height / 2 + 40);
  } else if (zustand === "fertig") {
    image(bild, 25, 20, 225, 150);
    textAlign(LEFT);
    text(`Bild: ${bild.width} × ${bild.height} Pixel`, 270, 50);
    text(`Planeten: ${daten.planeten.length}`, 270, 75);
    text(`Geladen in ${dauer.toFixed(0)} ms`, 270, 100);
    text("davon 800 ms absichtliche Pause", 270, 125);
  } else {
    fill(200, 40, 40);
    textAlign(CENTER);
    text("Laden fehlgeschlagen:", width / 2, height / 2 - 10);
    text(fehlertext, width / 2, height / 2 + 15);
  }

  fill(100);
  textAlign(LEFT);
  textSize(13);
  text(`Zustand: ${zustand}   n: neu laden   f: Fehler auslösen`, 25, height - 15);
}

function keyPressed() {
  if (key === "n") laden("katze.jpg");
  if (key === "f") laden("hund.jpg");
}
```

Lade mit **f**: Die Datei `hund.jpg` gibt es nicht, der Server antwortet mit dem Fehlercode 404 („nicht gefunden“). `Promise.all` wird abgelehnt, sobald auch nur einer der Ladevorgänge scheitert, und der Sketch zeigt den Fehler an, statt abzustürzen. Was der Fehlertext genau sagt, hängt vom Browser und von p5.js ab. p5.js meldet sich außerdem unter der Leinwand mit einem englischen Hinweis, dass beim Laden etwas schiefgegangen ist.

## Teil 4: Eine Wetter-Schnittstelle

Jetzt geht es an echte Daten. Der Dienst [Open-Meteo](https://open-meteo.com/) liefert Wettervorhersagen kostenlos und ohne Anmeldung. Was man haben will, steht als **Parameter** in der Adresse: hinter einem `?` jeweils `name=wert`, getrennt durch `&`. Zum Beispiel:

```
https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&hourly=temperature_2m,precipitation&timezone=Europe%2FBerlin&forecast_days=3
```

Das bedeutet: Vorhersage für den Ort mit Breitengrad 52,52 und Längengrad 13,41 (Berlin), stündliche Werte für Temperatur in 2 m Höhe und Niederschlag, Uhrzeiten in deutscher Zeit (`%2F` steht für den Schrägstrich in `Europe/Berlin`), drei Tage. Du kannst die Adresse auch direkt im Browser öffnen und dir die Antwort ansehen. Sie enthält unter anderem:

```
"hourly": {
  "time": ["2026-12-08T00:00", "2026-12-08T01:00", …],
  "temperature_2m": [3.1, 2.8, …],
  "precipitation": [0.0, 0.2, …]
}
```

Die drei Arrays gehören zusammen: Der Eintrag Nummer `i` in jedem Array beschreibt dieselbe Stunde. Der Sketch baut die Adresse mit einem Vorlagen-String aus den Koordinaten der gewählten Stadt zusammen. Mit den Tasten **1** bis **5** wechselst du die Stadt. Die Maus zeigt die Werte einer Stunde.

```python
%%p5 640 360
const STAEDTE = [
  { name: "Berlin", breite: 52.52, laenge: 13.41 },
  { name: "Hamburg", breite: 53.55, laenge: 9.99 },
  { name: "München", breite: 48.14, laenge: 11.58 },
  { name: "Köln", breite: 50.94, laenge: 6.96 },
  { name: "Wien", breite: 48.21, laenge: 16.37 },
];
const LINKS = 50;
const RECHTS = 620;
const OBEN = 50;
const UNTEN = 290;

let wetter = null;
let gewaehlt = 0;
let zustand = "lädt";

function setup() {
  createCanvas(640, 360);
  laden(0);
}

async function laden(nr) {
  gewaehlt = nr;
  zustand = "lädt";
  const stadt = STAEDTE[nr];
  const adresse = "https://api.open-meteo.com/v1/forecast" +
    `?latitude=${stadt.breite}&longitude=${stadt.laenge}` +
    "&hourly=temperature_2m,precipitation&timezone=Europe%2FBerlin&forecast_days=3";
  try {
    const antwort = await loadJSON(adresse);
    // Wurde inzwischen eine andere Stadt gewählt, ist diese Antwort veraltet.
    if (nr !== gewaehlt) return;
    wetter = antwort.hourly;
    zustand = "fertig";
  } catch (fehler) {
    if (nr !== gewaehlt) return;
    zustand = "fehler";
  }
}

function draw() {
  background(250);
  fill(30);
  noStroke();
  textSize(16);
  text(`Wetter in ${STAEDTE[gewaehlt].name}, nächste 3 Tage   (Tasten 1–5)`, LINKS, 28);
  textSize(13);

  if (zustand === "lädt") {
    text("Lade Vorhersage …", LINKS, 80);
    return;
  }
  if (zustand === "fehler") {
    fill(200, 40, 40);
    text("Keine Verbindung zu api.open-meteo.com. Bist du online?", LINKS, 80);
    return;
  }

  const temp = wetter.temperature_2m;
  const regen = wetter.precipitation;
  const zeit = wetter.time;
  const tMin = floor(min(temp)) - 1;
  const tMax = ceil(max(temp)) + 1;
  const xBei = (i) => map(i, 0, temp.length - 1, LINKS, RECHTS);
  const yBei = (t) => map(t, tMin, tMax, UNTEN, OBEN);

  // Tage abgrenzen und beschriften
  for (let i = 0; i < zeit.length; i++) {
    if (zeit[i].endsWith("T00:00")) {
      stroke(200);
      line(xBei(i), OBEN, xBei(i), UNTEN);
      noStroke();
      fill(90);
      const tag = new Date(zeit[i]).toLocaleDateString("de-DE", { weekday: "long", day: "numeric", month: "numeric" });
      text(tag, xBei(i) + 5, UNTEN + 18);
    }
  }

  // Regen als Balken (1 mm pro Stunde = 40 Pixel)
  noStroke();
  fill(80, 140, 230, 150);
  for (let i = 0; i < regen.length; i++) {
    const h = regen[i] * 40;
    rect(xBei(i) - 3, UNTEN - h, 6, h);
  }

  // Null-Grad-Linie
  if (tMin < 0 && tMax > 0) {
    stroke(120, 170, 255);
    line(LINKS, yBei(0), RECHTS, yBei(0));
  }

  // Temperaturkurve
  noFill();
  stroke(220, 70, 40);
  strokeWeight(2);
  beginShape();
  temp.forEach((t, i) => vertex(xBei(i), yBei(t)));
  endShape();
  strokeWeight(1);

  // Achse
  noStroke();
  fill(90);
  textAlign(RIGHT);
  for (let t = tMin; t <= tMax; t += 2) text(`${t}°`, LINKS - 8, yBei(t) + 4);
  textAlign(LEFT);

  // Werte unter der Maus
  if (mouseX >= LINKS && mouseX <= RECHTS && mouseY > OBEN && mouseY < UNTEN + 30) {
    const i = round(map(mouseX, LINKS, RECHTS, 0, temp.length - 1));
    stroke(80);
    line(xBei(i), OBEN, xBei(i), UNTEN);
    noStroke();
    fill(220, 70, 40);
    circle(xBei(i), yBei(temp[i]), 8);
    fill(30);
    const uhrzeit = zeit[i].slice(11);
    text(`${uhrzeit} Uhr: ${temp[i]} °C, Regen ${regen[i]} mm`, LINKS, UNTEN + 45);
  } else {
    fill(30);
    text(`Tiefstwert ${min(temp)} °C, Höchstwert ${max(temp)} °C, Regen gesamt ${regen.reduce((s, r) => s + r, 0).toFixed(1)} mm`, LINKS, UNTEN + 45);
  }
}

function keyPressed() {
  if (key >= "1" && key <= "5") laden(int(key) - 1);
}
```

Drückst du schnell hintereinander 1 und 2, laufen zwei Anfragen gleichzeitig. Welche zuerst zurückkommt, ist Zufall. Ohne die Prüfung `if (nr !== gewaehlt) return;` könnte die Antwort für Berlin eintreffen, nachdem du schon Hamburg gewählt hast, und die Kurve zeigte unter der Überschrift „Hamburg“ das Berliner Wetter. Solche Fehler heißen **Wettlaufsituationen** (race conditions). Sie treten nur manchmal auf und sind deshalb schwer zu finden.

> **Bitte freundlich abfragen:** Öffentliche Schnittstellen sind ein Geschenk. Frage sie nicht in `draw` ab, also 60-mal pro Sekunde, sondern nur, wenn es nötig ist. Open-Meteo erlaubt für private Zwecke viele tausend Anfragen am Tag, aber nicht unbegrenzt viele.

## Teil 5: Daten auswerten – Erdbeben der letzten Woche

Der Geologische Dienst der USA (USGS) veröffentlicht laufend alle Erdbeben weltweit. Die Datei mit allen Beben ab Stärke 2,5 aus den letzten sieben Tagen enthält meist einige hundert Einträge. Sie ist im Format **GeoJSON** geschrieben, einer JSON-Form für Orte auf der Erde. Jedes Beben ist ein `feature` mit zwei wichtigen Teilen:

```
{
  "properties": { "mag": 4.7, "place": "45 km SW of …", "time": 1765180800000 },
  "geometry": { "coordinates": [142.3, 38.1, 35.2] }
}
```

`mag` ist die Stärke (Magnitude), `time` der Zeitpunkt in Millisekunden seit dem 1. Januar 1970, `coordinates` sind Längengrad, Breitengrad und Tiefe in Kilometern. Manchmal fehlt die Stärke, dann steht dort `null`.

Der Sketch wandelt die Rohdaten zuerst mit `filter` und `map` in eine handliche Liste um (siehe Modul 35). Dann berechnet er mit `reduce` das stärkste Beben, die mittlere Tiefe und wie viele Beben in jede Stärkeklasse fallen. Mit **l** schaltest du die Höhe der Balken auf eine logarithmische Skala um.

```python
%%p5 640 380
const ADRESSE = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_week.geojson";
let beben = [];
let klassen = [];
let staerkstes;
let mittlereTiefe;
let logarithmisch = false;

async function setup() {
  createCanvas(640, 380);
  try {
    const daten = await loadJSON(ADRESSE);
    beben = daten.features
      .filter((f) => f.properties.mag !== null)
      .map((f) => ({
        staerke: f.properties.mag,
        ort: f.properties.place ?? "ohne Ortsangabe",
        zeit: new Date(f.properties.time),
        tiefe: f.geometry.coordinates[2],
      }));
  } catch (fehler) {
    print("Die Erdbebendaten konnten nicht geladen werden:", fehler.message);
    noLoop();
    return;
  }

  staerkstes = beben.reduce((a, b) => (b.staerke > a.staerke ? b : a));
  mittlereTiefe = beben.reduce((summe, b) => summe + b.tiefe, 0) / beben.length;

  // Klassen 2,5–3, 3–3,5, … bis 8,5
  for (let s = 2.5; s < 8.5; s += 0.5) {
    klassen.push({ von: s, anzahl: beben.filter((b) => b.staerke >= s && b.staerke < s + 0.5).length });
  }
  print(`${beben.length} Beben geladen.`);
}

function draw() {
  background(250);
  if (beben.length === 0) return;
  const unten = 300;
  const breite = 560 / klassen.length;
  const hoechste = max(klassen.map((k) => k.anzahl));
  const hoeheVon = (n) => logarithmisch
    ? map(Math.log10(n + 1), 0, Math.log10(hoechste + 1), 0, 220)
    : map(n, 0, hoechste, 0, 220);

  textSize(13);
  for (let i = 0; i < klassen.length; i++) {
    const k = klassen[i];
    const x = 50 + i * breite;
    const h = hoeheVon(k.anzahl);
    const ueber = mouseX > x && mouseX < x + breite;
    noStroke();
    fill(ueber ? color(240, 120, 40) : color(map(k.von, 2.5, 8, 200, 0), 80, 60));
    rect(x + 2, unten - h, breite - 4, h);
    fill(30);
    textAlign(CENTER);
    text(k.von.toFixed(1).replace(".", ","), x + breite / 2, unten + 16);
    if (k.anzahl > 0) text(k.anzahl, x + breite / 2, unten - h - 5);
  }

  textAlign(LEFT);
  fill(30);
  textSize(15);
  text(`${beben.length} Erdbeben ab Stärke 2,5 in den letzten 7 Tagen   (l: ${logarithmisch ? "logarithmisch" : "linear"})`, 20, 28);
  textSize(13);
  text(`Stärkstes: ${staerkstes.staerke.toFixed(1)} – ${staerkstes.ort}, ${staerkstes.zeit.toLocaleString("de-DE")}`, 20, 345);
  text(`Mittlere Tiefe: ${mittlereTiefe.toFixed(0)} km`, 20, 365);
}

function keyPressed() {
  if (key === "l") logarithmisch = !logarithmisch;
}
```

Ab Stärke 4,5 fallen die Balken nach rechts steil ab. Das ist ein Naturgesetz, das **Gutenberg-Richter-Gesetz**: Pro ganzer Stärkestufe gibt es ungefähr zehnmal weniger Beben. Auf der logarithmischen Skala, auf der jede Zehnerpotenz gleich viel Platz bekommt, wird daraus eine fast gerade Treppe.

Links davon passt das Bild nicht zum Gesetz: Die Klassen unter 4 sind kleiner, als sie sein müssten, und bei 4,0 steigen die Balken noch einmal an. Das liegt nicht an der Natur, sondern an der Messung. Weltweit erfasst der USGS Beben erst ab etwa Stärke 4 vollständig. Schwächere Beben kennt er vor allem dort, wo dichte Messnetze stehen: in Alaska, Kalifornien und anderen Teilen der USA. Die Daten zeigen also nicht nur die Erde, sondern auch, wo gemessen wird. Das gilt für viele Datensätze und lohnt sich immer zu fragen.

Übrigens: Ein paar Beben haben die Stärke 2,45. Der USGS zählt sie zur Datei „ab 2,5“, weil sie gerundet 2,5 ergeben. In die Klassen fallen sie nicht, deshalb ist die Summe der Balken etwas kleiner als die Zahl in der Überschrift.

## Teil 6: Abschlussprojekt – Erdbebenkarte

Zum Schluss kommen die Beben auf eine Weltkarte. Die einfachste Kartenform ist die **Plattkarte**: Der Längengrad (-180 bis 180) wird zur x-Koordinate, der Breitengrad (90 bis -90) zur y-Koordinate. Das verzerrt die Gebiete nahe den Polen, ist aber leicht zu rechnen, mit genau zwei `map`-Aufrufen.

Die Umrisse der Kontinente stammen aus dem Kartenprojekt *Natural Earth*, aufbereitet in der Datei `kuesten.json`. Sie enthält zwei Listen von Umrissen aus `[Länge, Breite]`-Paaren: `land` für die Landflächen und `seen` für Wasserflächen mitten im Land, die danach wieder in Meeresfarbe darübergemalt werden. In dieser groben Karte ist das nur das Kaspische Meer. Weil sich die Küsten nicht bewegen, zeichnet der Sketch sie nur einmal auf eine zweite Leinwand und legt diese in jedem Bild als Hintergrund hin. Beben und Küsten werden mit `Promise.all` gleichzeitig geladen.

Die Kreise sind umso größer, je stärker ein Beben war. Die Farbe zeigt die Tiefe: Rot liegt nahe der Oberfläche, Blau mehrere hundert Kilometer tief. Fahre mit der Maus über einen Kreis, um Ort, Stärke und Zeit zu sehen. Die **Leertaste** startet einen **Zeitraffer** durch den Monat: Jedes Beben leuchtet kurz auf, wenn es an der Reihe ist.

```python
%%p5 720 420
const BEBEN = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_month.geojson";
const KUESTEN = "https://cdn.jsdelivr.net/gh/fdoebbelin/p5-Kreativ-Programmieren@main/medien/kuesten.json";
const KARTE_H = 360;

let beben = [];
let karte;
let zustand = "lädt";
let zeitraffer = null;   // aktueller Zeitpunkt im Zeitraffer oder null
let anfang, ende;

function xVon(laenge) {
  return map(laenge, -180, 180, 0, width);
}

function yVon(breite) {
  return map(breite, 90, -90, 0, KARTE_H);
}

function setup() {
  createCanvas(720, 420);
  laden();
}

async function laden() {
  try {
    const [rohdaten, kuesten] = await Promise.all([loadJSON(BEBEN), loadJSON(KUESTEN)]);
    beben = rohdaten.features
      .filter((f) => f.properties.mag !== null)
      .map((f) => ({
        staerke: f.properties.mag,
        ort: f.properties.place ?? "ohne Ortsangabe",
        zeit: f.properties.time,
        x: xVon(f.geometry.coordinates[0]),
        y: yVon(f.geometry.coordinates[1]),
        tiefe: f.geometry.coordinates[2],
      }))
      .sort((a, b) => a.staerke - b.staerke);   // große Kreise zuletzt, also obenauf
    anfang = min(beben.map((b) => b.zeit));
    ende = max(beben.map((b) => b.zeit));
    karteZeichnen(kuesten);
    zustand = "fertig";
  } catch (fehler) {
    zustand = "fehler";
    print("Laden fehlgeschlagen:", fehler.message);
  }
}

function karteZeichnen(kuesten) {
  karte = createGraphics(width, KARTE_H);
  karte.background(20, 40, 70);
  // Gradnetz alle 30 Grad
  karte.stroke(255, 30);
  for (let l = -180; l <= 180; l += 30) karte.line(xVon(l), 0, xVon(l), KARTE_H);
  for (let b = -90; b <= 90; b += 30) karte.line(0, yVon(b), width, yVon(b));
  karte.stroke(110, 140, 120);
  karte.fill(60, 80, 70);
  for (const umriss of kuesten.land) umrissZeichnen(umriss);
  karte.fill(20, 40, 70);
  for (const umriss of kuesten.seen) umrissZeichnen(umriss);
}

function umrissZeichnen(umriss) {
  karte.beginShape();
  for (const [laenge, breite] of umriss) karte.vertex(xVon(laenge), yVon(breite));
  karte.endShape(CLOSE);
}

function farbeFuerTiefe(tiefe) {
  const t = constrain(tiefe / 300, 0, 1);
  return lerpColor(color(255, 80, 40), color(80, 120, 255), t);
}

function draw() {
  background(15);
  fill(220);
  noStroke();
  textSize(14);
  if (zustand === "lädt") {
    text("Lade Erdbeben und Küsten …", 20, 30);
    return;
  }
  if (zustand === "fehler") {
    text("Die Daten konnten nicht geladen werden. Bist du online?", 20, 30);
    return;
  }

  image(karte, 0, 0);

  if (zeitraffer !== null) {
    zeitraffer += (ende - anfang) / 900;   // ein Monat in 15 Sekunden
    if (zeitraffer > ende) zeitraffer = null;
  }

  let naechstes = null;
  let naechsterAbstand = 12;
  for (const b of beben) {
    if (zeitraffer !== null && b.zeit > zeitraffer) continue;
    const d = map(b.staerke, 2.5, 8, 3, 28);
    const c = farbeFuerTiefe(b.tiefe);
    c.setAlpha(170);
    fill(c);
    noStroke();
    circle(b.x, b.y, d);

    // Im Zeitraffer leuchtet ein Beben einen halben Tag lang auf
    if (zeitraffer !== null) {
      const alter = (zeitraffer - b.zeit) / 43200000;
      if (alter < 1) {
        noFill();
        stroke(255, 255 * (1 - alter));
        circle(b.x, b.y, d + 25 * alter);
      }
    }

    const abstand = dist(mouseX, mouseY, b.x, b.y);
    if (abstand < max(naechsterAbstand, d / 2)) {
      naechstes = b;
      naechsterAbstand = abstand;
    }
  }

  // Infozeile
  noStroke();
  fill(220);
  textSize(13);
  if (naechstes) {
    noFill();
    stroke(255);
    circle(naechstes.x, naechstes.y, map(naechstes.staerke, 2.5, 8, 3, 28) + 6);
    noStroke();
    fill(255);
    const wann = new Date(naechstes.zeit).toLocaleString("de-DE");
    text(`Stärke ${naechstes.staerke.toFixed(1)}, Tiefe ${naechstes.tiefe.toFixed(0)} km, ${wann}`, 12, KARTE_H + 22);
    text(naechstes.ort, 12, KARTE_H + 42);
  } else if (zeitraffer !== null) {
    text(`Zeitraffer: ${new Date(zeitraffer).toLocaleDateString("de-DE")}`, 12, KARTE_H + 22);
  } else {
    text(`${beben.length} Beben der letzten 30 Tage. Maus: Details   Leertaste: Zeitraffer`, 12, KARTE_H + 22);
    text("Farbe: rot = flach, blau = tief (300 km und mehr)", 12, KARTE_H + 42);
  }
}

function keyPressed() {
  if (key === " " && zustand === "fertig") {
    zeitraffer = zeitraffer === null ? anfang : null;
    return false;
  }
}
```

Auf der Karte erscheinen die Grenzen der **Erdplatten**, obwohl niemand sie eingezeichnet hat: Die Beben reihen sich rund um den Pazifik auf, den „Feuerring“, und ziehen sich vom Mittelmeer bis nach Indonesien. Einzelne Punkte mitten im Atlantik markieren den Mittelatlantischen Rücken. Die Daten zeichnen das Bild selbst. Das dichte Gewimmel kleiner Kreise in Alaska und im Westen der USA hat dagegen denselben Grund wie der Knick im Histogramm aus Teil 5: Dort werden auch schwache Beben gemessen. Die blauen, tiefen Beben liegen fast immer auf einer Seite eines Tiefseegrabens, etwa vor Japan oder Südamerika. Dort schiebt sich eine Platte schräg unter die andere und bebt noch in hunderten Kilometern Tiefe.

Die Daten sind echt und ändern sich ständig. Führst du die Zelle nächste Woche erneut aus, siehst du eine andere Karte.

## Übung

1. Ergänze in Teil 1 einen Schlüssel `"luftfeuchte": 82` im JSON-Text und zeige den Wert als Balken an. Was passiert, wenn du im Text ein Komma vergisst?
2. Erweitere Teil 2 um eine Ansicht, in der die Planeten nach ihrem Abstand zur Sonne auf einer Linie stehen. Nimm für den Abstand eine logarithmische Skala (`Math.log10`), sonst drängen sich die inneren Planeten in einer Ecke.
3. Frage in Teil 4 zusätzlich die Windgeschwindigkeit ab (Parameter `wind_speed_10m`) und zeichne sie als dritte Kurve. Füge deine eigene Stadt als Taste 6 hinzu. Ihre Koordinaten findest du auf jeder Kartenseite im Netz.
4. Bonus: Ersetze in Teil 6 die Plattkarte durch eine Ansicht als Globus in 3D (Modul 51). Ein Punkt mit Breite `b` und Länge `l` liegt auf einer Kugel mit Radius `r` bei `x = r * cos(b) * sin(l)`, `y = -r * sin(b)`, `z = r * cos(b) * cos(l)` (Winkel im Bogenmaß).

```python
%%p5 640 360
async function setup() {
  createCanvas(640, 360);
}

function draw() {
  background(250);
}
```
