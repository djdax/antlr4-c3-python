"""
Base symbol class for the symbol table implementation.
"""

from typing import Optional, Any, Dict, List, TYPE_CHECKING
from abc import ABC

from .types import SymbolKind

if TYPE_CHECKING:
    from antlr4 import ParseTree


class BaseSymbol(ABC):
    """Base class for all symbols in the symbol table."""

    def __init__(self, name: str = "", kind: Optional[SymbolKind] = None):
        """
        Initialize a base symbol.
        
        Args:
            name: The symbol name
            kind: The symbol kind
        """
        self.name = name
        self.kind = kind or SymbolKind.TERMINAL
        self.parent: Optional['BaseSymbol'] = None
        self.context: Optional['ParseTree'] = None
        self.attributes: Dict[str, Any] = {}

    @property
    def qualified_name(self) -> str:
        """Get the fully qualified name of this symbol."""
        if self.parent and hasattr(self.parent, 'qualified_name'):
            parent_name = self.parent.qualified_name
            if parent_name:
                return f"{parent_name}.{self.name}"
        return self.name

    @property
    def root(self) -> 'BaseSymbol':
        """Get the root symbol (symbol table) this symbol belongs to."""
        current = self
        while current.parent:
            current = current.parent
        return current

    def get_path_to_root(self) -> List['BaseSymbol']:
        """Get the path from this symbol to the root."""
        path = []
        current = self
        while current:
            path.append(current)
            current = current.parent
        return path

    def set_attribute(self, key: str, value: Any) -> None:
        """Set a custom attribute on this symbol."""
        self.attributes[key] = value

    def get_attribute(self, key: str, default: Any = None) -> Any:
        """Get a custom attribute from this symbol."""
        return self.attributes.get(key, default)

    def has_attribute(self, key: str) -> bool:
        """Check if this symbol has a specific attribute."""
        return key in self.attributes

    def __str__(self) -> str:
        """String representation of the symbol."""
        return f"{self.__class__.__name__}({self.name})"

    def __repr__(self) -> str:
        """Detailed string representation of the symbol."""
        return f"{self.__class__.__name__}(name='{self.name}', kind={self.kind})"