# Quantum Sudoku WFC

Ein kleines Python/Flask-Projekt, das Sudokus im Browser verwaltet und sie mit einer
Wave-Function-Collapse-inspirierten Constraint-Propagation animiert löst.

## Features

- Sudoku im Browser eingeben
- Sudoku speichern und laden
- gespeicherte Sudokus löschen
- Beispiel-Sudoku laden
- animierter Solve-Prozess
- Zellen als Kandidatenmengen/Superpositionen
- niedrigste Entropie als nächster Kollaps
- Backtracking bei Widerspruch

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Dann öffnen:

```text
http://localhost:5000
```

## Projektstruktur

```text
quantum_sudoku_wfc/
├── app.py
├── solver.py
├── storage.py
├── requirements.txt
├── data/
│   └── sudokus.json
├── static/
│   ├── app.js
│   └── style.css
└── templates/
    └── index.html
```

## Algorithmus-Idee

Jede Zelle ist eine Menge möglicher Werte.

```python
{1, 2, 3, 4, 5, 6, 7, 8, 9}
```

Eine gegebene oder gelöste Zelle ist kollabiert:

```python
{5}
```

Der Solver macht wiederholt:

1. Kandidaten aus Zeile, Spalte und Block entfernen
2. Singles propagieren
3. Hidden Singles finden
4. Wenn nichts mehr geht: Zelle mit niedrigster Entropie wählen
5. Kandidat ausprobieren
6. Bei Widerspruch zurückspringen
