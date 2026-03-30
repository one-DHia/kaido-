#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════╗
║  KAIDO v3 — Langage français pour les maths      ║
║  Syntaxe complète + bibliothèques Python          ║
╚══════════════════════════════════════════════════╝

  soit x = 5
  fonction f(x) = x^2 + 1
  fonction g(x) faire
      retourner x * 2
  fin
  pour i allant de 1 a 10 faire
      afficher(i)
  fin
  tant que x > 0 faire
      soit x = x - 1
  fin
  si x > 5 faire
      afficher("grand")
  sinon
      afficher("petit")
  fin
  importer numpy comme np
  depuis math utiliser sqrt, pi
  soit liste = [1, 2, 3]
"""
import re, math, sys, importlib

# ══════════════════════════════════════════════════
# 1. LEXER
# ══════════════════════════════════════════════════
REGLES = [
    ('COMMENTAIRE', r'#[^\n]*'),
    ('TEXTE',       r'"[^"]*"|\'[^\']*\''),
    ('NOMBRE',      r'\d+\.\d+|\d+'),
    ('MOT_CLE',     r'\b(?:soit|afficher|fonction|pour|allant|de|faire|fin|si|'
                    r'sinon|retourner|vrai|faux|et|ou|non|tant|que|importer|'
                    r'comme|depuis|utiliser|casser|continuer)\b'),
    ('MOT_A',       r'\ba\b'),          # mot-clé "a" séparé pour éviter ambiguité
    ('IDENTIFIANT', r'[a-zA-Z_]\w*'),
    ('OPERATEUR',   r'==|!=|<=|>=|[=+\-*/^<>]'),
    ('PARENTHESE',  r'[()]'),
    ('CROCHET',     r'[\[\]]'),
    ('POINT',       r'\.'),
    ('VIRGULE',     r','),
    ('ESPACE',      r'[ \t\n]+'),
]

def lexer(code):
    regex = '|'.join(f'(?P<{n}>{r})' for n, r in REGLES)
    tokens = []
    for m in re.finditer(regex, code):
        t, v = m.lastgroup, m.group()
        if t in ('ESPACE', 'COMMENTAIRE'):
            continue
        if t == 'TEXTE':
            tokens.append(('TEXTE', v[1:-1]))
        elif v == 'vrai':
            tokens.append(('BOOLEEN', True))
        elif v == 'faux':
            tokens.append(('BOOLEEN', False))
        elif t == 'MOT_A':
            tokens.append(('MOT_CLE', 'a'))
        else:
            tokens.append((t, v))
    tokens.append(('FIN', ''))
    return tokens

# ══════════════════════════════════════════════════
# 2. NŒUDS AST
# ══════════════════════════════════════════════════
class NN:   # NoeudNombre
    def __init__(self, v): self.val = float(v)
class NT:   # NoeudTexte
    def __init__(self, v): self.val = v
class NB:   # NoeudBooleen
    def __init__(self, v): self.val = v
class NVar:
    def __init__(self, n): self.nom = n
class NListe:
    def __init__(self, els): self.elements = els
class NIndex:
    def __init__(self, obj, idx): self.objet, self.index = obj, idx
class NAssign:
    def __init__(self, nom, expr): self.nom, self.expr = nom, expr
class NOp:
    def __init__(self, g, op, d): self.gauche, self.op, self.droite = g, op, d
class NNeg:
    def __init__(self, e): self.expr = e
class NNon:
    def __init__(self, e): self.expr = e
class NAfficher:
    def __init__(self, e): self.expr = e
class NFonction:        # fonction f(x) = expr
    def __init__(self, nom, params, expr): self.nom, self.params, self.expr = nom, params, expr
class NFonctionBloc:    # fonction f(x) faire ... fin
    def __init__(self, nom, params, corps): self.nom, self.params, self.corps = nom, params, corps
class NAttr:            # obj.attr
    def __init__(self, obj, attr): self.objet, self.attribut = obj, attr
class NAppel:           # expr(args)
    def __init__(self, f, args): self.fonction_expr, self.args = f, args
class NBoucle:          # pour i allant de X a Y faire ... fin
    def __init__(self, var, debut, fin, corps): self.var, self.debut, self.fin, self.corps = var, debut, fin, corps
class NTantQue:         # tant que cond faire ... fin
    def __init__(self, cond, corps): self.condition, self.corps = cond, corps
class NSi:
    def __init__(self, cond, vrai, faux=None): self.condition, self.corps_vrai, self.corps_faux = cond, vrai, faux
class NRetourner:
    def __init__(self, e): self.expr = e
class NImport:          # importer numpy [comme np]
    def __init__(self, module, alias=None): self.module, self.alias = module, alias
class NDepuis:          # depuis math utiliser sqrt, pi
    def __init__(self, module, noms): self.module, self.noms = module, noms
class NCasser: pass
class NContinuer: pass

# ══════════════════════════════════════════════════
# 3. PARSER
# ══════════════════════════════════════════════════
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def actuel(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else ('FIN', '')

    def avancer(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def consommer(self, val=None, type_t=None):
        tok = self.actuel()
        if val and tok[1] != val:
            raise SyntaxError(f"KAIDO : attendu '{val}', trouvé '{tok[1]}'")
        if type_t and tok[0] != type_t:
            raise SyntaxError(f"KAIDO : attendu {type_t}, trouvé '{tok[1]}'")
        return self.avancer()

    def parser(self):
        ast = []
        while self.actuel()[0] != 'FIN':
            n = self.parser_instruction()
            if n is not None:
                ast.append(n)
        return ast

    def parser_bloc(self):
        blk = []
        while self.actuel()[0] != 'FIN' and self.actuel()[1] not in ('fin', 'sinon'):
            n = self.parser_instruction()
            if n is not None:
                blk.append(n)
        return blk

    def parser_instruction(self):
        v = self.actuel()[1]
        if v == 'soit':       return self.p_assignation()
        if v == 'afficher':   return self.p_afficher()
        if v == 'fonction':   return self.p_fonction()
        if v == 'pour':       return self.p_boucle_pour()
        if v == 'tant':       return self.p_tant_que()
        if v == 'si':         return self.p_si()
        if v == 'retourner':  self.avancer(); return NRetourner(self.parser_expression())
        if v == 'importer':   return self.p_importer()
        if v == 'depuis':     return self.p_depuis()
        if v == 'casser':     self.avancer(); return NCasser()
        if v == 'continuer':  self.avancer(); return NContinuer()
        return self.parser_expression()

    def p_assignation(self):
        self.consommer('soit')
        nom = self.consommer(type_t='IDENTIFIANT')[1]
        self.consommer('=')
        return NAssign(nom, self.parser_expression())

    def p_afficher(self):
        self.consommer('afficher')
        self.consommer('(')
        expr = self.parser_expression()
        self.consommer(')')
        return NAfficher(expr)

    def p_fonction(self):
        self.consommer('fonction')
        nom = self.consommer(type_t='IDENTIFIANT')[1]
        self.consommer('(')
        params = []
        while self.actuel()[1] != ')':
            params.append(self.consommer(type_t='IDENTIFIANT')[1])
            if self.actuel()[1] == ',': self.avancer()
        self.consommer(')')
        if self.actuel()[1] == '=':
            self.avancer()
            return NFonction(nom, params, self.parser_expression())
        elif self.actuel()[1] == 'faire':
            self.consommer('faire')
            corps = self.parser_bloc()
            self.consommer('fin')
            return NFonctionBloc(nom, params, corps)
        raise SyntaxError("KAIDO : attendu '=' ou 'faire' après fonction")

    def p_boucle_pour(self):
        self.consommer('pour')
        var = self.consommer(type_t='IDENTIFIANT')[1]
        self.consommer('allant')
        self.consommer('de')
        debut = self.parser_expression()
        self.consommer('a')
        fin = self.parser_expression()
        self.consommer('faire')
        corps = self.parser_bloc()
        self.consommer('fin')
        return NBoucle(var, debut, fin, corps)

    def p_tant_que(self):
        self.consommer('tant')
        self.consommer('que')
        cond = self.parser_expression()
        self.consommer('faire')
        corps = self.parser_bloc()
        self.consommer('fin')
        return NTantQue(cond, corps)

    def p_si(self):
        self.consommer('si')
        cond = self.parser_expression()
        self.consommer('faire')
        vrai = self.parser_bloc()
        faux = None
        if self.actuel()[1] == 'sinon':
            self.avancer()
            if self.actuel()[1] == 'si':
                faux = [self.p_si()]
            else:
                faux = self.parser_bloc()
                self.consommer('fin')
            return NSi(cond, vrai, faux)
        self.consommer('fin')
        return NSi(cond, vrai, faux)

    def p_importer(self):
        self.consommer('importer')
        parts = [self.consommer(type_t='IDENTIFIANT')[1]]
        while self.actuel()[1] == '.':
            self.avancer()
            parts.append(self.consommer(type_t='IDENTIFIANT')[1])
        module = '.'.join(parts)
        alias = None
        if self.actuel()[1] == 'comme':
            self.avancer()
            alias = self.consommer(type_t='IDENTIFIANT')[1]
        return NImport(module, alias)

    def p_depuis(self):
        self.consommer('depuis')
        parts = [self.consommer(type_t='IDENTIFIANT')[1]]
        while self.actuel()[1] == '.':
            self.avancer()
            parts.append(self.consommer(type_t='IDENTIFIANT')[1])
        module = '.'.join(parts)
        self.consommer('utiliser')
        noms = [self.consommer(type_t='IDENTIFIANT')[1]]
        while self.actuel()[1] == ',':
            self.avancer()
            noms.append(self.consommer(type_t='IDENTIFIANT')[1])
        return NDepuis(module, noms)

    # ── Expressions (priorité croissante) ──────────
    def parser_expression(self): return self.p_ou()

    def p_ou(self):
        n = self.p_et()
        while self.actuel()[1] == 'ou':
            self.avancer(); n = NOp(n, 'ou', self.p_et())
        return n

    def p_et(self):
        n = self.p_comp()
        while self.actuel()[1] == 'et':
            self.avancer(); n = NOp(n, 'et', self.p_comp())
        return n

    def p_comp(self):
        n = self.p_add()
        while self.actuel()[1] in ('==', '!=', '<', '>', '<=', '>='):
            op = self.avancer()[1]; n = NOp(n, op, self.p_add())
        return n

    def p_add(self):
        n = self.p_mul()
        while self.actuel()[1] in ('+', '-'):
            op = self.avancer()[1]; n = NOp(n, op, self.p_mul())
        return n

    def p_mul(self):
        n = self.p_pow()
        while self.actuel()[1] in ('*', '/'):
            op = self.avancer()[1]; n = NOp(n, op, self.p_pow())
        return n

    def p_pow(self):
        n = self.p_unaire()
        while self.actuel()[1] == '^':
            self.avancer(); n = NOp(n, '^', self.p_unaire())
        return n

    def p_unaire(self):
        if self.actuel()[1] == '-':
            self.avancer(); return NNeg(self.p_unaire())
        if self.actuel()[1] == 'non':
            self.avancer(); return NNon(self.p_unaire())
        return self.p_postfixe()

    def p_postfixe(self):
        n = self.p_primaire()
        while True:
            if self.actuel()[1] == '.':
                self.avancer()
                attr = self.consommer(type_t='IDENTIFIANT')[1]
                n = NAttr(n, attr)
            elif self.actuel()[1] == '(':
                self.avancer()
                args = []
                while self.actuel()[1] != ')':
                    args.append(self.parser_expression())
                    if self.actuel()[1] == ',': self.avancer()
                self.consommer(')')
                n = NAppel(n, args)
            elif self.actuel()[1] == '[':
                self.avancer()
                idx = self.parser_expression()
                self.consommer(']')
                n = NIndex(n, idx)
            else:
                break
        return n

    def p_primaire(self):
        tok = self.actuel()
        if tok[0] == 'NOMBRE':   self.avancer(); return NN(tok[1])
        if tok[0] == 'TEXTE':    self.avancer(); return NT(tok[1])
        if tok[0] == 'BOOLEEN':  self.avancer(); return NB(tok[1])
        if tok[0] == 'IDENTIFIANT': self.avancer(); return NVar(tok[1])
        if tok[1] == '[':
            self.avancer()
            els = []
            while self.actuel()[1] != ']':
                els.append(self.parser_expression())
                if self.actuel()[1] == ',': self.avancer()
            self.consommer(']')
            return NListe(els)
        if tok[1] == '(':
            self.avancer()
            e = self.parser_expression()
            self.consommer(')')
            return e
        raise SyntaxError(f"KAIDO : token inattendu '{tok[1]}'")

# ══════════════════════════════════════════════════
# 4. INTERPRÉTEUR
# ══════════════════════════════════════════════════
class _Ret:
    def __init__(self, v): self.val = v
class _Break: pass
class _Continue: pass

class InterpreteurKaido:
    def __init__(self):
        self.memoire    = {}
        self.fonctions  = {}
        self._init_natifs()

    def _init_natifs(self):
        m = math
        self.natifs = {
            # maths de base
            'racine':    lambda a: m.sqrt(a[0]),
            'abs':       lambda a: abs(a[0]),
            'exp':       lambda a: m.exp(a[0]),
            'log':       lambda a: m.log10(a[0]),
            'ln':        lambda a: m.log(a[0]),
            'sol':       lambda a: m.floor(a[0]),
            'plafond':   lambda a: m.ceil(a[0]),
            'arrondir':  lambda a: round(a[0]) if len(a)==1 else round(a[0], int(a[1])),
            # trigo (degrés)
            'sin':       lambda a: m.sin(m.radians(a[0])),
            'cos':       lambda a: m.cos(m.radians(a[0])),
            'tan':       lambda a: m.tan(m.radians(a[0])),
            'arcsin':    lambda a: m.degrees(m.asin(a[0])),
            'arccos':    lambda a: m.degrees(m.acos(a[0])),
            'arctan':    lambda a: m.degrees(m.atan(a[0])),
            # listes
            'max':       lambda a: max(a[0]) if len(a)==1 and hasattr(a[0],'__iter__') else max(a),
            'min':       lambda a: min(a[0]) if len(a)==1 and hasattr(a[0],'__iter__') else min(a),
            'somme':     lambda a: sum(a[0]) if len(a)==1 else sum(a),
            'longueur':  lambda a: len(a[0]),
            'ajouter':   lambda a: a[0].append(a[1]) or a[0],
            'supprimer': lambda a: a[0].pop(int(a[1])) if len(a)>1 else a[0].pop(),
            'inverser':  lambda a: list(reversed(a[0])),
            'trier':     lambda a: sorted(a[0]),
            # conversions
            'entier':    lambda a: int(a[0]),
            'decimal':   lambda a: float(a[0]),
            'texte':     lambda a: str(a[0]),
            # I/O
            'entree':    lambda a: input(a[0] if a else ''),
            'afficher':  lambda a: print(*a) or None,
        }
        # constantes pré-chargées
        self.memoire.update({'pi': m.pi, 'e': m.e, 'inf': m.inf,
                             'vrai': True, 'faux': False})

    # ── Exécution ──────────────────────────────────
    def executer(self, ast):
        for n in ast:
            if n is None: continue
            r = self.visiter(n, self.memoire)
            if isinstance(r, (_Ret, _Break, _Continue)): break

    def visiter(self, n, env):
        if isinstance(n, NN):       return n.val
        if isinstance(n, NT):       return n.val
        if isinstance(n, NB):       return n.val
        if isinstance(n, NNeg):     return -self.visiter(n.expr, env)
        if isinstance(n, NNon):     return not self.visiter(n.expr, env)
        if isinstance(n, NCasser):  return _Break()
        if isinstance(n, NContinuer): return _Continue()

        if isinstance(n, NVar):
            nm = n.nom
            if nm in env:           return env[nm]
            if nm in self.memoire:  return self.memoire[nm]
            if nm in self.fonctions:return self.fonctions[nm]
            if nm in self.natifs:   return self.natifs[nm]
            raise NameError(f"KAIDO : '{nm}' non défini")

        if isinstance(n, NListe):
            return [self.visiter(e, env) for e in n.elements]

        if isinstance(n, NIndex):
            obj = self.visiter(n.objet, env)
            idx = int(self.visiter(n.index, env))
            return obj[idx]

        if isinstance(n, NAssign):
            v = self.visiter(n.expr, env)
            env[n.nom] = v
            self.memoire[n.nom] = v
            return v

        if isinstance(n, NOp):
            g = self.visiter(n.gauche, env)
            d = self.visiter(n.droite, env)
            op = n.op
            if op == '+':  return g + d
            if op == '-':  return g - d
            if op == '*':  return g * d
            if op == '/':
                if d == 0: raise ZeroDivisionError("KAIDO : division par zéro !")
                return g / d
            if op == '^':  return g ** d
            if op == '==': return g == d
            if op == '!=': return g != d
            if op == '<':  return g < d
            if op == '>':  return g > d
            if op == '<=': return g <= d
            if op == '>=': return g >= d
            if op == 'et': return g and d
            if op == 'ou': return g or d

        if isinstance(n, NAfficher):
            v = self.visiter(n.expr, env)
            self._print(v)
            return v

        if isinstance(n, (NFonction, NFonctionBloc)):
            self.fonctions[n.nom] = n
            return None

        if isinstance(n, NAttr):
            obj = self.visiter(n.objet, env)
            return getattr(obj, n.attribut)

        if isinstance(n, NAppel):
            args = [self.visiter(a, env) for a in n.args]
            fe = n.fonction_expr

            # obj.methode(args)
            if isinstance(fe, NAttr):
                obj = self.visiter(fe.objet, env)
                return getattr(obj, fe.attribut)(*args)

            # nom(args)
            if isinstance(fe, NVar):
                nm = fe.nom
                if nm in self.natifs:           return self.natifs[nm](args)
                if nm in self.fonctions:        return self._call(self.fonctions[nm], args, env)
                # callable Python (depuis import)
                for scope in (env, self.memoire):
                    if nm in scope and callable(scope[nm]):
                        # auto-convert float→int pour les fonctions stdlib (ex: factorial)
                        args_conv = [int(a) if isinstance(a, float) and a == int(a) else a for a in args]
                        try:    return scope[nm](*args_conv)
                        except TypeError: return scope[nm](*args)
                raise NameError(f"KAIDO : '{nm}' n'est pas une fonction")

            # expression appelable générique
            fn = self.visiter(fe, env)
            if callable(fn): return fn(*args)
            raise TypeError(f"KAIDO : pas une fonction")

        if isinstance(n, NBoucle):
            debut = int(self.visiter(n.debut, env))
            fin   = int(self.visiter(n.fin,   env))
            for i in range(debut, fin + 1):
                env[n.var] = float(i); self.memoire[n.var] = float(i)
                for instr in n.corps:
                    r = self.visiter(instr, env)
                    if isinstance(r, _Ret):   return r
                    if isinstance(r, _Break): return None
                    if isinstance(r, _Continue): break

        if isinstance(n, NTantQue):
            while self.visiter(n.condition, env):
                for instr in n.corps:
                    r = self.visiter(instr, env)
                    if isinstance(r, _Ret):   return r
                    if isinstance(r, _Break): return None
                    if isinstance(r, _Continue): break

        if isinstance(n, NSi):
            corps = n.corps_vrai if self.visiter(n.condition, env) else (n.corps_faux or [])
            for instr in corps:
                r = self.visiter(instr, env)
                if isinstance(r, (_Ret, _Break, _Continue)): return r

        if isinstance(n, NRetourner):
            return _Ret(self.visiter(n.expr, env))

        if isinstance(n, NImport):
            try:
                mod = importlib.import_module(n.module)
                alias = n.alias or n.module.split('.')[-1]
                self.memoire[alias] = mod; env[alias] = mod
                print(f"  📦 '{n.module}' importé → '{alias}'")
            except ImportError:
                raise ImportError(f"KAIDO : impossible d'importer '{n.module}'")

        if isinstance(n, NDepuis):
            try:
                mod = importlib.import_module(n.module)
                for nm in n.noms:
                    v = getattr(mod, nm)
                    self.memoire[nm] = v; env[nm] = v
                print(f"  📦 Depuis '{n.module}' : {', '.join(n.noms)}")
            except (ImportError, AttributeError) as err:
                raise ImportError(f"KAIDO : {err}")

        return None

    def _call(self, fn, args, env):
        local = dict(self.memoire)
        for p, a in zip(fn.params, args): local[p] = a
        if isinstance(fn, NFonction):
            r = self.visiter(fn.expr, local)
            return r.val if isinstance(r, _Ret) else r
        for instr in fn.corps:
            r = self.visiter(instr, local)
            if isinstance(r, _Ret): return r.val
        return None

    def _print(self, v):
        if isinstance(v, float) and v == int(v): v = int(v)
        print(f"  ➜  {v}")

# ══════════════════════════════════════════════════
# 5. RUNNER — exécute du code KAIDO
# ══════════════════════════════════════════════════
def executer_code(code, moteur=None):
    if moteur is None: moteur = InterpreteurKaido()
    tokens = lexer(code)
    ast    = Parser(tokens).parser()
    moteur.executer(ast)
    return moteur

def executer_fichier(chemin):
    with open(chemin, encoding='utf-8') as f:
        code = f.read()
    print(f"\n  📄 Fichier : {chemin}\n")
    executer_code(code)

# ══════════════════════════════════════════════════
# 6. REPL — mode interactif
# ══════════════════════════════════════════════════
def repl():
    print()
    print("╔══════════════════════════════════════╗")
    print("║   KAIDO v3 — Mode Interactif         ║")
    print("║   Tapez 'quitter' pour sortir        ║")
    print("╚══════════════════════════════════════╝")
    moteur = InterpreteurKaido()
    while True:
        try:
            ligne = input("\nkaido› ").strip()
            if not ligne: continue
            if ligne.lower() in ('quitter', 'exit', 'quit'):
                print("Au revoir !"); break
            executer_code(ligne, moteur)
        except KeyboardInterrupt:
            print("\nAu revoir !"); break
        except Exception as ex:
            print(f"  ❌ {ex}")

# ══════════════════════════════════════════════════
# 7. PROGRAMME DE DÉMONSTRATION
# ══════════════════════════════════════════════════
DEMO = '''
# ── Variables ─────────────────────────────────────
soit x = 10
soit nom = "Kaido"
soit liste = [1, 4, 9, 16, 25]

# ── Fonctions ─────────────────────────────────────
fonction carre(n) = n ^ 2

fonction triangle(n) faire
    soit total = n * (n + 1) / 2
    retourner total
fin

# ── Affichages ────────────────────────────────────
afficher(carre(x))
afficher(triangle(10))
afficher(racine(144))
afficher(sin(30))
afficher(longueur(liste))

# ── Boucle pour ───────────────────────────────────
pour i allant de 1 a 5 faire
    afficher(carre(i))
fin

# ── Tant que ──────────────────────────────────────
soit n = 3
tant que n > 0 faire
    afficher(n)
    soit n = n - 1
fin

# ── Condition ─────────────────────────────────────
si x >= 10 et x < 100 faire
    afficher("x est dans [10, 100[")
sinon
    afficher("hors intervalle")
fin

# ── Bibliothèque Python ───────────────────────────
depuis math utiliser factorial, gcd
afficher(factorial(6))
afficher(gcd(48, 18))
'''

if __name__ == '__main__':
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if arg == '--repl':
            repl()
        else:
            executer_fichier(arg)
    else:
        # Démonstration par défaut
        print()
        print("╔══════════════════════════════════════╗")
        print("║   KAIDO v3 — Démonstration complète  ║")
        print("╚══════════════════════════════════════╝")
        print("\n── CODE ─────────────────────────────────")
        for ligne in DEMO.strip().split('\n'):
            if ligne.strip():
                print(f"  {ligne}")
        print("\n── SORTIE ───────────────────────────────")
        try:
            executer_code(DEMO)
        except Exception as ex:
            print(f"  ❌ {ex}")
        print("\n─────────────────────────────────────────")
        print("  Utilisations :")
        print("  python3 kaido_v3.py           → démo")
        print("  python3 kaido_v3.py --repl    → interactif")
        print("  python3 kaido_v3.py prog.kaido → exécuter fichier")
        print("─────────────────────────────────────────\n")
