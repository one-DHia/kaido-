# --- 1. LES NŒUDS DE L'ARBRE (AST) ---
# Ce sont les "briques de compréhension" de notre langage

class NoeudNombre:
    def __init__(self, valeur):
        self.valeur = float(valeur)
    def __repr__(self):
        return f"Nombre({self.valeur})"

class NoeudVariable:
    def __init__(self, nom):
        self.nom = nom
    def __repr__(self):
        return f"Variable({self.nom})"

class NoeudAssignation:
    def __init__(self, nom_var, valeur):
        self.nom_var = nom_var
        self.valeur = valeur
    def __repr__(self):
        return f"Action: ASSIGNER [{self.valeur}] à [{self.nom_var}]"

# --- 2. LE PARSER (Le Constructeur d'Arbre) ---
class ParserKaido:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0 # Notre position actuelle dans la liste des tokens

    def token_actuel(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return ('FIN', '')

    def avancer(self):
        self.pos += 1

    def parser(self):
        arbre_ast = []
        while self.token_actuel()[0] != 'FIN':
            if self.token_actuel()[1] == 'soit':
                arbre_ast.append(self.parser_assignation())
            else:
                self.avancer() # Pour l'instant, on ignore le reste (fonctions, etc.)
        return arbre_ast

    def parser_assignation(self):
        # On s'attend à lire : "soit" -> "variable" -> "=" -> "nombre"
        self.avancer() # On passe le mot "soit"
        
        nom_var = self.token_actuel()[1] # On récupère "x"
        self.avancer() # On passe "x"
        
        self.avancer() # On passe le "="
        
        valeur_str = self.token_actuel()[1] # On récupère "5"
        noeud_valeur = NoeudNombre(valeur_str)
        self.avancer() # On passe "5"
        
        return NoeudAssignation(nom_var, noeud_valeur)

# --- 3. TEST DU PARSER ---
print("\n--- ANALYSE SYNTAXIQUE (AST) ---")

# On simule les tokens de la première ligne de ton code "soit x = 5"
tokens_pour_test = [
    ('MOT_CLE', 'soit'), 
    ('IDENTIFIANT', 'x'), 
    ('OPERATEUR', '='), 
    ('NOMBRE', '5')
]

parser = ParserKaido(tokens_pour_test)
arbre = parser.parser()

for noeud in arbre:
    print(noeud)