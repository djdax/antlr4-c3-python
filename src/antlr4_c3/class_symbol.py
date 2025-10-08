"""
Class symbol implementation.
"""

from typing import List, Optional

from .scoped_symbol import ScopedSymbol
from .types import SymbolKind


class ClassSymbol(ScopedSymbol):
    """A symbol representing a class."""

    def __init__(self, name: str, super_class: Optional[str] = None):
        """
        Initialize a class symbol.
        
        Args:
            name: The class name
            super_class: The superclass name (optional)
        """
        super().__init__(name, SymbolKind.CLASS)
        self.super_class = super_class
        self.interfaces: List[str] = []
        self.is_abstract = False
        self.is_final = False
        self.visibility = "public"  # public, private, protected

    def add_interface(self, interface_name: str) -> None:
        """
        Add an interface that this class implements.
        
        Args:
            interface_name: The interface name
        """
        if interface_name not in self.interfaces:
            self.interfaces.append(interface_name)

    def remove_interface(self, interface_name: str) -> bool:
        """
        Remove an interface from this class.
        
        Args:
            interface_name: The interface name to remove
            
        Returns:
            True if the interface was removed, False if not found
        """
        if interface_name in self.interfaces:
            self.interfaces.remove(interface_name)
            return True
        return False

    @property
    def inheritance_info(self) -> str:
        """Get inheritance information as a string."""
        parts = []
        if self.super_class:
            parts.append(self.super_class)
        parts.extend(self.interfaces)
        return f"({', '.join(parts)})" if parts else ""

    def __str__(self) -> str:
        """String representation of the class."""
        inheritance = self.inheritance_info
        abstract = "abstract " if self.is_abstract else ""
        return f"{abstract}class {self.name}{inheritance}"

    def __repr__(self) -> str:
        """Detailed string representation of the class."""
        return (f"ClassSymbol(name='{self.name}', super='{self.super_class}', "
                f"interfaces={self.interfaces}, abstract={self.is_abstract})")