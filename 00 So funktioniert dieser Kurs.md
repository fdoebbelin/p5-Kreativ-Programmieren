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

# 00 So funktioniert dieser Kurs

In diesem Kurs lernst du Programmieren, indem du Bilder, Animationen und kleine Spiele baust. Die Sprache ist **JavaScript**, das Werkzeug ist **p5.js**: eine Bibliothek, die das Zeichnen im Browser so einfach macht wie das Schreiben auf Papier. Jede Zeile Code hat ein sichtbares Ergebnis – du siehst sofort, was dein Programm tut.

## Lernziele

- Du weißt, wie eine Lektion aufgebaut ist und wie du ihre Beispiele ausführst.
- Du hast deinen ersten Sketch gestartet und verändert.
- Du weißt, wo Ausgaben und Fehlermeldungen erscheinen.

## Wie die Lektionen aufgebaut sind

Jede Lektion ist eine Markdown-Datei, die JupyterLab als Notebook öffnet. Sie besteht aus Textzellen zum Lesen und Codezellen zum Ausführen. Eine Codezelle führst du mit **Umschalt + Enter** aus.

Ganz oben in jeder Lektion steht eine Zelle, die die Zellmagie `%%p5` lädt. Führe sie immer zuerst aus:

```python
%load_ext p5magic
```

Danach zeigt jede Zelle, die mit `%%p5` beginnt, ihren JavaScript-Code als **Sketch** an – so heißen Programme in p5.js. Die beiden Zahlen hinter `%%p5` legen Breite und Höhe des Anzeigebereichs fest.

## Dein erster Sketch

Führe die nächste Zelle aus. Fahre danach mit der Maus über die graue Fläche.

```python
%%p5 400 300
function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(220);
  circle(mouseX, mouseY, 40);
}
```

Der Kreis folgt deiner Maus. Was hier genau passiert, lernst du in den nächsten Lektionen. Für den Moment genügt: `createCanvas` legt eine Leinwand an, `background` malt sie grau, `circle` zeichnet einen Kreis an der Mausposition.

## Ausgaben und Fehler

Mit `print()` schreibst du Text unter die Leinwand. Das hilft später, wenn du herausfinden willst, was dein Programm gerade denkt.

```python
%%p5 400 120
function setup() {
  createCanvas(400, 80);
  background(255, 220, 150);
  print("Hallo aus p5.js!");
  print("Die Leinwand ist", width, "Pixel breit.");
}
```

Fehler erscheinen an derselben Stelle in roter Schrift. Probier es aus: Schreibe in der Zelle oben `prnt` statt `print` und führe sie erneut aus. Die Meldung sagt dir, dass JavaScript `prnt` nicht kennt. Korrigiere den Tippfehler danach wieder.

> **Tastatur:** Sketches, die auf Tasten reagieren, bekommen deine Eingaben erst, wenn du einmal in die Leinwand geklickt hast.

## Übung

1. Ändere im ersten Sketch die Zahl `40` und beobachte, was passiert.
2. Ersetze `220` in `background(220)` durch `0` und dann durch `255`. Was bedeuten die Zahlen wohl?
3. Verschiebe `background(220);` aus `draw` nach `setup`. Fahre wieder mit der Maus – was ist anders?

```python
%%p5 400 300
// Hier ist Platz für deine Versuche.
function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(220);
  circle(mouseX, mouseY, 40);
}
```
