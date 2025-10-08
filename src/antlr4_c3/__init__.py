"""
ANTLR4 Code Completion Core - Python Port

A grammar agnostic code completion engine for ANTLR4 based parsers.
"""

# Import symbol table components (these don't require antlr4)
from .symbol_table import SymbolTable
from .base_symbol import BaseSymbol
from .scoped_symbol import ScopedSymbol
from .variable_symbol import VariableSymbol
from .method_symbol import MethodSymbol
from .class_symbol import ClassSymbol
from .namespace_symbol import NamespaceSymbol
from .types import SymbolKind

__version__ = "3.4.3"
__author__ = "Mike Lischke"

# Try to import code completion core (requires antlr4)
try:
    from .code_completion_core import CodeCompletionCore, CandidatesCollection
    _HAS_ANTLR4 = True
    __all__ = [
        "CodeCompletionCore",
        "CandidatesCollection", 
        "SymbolTable",
        "BaseSymbol",
        "ScopedSymbol",
        "VariableSymbol",
        "MethodSymbol",
        "ClassSymbol",
        "NamespaceSymbol",
        "SymbolKind",
    ]
except ImportError:
    _HAS_ANTLR4 = False
    __all__ = [
        "SymbolTable",
        "BaseSymbol",
        "ScopedSymbol",
        "VariableSymbol",
        "MethodSymbol",
        "ClassSymbol",
        "NamespaceSymbol",
        "SymbolKind",
    ]