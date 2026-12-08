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

# 50 Pixel und Bilder

Jedes Bild auf dem Bildschirm besteht aus winzigen Farbpunkten, den **Pixeln**. Bisher hast du Formen gezeichnet und p5.js hat entschieden, welche Pixel welche Farbe bekommen. In diesem Modul greifst du selbst auf die Pixel zu: Du malst Pixel für Pixel, lädst Fotos, untersuchst ihre Farben, schreibst eigene Filter und baust am Ende eine Fotokabine für deine Kamera.

## Lernziele

- Du kennst den Aufbau des Pixel-Arrays und berechnest den Index eines Pixels.
- Du lädst ein Bild mit `await loadImage()` in einem `async`-Setup.
- Du wendest die eingebauten Filter von p5.js an.
- Du schreibst eigene Bildeffekte, indem du Pixelwerte umrechnest.
- Du verwandelst ein Bild in Mosaik, Rasterdruck und Pointillismus.
- Du verarbeitest das Bild der Kamera in Echtzeit.

```python
%load_ext p5magic
```

## Teil 1: Das Pixel-Array

Nach `loadPixels()` liegen alle Pixel der Leinwand im Array `pixels`. Jedes Pixel belegt darin **vier** Einträge hintereinander: Rot, Grün, Blau und die Deckkraft (Alpha), jeweils von 0 bis 255. Die Pixel sind Zeile für Zeile abgelegt, links oben beginnend. Das Pixel an der Stelle `(x, y)` beginnt deshalb beim Index

```
i = 4 * (x + y * width)
```

`y * width` überspringt alle Zeilen darüber, `x` zählt in der eigenen Zeile weiter, und die 4 steht für die vier Einträge pro Pixel. Nach dem Ändern überträgt `updatePixels()` das Array zurück auf die Leinwand.

Eine Falle gibt es: Auf hochauflösenden Bildschirmen arbeitet p5.js mit doppelt so vielen Pixeln, wie die Leinwand groß ist. `pixelDensity(1)` schaltet das ab, damit die Formel stimmt.

Der Sketch berechnet jedes Pixel selbst. Rot wächst nach rechts, Blau nach unten, und der Grünanteil bildet Wellenringe um die Maus.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
  pixelDensity(1);
}

function draw() {
  loadPixels();
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const i = 4 * (x + y * width);
      const abstand = dist(x, y, mouseX, mouseY);
      pixels[i] = map(x, 0, width, 0, 255);                        // Rot
      pixels[i + 1] = 128 + 127 * sin(abstand * 0.1 - frameCount * 0.2); // Grün
      pixels[i + 2] = map(y, 0, height, 0, 255);                   // Blau
      pixels[i + 3] = 255;                                         // Deckkraft
    }
  }
  updatePixels();
}
```

Das sind 120 000 Pixel, also 480 000 Zahlen in jedem Bild der Animation, und der Browser schafft das trotzdem flüssig. Für Formen bleiben `circle` und `rect` die bessere Wahl. Pixel lohnen sich, wenn jeder Punkt seine eigene Farbe aus einer Formel oder aus einem Foto bekommt.

## Teil 2: Ein Bild laden

Ein Foto lädt `loadImage(adresse)`. Laden dauert, deshalb gibt `loadImage` in p5.js 2 ein **Versprechen** (Promise) zurück: einen Gutschein für das Bild, das später eintrifft. Mit `await` wartet das Programm, bis das Bild da ist. `await` ist nur in Funktionen erlaubt, die mit `async` markiert sind, deshalb heißt es hier `async function setup()`. p5.js startet `draw()` erst, wenn ein solches Setup fertig ist. In Modul 53 lernst du `async` und `await` genauer kennen.

Das Foto liegt im Ordner `medien` dieses Kurses und wird über jsDelivr aus dem Repository geladen. Bilder von fremden Seiten kann ein Sketch nur dann Pixel für Pixel lesen, wenn der Server das erlaubt (das heißt **CORS**). jsDelivr erlaubt es. Eine Datei, die nur neben dem Notebook auf deinem Rechner liegt, kann der Sketch dagegen nicht laden: Er läuft abgeschottet und kennt keine Dateipfade.

Bewege die Maus über das Bild. `bild.get(x, y)` liefert die Farbe eines Pixels als Array `[rot, grün, blau, alpha]`. Unten siehst du die Farbe, ihre Werte und eine Lupe. `noSmooth()` sorgt dafür, dass die vergrößerten Pixel scharfe Kanten behalten.

```python
%%p5 450 380
const BILD = "https://cdn.jsdelivr.net/gh/fdoebbelin/p5-Kreativ-Programmieren@main/medien/katze.jpg";
let bild;

async function setup() {
  createCanvas(450, 380);
  bild = await loadImage(BILD);
  print("Bild geladen:", bild.width, "x", bild.height, "Pixel");
  noSmooth();
}

function draw() {
  background(30);
  image(bild, 0, 0);

  const x = constrain(floor(mouseX), 0, bild.width - 1);
  const y = constrain(floor(mouseY), 0, bild.height - 1);
  const [r, g, b] = bild.get(x, y);

  noFill();
  stroke(255);
  rect(x - 5, y - 5, 10, 10);

  // Lupe: 10 x 10 Pixel um die Maus, siebenfach vergrößert
  image(bild, 370, 305, 70, 70, x - 5, y - 5, 10, 10);
  noFill();
  stroke(255);
  rect(370, 305, 70, 70);

  noStroke();
  fill(r, g, b);
  rect(10, 310, 60, 60);
  fill(255);
  textSize(14);
  text(`x ${x}   y ${y}`, 85, 330);
  text(`Rot ${r}   Grün ${g}   Blau ${b}`, 85, 352);
}
```

Fahre über das Auge der Katze: Die Iris ist gar nicht einfach grün, sondern ein Gemisch aus vielen ähnlichen Tönen. Kein Pixel hat dieselbe Farbe wie sein Nachbar, und gerade das lässt ein Foto echt aussehen.

## Teil 3: Eingebaute Filter

`filter(art)` verändert alles, was bis dahin auf der Leinwand steht. p5.js kennt unter anderem diese Filter:

| Filter | Wirkung | Wert |
|---|---|---|
| `GRAY` | Graustufen | – |
| `INVERT` | Farben umkehren (Negativ) | – |
| `THRESHOLD` | nur Schwarz und Weiß | Schwelle von 0 bis 1 |
| `POSTERIZE` | wenige Farbstufen wie auf einem Plakat | Stufen pro Farbkanal |
| `BLUR` | weichzeichnen | Stärke |
| `ERODE` / `DILATE` | helle Flächen schrumpfen / wachsen lassen | – |

Wähle den Filter mit den Tasten 1 bis 7. Die Maus ist ein Schieber: Links von ihr siehst du das Original, rechts das gefilterte Bild. Dafür zeichnet der Sketch zuerst das ganze Bild, filtert die Leinwand und malt dann den linken Teil des Originals darüber. `image()` mit neun Werten zeichnet nur einen Ausschnitt: die ersten vier Zahlen geben die Zielfläche an, die letzten vier den Ausschnitt aus dem Bild.

```python
%%p5 450 330
const BILD = "https://cdn.jsdelivr.net/gh/fdoebbelin/p5-Kreativ-Programmieren@main/medien/katze.jpg";
let bild;
let filterListe;
let nummer = 0;

async function setup() {
  createCanvas(450, 330);
  bild = await loadImage(BILD);
  // Die Konstanten wie GRAY gibt es erst, wenn p5.js läuft, deshalb steht die Liste hier.
  filterListe = [
    { name: "GRAY", art: GRAY },
    { name: "INVERT", art: INVERT },
    { name: "THRESHOLD", art: THRESHOLD, wert: 0.5 },
    { name: "POSTERIZE", art: POSTERIZE, wert: 3 },
    { name: "BLUR", art: BLUR, wert: 4 },
    { name: "ERODE", art: ERODE },
    { name: "DILATE", art: DILATE },
  ];
}

function draw() {
  background(30);
  const f = filterListe[nummer];
  image(bild, 0, 0);
  if (f.wert === undefined) {
    filter(f.art);
  } else {
    filter(f.art, f.wert);
  }

  // Links von der Maus das Original darüberzeichnen
  const grenze = constrain(floor(mouseX), 0, bild.width);
  if (grenze > 0) {
    image(bild, 0, 0, grenze, bild.height, 0, 0, grenze, bild.height);
  }
  stroke(255);
  line(grenze, 0, grenze, bild.height);

  noStroke();
  fill(30);
  rect(0, bild.height, width, height - bild.height);
  fill(255);
  textSize(14);
  const wert = f.wert === undefined ? "" : `, ${f.wert}`;
  text(`${nummer + 1}: filter(${f.name}${wert})   Tasten 1–7`, 10, height - 10);
}

function keyPressed() {
  if (key >= "1" && key <= "7") {
    nummer = int(key) - 1;
  }
}
```

Das Rechteck unter dem Bild wird jedes Mal neu gemalt, weil `filter` auch die Textzeile verändern würde. Ein Filter wirkt also nie auf eine einzelne Form, sondern immer auf die ganze Leinwand. Soll nur das Bild gefiltert werden, geht das mit `bild.filter(GRAY)`. Das verändert allerdings das Bild selbst, das Original ist danach weg.

## Teil 4: Eigene Bildeffekte

Die eingebauten Filter sind bequem, aber mit dem Pixel-Array kannst du jeden Effekt selbst bauen. Der Sketch geht durch alle Pixel des Fotos, rechnet die Farbe um und schreibt sie in die Leinwand. Weil Leinwand und Bild gleich breit sind (450 Pixel), hat jedes Pixel in beiden Arrays denselben Index. Die Leinwand ist nur höher, unten bleibt Platz für die Textzeile.

Der wichtigste Baustein ist die **Helligkeit** eines Pixels. Das Auge nimmt Grün viel heller wahr als Blau, deshalb gewichtet man die Kanäle unterschiedlich:

```
grau = 0.299 * rot + 0.587 * grün + 0.114 * blau
```

Mit den Tasten 1 bis 5 wählst du den Effekt. Bei Schwellenwert und Helligkeit stellt die Maus von links nach rechts den Wert ein.

```python
%%p5 450 330
const BILD = "https://cdn.jsdelivr.net/gh/fdoebbelin/p5-Kreativ-Programmieren@main/medien/katze.jpg";
const NAMEN = ["Graustufen", "Schwellenwert", "Kanäle tauschen", "Sepia", "Helligkeit"];
let bild;
let modus = 0;

async function setup() {
  createCanvas(450, 330);
  pixelDensity(1);
  bild = await loadImage(BILD);
  bild.loadPixels();
}

function draw() {
  const regler = constrain(mouseX / width, 0, 1);
  loadPixels();
  for (let i = 0; i < bild.pixels.length; i += 4) {
    let r = bild.pixels[i];
    let g = bild.pixels[i + 1];
    let b = bild.pixels[i + 2];
    const grau = 0.299 * r + 0.587 * g + 0.114 * b;

    if (modus === 0) {
      r = grau;
      g = grau;
      b = grau;
    } else if (modus === 1) {
      const wert = grau > regler * 255 ? 255 : 0;
      r = wert;
      g = wert;
      b = wert;
    } else if (modus === 2) {
      [r, g, b] = [b, r, g];
    } else if (modus === 3) {
      [r, g, b] = [
        0.393 * r + 0.769 * g + 0.189 * b,
        0.349 * r + 0.686 * g + 0.168 * b,
        0.272 * r + 0.534 * g + 0.131 * b,
      ];
    } else if (modus === 4) {
      const faktor = regler * 2;
      r *= faktor;
      g *= faktor;
      b *= faktor;
    }

    pixels[i] = r;
    pixels[i + 1] = g;
    pixels[i + 2] = b;
    pixels[i + 3] = 255;
  }
  updatePixels();

  noStroke();
  fill(30);
  rect(0, bild.height, width, height - bild.height);
  fill(255);
  textSize(14);
  let zeile = `${modus + 1}: ${NAMEN[modus]}   Tasten 1–5`;
  if (modus === 1 || modus === 4) zeile += `   Regler ${regler.toFixed(2)}`;
  text(zeile, 10, height - 10);
}

function keyPressed() {
  if (key >= "1" && key <= "5") {
    modus = int(key) - 1;
  }
}
```

Bei Sepia und Helligkeit können Werte über 255 herauskommen. Das ist kein Problem: Das Pixel-Array speichert nur ganze Zahlen von 0 bis 255 und schneidet alles darüber ab. Beim Kanaltausch geschieht etwas Überraschendes. Die Katze wird türkisgrün, weil der kräftige Rotanteil ihres Fells jetzt im Grünkanal landet. Das Bild wirkt aber genauso scharf wie vorher. Die Formen stecken in den Helligkeitsunterschieden, nicht in den Farben.

## Teil 5: Bilder aus Bildpunkten

Ein Bild lässt sich auch als **Material** verwenden: Man liest seine Farben und malt damit etwas Neues. Drei klassische Verfahren, umschaltbar mit den Tasten 1 bis 3:

- **Mosaik**: Das Bild wird in Quadrate zerlegt, jedes bekommt die Farbe seines Mittelpunkts.
- **Rasterdruck**: Schwarze Punkte auf weißem Papier, dunkle Stellen bekommen große Punkte. So druckten Zeitungen früher ihre Fotos.
- **Pointillismus**: Viele bunte Tupfer an zufälligen Stellen, wie bei den Gemälden von Georges Seurat. Hier wächst das Bild mit der Zeit.

Die Maus steuert die Größe der Zellen. Die Funktion `farbeBei` liest die Farbe direkt aus dem Pixel-Array des Bildes, das ist schneller als `bild.get()`.

```python
%%p5 450 330
const BILD = "https://cdn.jsdelivr.net/gh/fdoebbelin/p5-Kreativ-Programmieren@main/medien/katze.jpg";
const NAMEN = ["Mosaik", "Rasterdruck", "Pointillismus"];
let bild;
let modus = 0;

async function setup() {
  createCanvas(450, 330);
  bild = await loadImage(BILD);
  bild.loadPixels();
  background(255);
}

function farbeBei(x, y) {
  const px = constrain(floor(x), 0, bild.width - 1);
  const py = constrain(floor(y), 0, bild.height - 1);
  const i = 4 * (px + py * bild.width);
  return [bild.pixels[i], bild.pixels[i + 1], bild.pixels[i + 2]];
}

function draw() {
  const zelle = floor(map(mouseX, 0, width, 4, 30, true));
  noStroke();

  if (modus === 0) {
    background(255);
    for (let y = 0; y < bild.height; y += zelle) {
      for (let x = 0; x < bild.width; x += zelle) {
        fill(...farbeBei(x + zelle / 2, y + zelle / 2));
        rect(x, y, zelle, zelle);
      }
    }
  } else if (modus === 1) {
    background(255);
    fill(0);
    for (let y = 0; y < bild.height; y += zelle) {
      for (let x = 0; x < bild.width; x += zelle) {
        const [r, g, b] = farbeBei(x + zelle / 2, y + zelle / 2);
        const hell = (0.299 * r + 0.587 * g + 0.114 * b) / 255;
        circle(x + zelle / 2, y + zelle / 2, zelle * 1.2 * (1 - hell));
      }
    }
  } else {
    // Pointillismus: kein background, die Tupfer sammeln sich an
    for (let n = 0; n < 150; n++) {
      const x = random(bild.width);
      const y = random(bild.height);
      fill(...farbeBei(x, y), 180);
      circle(x, y, random(zelle * 0.5, zelle));
    }
  }

  fill(30);
  rect(0, bild.height, width, height - bild.height);
  fill(255);
  textSize(14);
  text(`${modus + 1}: ${NAMEN[modus]}   Zellgröße ${zelle}   Tasten 1–3`, 10, height - 10);
}

function keyPressed() {
  if (key >= "1" && key <= "3") {
    modus = int(key) - 1;
    background(255);
  }
}
```

Beim Rasterdruck gibt es nur zwei Farben, Schwarz und Weiß. Trotzdem erkennst du Fell, Augen und Schnurrhaare, wenn die Zellen klein genug sind, denn dein Auge mischt Punkte und Papier zu Grautönen. Kneif die Augen etwas zusammen, wenn die Zellen groß sind: Dann taucht die Katze wieder auf.

## Teil 6: Abschlussprojekt – Fotokabine

Jetzt kommt die Kamera dazu. `createCapture(VIDEO)` startet sie und liefert ein Video, das du wie ein Bild mit `image()` zeichnen kannst. Die Zelle beginnt mit `%%p5 640 520 --kamera`: Erst diese Option erlaubt dem Sketch, die Kamera anzufragen. Der Browser fragt dich dann, ob du den Zugriff erlaubst. Das Bild bleibt in deinem Browser und wird nirgendwohin geschickt.

Hast du keine Kamera oder lehnst du ab, nimmt die Fotokabine das Katzenfoto. Die Kamera übernimmt erst, wenn die Funktion aufgerufen wird, die `createCapture` als Rückmeldung bekommt.

Damit alle Effekte für Foto und Kamera gleich funktionieren, zeichnet der Sketch die Quelle in jedem Bild der Animation zuerst klein in eine zweite, unsichtbare Leinwand (`createGraphics`) mit 80 × 60 Pixeln. Jedes dieser Pixel wird zu einer Zelle von 8 × 8 Pixeln auf der großen Leinwand. Das Kamerabild wird dabei gespiegelt, so wie du es aus einem Spiegel kennst.

Die Effekte wählst du mit den Tasten 1 bis 6:

1. **Spiegel**: das unveränderte Bild
2. **Rasterdruck** aus Teil 5
3. **Mosaik** aus Teil 5
4. **Wärmebild**: Die Helligkeit wird zu einer Farbe zwischen Dunkelblau, Rot und Gelb, wie bei einer Wärmebildkamera
5. **Bewegung**: Jede Zelle vergleicht ihre Helligkeit mit dem vorigen Bild. Wo sich etwas bewegt, leuchtet es.
6. **Zeichen**: Das Bild aus Buchstaben, dunkle Stellen bekommen Zeichen mit viel Tinte

Mit **s** speicherst du ein Foto als PNG-Datei.

```python
%%p5 640 520 --kamera
const BILD = "https://cdn.jsdelivr.net/gh/fdoebbelin/p5-Kreativ-Programmieren@main/medien/katze.jpg";
const SPALTEN = 80;
const ZEILEN = 60;
const ZELLE = 8;
const NAMEN = ["Spiegel", "Rasterdruck", "Mosaik", "Wärmebild", "Bewegung", "Zeichen"];
const ZEICHEN = " .:-=+*#%@";

let bild;
let kamera = null;
let kameraBereit = false;
let klein;
let vorher = [];
let modus = 0;

async function setup() {
  createCanvas(640, 520);
  bild = await loadImage(BILD);
  klein = createGraphics(SPALTEN, ZEILEN);
  klein.pixelDensity(1);
  try {
    kamera = createCapture(VIDEO, () => {
      kameraBereit = true;
      print("Kamera läuft.");
    });
    kamera.hide();
  } catch (fehler) {
    print("Keine Kamera verfügbar, die Fotokabine nimmt das Katzenfoto.");
  }
  textFont("monospace");
}

// Zeichnet die Quelle klein in die Hilfsleinwand und liefert deren Pixel.
function kleinesBild() {
  klein.push();
  if (kameraBereit) {
    klein.translate(SPALTEN, 0);
    klein.scale(-1, 1);
    klein.image(kamera, 0, 0, SPALTEN, ZEILEN);
  } else {
    klein.image(bild, 0, 0, SPALTEN, ZEILEN);
  }
  klein.pop();
  klein.loadPixels();
  return klein.pixels;
}

function helligkeitBei(px, i) {
  return (0.299 * px[i] + 0.587 * px[i + 1] + 0.114 * px[i + 2]) / 255;
}

function waermefarbe(h) {
  const kalt = color(10, 10, 80);
  const mittel = color(200, 20, 80);
  const heiss = color(255, 230, 60);
  return h < 0.5 ? lerpColor(kalt, mittel, h * 2) : lerpColor(mittel, heiss, (h - 0.5) * 2);
}

function draw() {
  background(255);
  const px = kleinesBild();
  noStroke();

  if (modus === 0) {
    push();
    if (kameraBereit) {
      translate(width, 0);
      scale(-1, 1);
      image(kamera, 0, 0, 640, 480);
    } else {
      image(bild, 0, 0, 640, 480);
    }
    pop();
  }

  for (let y = 0; y < ZEILEN; y++) {
    for (let x = 0; x < SPALTEN; x++) {
      const i = 4 * (x + y * SPALTEN);
      const h = helligkeitBei(px, i);
      const mx = x * ZELLE + ZELLE / 2;
      const my = y * ZELLE + ZELLE / 2;

      if (modus === 1) {
        fill(0);
        circle(mx, my, ZELLE * 1.3 * (1 - h));
      } else if (modus === 2) {
        fill(px[i], px[i + 1], px[i + 2]);
        rect(x * ZELLE, y * ZELLE, ZELLE, ZELLE);
      } else if (modus === 3) {
        fill(waermefarbe(h));
        rect(x * ZELLE, y * ZELLE, ZELLE, ZELLE);
      } else if (modus === 4) {
        const k = x + y * SPALTEN;
        const unterschied = abs(h - (vorher[k] ?? h));
        fill(h * 60);
        rect(x * ZELLE, y * ZELLE, ZELLE, ZELLE);
        if (unterschied > 0.06) {
          fill(80, 255, 120, min(255, unterschied * 1500));
          rect(x * ZELLE, y * ZELLE, ZELLE, ZELLE);
        }
        vorher[k] = h;
      } else if (modus === 5 && x % 2 === 0 && y % 2 === 0) {
        fill(0);
        textSize(15);
        textAlign(CENTER, CENTER);
        const stelle = floor((1 - h) * (ZEICHEN.length - 1));
        text(ZEICHEN[stelle], mx + ZELLE / 2, my + ZELLE / 2);
      }
    }
  }

  fill(30);
  rect(0, 480, width, 40);
  fill(255);
  textSize(14);
  textAlign(LEFT, BASELINE);
  const quelle = kameraBereit ? "Kamera" : "Katzenfoto";
  text(`${modus + 1}: ${NAMEN[modus]}   Quelle: ${quelle}   Tasten 1–6, s speichert`, 10, 505);
}

function keyPressed() {
  if (key >= "1" && key <= "6") {
    modus = int(key) - 1;
    vorher = [];
  }
  if (key === "s") {
    saveCanvas("fotokabine", "png");
  }
}
```

Beim Bewegungseffekt steckt das ganze Verfahren in einer einzigen Zeile: `abs(h - vorher[k])` ist der Unterschied zwischen jetzt und eben. Halte still, und das Bild wird fast schwarz. Bewege eine Hand, und ihr Umriss leuchtet grün. Auf genau diesem Prinzip beruhen einfache Bewegungsmelder und Spiele, die man mit dem Körper steuert. Mit dem Katzenfoto bleibt der Effekt dunkel, denn ein Foto bewegt sich nicht.

Der Ausdruck `vorher[k] ?? h` nimmt `h` selbst, solange es für die Zelle noch keinen alten Wert gibt. So leuchtet beim Umschalten nicht das ganze Bild auf.

> **Kamera geht nicht?** Erscheint eine Meldung über fehlenden Zugriff, prüfe die Freigabe in der Adressleiste des Browsers. Manche Umgebungen, etwa Editoren mit eingebauter Notebook-Ansicht, sperren die Kamera ganz. In JupyterLab und in der Browser-Fassung des Kurses funktioniert sie.

## Übung

1. Ändere Teil 1 so, dass das Bild ein Schachbrett aus 20 × 20 Pixel großen Feldern zeigt. Tipp: `(floor(x / 20) + floor(y / 20)) % 2`.
2. Baue in Teil 4 einen sechsten Effekt **Rotfilter**, bei dem nur Pixel ihre Farbe behalten, deren Rotanteil deutlich größer als Grün und Blau ist. Alle anderen werden grau.
3. Ersetze in Teil 5 im Pointillismus die Kreise durch kurze Striche, die in Richtung der Helligkeit zeigen: `line(x, y, x + cos(h * TWO_PI) * 8, y + sin(h * TWO_PI) * 8)`. Probiere auch das Kaffeefoto aus: Ersetze `katze.jpg` durch `kaffee.jpg`.
4. Bonus: Erweitere die Fotokabine um einen **Zeitraffer-Streifen**. Speichere jede Sekunde ein kleines Bild mit `get()` in einem Array und zeige die letzten acht als Filmstreifen am unteren Rand.

```python
%%p5 450 330
function setup() {
  createCanvas(450, 330);
}

function draw() {
  background(220);
}
```
