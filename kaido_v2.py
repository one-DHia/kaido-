import re
import math

# ============================================================
#  ██╗  ██╗ █████╗ ██╗██████╗  ██████╗ 
#  ██║ ██╔╝██╔══██╗██║██╔══██╗██╔═══██╗
#  █████╔╝ ███████║██║██║  ██║██║   ██║
#  ██╔═██╗ ██╔══██║██║██║  ██║██║   ██║
#  ██║  ██╗██║  ██║██║██████╔╝╚██████╔╝
#  ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝╚═════╝  ╚═════╝ 
#  Langage de programmation français pour les mathématiques
#  Version 2.0
# ============================================================


# ==========================================
# 1. LE LEXER — Découpe le code en mots
# ==========================================
REGLES = [
    ('NOMBRE',      r'\d+(\.\d*)?'),
    ('MOT_CLE',     r'\b(soit|afficher|fonction|pour|allant|de|a|faire|fin|si|sinon|retourner|vrai|faux)\b'),
    ('IDENTIFIANT', r'[a-zA-Z_]\w*'),
    ('OPERATEUR',   r'(==|!=|<=|>=|[=+\-*/^<>])'),
    ('PARENTHESE',  r'[()]'),
    ('VIRGULE',     r','),
    ('ESPACE',      r'[ \t\n]+'),
]

def lexer(code):
    regex = '|'.join(f'(?P<{n}>{r})' for n, r in REGLES)
    tokens = []
    for match in re.finditer(regex, code):
        type_t = match.lastgroup
        val = match.group()
        if type_t == 'ESPACE':
            continue
        # Les booléens
        if val == 'vrai':
            tokens.append(('BOOLEEN', True))
        elif val == 'faux':
            tokens.append(('BOOLEEN', False))
        else:
            tokens.append((type_t, val))
    tokens.append(('FIN', ''))
    return tokens


# ==========================================
# 2. LES NŒUDS DE L'AST
# ==========================================
class NoeudNombre:
    def __init__(self, val): self.val = float(val)

class NoeudBooleen:
    def __init__(self, val): self.val = val

class NoeudVar:
    def __init__(self, nom): self.nom = nom

class NoeudAssignation:
    def __init__(self, nom, expr): self.nom, self.expr = nom, expr

class NoeudOperation:
    def __init__(self, g, op, d): self.gauche, self.op, self.droite = g, op, d

class NoeudAfficher:
    def __init__(self, expr): self.expr = expr

class NoeudFonction:
    """Définition : fonction f(x) = x^2 + 1"""
    def __init__(self, nom, params, expr):
        self.nom = nom
        self.params = params   # liste de noms de paramètres
        self.expr = expr

class NoeudAppelFonction:
    """Appel : f(3)"""
    def __init__(self, nom, args):
        self.nom = nom
        self.args = args       # liste d'expressions

class NoeudBoucle:
    """Pour i allant de 1 a 10 faire ... fin"""
    def __init__(self, var, debut, fin, corps):
        self.var = var
        self.debut = debut
        self.fin = fin
        self.corps = corps

class NoeudSi:
    """si condition faire ... sinon ... fin"""
    def __init__(self, condition, corps_vrai, corps_faux=None):
        self.condition = condition
        self.corps_vrai = corps_vrai
        self.corps_faux = corps_faux

class NoeudRetourner:
    def __init__(self, expr): self.expr = expr


# ==========================================
# 3. LE PARSER — Construit l'arbre de sens
# ==========================================
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def actuel(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else ('FIN', '')

    def avancer(self):
        self.pos += 1

    def consommer(self, valeur_attendue=None, type_attendu=None):
        tok = self.actuel()
        if valeur_attendue and tok[1] != valeur_attendue:
            raise SyntaxError(f"KAIDO ERREUR : attendu '{valeur_attendue}', trouvé '{tok[1]}'")
        if type_attendu and tok[0] != type_attendu:
            raise SyntaxError(f"KAIDO ERREUR : attendu un {type_attendu}, trouvé '{tok[1]}'")
        self.avancer()
        return tok

    def parser(self):
        ast = []
        while self.actuel()[0] != 'FIN':
            ast.append(self.parser_instruction())
        return ast

    def parser_instruction(self):
        tok = self.actuel()

        if tok[1] == 'soit':
            return self.parser_assignation()
        elif tok[1] == 'afficher':
            return self.parser_afficher()
        elif tok[1] == 'fonction':
            return self.parser_definition_fonction()
        elif tok[1] == 'pour':
            return self.parser_boucle()
        elif tok[1] == 'si':
            return self.parser_si()
        elif tok[1] == 'retourner':
            return self.parser_retourner()
        else:
            self.avancer()
            return None

    def parser_assignation(self):
        self.consommer('soit')
        nom = self.consommer(type_attendu='IDENTIFIANT')[1]
        self.consommer('=')
        return NoeudAssignation(nom, self.parser_expression())

    def parser_afficher(self):
        self.consommer('afficher')
        self.consommer('(')
        expr = self.parser_expression()
        self.consommer(')')
        return NoeudAfficher(expr)

    def parser_definition_fonction(self):
        self.consommer('fonction')
        nom = self.consommer(type_attendu='IDENTIFIANT')[1]
        self.consommer('(')
        params = []
        while self.actuel()[1] != ')':
            params.append(self.consommer(type_attendu='IDENTIFIANT')[1])
            if self.actuel()[1] == ',':
                self.avancer()
        self.consommer(')')
        self.consommer('=')
        expr = self.parser_expression()
        return NoeudFonction(nom, params, expr)

    def parser_boucle(self):
        self.consommer('pour')
        var = self.consommer(type_attendu='IDENTIFIANT')[1]
        self.consommer('allant')
        self.consommer('de')
        debut = self.parser_expression()
        self.consommer('a')
        fin_expr = self.parser_expression()
        self.consommer('faire')
        corps = []
        while self.actuel()[1] not in ['fin', '']:
            instr = self.parser_instruction()
            if instr: corps.append(instr)
        self.consommer('fin')
        return NoeudBoucle(var, debut, fin_expr, corps)

    def parser_si(self):
        self.consommer('si')
        condition = self.parser_expression()
        self.consommer('faire')
        corps_vrai = []
        while self.actuel()[1] not in ['sinon', 'fin', '']:
            instr = self.parser_instruction()
            if instr: corps_vrai.append(instr)
        corps_faux = []
        if self.actuel()[1] == 'sinon':
            self.avancer()
            while self.actuel()[1] not in ['fin', '']:
                instr = self.parser_instruction()
                if instr: corps_faux.append(instr)
        self.consommer('fin')
        return NoeudSi(condition, corps_vrai, corps_faux if corps_faux else None)

    def parser_retourner(self):
        self.consommer('retourner')
        return NoeudRetourner(self.parser_expression())

    # --- Priorité des opérations (PEMDAS) ---
    def parser_expression(self):
        noeud = self.parser_comparaison()
        return noeud

    def parser_comparaison(self):
        noeud = self.parser_addition()
        while self.actuel()[1] in ['==', '!=', '<', '>', '<=', '>=']:
            op = self.actuel()[1]
            self.avancer()
            noeud = NoeudOperation(noeud, op, self.parser_addition())
        return noeud

    def parser_addition(self):
        noeud = self.parser_multiplication()
        while self.actuel()[1] in ['+', '-']:
            op = self.actuel()[1]
            self.avancer()
            noeud = NoeudOperation(noeud, op, self.parser_multiplication())
        return noeud

    def parser_multiplication(self):
        noeud = self.parser_puissance()
        while self.actuel()[1] in ['*', '/']:
            op = self.actuel()[1]
            self.avancer()
            noeud = NoeudOperation(noeud, op, self.parser_puissance())
        return noeud

    def parser_puissance(self):
        noeud = self.parser_facteur()
        while self.actuel()[1] == '^':
            self.avancer()
            noeud = NoeudOperation(noeud, '^', self.parser_facteur())
        return noeud

    def parser_facteur(self):
        tok = self.actuel()

        if tok[0] == 'NOMBRE':
            self.avancer()
            return NoeudNombre(tok[1])

        elif tok[0] == 'BOOLEEN':
            self.avancer()
            return NoeudBooleen(tok[1])

        elif tok[0] == 'IDENTIFIANT':
            self.avancer()
            if self.actuel()[1] == '(':  # Appel de fonction
                self.avancer()           # Passe '('
                args = []
                while self.actuel()[1] != ')':
                    args.append(self.parser_expression())
                    if self.actuel()[1] == ',':
                        self.avancer()
                self.avancer()           # Passe ')'
                return NoeudAppelFonction(tok[1], args)
            return NoeudVar(tok[1])

        elif tok[1] == '(':
            self.avancer()
            expr = self.parser_expression()
            self.consommer(')')
            return expr

        else:
            raise SyntaxError(f"KAIDO ERREUR : token inattendu '{tok[1]}'")


# ==========================================
# 4. L'INTERPRÉTEUR — Exécute le programme
# ==========================================
class InterpreteurKaido:
    def __init__(self):
        self.memoire = {}        # Variables globales
        self.fonctions = {}      # Fonctions définies
        self._init_maths()

    def _init_maths(self):
        """Fonctions mathématiques natives du langage"""
        self.fonctions_natives = {
            'racine':  lambda args: math.sqrt(args[0]),
            'abs':     lambda args: abs(args[0]),
            'sin':     lambda args: math.sin(math.radians(args[0])),
            'cos':     lambda args: math.cos(math.radians(args[0])),
            'tan':     lambda args: math.tan(math.radians(args[0])),
            'log':     lambda args: math.log10(args[0]),
            'ln':      lambda args: math.log(args[0]),
            'arrondir':lambda args: round(args[0]),
            'pi':      lambda args: math.pi,
            'e':       lambda args: math.e,
        }

    def executer(self, ast):
        for noeud in ast:
            if noeud:
                resultat = self.visiter(noeud, self.memoire)
                if isinstance(resultat, _Retour):
                    break

    def visiter(self, noeud, memoire_locale):
        # --- Nombre brut ---
        if isinstance(noeud, NoeudNombre):
            return noeud.val

        # --- Booléen brut ---
        elif isinstance(noeud, NoeudBooleen):
            return noeud.val

        # --- Variable : cherche dans la mémoire locale puis globale ---
        elif isinstance(noeud, NoeudVar):
            if noeud.nom in memoire_locale:
                return memoire_locale[noeud.nom]
            elif noeud.nom in self.memoire:
                return self.memoire[noeud.nom]
            raise NameError(f"KAIDO ERREUR : variable '{noeud.nom}' inconnue")

        # --- Assignation : soit x = ... ---
        elif isinstance(noeud, NoeudAssignation):
            val = self.visiter(noeud.expr, memoire_locale)
            memoire_locale[noeud.nom] = val
            self.memoire[noeud.nom] = val
            return val

        # --- Opération : +, -, *, /, ^, ==, < ... ---
        elif isinstance(noeud, NoeudOperation):
            g = self.visiter(noeud.gauche, memoire_locale)
            d = self.visiter(noeud.droite, memoire_locale)
            op = noeud.op
            if op == '+':  return g + d
            if op == '-':  return g - d
            if op == '*':  return g * d
            if op == '/':
                if d == 0: raise ZeroDivisionError("KAIDO ERREUR : division par zéro !")
                return g / d
            if op == '^':  return g ** d
            if op == '==': return g == d
            if op == '!=': return g != d
            if op == '<':  return g < d
            if op == '>':  return g > d
            if op == '<=': return g <= d
            if op == '>=': return g >= d

        # --- Afficher ---
        elif isinstance(noeud, NoeudAfficher):
            val = self.visiter(noeud.expr, memoire_locale)
            # Affichage propre
            if isinstance(val, float) and val == int(val):
                val = int(val)
            print(f"  ➜  {val}")
            return val

        # --- Définition de fonction ---
        elif isinstance(noeud, NoeudFonction):
            self.fonctions[noeud.nom] = noeud
            return None

        # --- Appel de fonction ---
        elif isinstance(noeud, NoeudAppelFonction):
            # Fonctions natives (racine, sin, cos...)
            if noeud.nom in self.fonctions_natives:
                args = [self.visiter(a, memoire_locale) for a in noeud.args]
                return self.fonctions_natives[noeud.nom](args)

            if noeud.nom not in self.fonctions:
                raise NameError(f"KAIDO ERREUR : fonction '{noeud.nom}' non définie")

            func = self.fonctions[noeud.nom]
            args = [self.visiter(a, memoire_locale) for a in noeud.args]

            # Crée un espace mémoire local pour la fonction
            env_local = dict(zip(func.params, args))
            return self.visiter(func.expr, env_local)

        # --- Boucle : pour i allant de 1 a 10 faire ... fin ---
        elif isinstance(noeud, NoeudBoucle):
            debut = int(self.visiter(noeud.debut, memoire_locale))
            fin   = int(self.visiter(noeud.fin, memoire_locale))
            for i in range(debut, fin + 1):
                memoire_locale[noeud.var] = float(i)
                self.memoire[noeud.var] = float(i)
                for instr in noeud.corps:
                    res = self.visiter(instr, memoire_locale)
                    if isinstance(res, _Retour):
                        return res

        # --- Condition : si ... faire ... sinon ... fin ---
        elif isinstance(noeud, NoeudSi):
            condition = self.visiter(noeud.condition, memoire_locale)
            if condition:
                for instr in noeud.corps_vrai:
                    res = self.visiter(instr, memoire_locale)
                    if isinstance(res, _Retour): return res
            elif noeud.corps_faux:
                for instr in noeud.corps_faux:
                    res = self.visiter(instr, memoire_locale)
                    if isinstance(res, _Retour): return res

        # --- Retourner ---
        elif isinstance(noeud, NoeudRetourner):
            return _Retour(self.visiter(noeud.expr, memoire_locale))

        return None


class _Retour:
    """Wrapper interne pour propager les valeurs de retour"""
    def __init__(self, val): self.val = val


# ==========================================
# 🚀 PROGRAMME DE DÉMO KAIDO
# ==========================================
PROGRAMME_DEMO = """
soit x = 5
soit gravite = 9.81
fonction f(x) = x^2 + 2*x + 1
afficher(f(x))
afficher(racine(16))
afficher(gravite * 2)
pour i allant de 1 a 5 faire
    afficher(i * i)
fin
si x >= 5 faire
    afficher(x)
sinon
    afficher(0)
fin
"""

if __name__ == '__main__':
    print()
    print("╔══════════════════════════════════════╗")
    print("║   KAIDO — Langage Mathématique FR    ║")
    print("║              Version 2.0             ║")
    print("╚══════════════════════════════════════╝")
    print()
    print("── CODE SOURCE ─────────────────────────")
    for ligne in PROGRAMME_DEMO.strip().split('\n'):
        print(f"  {ligne}")
    print()
    print("── SORTIE ──────────────────────────────")

    try:
        tokens = lexer(PROGRAMME_DEMO)
        arbre  = Parser(tokens).parser()
        moteur = InterpreteurKaido()
        moteur.executer(arbre)

        print()
        print("── MÉMOIRE FINALE ──────────────────────")
        for nom, val in moteur.memoire.items():
            affichage = int(val) if isinstance(val, float) and val == int(val) else val
            print(f"  {nom} = {affichage}")
    except Exception as e:
        print(f"\n  ❌ {e}")
    
    print()
    print("────────────────────────────────────────")