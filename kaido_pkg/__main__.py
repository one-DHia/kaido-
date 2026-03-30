"""
Point d'entrée : python -m kaido  ou  kaido (après pip install)
"""
import sys
from .interpreteur import repl, executer_fichier, executer_code, InterpreteurKaido

def main():
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if arg in ('--repl', '-i'):
            repl()
        elif arg in ('--version', '-v'):
            from . import __version__
            print(f"KAIDO v{__version__}")
        elif arg in ('--aide', '--help', '-h'):
            print("""
╔══════════════════════════════════════════╗
║   KAIDO — Langage français pour les maths ║
╚══════════════════════════════════════════╝

Utilisation :
  kaido                    → démonstration
  kaido --repl             → mode interactif
  kaido fichier.kaido      → exécuter un fichier
  kaido --version          → voir la version
  kaido --aide             → cette aide
""")
        else:
            executer_fichier(arg)
    else:
        # Démo par défaut
        from .interpreteur import DEMO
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
        print("Tapez 'kaido --repl' pour le mode interactif")
        print("Tapez 'kaido --aide' pour l'aide complète\n")

if __name__ == '__main__':
    main()
