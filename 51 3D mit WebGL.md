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

# 51 3D mit WebGL

Bisher war die Leinwand flach: `x` nach rechts, `y` nach unten. Mit dem Zusatz `WEBGL` in `createCanvas` bekommt sie eine dritte Achse, `z`, die aus dem Bildschirm heraus auf dich zeigt. Die Grafikkarte rechnet dann Körper, Licht und Schatten aus, so wie in Computerspielen. In diesem Modul baust du 3D-Szenen aus Grundkörpern, beleuchtest sie, formst eine Landschaft und fliegst am Ende mit einem Gleiter darüber.

## Lernziele

- Du kennst das Koordinatensystem im WEBGL-Modus und die eingebauten Körper.
- Du setzt Szenen mit `translate`, `rotateX/Y/Z`, `push` und `pop` im Raum zusammen.
- Du beleuchtest Körper mit verschiedenen Lichtquellen und Materialien.
- Du baust eigene Formen aus Dreiecken, etwa eine Landschaft aus Rauschen.
- Du steuerst die Kamera und überziehst Körper mit Texturen.

```python
%load_ext p5magic
```

## Teil 1: Die dritte Dimension

Mit `createCanvas(600, 300, WEBGL)` ändert sich zweierlei. Erstens liegt der Nullpunkt jetzt in der **Mitte** der Leinwand, nicht links oben. Zweitens gibt es die z-Achse: Positive Werte kommen auf dich zu, negative gehen in die Tiefe. `x` zeigt weiterhin nach rechts und `y` nach unten.

Statt Kreisen und Rechtecken gibt es Körper: `box`, `sphere`, `torus` (ein Ring), `cone`, `cylinder` und `ellipsoid`. Sie werden immer im Nullpunkt gezeichnet. Um sie zu verteilen, verschiebst du mit `translate(x, y, z)` das Koordinatensystem, wie in Lektion 03.

`normalMaterial()` färbt jede Fläche nach der Richtung, in die sie zeigt. Das braucht kein Licht und macht die Form gut sichtbar. Mit `orbitControl()` kannst du die Szene mit gedrückter Maustaste drehen und mit dem Mausrad heranzoomen. Probier es aus.

```python
%%p5 600 300
function setup() {
  createCanvas(600, 300, WEBGL);
}

function draw() {
  background(30);
  orbitControl();
  normalMaterial();
  noStroke();

  const koerper = [
    () => box(50),
    () => sphere(32),
    () => torus(28, 10),
    () => cone(28, 60),
    () => cylinder(25, 60),
    () => ellipsoid(20, 35, 25),
  ];

  for (let i = 0; i < koerper.length; i++) {
    push();
    translate(-250 + i * 100, 0, 0);
    rotateX(frameCount * 0.01);
    rotateY(frameCount * 0.013 + i);
    koerper[i]();
    pop();
  }
}
```

Jeder Körper steht zwischen `push()` und `pop()`. So wirkt die Verschiebung nur auf ihn, und der nächste beginnt wieder in der Mitte. Ohne `noStroke()` zeichnet p5.js die Kanten der vielen kleinen Dreiecke, aus denen jeder Körper besteht. Lösche die Zeile einmal und sieh dir an, wie eine Kugel aufgebaut ist.

## Teil 2: Eine Welle aus Würfeln

Transformationen lassen sich wie in 2D stapeln. Der Sketch kippt die ganze Szene zuerst mit `rotateX`, damit du schräg von oben auf den Boden blickst. Dann stellt er ein Raster aus Säulen auf. Die Höhe jeder Säule hängt vom Abstand zur Mitte ab und schwingt mit `sin`, wie die Wellen aus Modul 22. Weil alle Säulen dieselbe Formel mit verschobener Phase benutzen, läuft eine Welle nach außen.

`box(b, h, t)` mit drei Werten zeichnet einen Quader mit Breite, Höhe und Tiefe. Die Farbe kommt diesmal aus dem HSB-Farbraum und hängt von der Höhe ab.

```python
%%p5 600 400
const ANZAHL = 15;
const ABSTAND = 26;

function setup() {
  createCanvas(600, 400, WEBGL);
  colorMode(HSB);
}

function draw() {
  background(230, 40, 15);
  orbitControl();
  rotateX(-PI / 5);
  rotateY(frameCount * 0.004);
  noStroke();
  ambientLight(0, 0, 40);
  directionalLight(0, 0, 100, 0.4, 1, -0.6);

  const mitte = (ANZAHL - 1) / 2;
  for (let i = 0; i < ANZAHL; i++) {
    for (let j = 0; j < ANZAHL; j++) {
      const abstand = dist(i, j, mitte, mitte);
      const hoehe = map(sin(abstand * 0.7 - frameCount * 0.06), -1, 1, 20, 140);
      push();
      translate((i - mitte) * ABSTAND, -hoehe / 2, (j - mitte) * ABSTAND);
      fill(map(hoehe, 20, 140, 180, 330), 70, 95);
      box(ABSTAND - 4, hoehe, ABSTAND - 4);
      pop();
    }
  }
}
```

Die Säulen stehen auf dem Boden, weil jede um die Hälfte ihrer Höhe nach oben (negatives `y`) geschoben wird: `box` zeichnet vom Mittelpunkt aus. Die beiden Lichtzeilen erklärt der nächste Teil. Ohne Licht sähen alle Seiten einer Säule gleich aus, und die Würfel wären nur flache bunte Flecken.

## Teil 3: Licht und Material

Wie hell eine Fläche erscheint, hängt vom Licht ab und davon, aus welchem Material sie ist. p5.js kennt drei Arten von Licht:

| Licht | Wirkung |
|---|---|
| `ambientLight(farbe)` | Grundhelligkeit von überall, ohne Richtung |
| `directionalLight(farbe, x, y, z)` | paralleles Licht aus einer Richtung, wie Sonnenlicht |
| `pointLight(farbe, x, y, z)` | Licht, das von einem Punkt in alle Richtungen strahlt, wie eine Glühbirne |

Beim Material bestimmt `fill()` die Grundfarbe. `specularMaterial()` macht eine Oberfläche glänzend, `shininess()` legt fest, wie scharf der Glanzpunkt ist. `emissiveMaterial()` lässt einen Körper selbst leuchten, unabhängig vom Licht.

Die drei Kugeln sind matt, glänzend und selbstleuchtend. Die kleine weiße Kugel zeigt, wo das Punktlicht ist: Es folgt der Maus. Mit den Tasten 1, 2 und 3 schaltest du die drei Lichtarten einzeln ein und aus.

```python
%%p5 600 350
let umgebung = true;
let richtung = true;
let punkt = true;

function setup() {
  createCanvas(600, 350, WEBGL);
}

function draw() {
  background(20);
  noStroke();

  const lx = mouseX - width / 2;
  const ly = mouseY - height / 2;
  // Immer aufrufen, notfalls mit 0 (siehe unten)
  ambientLight(umgebung ? 50 : 0);
  if (richtung) directionalLight(120, 120, 160, -1, 0.5, -1);
  if (punkt) {
    pointLight(255, 230, 180, lx, ly, 120);
    push();
    translate(lx, ly, 120);
    emissiveMaterial(255, 240, 200);
    sphere(6);
    pop();
  }

  // matt
  push();
  translate(-180, 0, 0);
  fill(200, 80, 60);
  sphere(70);
  pop();

  // glänzend
  push();
  fill(60, 120, 200);
  specularMaterial(255);
  shininess(40);
  sphere(70);
  pop();

  // selbstleuchtend
  push();
  translate(180, 0, 0);
  fill(40, 160, 80);
  emissiveMaterial(30, 90, 40);
  sphere(70);
  pop();
}

function keyPressed() {
  if (key === "1") umgebung = !umgebung;
  if (key === "2") richtung = !richtung;
  if (key === "3") punkt = !punkt;
  print(`Umgebungslicht ${umgebung ? "an" : "aus"}, Richtungslicht ${richtung ? "an" : "aus"}, Punktlicht ${punkt ? "an" : "aus"}`);
}
```

Schalte alle drei Lichter aus: Die matte und die glänzende Kugel verschwinden fast, die grüne leuchtet weiter. Das Umgebungslicht wird dabei nicht weggelassen, sondern auf 0 gestellt. Ruft ein Sketch nämlich gar keine Lichtfunktion auf, schaltet p5.js die Beleuchtung ganz ab und malt jeden Körper flach in seiner `fill`-Farbe, wie in Teil 1 ohne `normalMaterial`. Führst du die Maus nah an die blaue Kugel heran, wandert ihr Glanzpunkt mit. Lichter und Materialien gelten wie `fill` für alles, was danach gezeichnet wird, deshalb steht jede Kugel in ihrem eigenen `push`/`pop`. Die Lichter selbst gelten nur für das aktuelle Bild der Animation und müssen in jedem `draw` neu gesetzt werden.

## Teil 4: Eigene Formen – eine Landschaft

Jeder Körper besteht aus Dreiecken, und eigene Formen baust du genauso. Mit `beginShape(TRIANGLE_STRIP)` entsteht aus einer Folge von Punkten ein Band aus Dreiecken: Jeder neue Punkt bildet mit den zwei vorigen ein Dreieck. Gibst du abwechselnd einen Punkt aus Reihe `z` und einen aus Reihe `z + 1` an, entsteht ein Streifen zwischen zwei Reihen. Viele Streifen nebeneinander ergeben eine Fläche.

Die Höhe jedes Punktes kommt aus `noise()` (Lektion 11 und Modul 32). Damit die Landschaft vorbeizieht, wandert der Ausschnitt aus dem Rauschen mit `flug` weiter. Die Farbe hängt von der Höhe ab: Wasser, Strand, Wiese, Fels, Schnee. Im WEBGL-Modus darf vor jedem `vertex` ein eigenes `fill` stehen, die Grafikkarte verläuft die Farben dann zwischen den Ecken.

```python
%%p5 600 400
const SPALTEN = 40;
const REIHEN = 30;
const ZELLE = 20;
const WASSER = -10;
let flug = 0;

function hoeheBei(i, j) {
  return map(noise(i * 0.1, (j - flug) * 0.1), 0, 1, -120, 160);
}

function farbeFuer(h) {
  if (h <= WASSER) return color(40, 90, 170);
  if (h < 5) return color(220, 200, 140);
  if (h < 70) return color(70, 150, 60);
  if (h < 110) return color(110, 100, 90);
  return color(245);
}

function setup() {
  createCanvas(600, 400, WEBGL);
}

function draw() {
  background(150, 200, 240);
  flug += 0.05;
  rotateX(PI / 3);
  translate(-SPALTEN * ZELLE / 2, -REIHEN * ZELLE / 2 - 60, -40);
  noStroke();

  for (let j = 0; j < REIHEN - 1; j++) {
    beginShape(TRIANGLE_STRIP);
    for (let i = 0; i < SPALTEN; i++) {
      for (const jj of [j, j + 1]) {
        const h = hoeheBei(i, jj);
        fill(farbeFuer(h));
        vertex(i * ZELLE, jj * ZELLE, max(h, WASSER));
      }
    }
    endShape();
  }
}
```

Hier zeigt die Höhe in Richtung `z`, denn die ganze Fläche liegt zuerst flach im Bildschirm (x und y) und wird dann mit `rotateX(PI / 3)` nach hinten gekippt. Alles unter dem Wasserspiegel wird mit `max(h, WASSER)` auf seine Höhe angehoben, so entstehen glatte Seen. Weil `flug` die Reihen im Rauschen verschiebt, scheint die Landschaft auf dich zuzukommen, obwohl das Gitter stillsteht.

## Teil 5: Kamera und Texturen

Bisher hast du die Welt gedreht, um sie von der Seite zu sehen. Natürlicher ist es oft, die **Kamera** zu bewegen. `camera(x, y, z, zielX, zielY, zielZ, 0, 1, 0)` stellt sie an den Punkt `(x, y, z)` und richtet sie auf das Ziel. Die letzten drei Zahlen legen fest, welche Richtung auf dem Bildschirm senkrecht erscheint. `(0, 1, 0)` ist die Voreinstellung von p5.js: Die y-Achse bleibt senkrecht und zeigt wie gewohnt nach unten. Hier kreist die Kamera auf einer Kreisbahn um die Szene, mit `cos` und `sin` wie in Modul 22. Die Maus regelt ihre Höhe.

Eine **Textur** ist ein Bild, das auf einen Körper geklebt wird. Als Bild taugt alles, was p5.js zeichnen kann, auch eine zweite Leinwand aus `createGraphics`. Der Sketch malt in jedem Bild der Animation eine kleine 2D-Animation auf so eine Leinwand und benutzt sie mit `texture()` als Oberfläche für Würfel und Boden.

```python
%%p5 600 400
let tafel;

function setup() {
  createCanvas(600, 400, WEBGL);
  tafel = createGraphics(200, 200);
}

function tafelMalen() {
  tafel.colorMode(HSB);
  tafel.background((frameCount * 0.5) % 360, 50, 95);
  tafel.noStroke();
  for (let i = 0; i < 8; i++) {
    const w = frameCount * 0.03 + i * TWO_PI / 8;
    tafel.fill((i * 45) % 360, 80, 70);
    tafel.circle(100 + cos(w) * 60, 100 + sin(w) * 60, 30);
  }
  tafel.fill(255);
  tafel.textAlign(CENTER, CENTER);
  tafel.textSize(36);
  tafel.text("p5", 100, 100);
}

function draw() {
  background(25);
  tafelMalen();

  const winkel = frameCount * 0.01;
  const hoehe = map(mouseY, 0, height, -400, -40, true);
  camera(cos(winkel) * 400, hoehe, sin(winkel) * 400, 0, 0, 0, 0, 1, 0);

  noStroke();
  ambientLight(150);
  directionalLight(255, 255, 255, -0.5, 1, -0.3);

  // Boden mit der Tafel als Textur
  push();
  translate(0, 80, 0);
  rotateX(HALF_PI);
  texture(tafel);
  plane(500, 500);
  pop();

  // Würfel mit derselben Textur
  push();
  rotateY(frameCount * 0.02);
  texture(tafel);
  box(110);
  pop();

  // Kugeln als Orientierung
  for (let i = 0; i < 4; i++) {
    push();
    rotateY(i * HALF_PI);
    translate(180, 40, 0);
    fill(240, 180, 60);
    sphere(25);
    pop();
  }
}
```

Die Schrift „p5“ steht auf der Tafel, nicht in der 3D-Szene. Text direkt im WEBGL-Modus braucht eine geladene Schriftdatei. Der Umweg über `createGraphics` ist dagegen einfach und erlaubt alles, was du in 2D kannst, auf jeder Fläche im Raum.

## Teil 6: Abschlussprojekt – Gleiterflug

Jetzt kommt alles zusammen: Eine endlose Inselwelt aus Rauschen, ein Gleiter, den du mit den Pfeiltasten steuerst, eine Kamera, die ihm folgt, und leuchtende Ringe, durch die du fliegen sollst. Berührst du den Boden oder das Wasser, ist der Flug zu Ende.

So ist das Spiel aufgebaut:

- **Welt:** Die Höhe der Landschaft ist eine Funktion `boden(x, z)` aus Rauschen. Weil sie für jeden Punkt immer denselben Wert liefert, kann der Sketch in jedem Bild den Ausschnitt vor dem Gleiter neu zeichnen, und die Welt bleibt trotzdem dieselbe.
- **Gleiter:** Er fliegt in Richtung negatives `z`. Links und rechts verschieben ihn seitlich, hoch und runter ändern seine Höhe. Beim Lenken neigt er sich in die Kurve.
- **Kamera:** Sie sitzt hinter und etwas über dem Gleiter und schaut weit nach vorn.
- **Dunst:** Ferne Teile der Landschaft werden zur Himmelsfarbe hin aufgehellt, so verschwindet der Rand der Welt im Dunst.
- **Ringe:** Sie erscheinen weit vorn über dem Boden. Fliegt der Gleiter dicht genug durch die Mitte, gibt es einen Punkt.
- **Anzeige:** Punkte und Tempo stehen in einem Textfeld unter der Leinwand, das `createDiv` anlegt.

Klicke in die Leinwand und steuere mit den Pfeiltasten. Nach einem Absturz startet die Leertaste einen neuen Flug.

```python
%%p5 640 420
const ZELLE = 40;
const BREITE = 1600;
const SICHT = 1800;
const WASSER = 0;
const HIMMEL = [170, 210, 240];

let gleiter;
let ringe;
let tempo;
let punkte;
let abgestuerzt;
let anzeige;

function boden(x, z) {
  const grob = noise(x * 0.0015 + 100, z * 0.0015);
  const fein = noise(x * 0.006, z * 0.006);
  return (grob - 0.42) * 700 + fein * 60;
}

function setup() {
  createCanvas(640, 420, WEBGL);
  anzeige = createDiv("");
  anzeige.style("font", "15px sans-serif");
  anzeige.style("padding", "6px 4px");
  neuerFlug();
}

function neuerFlug() {
  gleiter = { x: 0, hoehe: 260, z: 0, neigung: 0 };
  ringe = [];
  tempo = 6;
  punkte = 0;
  abgestuerzt = false;
}

function landschaftsfarbe(h, entfernung) {
  let c;
  if (h <= WASSER) c = [40, 100, 170];
  else if (h < 20) c = [225, 205, 150];
  else if (h < 160) c = [70, 145, 60];
  else if (h < 240) c = [120, 110, 100];
  else c = [245, 245, 250];
  const dunst = constrain(entfernung / SICHT, 0, 1) ** 1.5;
  return color(...c.map((wert, k) => lerp(wert, HIMMEL[k], dunst)));
}

function landschaftZeichnen() {
  const zVorn = floor((gleiter.z - SICHT) / ZELLE) * ZELLE;
  const zHinten = gleiter.z + 300;
  const xLinks = floor((gleiter.x - BREITE / 2) / ZELLE) * ZELLE;
  noStroke();
  for (let z = zVorn; z < zHinten; z += ZELLE) {
    beginShape(TRIANGLE_STRIP);
    for (let x = xLinks; x <= xLinks + BREITE; x += ZELLE) {
      for (const zz of [z, z + ZELLE]) {
        const h = boden(x, zz);
        fill(landschaftsfarbe(h, gleiter.z - zz));
        vertex(x, -max(h, WASSER), zz);
      }
    }
    endShape();
  }
}

function gleiterZeichnen() {
  push();
  translate(gleiter.x, -gleiter.hoehe, gleiter.z);
  rotateZ(gleiter.neigung);
  fill(240, 90, 60);
  box(10, 8, 46);                 // Rumpf
  fill(250);
  box(90, 3, 18);                 // Flügel
  translate(0, -6, 20);
  fill(240, 90, 60);
  box(30, 3, 8);                  // Höhenleitwerk
  pop();
}

function ringeAktualisieren() {
  if (frameCount % 50 === 0) {
    const x = gleiter.x + random(-300, 300);
    const z = gleiter.z - SICHT * 0.9;
    const h = max(boden(x, z), WASSER) + random(80, 200);
    ringe.push({ x, z, h, getroffen: false });
  }
  for (const r of ringe) {
    if (!r.getroffen && abs(r.z - gleiter.z) < tempo) {
      if (dist(r.x, r.h, gleiter.x, gleiter.hoehe) < 40) {
        r.getroffen = true;
        punkte++;
        tempo += 0.3;
      }
    }
  }
  ringe = ringe.filter((r) => r.z < gleiter.z + 200);
}

function ringeZeichnen() {
  for (const r of ringe) {
    push();
    translate(r.x, -r.h, r.z);
    if (r.getroffen) {
      emissiveMaterial(80, 255, 120);
      fill(80, 255, 120);
    } else {
      emissiveMaterial(255, 200, 0);
      fill(255, 210, 40);
    }
    torus(45, 5);
    pop();
  }
}

function steuern() {
  let lenkung = 0;
  if (keyIsDown(LEFT_ARROW)) lenkung = -1;
  if (keyIsDown(RIGHT_ARROW)) lenkung = 1;
  if (keyIsDown(UP_ARROW)) gleiter.hoehe += 3;
  if (keyIsDown(DOWN_ARROW)) gleiter.hoehe -= 3;
  gleiter.hoehe = min(gleiter.hoehe, 500);
  gleiter.x += lenkung * 5;
  gleiter.neigung = lerp(gleiter.neigung, lenkung * 0.5, 0.1);
  gleiter.z -= tempo;
}

function draw() {
  background(...HIMMEL);

  if (!abgestuerzt) {
    steuern();
    ringeAktualisieren();
    if (gleiter.hoehe < max(boden(gleiter.x, gleiter.z), WASSER) + 4) {
      abgestuerzt = true;
    }
  }

  camera(gleiter.x, -gleiter.hoehe - 70, gleiter.z + 220,
         gleiter.x, -gleiter.hoehe - 20, gleiter.z - 400, 0, 1, 0);
  perspective(PI / 3, width / height, 5, 4000);
  ambientLight(110);
  directionalLight(255, 250, 230, -0.3, 1, -0.5);

  landschaftZeichnen();
  ringeZeichnen();
  gleiterZeichnen();

  if (frameCount % 5 === 0) {
    const zustand = abgestuerzt ? "<b>Abgestürzt!</b> Leertaste: neuer Flug" : "Pfeiltasten steuern";
    anzeige.html(`Ringe: ${punkte} &nbsp; Tempo: ${tempo.toFixed(1)} &nbsp; Höhe: ${round(gleiter.hoehe)} &nbsp; ${zustand}`);
  }
}

function keyPressed() {
  if (key === " " && abgestuerzt) neuerFlug();
  if ([LEFT_ARROW, RIGHT_ARROW, UP_ARROW, DOWN_ARROW].includes(keyCode) || key === " ") return false;
}
```

Zwei Kniffe stecken in dem Spiel. Erstens zeichnet `landschaftZeichnen` nur die Zellen in einem Rechteck vor dem Gleiter. Die Gitterlinien liegen dabei immer auf Vielfachen von `ZELLE` (das macht `floor(... / ZELLE) * ZELLE`), deshalb flackern die Berge beim Weiterfliegen nicht. Zweitens prüft ein Ring nur dann, ob er getroffen wurde, wenn der Gleiter gerade durch seine Ebene fliegt (`abs(r.z - gleiter.z) < tempo`). Dann reicht ein Abstand in zwei Dimensionen, nämlich seitlich und in der Höhe.

`perspective(PI / 3, width / height, 5, 4000)` legt den Blickwinkel fest und vor allem, wie weit die Kamera sieht: Alles, was weiter als 4000 entfernt ist, schneidet sie ab.

## Übung

1. Ergänze in Teil 1 einen siebten Körper: einen Schneemann aus drei übereinandergestapelten Kugeln mit einem Kegel als Nase.
2. Ändere in Teil 2 die Formel für die Höhe so, dass die Welle von links nach rechts läuft statt von der Mitte nach außen. Tipp: Ersetze `abstand` durch `i`.
3. Lass in Teil 3 das Punktlicht von selbst auf einer Kreisbahn um die mittlere Kugel kreisen, statt der Maus zu folgen.
4. Bonus: Gib dem Gleiter in Teil 6 Aufwind: Fliegt er über Fels oder Schnee (große Bodenhöhe), steigt er langsam von selbst. Über Wasser sinkt er leicht. Wird das Spiel dadurch leichter oder schwerer?

```python
%%p5 600 400
function setup() {
  createCanvas(600, 400, WEBGL);
}

function draw() {
  background(30);
  orbitControl();
  normalMaterial();
  box(100);
}
```
