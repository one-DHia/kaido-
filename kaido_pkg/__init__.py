"""
KAIDO — Langage de programmation français pour les mathématiques
"""
from .interpreteur import InterpreteurKaido, lexer, Parser, executer_code, executer_fichier

__version__ = "4.0.0"
__author__  = "Dhiano"
__all__     = ["InterpreteurKaido", "lexer", "Parser", "executer_code", "executer_fichier"]
