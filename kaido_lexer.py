import re

# 1. Définition des règles de grammaire du langage KAIDO
REGLES_LEXICALES = [
    ('COMMENTAIRE', r'//.*'),                   # Les commentaires commencent par //
    ('NOMBRE',      r'\d+(\.\d*)?'),            # Entiers et décimaux
    ('MOT_CLE',     r'\b(soit|fonction|afficher|pour|allant|de|a|faire|fin|derivee)\b'),
    ('CHAINE',      r'".*?"'),                  # Texte entre guillemets
    ('IDENTIFIANT', r'[a-zA-Z_]\w*'),           # Noms de variables ou fonctions (x, f, f_prime)
    ('OPERATEUR',   r'[+\-*/^=]'),              # Opérations mathématiques (le ^ remplace le ** de python)
    ('PARENTHESE',  r'[()]'),                   # ( et )
    ('PONCTUATION', r'[:,]'),                   # , et :
    ('ESPACE',      r'[ \t\n]+'),               # Espaces et sauts de ligne (à ignorer)
    ('INCONNU',     r'.'),                      # Tout ce qui n'est pas reconnu (Erreur)
]

# 2. Le Moteur du Lexer
def lexer_kaido(code_source):
    # On assemble toutes les règles en une super expression régulière
    regex_combinee = '|'.join(f'(?P<{nom}>{regex})' for nom, regex in REGLES_LEXICALES)
    
    tokens = []
    for match in re.finditer(regex_combinee, code_source):
        type_token = match.lastgroup
        valeur = match.group()
        
        # On ignore les espaces et les commentaires pour la machine
        if type_token not in ['ESPACE', 'COMMENTAIRE']:
            if type_token == 'INCONNU':
                raise SyntaxError(f"KAIDO ERREUR : Caractère non reconnu '{valeur}'")
            tokens.append((type_token, valeur))
            
    return tokens

# --- 3. TEST DU LANGAGE KAIDO ---
code_test = """
soit x = 5
fonction f(x) = x^2 + 2
afficher(f(x))
"""

print("--- ANALYSE LEXICALE KAIDO ---")
tokens_trouves = lexer_kaido(code_test)
for token in tokens_trouves:
    print(f"[{token[0]}] -> {token[1]}")