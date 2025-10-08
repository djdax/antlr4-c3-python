"""
Namespace symbol implementation.
"""

from .scoped_symbol import ScopedSymbol
from .types import SymbolKind


class NamespaceSymbol(ScopedSymbol):
    """A symbol representing a namespace or package."""

    def __init__(self, name: str):
        """
        Initialize a namespace symbol.
        
        Args:
            name: The namespace name
        """
        super().__init__(name, SymbolKind.NAMESPACE)

    def __str__(self) -> str:
        """String representation of the namespace."""
        return f"namespace {self.name}"

    def __repr__(self) -> str:
        """Detailed string representation of the namespace."""
        return f"NamespaceSymbol(name='{self.name}', symbols={len(self._children)})"