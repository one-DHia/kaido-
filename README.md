# KAIDO 🇫🇷

> **Un langage de programmation en français, conçu pour les mathématiques.**

```
╔══════════════════════════════════════════╗
║   KAIDO v4 — Langage français pour les   ║
║              mathématiques               ║
╚══════════════════════════════════════════╝
```

---

## 📖 Présentation

**KAIDO** est un langage de programmation interprété, écrit en Python, dont toute la syntaxe est en **français**. Il est conçu pour être simple, lisible, et puissant pour faire des mathématiques : fonctions, boucles, calcul numérique, graphiques, et bien plus.

Il peut également utiliser toutes les **bibliothèques Python** (`numpy`, `math`, `matplotlib`, etc.) directement depuis le code KAIDO.

---

## 🚀 Lancement

```bash
# Démonstration
python3 kaido_v4.py

# Mode interactif (REPL)
python3 kaido_v4.py --repl

# Exécuter un fichier .kaido
python3 kaido_v4.py mon_programme.kaido
```

---

## 📚 Syntaxe complète

### Variables

```kaido
soit x = 5
soit nom = "Kaido"
soit liste = [1, 2, 3, 4, 5]
soit matrice = [[1, 2], [3, 4]]
```

### Affichage

```kaido
afficher(x)
afficher("Bonjour {nom}, x vaut {x}")   # interpolation
afficher("Min :", min(liste), "Max :", max(liste))   # valeurs multiples
```

### Opérations mathématiques

```kaido
soit a = 10 + 3      # addition
soit b = 10 - 3      # soustraction
soit c = 10 * 3      # multiplication
soit d = 10 / 3      # division
soit e = 10 ^ 2      # puissance
soit f = 10 % 3      # modulo
```

### Fonctions — simple

```kaido
fonction carre(x) = x^2
fonction hypotenuse(a, b) = racine(a^2 + b^2)

afficher(carre(5))
afficher(hypotenuse(3, 4))
```

### Fonctions — multi-lignes

```kaido
fonction factorielle(n) faire
    si n <= 1 faire
        retourner 1
    sinon
        retourner n * factorielle(n - 1)
    fin
fin

afficher(factorielle(7))
```

### Boucle `pour`

```kaido
pour i allant de 1 a 10 faire
    afficher(i)
fin
```

### Boucle `tant que`

```kaido
soit n = 10
tant que n > 0 faire
    afficher(n)
    soit n = n - 1
fin
```

### Conditions

```kaido
si x > 0 faire
    afficher("positif")
sinon si x < 0 faire
    afficher("négatif")
sinon
    afficher("zero")
fin
```

### Opérateurs logiques

```kaido
si x > 0 et x < 100 faire
    afficher("dans l intervalle")
fin

si x == 0 ou x == 1 faire
    afficher("binaire")
fin

si non (x > 10) faire
    afficher("x est petit")
fin
```

### Listes

```kaido
soit notes = [12, 15, 8, 19]
afficher(notes[0])          # accès par index
notes[2] = 17               # modification
ajouter(notes, 20)          # ajouter un élément
supprimer(notes, 0)         # supprimer à l'index 0
afficher(longueur(notes))   # taille
afficher(somme(notes))      # somme
afficher(trier(notes))      # tri
afficher(inverser(notes))   # inverser
```

### Séquences

```kaido
soit pairs = sequence(0, 20, 2)    # [0, 2, 4, ..., 20]
soit entiers = sequence(1, 10)     # [1, 2, ..., 10]
```

### Structs (types personnalisés)

```kaido
type Point faire
    x
    y
fin

soit p = Point(3, 4)
afficher("Coordonnées : ({p.x}, {p.y})")
soit p.x = 10
afficher(racine(p.x^2 + p.y^2))
```

### Gestion d'erreurs

```kaido
essayer
    soit r = 10 / 0
attraper erreur
    afficher("Erreur : {erreur}")
fin
```

### Inclure un fichier

```kaido
inclure("mes_fonctions.kaido")
```

---

## 🔢 Fonctions mathématiques natives

| Fonction | Description | Exemple |
|---|---|---|
| `racine(x)` | Racine carrée | `racine(16)` → `4` |
| `abs(x)` | Valeur absolue | `abs(-5)` → `5` |
| `exp(x)` | Exponentielle eˣ | `exp(1)` → `2.718...` |
| `log(x)` | Logarithme base 10 | `log(100)` → `2` |
| `ln(x)` | Logarithme naturel | `ln(e)` → `1` |
| `sin(x)` | Sinus (degrés) | `sin(30)` → `0.5` |
| `cos(x)` | Cosinus (degrés) | `cos(60)` → `0.5` |
| `tan(x)` | Tangente (degrés) | `tan(45)` → `1` |
| `arcsin(x)` | Arcsinus → degrés | |
| `arccos(x)` | Arccosinus → degrés | |
| `arctan(x)` | Arctangente → degrés | |
| `sol(x)` | Plancher ⌊x⌋ | `sol(3.7)` → `3` |
| `plafond(x)` | Plafond ⌈x⌉ | `plafond(3.2)` → `4` |
| `arrondir(x, n)` | Arrondi à n décimales | `arrondir(3.14159, 2)` → `3.14` |
| `max(liste)` | Maximum | |
| `min(liste)` | Minimum | |
| `somme(liste)` | Somme | |

### Constantes

| Constante | Valeur |
|---|---|
| `pi` | 3.14159... |
| `e` | 2.71828... |
| `inf` | ∞ |
| `vrai` | True |
| `faux` | False |

---

## 📐 Calcul numérique avancé

### Dérivée numérique

```kaido
fonction f(x) = x^3 - 2*x + 1
afficher(derivee(f, 2))         # f'(2) ≈ 10.0
afficher(derivee(f, 2, 0.001))  # avec pas h = 0.001
```

### Intégrale numérique

```kaido
fonction g(x) = x^2
afficher(integrale(g, 0, 3))          # ∫₀³ x² dx ≈ 9.0
afficher(integrale(g, 0, 3, 10000))   # avec 10000 subdivisions
```

### Tracer un graphique

> Nécessite `pip install matplotlib`

```kaido
fonction f(x) = sin(x)
fonction g(x) = cos(x)
tracer(f, g, -180, 180)      # trace f et g de -180 à 180
tracer(f, 0, 360, 500)       # 500 points
```

---

## 🔧 Fonctions d'ordre supérieur

```kaido
fonction double(n) = n * 2
fonction pair(n) = n % 2 == 0
fonction addition(a, b) = a + b

soit nums = sequence(1, 10)

afficher(appliquer(double, nums))     # map  → [2, 4, 6, 8, 10, ...]
afficher(filtrer(pair, nums))         # filter → [2, 4, 6, 8, 10]
afficher(reduire(addition, nums))     # reduce → 55
afficher(trier_par(double, nums))     # tri par critère
```

---

## 📦 Bibliothèques Python

```kaido
# Importer un module complet
importer numpy comme np
importer matplotlib.pyplot comme plt

# Importer des fonctions spécifiques
depuis math utiliser factorial, gcd, comb
depuis random utiliser randint, shuffle

afficher(factorial(10))
afficher(gcd(48, 18))
afficher(randint(1, 100))
```

---

## 💡 Exemple complet

```kaido
# Programme : Analyse d'une liste de notes

soit notes = [14, 8, 17, 12, 19, 6, 15]

afficher("=== ANALYSE DES NOTES ===")
afficher("Notes : {notes}")
afficher("Nombre : {longueur(notes)}")
afficher("Moyenne : {arrondir(somme(notes) / longueur(notes), 2)}")
afficher("Min : {min(notes)}  Max : {max(notes)}")

# Classement
soit classement = trier(notes)
afficher("Classement : {inverser(classement)}")

# Mentions
fonction mention(n) faire
    si n >= 16 faire retourner "Très bien" fin
    si n >= 14 faire retourner "Bien" fin
    si n >= 12 faire retourner "Assez bien" fin
    retourner "Insuffisant"
fin

pour i allant de 0 a longueur(notes) - 1 faire
    afficher("{notes[i]} → {mention(notes[i])}")
fin
```

---

## 📁 Structure du projet

```
kaido/
├── kaido_v4.py       ← Fichier principal (utilise celui-là !)
├── kaido_v3.py       ← Version précédente
├── kaido_v2.py       ← Version précédente
├── kaido_lexer.py    ← Lexer initial (archive)
├── kaido_parser.py   ← Parser initial (archive)
├── kaido_interpreteur.py ← Interpréteur initial (archive)
└── README.md         ← Ce fichier
```

> ✅ **Utilise uniquement `kaido_v4.py`** pour tous tes programmes.

---

## 🗺️ Feuille de route (prochaines versions)

- [ ] Coloration syntaxique VSCode pour `.kaido`
- [ ] Compilateur vers Python (génère du `.py`)
- [ ] Système de modules (`module MonModule faire ... fin`)
- [ ] Calcul symbolique (dérivée exacte)
- [ ] Débogueur pas-à-pas
- [ ] Site de documentation officiel

---

## 👤 Auteur

**KAIDO** — Créé par Dhiano  
Un langage fait maison, en français, pour les maths. 🇫🇷

---

*"Programmer en français, penser en mathématiques."*
