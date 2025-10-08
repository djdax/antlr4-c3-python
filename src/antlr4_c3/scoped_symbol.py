"""
Scoped symbol implementation for symbols that can contain other symbols.
"""

from typing import List, Dict, Optional, Type, TypeVar, Iterator, Set, TYPE_CHECKING
from abc import ABC

from .base_symbol import BaseSymbol
from .types import SymbolKind

if TYPE_CHECKING:
    from antlr4 import ParseTree

T = TypeVar('T', bound=BaseSymbol)


class ScopedSymbol(BaseSymbol, ABC):
    """A symbol that can contain other symbols (has a scope)."""

    def __init__(self, name: str = "", kind: Optional[SymbolKind] = None):
        """
        Initialize a scoped symbol.
        
        Args:
            name: The symbol name
            kind: The symbol kind
        """
        super().__init__(name, kind)
        self._children: Dict[str, BaseSymbol] = {}

    @property
    def children(self) -> List[BaseSymbol]:
        """Get all child symbols."""
        return list(self._children.values())

    def add_symbol(self, symbol: BaseSymbol) -> None:
        """
        Add a symbol to this scope.
        
        Args:
            symbol: The symbol to add
            
        Raises:
            ValueError: If a symbol with the same name already exists
        """
        if symbol.name in self._children:
            existing = self._children[symbol.name]
            raise ValueError(
                f"Duplicate symbol '{symbol.name}' in scope '{self.name}'. "
                f"Existing: {existing}, New: {symbol}"
            )
        
        self._children[symbol.name] = symbol
        symbol.parent = self

    def remove_symbol(self, symbol: BaseSymbol) -> bool:
        """
        Remove a symbol from this scope.
        
        Args:
            symbol: The symbol to remove
            
        Returns:
            True if the symbol was removed, False if not found
        """
        if symbol.name in self._children and self._children[symbol.name] is symbol:
            del self._children[symbol.name]
            symbol.parent = None
            return True
        return False

    def resolve(self, name: str, local_only: bool = False) -> Optional[BaseSymbol]:
        """
        Resolve a symbol by name.
        
        Args:
            name: The symbol name to resolve
            local_only: If True, only search in this scope
            
        Returns:
            The resolved symbol or None if not found
        """
        # Check local scope first
        if name in self._children:
            return self._children[name]
        
        # If not local only, search parent scopes
        if not local_only and self.parent and isinstance(self.parent, ScopedSymbol):
            return self.parent.resolve(name, local_only=False)
        
        return None

    def resolve_sync(self, name: str, local_only: bool = False) -> Optional[BaseSymbol]:
        """Synchronous version of resolve (for compatibility)."""
        return self.resolve(name, local_only)

    def get_symbols_of_type(self, symbol_type: Type[T], local_only: bool = False) -> List[T]:
        """
        Get all symbols of a specific type.
        
        Args:
            symbol_type: The type of symbols to retrieve
            local_only: If True, only search in this scope
            
        Returns:
            List of symbols of the specified type
        """
        result = []
        
        # Collect from local scope
        for symbol in self._children.values():
            if isinstance(symbol, symbol_type):
                result.append(symbol)
        
        # Collect from parent scopes if not local only
        if not local_only and self.parent and isinstance(self.parent, ScopedSymbol):
            result.extend(self.parent.get_symbols_of_type(symbol_type, local_only=False))
        
        return result

    def get_all_symbols(self, symbol_type: Type[T], local_only: bool = False) -> List[T]:
        """Get all symbols of a specific type (async compatible method)."""
        return self.get_symbols_of_type(symbol_type, local_only)

    def get_all_symbols_sync(self, symbol_type: Type[T], local_only: bool = False) -> List[T]:
        """Synchronous version of get_all_symbols."""
        return self.get_symbols_of_type(symbol_type, local_only)

    def get_nested_symbols_of_type(self, symbol_type: Type[T]) -> List[T]:
        """
        Get all nested symbols of a specific type (recursive search).
        
        Args:
            symbol_type: The type of symbols to retrieve
            
        Returns:
            List of symbols of the specified type found recursively
        """
        result = []
        
        for symbol in self._children.values():
            if isinstance(symbol, symbol_type):
                result.append(symbol)
            
            if isinstance(symbol, ScopedSymbol):
                result.extend(symbol.get_nested_symbols_of_type(symbol_type))
        
        return result

    def symbol_with_context(self, context: 'ParseTree') -> Optional[BaseSymbol]:
        """
        Find a symbol associated with a specific parse tree context.
        
        Args:
            context: The parse tree context to search for
            
        Returns:
            The symbol associated with the context or None
        """
        for symbol in self._children.values():
            if symbol.context is context:
                return symbol
            
            if isinstance(symbol, ScopedSymbol):
                nested_result = symbol.symbol_with_context(context)
                if nested_result:
                    return nested_result
        
        return None

    def symbol_with_context_sync(self, context: 'ParseTree') -> Optional[BaseSymbol]:
        """Synchronous version of symbol_with_context."""
        return self.symbol_with_context(context)

    def get_symbol_names(self, local_only: bool = True) -> Set[str]:
        """
        Get all symbol names in this scope.
        
        Args:
            local_only: If True, only return names from this scope
            
        Returns:
            Set of symbol names
        """
        names = set(self._children.keys())
        
        if not local_only and self.parent and isinstance(self.parent, ScopedSymbol):
            names.update(self.parent.get_symbol_names(local_only=False))
        
        return names

    def clear(self) -> None:
        """Remove all symbols from this scope."""
        for symbol in self._children.values():
            symbol.parent = None
        self._children.clear()

    def __contains__(self, name: str) -> bool:
        """Check if a symbol with the given name exists in this scope."""
        return name in self._children

    def __getitem__(self, name: str) -> BaseSymbol:
        """Get a symbol by name."""
        return self._children[name]

    def __iter__(self) -> Iterator[BaseSymbol]:
        """Iterate over all symbols in this scope."""
        return iter(self._children.values())

    def __len__(self) -> int:
        """Get the number of symbols in this scope."""
        return len(self._children)