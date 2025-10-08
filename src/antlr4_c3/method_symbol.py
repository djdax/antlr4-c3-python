"""
Method symbol implementation.
"""

from typing import List, Optional

from .scoped_symbol import ScopedSymbol
from .types import SymbolKind


class MethodSymbol(ScopedSymbol):
    """A symbol representing a method or function."""

    def __init__(self, name: str, return_type: Optional[str] = None):
        """
        Initialize a method symbol.
        
        Args:
            name: The method name
            return_type: The return type (optional)
        """
        super().__init__(name, SymbolKind.METHOD)
        self.return_type = return_type
        self.parameters: List[str] = []
        self.is_static = False
        self.is_abstract = False
        self.is_virtual = False
        self.visibility = "public"  # public, private, protected

    def add_parameter(self, param_name: str, param_type: Optional[str] = None) -> None:
        """
        Add a parameter to this method.
        
        Args:
            param_name: The parameter name
            param_type: The parameter type (optional)
        """
        param_str = f"{param_name}: {param_type}" if param_type else param_name
        self.parameters.append(param_str)

    @property
    def signature(self) -> str:
        """Get the method signature."""
        params = ", ".join(self.parameters)
        return_info = f" -> {self.return_type}" if self.return_type else ""
        return f"{self.name}({params}){return_info}"

    def __str__(self) -> str:
        """String representation of the method."""
        return f"def {self.signature}"

    def __repr__(self) -> str:
        """Detailed string representation of the method."""
        return (f"MethodSymbol(name='{self.name}', return_type='{self.return_type}', "
                f"params={len(self.parameters)}, static={self.is_static})")