import re

# ==========================================
# 1. LE LEXER (Découpage des mots)
# ==========================================
REGLES = [
    ('NOMBRE',      r'\d+(\.\d*)?'),
    ('MOT_CLE',     r'\b(soit|afficher)\b'),
    ('IDENTIFIANT', r'[a-zA-Z_]\w*'),
    ('OPERATEUR',   r'[=+\-*/^]'),
    ('ESPACE',      r'[ \t\n]+'),
]

def lexer(code):
    regex = '|'.join(f'(?P<{n}>{r})' for n, r in REGLES)
    tokens = []
    for match in re.finditer(regex, code):
        type_t = match.lastgroup
        if type_t != 'ESPACE':
            tokens.append((type_t, match.group()))
    tokens.append(('FIN', ''))
    return tokens

# ==========================================
# 2. LE PARSER (Compréhension logique)
# ==========================================
class NoeudNombre:
    def __init__(self, val): self.val = float(val)

class NoeudAssignation:
    def __init__(self, nom, val): 
        self.nom = nom
        self.val = val

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def avancer(self): self.pos += 1
    def token_actuel(self): return self.tokens[self.pos]

    def parser(self):
        ast = []
        while self.token_actuel()[0] != 'FIN':
            if self.token_actuel()[1] == 'soit':
                self.avancer() # Passe 'soit'
                nom_var = self.token_actuel()[1]
                self.avancer() # Passe le nom
                self.avancer() # Passe le '='
                valeur = NoeudNombre(self.token_actuel()[1])
                self.avancer() # Passe le nombre
                ast.append(NoeudAssignation(nom_var, valeur))
            else:
                self.avancer()
        return ast

# ==========================================
# 3. L'INTERPRÉTEUR (Exécution en mémoire)
# ==========================================
class InterpreteurKaido:
    def __init__(self):
        # C'est ici que Kaido se souvient de tout !
        self.memoire = {} 

    def executer(self, ast):
        for noeud in ast:
            self.visiter(noeud)

    def visiter(self, noeud):
        # Si le noeud est une Assignation (soit x = 5)
        if isinstance(noeud, NoeudAssignation):
            valeur_finale = self.visiter(noeud.val)
            self.memoire[noeud.nom] = valeur_finale
            print(f"[KAIDO SYSTEM] -> Variable '{noeud.nom}' sauvegardée avec la valeur : {valeur_finale}")
            
        # Si le noeud est juste un nombre (5)
        elif isinstance(noeud, NoeudNombre):
            return noeud.val


# ==========================================
# 🚀 LANCEMENT DU LANGAGE KAIDO V1.0
# ==========================================
code_source = """
soit x = 5
soit gravite = 9.81
"""

print("--- COMPILATION ET EXÉCUTION KAIDO ---")
tokens = lexer(code_source)
arbre = Parser(tokens).parser()

moteur = InterpreteurKaido()
moteur.executer(arbre)

print("\n--- ÉTAT DE LA MÉMOIRE RAM ---")
print(moteur.memoire)