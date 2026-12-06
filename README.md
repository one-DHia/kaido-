# KAIDO

> **A French-syntax programming language built in Python, designed for mathematics.**

**KAIDO** is an interpreted programming language whose entire syntax is written in French (`soit`, `fonction`, `pour`, `tant que`, `si`, `afficher`, `derivee`, `integrale`, `tracer`). Designed to be readable, expressive, and approachable for students and math enthusiasts, it supports functions, recursion, loops, custom structs, error handling, numerical calculus, plotting, and direct interoperability with Python libraries (`numpy`, `matplotlib`, `math`, etc.).

## Features

- **Natural French Syntax**: Variables (`soit`), conditionals (`si / sinon si / sinon / fin`), loops (`pour ... allant de ... a ... faire`, `tant que`), functions (`fonction`), structs (`type`), error handling (`essayer / attraper`), and file imports (`inclure`).
- **Built-in Math & Numerical Calculus**:
  - Standard functions: `racine`, `abs`, `exp`, `log`, `ln`, `sin`, `cos`, `tan`, `arcsin`, `arccos`, `arctan`, `sol`, `plafond`, `arrondir`, `min`, `max`, `somme`.
  - Constants: `pi`, `e`, `inf`, `vrai`, `faux`.
  - Numerical differentiation (`derivee(f, x, h)`), numerical integration (`integrale(f, a, b, n)`), and function plotting (`tracer(f, g, min, max)` via `matplotlib`).
- **Higher-Order Functions**: `appliquer` (map), `filtrer` (filter), `reduire` (reduce), and `trier_par`.
- **Full Python Interoperability**: Import any Python module or function directly inside KAIDO (`importer numpy comme np`, `depuis math utiliser factorial, gcd`).
- **Installable CLI & Package**: Packaged via `pyproject.toml` (`kaido_pkg`) exposing the `kaido` command.
- **VS Code Extension Included**: Syntax highlighting, language configuration, and snippets for `.kaido` files in `kaido-vscode/`.

## Quick Example

```kaido
fonction carre(x) = x^2

fonction factorielle(n) faire
    si n <= 1 faire
        retourner 1
    sinon
        retourner n * factorielle(n - 1)
    fin
fin

soit notes = [14, 8, 17, 12, 19]
afficher("Moyenne : {arrondir(somme(notes) / longueur(notes), 2)}")
afficher("5! = {factorielle(5)}")

# Numerical calculus
fonction f(x) = x^3 - 2*x + 1
afficher("f'(2) ≈ {derivee(f, 2)}")
afficher("∫₀³ x² dx ≈ {integrale(carre, 0, 3)}")

# Python interoperability
depuis math utiliser gcd
afficher("PGCD(48, 18) = {gcd(48, 18)}")
```

## Getting Started

### Prerequisites

- Python 3.8+
- *(Optional)* `matplotlib` and `numpy` for plotting (`tracer`)

### Option 1 — Run Directly

```bash
git clone https://github.com/one-DHia/kaido-.git
cd kaido-

# Run built-in demo
python3 kaido_v4.py

# Start interactive REPL
python3 kaido_v4.py --repl

# Execute a .kaido script
python3 kaido_v4.py my_program.kaido
```

### Option 2 — Install as a Package

```bash
pip install .
# With plotting & NumPy extras:
pip install ".[graphiques]"

# Run the CLI
kaido --repl
```

## Project Structure

```text
kaido-/
├── pyproject.toml               # Package metadata & `kaido` CLI entry point
├── kaido_pkg/                   # Installable Python package (__main__.py, interpreteur.py)
├── kaido_v4.py                  # Latest standalone interpreter (v4)
├── kaido_v3.py / kaido_v2.py    # Earlier interpreter iterations
├── kaido_lexer.py               # Initial lexer (archive)
├── kaido_parser.py              # Initial parser (archive)
├── kaido_interpreteur.py        # Initial interpreter (archive)
└── kaido-vscode/                # VS Code extension (TextMate grammar & snippets for .kaido)
```

## Roadmap

- [x] VS Code syntax highlighting & snippets (`kaido-vscode/`)
- [ ] Transpiler to Python (`.kaido` → `.py`)
- [ ] Module system (`module MonModule faire ... fin`)
- [ ] Symbolic differentiation
- [ ] Step-by-step debugger

## Author & License

Created by **Dhiano** ([one-DHia](https://github.com/one-DHia)). Licensed under the **MIT** License.
