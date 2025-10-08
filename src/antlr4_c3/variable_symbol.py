"""
Variable symbol implementation.
"""

from typing import Optional, Any

from .base_symbol import BaseSymbol
from .types import SymbolKind


class VariableSymbol(BaseSymbol):
    """A symbol representing a variable."""

    def __init__(self, name: str, var_type: Optional[str] = None, value: Any = None):
        """
        Initialize a variable symbol.
        
        Args:
            name: The variable name
            var_type: The variable type (optional)
            value: The variable value (optional)
        """
        super().__init__(name, SymbolKind.VARIABLE)
        self.var_type = var_type
        self.value = value
        self.is_const = False
        self.is_static = False

    def __str__(self) -> str:
        """String representation of the variable."""
        type_info = f": {self.var_type}" if self.var_type else ""
        return f"var {self.name}{type_info}"

    def __repr__(self) -> str:
        """Detailed string representation of the variable."""
        return (f"VariableSymbol(name='{self.name}', type='{self.var_type}', "
                f"const={self.is_const}, static={self.is_static})")