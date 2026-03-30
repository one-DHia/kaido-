#!/usr/bin/env python3
"""
KAIDO v4 — Langage français complet pour les mathématiques
Nouveautés : %, interpolation, afficher multiple, liste[i]=val,
récursion, dérivée, intégrale, matrices, essayer/attraper,
inclure, tracer, structs, appliquer/filtrer/reduire, séquences.
"""
import re, math, sys, importlib, functools, os

# ═══════════════════════════════════════════════════════════
# 1. LEXER
# ═══════════════════════════════════════════════════════════
REGLES = [
    ('COMMENTAIRE', r'#[^\n]*'),
    ('TEXTE',       r'"[^"]*"|\'[^\']*\''),
    ('NOMBRE',      r'\d+\.\d+|\d+'),
    ('MOT_CLE',     r'\b(?:soit|afficher|fonction|pour|allant|de|faire|fin|si|'
                    r'sinon|retourner|vrai|faux|et|ou|non|tant|que|importer|'
                    r'comme|depuis|utiliser|casser|continuer|type|essayer|attraper)\b'),
    ('MOT_A',       r'\ba\b'),
    ('IDENTIFIANT', r'[a-zA-Z_]\w*'),
    ('OPERATEUR',   r'==|!=|<=|>=|[=+\-*/^<>%]'),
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
        if t in ('ESPACE', 'COMMENTAIRE'): continue
        if t == 'TEXTE':    tokens.append(('TEXTE', v[1:-1]))
        elif v == 'vrai':   tokens.append(('BOOLEEN', True))
        elif v == 'faux':   tokens.append(('BOOLEEN', False))
        elif t == 'MOT_A':  tokens.append(('MOT_CLE', 'a'))
        else:               tokens.append((t, v))
    tokens.append(('FIN', ''))
    return tokens

# ═══════════════════════════════════════════════════════════
# 2. NŒUDS AST
# ═══════════════════════════════════════════════════════════
class NN:
    def __init__(self, v): self.val = float(v)
class NT:
    def __init__(self, v): self.val = v
class NB:
    def __init__(self, v): self.val = v
class NVar:
    def __init__(self, n): self.nom = n
class NListe:
    def __init__(self, els): self.elements = els
class NIndex:
    def __init__(self, obj, idx): self.objet, self.index = obj, idx
class NAssign:
    def __init__(self, nom, expr): self.nom, self.expr = nom, expr
class NAssignIndex:
    def __init__(self, obj, idx, expr): self.objet, self.index, self.expr = obj, idx, expr
class NAssignAttr:
    def __init__(self, obj, attr, expr): self.objet, self.attribut, self.expr = obj, attr, expr
class NOp:
    def __init__(self, g, op, d): self.gauche, self.op, self.droite = g, op, d
class NNeg:
    def __init__(self, e): self.expr = e
class NNon:
    def __init__(self, e): self.expr = e
class NAfficher:
    def __init__(self, exprs): self.exprs = exprs
class NFonction:
    def __init__(self, nom, params, expr): self.nom, self.params, self.expr = nom, params, expr
class NFonctionBloc:
    def __init__(self, nom, params, corps): self.nom, self.params, self.corps = nom, params, corps
class NAttr:
    def __init__(self, obj, attr): self.objet, self.attribut = obj, attr
class NAppel:
    def __init__(self, f, args): self.fonction_expr, self.args = f, args
class NBoucle:
    def __init__(self, var, debut, fin, corps): self.var, self.debut, self.fin, self.corps = var, debut, fin, corps
class NTantQue:
    def __init__(self, cond, corps): self.condition, self.corps = cond, corps
class NSi:
    def __init__(self, cond, vrai, faux=None): self.condition, self.corps_vrai, self.corps_faux = cond, vrai, faux
class NRetourner:
    def __init__(self, e): self.expr = e
class NImport:
    def __init__(self, module, alias=None): self.module, self.alias = module, alias
class NDepuis:
    def __init__(self, module, noms): self.module, self.noms = module, noms
class NType:
    def __init__(self, nom, champs): self.nom, self.champs = nom, champs
class NEssayer:
    def __init__(self, corps, attraper, var_err=None): self.corps, self.attraper, self.var_err = corps, attraper, var_err
class NCasser: pass
class NContinuer: pass

# ═══════════════════════════════════════════════════════════
# 3. PARSER
# ═══════════════════════════════════════════════════════════
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def actuel(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else ('FIN', '')

    def suivant(self):
        i = self.pos + 1
        return self.tokens[i] if i < len(self.tokens) else ('FIN', '')

    def avancer(self):
        tok = self.tokens[self.pos]; self.pos += 1; return tok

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
            if n is not None: ast.append(n)
        return ast

    def parser_bloc(self):
        blk = []
        stops = ('fin', 'sinon', 'attraper')
        while self.actuel()[0] != 'FIN' and self.actuel()[1] not in stops:
            n = self.parser_instruction()
            if n is not None: blk.append(n)
        return blk

    def parser_instruction(self):
        t, v = self.actuel()

        # Lookahead: ident[i] = val  ou  ident.attr = val
        if t == 'IDENTIFIANT':
            saved = self.pos
            expr = self.parser_postfixe()
            if self.actuel()[1] == '=' and self.suivant()[1] != '=':
                if isinstance(expr, NIndex):
                    self.avancer()
                    return NAssignIndex(expr.objet, expr.index, self.parser_expression())
                if isinstance(expr, NAttr):
                    self.avander = self.avancer()
                    self.avander = None
                    self.pos -= 1; self.avancer()
                    return NAssignAttr(expr.objet, expr.attribut, self.parser_expression())
            self.pos = saved

        if v == 'soit':      return self.p_assignation()
        if v == 'afficher':  return self.p_afficher()
        if v == 'fonction':  return self.p_fonction()
        if v == 'pour':      return self.p_boucle_pour()
        if v == 'tant':      return self.p_tant_que()
        if v == 'si':        return self.p_si()
        if v == 'retourner': self.avancer(); return NRetourner(self.parser_expression())
        if v == 'importer':  return self.p_importer()
        if v == 'depuis':    return self.p_depuis()
        if v == 'type':      return self.p_type()
        if v == 'essayer':   return self.p_essayer()
        if v == 'casser':    self.avancer(); return NCasser()
        if v == 'continuer': self.avancer(); return NContinuer()
        return self.parser_expression()

    def p_assignation(self):
        self.consommer('soit')
        nom = self.consommer(type_t='IDENTIFIANT')[1]
        self.consommer('=')
        return NAssign(nom, self.parser_expression())

    def p_afficher(self):
        self.consommer('afficher')
        self.consommer('(')
        exprs = [self.parser_expression()]
        while self.actuel()[1] == ',':
            self.avancer(); exprs.append(self.parser_expression())
        self.consommer(')')
        return NAfficher(exprs)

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
            self.avancer(); return NFonction(nom, params, self.parser_expression())
        elif self.actuel()[1] == 'faire':
            self.consommer('faire')
            corps = self.parser_bloc()
            self.consommer('fin')
            return NFonctionBloc(nom, params, corps)
        raise SyntaxError("KAIDO : attendu '=' ou 'faire' après fonction")

    def p_boucle_pour(self):
        self.consommer('pour')
        var = self.consommer(type_t='IDENTIFIANT')[1]
        self.consommer('allant'); self.consommer('de')
        debut = self.parser_expression()
        self.consommer('a')
        fin = self.parser_expression()
        self.consommer('faire')
        corps = self.parser_bloc()
        self.consommer('fin')
        return NBoucle(var, debut, fin, corps)

    def p_tant_que(self):
        self.consommer('tant'); self.consommer('que')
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
            self.avancer(); parts.append(self.consommer(type_t='IDENTIFIANT')[1])
        module = '.'.join(parts)
        alias = None
        if self.actuel()[1] == 'comme':
            self.avancer(); alias = self.consommer(type_t='IDENTIFIANT')[1]
        return NImport(module, alias)

    def p_depuis(self):
        self.consommer('depuis')
        parts = [self.consommer(type_t='IDENTIFIANT')[1]]
        while self.actuel()[1] == '.':
            self.avancer(); parts.append(self.consommer(type_t='IDENTIFIANT')[1])
        module = '.'.join(parts)
        self.consommer('utiliser')
        noms = [self.consommer(type_t='IDENTIFIANT')[1]]
        while self.actuel()[1] == ',':
            self.avancer(); noms.append(self.consommer(type_t='IDENTIFIANT')[1])
        return NDepuis(module, noms)

    def p_type(self):
        self.consommer('type')
        nom = self.consommer(type_t='IDENTIFIANT')[1]
        self.consommer('faire')
        champs = []
        while self.actuel()[1] not in ('fin', ''):
            if self.actuel()[0] == 'IDENTIFIANT':
                champs.append(self.avancer()[1])
            else:
                self.avancer()
        self.consommer('fin')
        return NType(nom, champs)

    def p_essayer(self):
        self.consommer('essayer')
        corps = self.parser_bloc()
        self.consommer('attraper')
        var_err = None
        if self.actuel()[0] == 'IDENTIFIANT':
            var_err = self.avancer()[1]
        attraper = self.parser_bloc()
        self.consommer('fin')
        return NEssayer(corps, attraper, var_err)

    # ── Expressions ──────────────────────────────────────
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
        while self.actuel()[1] in ('*', '/', '%'):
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
        return self.parser_postfixe()

    def parser_postfixe(self):
        n = self.p_primaire()
        while True:
            if self.actuel()[1] == '.' and self.suivant()[0] == 'IDENTIFIANT':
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
        if tok[0] == 'NOMBRE':     self.avancer(); return NN(tok[1])
        if tok[0] == 'TEXTE':      self.avancer(); return NT(tok[1])
        if tok[0] == 'BOOLEEN':    self.avancer(); return NB(tok[1])
        if tok[0] == 'IDENTIFIANT':self.avancer(); return NVar(tok[1])
        if tok[1] == '[':
            self.avancer()
            els = []
            while self.actuel()[1] != ']':
                els.append(self.parser_expression())
                if self.actuel()[1] == ',': self.avancer()
            self.consommer(']')
            return NListe(els)
        if tok[1] == '(':
            self.avancer(); e = self.parser_expression(); self.consommer(')'); return e
        raise SyntaxError(f"KAIDO : token inattendu '{tok[1]}'")

# ═══════════════════════════════════════════════════════════
# 4. OBJETS KAIDO (structs)
# ═══════════════════════════════════════════════════════════
class KaidoObjet:
    def __init__(self, type_nom, vals):
        self.__kaido_type__ = type_nom
        for k, v in vals.items(): setattr(self, k, v)
    def __repr__(self):
        ch = {k: v for k, v in self.__dict__.items() if not k.startswith('_')}
        return f"{self.__kaido_type__}({ch})"

# ═══════════════════════════════════════════════════════════
# 5. INTERPRÉTEUR
# ═══════════════════════════════════════════════════════════
class _Ret:
    def __init__(self, v): self.val = v
class _Break: pass
class _Continue: pass

class InterpreteurKaido:
    def __init__(self):
        self.memoire   = {}
        self.fonctions = {}
        self._init_natifs()

    def _init_natifs(self):
        m = math
        self.natifs = {
            'racine':    lambda a: m.sqrt(a[0]),
            'abs':       lambda a: abs(a[0]),
            'exp':       lambda a: m.exp(a[0]),
            'log':       lambda a: m.log10(a[0]),
            'ln':        lambda a: m.log(a[0]),
            'sol':       lambda a: m.floor(a[0]),
            'plafond':   lambda a: m.ceil(a[0]),
            'arrondir':  lambda a: round(a[0]) if len(a)==1 else round(a[0], int(a[1])),
            'sin':       lambda a: m.sin(m.radians(a[0])),
            'cos':       lambda a: m.cos(m.radians(a[0])),
            'tan':       lambda a: m.tan(m.radians(a[0])),
            'arcsin':    lambda a: m.degrees(m.asin(a[0])),
            'arccos':    lambda a: m.degrees(m.acos(a[0])),
            'arctan':    lambda a: m.degrees(m.atan(a[0])),
            'max':       lambda a: max(a[0]) if len(a)==1 and hasattr(a[0],'__iter__') else max(a),
            'min':       lambda a: min(a[0]) if len(a)==1 and hasattr(a[0],'__iter__') else min(a),
            'somme':     lambda a: sum(a[0]) if len(a)==1 else sum(a),
            'longueur':  lambda a: len(a[0]),
            'ajouter':   lambda a: a[0].append(a[1]) or a[0],
            'supprimer': lambda a: a[0].pop(int(a[1])) if len(a)>1 else a[0].pop(),
            'inverser':  lambda a: list(reversed(a[0])),
            'trier':     lambda a: sorted(a[0]),
            'sequence':  lambda a: list(range(int(a[0]), int(a[1])+1, int(a[2]) if len(a)>2 else 1)),
            'entier':    lambda a: int(a[0]),
            'decimal':   lambda a: float(a[0]),
            'texte':     lambda a: str(a[0]),
            'entree':    lambda a: input(a[0] if a else ''),
            'erreur':    lambda a: (_ for _ in ()).throw(RuntimeError(a[0] if a else 'erreur')),
        }
        # Fonctions d'ordre supérieur (traitées séparément car prennent des fonctions)
        self.ho = {'appliquer', 'filtrer', 'reduire', 'trier_par',
                   'tracer', 'derivee', 'integrale', 'inclure'}
        self.memoire.update({'pi': m.pi, 'e': m.e, 'inf': m.inf,
                             'vrai': True, 'faux': False})

    # ── Interpolation : "bonjour {nom}" ────────────────
    def _interpoler(self, texte, env):
        def evaluer(match):
            try:
                toks = lexer(match.group(1))
                noeud = Parser(toks).parser_expression()
                r = self.visiter(noeud, env)
                if isinstance(r, float) and r == int(r): r = int(r)
                return str(r)
            except Exception:
                return match.group(0)
        # inject parser_expression into Parser for single-expression parse
        p = Parser([]); p.tokens = []; p.pos = 0
        return re.sub(r'\{([^}]+)\}', evaluer, texte)

    # ── Fonctions d'ordre supérieur ────────────────────
    def _call_any(self, fn, args, env):
        if isinstance(fn, (NFonction, NFonctionBloc)):
            return self._call(fn, args, env)
        if callable(fn):
            return fn(*args)
        raise TypeError(f"KAIDO : pas une fonction")

    def _appel_ho(self, nm, arg_noeuds, env):
        if nm == 'inclure':
            chemin = self.visiter(arg_noeuds[0], env)
            if not os.path.isabs(chemin):
                chemin = os.path.join(os.getcwd(), chemin)
            with open(chemin, encoding='utf-8') as f: code = f.read()
            self.executer(Parser(lexer(code)).parser())
            return None

        if nm == 'derivee':
            fn = self.visiter(arg_noeuds[0], env)
            x  = self.visiter(arg_noeuds[1], env)
            h  = self.visiter(arg_noeuds[2], env) if len(arg_noeuds) > 2 else 1e-7
            return (self._call_any(fn, [x+h], env) - self._call_any(fn, [x-h], env)) / (2*h)

        if nm == 'integrale':
            fn = self.visiter(arg_noeuds[0], env)
            a  = self.visiter(arg_noeuds[1], env)
            b  = self.visiter(arg_noeuds[2], env)
            n  = int(self.visiter(arg_noeuds[3], env)) if len(arg_noeuds) > 3 else 1000
            h  = (b - a) / n
            s  = self._call_any(fn, [a], env) + self._call_any(fn, [b], env)
            s += sum(2 * self._call_any(fn, [a + i*h], env) for i in range(1, n))
            return s * h / 2

        if nm == 'appliquer':
            fn   = self.visiter(arg_noeuds[0], env)
            lst  = self.visiter(arg_noeuds[1], env)
            return [self._call_any(fn, [x], env) for x in lst]

        if nm == 'filtrer':
            fn   = self.visiter(arg_noeuds[0], env)
            lst  = self.visiter(arg_noeuds[1], env)
            return [x for x in lst if self._call_any(fn, [x], env)]

        if nm == 'reduire':
            fn   = self.visiter(arg_noeuds[0], env)
            lst  = self.visiter(arg_noeuds[1], env)
            return functools.reduce(lambda a, b: self._call_any(fn, [a, b], env), lst)

        if nm == 'trier_par':
            fn   = self.visiter(arg_noeuds[0], env)
            lst  = self.visiter(arg_noeuds[1], env)
            return sorted(lst, key=lambda x: self._call_any(fn, [x], env))

        if nm == 'tracer':
            self._tracer(arg_noeuds, env)
            return None

    def _tracer(self, arg_noeuds, env):
        try:
            import matplotlib.pyplot as plt
            import numpy as np
        except ImportError:
            print("  ❌ KAIDO : installe matplotlib → pip install matplotlib"); return

        # Collect functions until we hit a number
        fns, i = [], 0
        while i < len(arg_noeuds):
            val = self.visiter(arg_noeuds[i], env)
            if isinstance(val, (NFonction, NFonctionBloc, type(lambda:0))): fns.append(val); i += 1
            else: break

        debut = self.visiter(arg_noeuds[i], env)   if i < len(arg_noeuds) else -10
        fin   = self.visiter(arg_noeuds[i+1], env) if i+1 < len(arg_noeuds) else 10
        n     = int(self.visiter(arg_noeuds[i+2], env)) if i+2 < len(arg_noeuds) else 300

        xs = np.linspace(debut, fin, n)
        plt.figure(figsize=(10, 6))
        plt.style.use('dark_background') if hasattr(plt, 'style') else None
        couleurs = ['#00d4ff', '#ff6b6b', '#51cf66', '#ffd43b', '#cc5de8']
        for k, fn in enumerate(fns):
            ys = [self._call_any(fn, [float(x)], env) for x in xs]
            label = fn.nom if hasattr(fn, 'nom') else f"f{k+1}"
            plt.plot(xs, ys, color=couleurs[k % len(couleurs)], linewidth=2, label=label)
        plt.grid(True, alpha=0.3)
        plt.axhline(0, color='white', linewidth=0.5)
        plt.axvline(0, color='white', linewidth=0.5)
        plt.legend(fontsize=12)
        plt.title("KAIDO — Graphique", fontsize=14)
        plt.xlabel("x"); plt.ylabel("y")
        plt.tight_layout()
        plt.show()

    # ── Exécution principale ───────────────────────────
    def executer(self, ast):
        for n in ast:
            if n is None: continue
            r = self.visiter(n, self.memoire)
            if isinstance(r, (_Ret, _Break, _Continue)): break

    def visiter(self, n, env):
        # Primitives
        if isinstance(n, NN):       return n.val
        if isinstance(n, NT):       return self._interpoler(n.val, env)
        if isinstance(n, NB):       return n.val
        if isinstance(n, NNeg):     return -self.visiter(n.expr, env)
        if isinstance(n, NNon):     return not self.visiter(n.expr, env)
        if isinstance(n, NCasser):  return _Break()
        if isinstance(n, NContinuer): return _Continue()

        # Variable
        if isinstance(n, NVar):
            nm = n.nom
            for scope in (env, self.memoire, self.fonctions, self.natifs):
                if nm in scope: return scope[nm]
            raise NameError(f"KAIDO : '{nm}' non défini")

        # Liste et indexation
        if isinstance(n, NListe):
            return [self.visiter(e, env) for e in n.elements]

        if isinstance(n, NIndex):
            obj = self.visiter(n.objet, env)
            idx = int(self.visiter(n.index, env))
            return obj[idx]

        # Assignations
        if isinstance(n, NAssign):
            v = self.visiter(n.expr, env)
            env[n.nom] = v; self.memoire[n.nom] = v
            return v

        if isinstance(n, NAssignIndex):
            obj = self.visiter(n.objet, env)
            idx = int(self.visiter(n.index, env))
            val = self.visiter(n.expr, env)
            obj[idx] = val
            return val

        if isinstance(n, NAssignAttr):
            obj = self.visiter(n.objet, env)
            val = self.visiter(n.expr, env)
            setattr(obj, n.attribut, val)
            return val

        # Opération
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
            if op == '%':  return g % d
            if op == '^':  return g ** d
            if op == '==': return g == d
            if op == '!=': return g != d
            if op == '<':  return g < d
            if op == '>':  return g > d
            if op == '<=': return g <= d
            if op == '>=': return g >= d
            if op == 'et': return g and d
            if op == 'ou': return g or d

        # Afficher (multiple valeurs)
        if isinstance(n, NAfficher):
            vals = [self.visiter(e, env) for e in n.exprs]
            def fmt(v):
                if isinstance(v, float) and v == int(v): return str(int(v))
                return str(v)
            print("  ➜  " + "  ".join(fmt(v) for v in vals))
            return vals[0] if len(vals) == 1 else vals

        # Définition de fonctions
        if isinstance(n, (NFonction, NFonctionBloc)):
            self.fonctions[n.nom] = n
            return None

        # Accès attribut
        if isinstance(n, NAttr):
            return getattr(self.visiter(n.objet, env), n.attribut)

        # Appel de fonction
        if isinstance(n, NAppel):
            fe = n.fonction_expr

            # Méthode Python : obj.methode(args)
            if isinstance(fe, NAttr):
                obj  = self.visiter(fe.objet, env)
                meth = getattr(obj, fe.attribut)
                args = [self.visiter(a, env) for a in n.args]
                safe = [int(a) if isinstance(a, float) and a == int(a) else a for a in args]
                try:   return meth(*safe)
                except TypeError: return meth(*args)

            if isinstance(fe, NVar):
                nm = fe.nom

                # Fonctions d'ordre supérieur
                if nm in self.ho:
                    return self._appel_ho(nm, n.args, env)

                # Natifs simples
                if nm in self.natifs:
                    args = [self.visiter(a, env) for a in n.args]
                    return self.natifs[nm](args)

                # Fonctions KAIDO
                if nm in self.fonctions:
                    args = [self.visiter(a, env) for a in n.args]
                    return self._call(self.fonctions[nm], args, env)

                # Callable Python (depuis import / struct)
                for scope in (env, self.memoire):
                    if nm in scope and callable(scope[nm]):
                        args = [self.visiter(a, env) for a in n.args]
                        safe = [int(a) if isinstance(a, float) and a == int(a) else a for a in args]
                        try:   return scope[nm](*safe)
                        except TypeError: return scope[nm](*args)

                raise NameError(f"KAIDO : '{nm}' n'est pas une fonction")

            fn = self.visiter(fe, env)
            args = [self.visiter(a, env) for a in n.args]
            if callable(fn): return fn(*args)
            raise TypeError("KAIDO : pas une fonction")

        # Boucle pour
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

        # Tant que
        if isinstance(n, NTantQue):
            while self.visiter(n.condition, env):
                for instr in n.corps:
                    r = self.visiter(instr, env)
                    if isinstance(r, _Ret):   return r
                    if isinstance(r, _Break): return None
                    if isinstance(r, _Continue): break

        # Condition
        if isinstance(n, NSi):
            corps = n.corps_vrai if self.visiter(n.condition, env) else (n.corps_faux or [])
            for instr in corps:
                r = self.visiter(instr, env)
                if isinstance(r, (_Ret, _Break, _Continue)): return r

        # Retourner
        if isinstance(n, NRetourner):
            return _Ret(self.visiter(n.expr, env))

        # Importer
        if isinstance(n, NImport):
            try:
                mod   = importlib.import_module(n.module)
                alias = n.alias or n.module.split('.')[-1]
                self.memoire[alias] = mod; env[alias] = mod
                print(f"  📦 '{n.module}' importé → '{alias}'")
            except ImportError:
                raise ImportError(f"KAIDO : impossible d'importer '{n.module}'")

        # Depuis
        if isinstance(n, NDepuis):
            try:
                mod = importlib.import_module(n.module)
                for nm in n.noms:
                    v = getattr(mod, nm)
                    self.memoire[nm] = v; env[nm] = v
                print(f"  📦 Depuis '{n.module}' : {', '.join(n.noms)}")
            except (ImportError, AttributeError) as err:
                raise ImportError(f"KAIDO : {err}")

        # Type (struct)
        if isinstance(n, NType):
            champs = n.champs
            nom    = n.nom
            def constructeur(*args):
                vals = dict(zip(champs, args))
                return KaidoObjet(nom, vals)
            self.memoire[nom] = constructeur
            env[nom] = constructeur

        # Essayer / Attraper
        if isinstance(n, NEssayer):
            try:
                for instr in n.corps:
                    r = self.visiter(instr, env)
                    if isinstance(r, (_Ret, _Break, _Continue)): return r
            except Exception as err:
                if n.var_err:
                    env[n.var_err] = str(err)
                    self.memoire[n.var_err] = str(err)
                for instr in n.attraper:
                    r = self.visiter(instr, env)
                    if isinstance(r, (_Ret, _Break, _Continue)): return r

        return None

    def _call(self, fn, args, env):
        local = dict(self.memoire)
        local.update(dict(zip(fn.params, args)))
        if isinstance(fn, NFonction):
            r = self.visiter(fn.expr, local)
            return r.val if isinstance(r, _Ret) else r
        for instr in fn.corps:
            r = self.visiter(instr, local)
            if isinstance(r, _Ret): return r.val
        return None

# ═══════════════════════════════════════════════════════════
# 6. RUNNER + REPL
# ═══════════════════════════════════════════════════════════
def executer_code(code, moteur=None):
    if moteur is None: moteur = InterpreteurKaido()
    moteur.executer(Parser(lexer(code)).parser())
    return moteur

def executer_fichier(chemin):
    with open(chemin, encoding='utf-8') as f: code = f.read()
    print(f"\n  📄 Fichier : {chemin}\n")
    executer_code(code)

def repl():
    print()
    print("╔══════════════════════════════════════╗")
    print("║   KAIDO v4 — Mode Interactif         ║")
    print("║   'quitter' pour sortir              ║")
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

# ═══════════════════════════════════════════════════════════
# 7. DÉMONSTRATION
# ═══════════════════════════════════════════════════════════
DEMO = '''
# ── Variables et texte interpolé ──────────────────────────
soit x = 42
soit prenom = "Kaido"
afficher("Bonjour {prenom}, x vaut {x} et x^2 = {x^2}")

# ── Modulo ────────────────────────────────────────────────
afficher(x % 5)

# ── Fonctions récursives ──────────────────────────────────
fonction facto(n) faire
    si n <= 1 faire
        retourner 1
    sinon
        retourner n * facto(n - 1)
    fin
fin
afficher(facto(7))

# ── Dérivée numérique ─────────────────────────────────────
fonction f(x) = x^3 - 2*x
afficher(derivee(f, 2))

# ── Intégrale numérique ───────────────────────────────────
fonction g(x) = x^2
afficher(integrale(g, 0, 3))

# ── Listes et affectation ─────────────────────────────────
soit notes = [12, 15, 8, 19, 11]
notes[2] = 17
afficher(notes)
afficher(somme(notes) / longueur(notes))

# ── Afficher multiple ─────────────────────────────────────
afficher("Min :", min(notes), "Max :", max(notes))

# ── Fonctions d ordre superieur ──────────────────────────
fonction double(n) = n * 2
fonction pair(n) = n % 2 == 0
soit seq = sequence(1, 10)
afficher(appliquer(double, seq))
afficher(filtrer(pair, seq))
afficher(reduire(f, [1, 2, 3, 4]))

# ── Essayer / Attraper ────────────────────────────────────
essayer
    soit r = 10 / 0
attraper err
    afficher("Erreur attrapee : {err}")
fin

# ── Struct / Type ─────────────────────────────────────────
type Point faire
    x
    y
fin
soit p = Point(3, 4)
afficher("Point : ({p.x}, {p.y})")
soit dist = racine(p.x^2 + p.y^2)
afficher("Distance a l origine : {dist}")

# ── Bibliothèque Python ───────────────────────────────────
depuis math utiliser factorial, gcd, comb
afficher(factorial(10))
afficher(gcd(84, 36))
afficher(comb(10, 3))
'''

if __name__ == '__main__':
    if len(sys.argv) > 1:
        if sys.argv[1] == '--repl': repl()
        else: executer_fichier(sys.argv[1])
    else:
        print()
        print("╔══════════════════════════════════════════╗")
        print("║   KAIDO v4 — Démonstration complète      ║")
        print("╚══════════════════════════════════════════╝")
        print("\n── SORTIE ───────────────────────────────────")
        try:
            executer_code(DEMO)
        except Exception as ex:
            print(f"  ❌ {ex}")
        print()
        print("── COMMANDES ────────────────────────────────")
        print("  python3 kaido_v4.py              → démo")
        print("  python3 kaido_v4.py --repl       → interactif")
        print("  python3 kaido_v4.py prog.kaido   → exécuter")
        print("─────────────────────────────────────────────\n")
