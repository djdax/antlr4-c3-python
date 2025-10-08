"""
Symbol table implementation for managing symbols and their relationships.
"""

from typing import List, Dict, Optional, Type, TypeVar, Set, Any, TYPE_CHECKING
from dataclasses import dataclass

from .scoped_symbol import ScopedSymbol
from .base_symbol import BaseSymbol
# Import will be done locally to avoid circular imports
from .types import SymbolKind

if TYPE_CHECKING:
    from antlr4 import ParseTree

T = TypeVar('T', bound=BaseSymbol)


@dataclass
class SymbolTableOptions:
    """Configuration options for the symbol table."""
    allow_duplicate_symbols: bool = False
    case_sensitive: bool = True


class SymbolTable(ScopedSymbol):
    """
    A symbol table implementation that manages symbols and their relationships.
    This is the root scope for all symbols.
    """

    def __init__(self, name: str = "Global", options: Optional[SymbolTableOptions] = None):
        """
        Initialize the symbol table.
        
        Args:
            name: Name of the symbol table
            options: Configuration options
        """
        super().__init__(name, SymbolKind.NAMESPACE)
        self.options = options or SymbolTableOptions()
        self._dependencies: List['SymbolTable'] = []

    @property
    def info(self) -> Dict[str, int]:
        """Get information about the symbol table."""
        return {
            'dependency_count': len(self._dependencies),
            'symbol_count': self._count_all_symbols()
        }

    def _count_all_symbols(self) -> int:
        """Count all symbols in the table recursively."""
        count = len(self._children)
        for symbol in self._children.values():
            if isinstance(symbol, ScopedSymbol):
                count += symbol._count_all_symbols() if hasattr(symbol, '_count_all_symbols') else len(symbol.children)
        return count

    def add_dependencies(self, *tables: 'SymbolTable') -> None:
        """
        Add dependency symbol tables.
        
        Args:
            tables: Symbol tables to add as dependencies
        """
        for table in tables:
            if table not in self._dependencies:
                self._dependencies.append(table)

    def remove_dependency(self, table: 'SymbolTable') -> None:
        """
        Remove a dependency symbol table.
        
        Args:
            table: Symbol table to remove from dependencies
        """
        if table in self._dependencies:
            self._dependencies.remove(table)

    def add_new_symbol_of_type(
        self, 
        symbol_type: Type[T], 
        parent: Optional[ScopedSymbol], 
        *args, 
        **kwargs
    ) -> T:
        """
        Create and add a new symbol of the specified type.
        
        Args:
            symbol_type: The type of symbol to create
            parent: The parent scope (None for root level)
            args: Arguments to pass to the symbol constructor
            kwargs: Keyword arguments to pass to the symbol constructor
            
        Returns:
            The newly created symbol
        """
        symbol = symbol_type(*args, **kwargs)
        
        target_scope = parent if parent else self
        target_scope.add_symbol(symbol)
        
        return symbol

    def add_new_namespace_from_path(
        self, 
        parent: Optional[ScopedSymbol], 
        path: str, 
        delimiter: str = "."
    ) -> 'NamespaceSymbol':
        """
        Add a new namespace from a path string.
        
        Args:
            parent: The parent scope
            path: The namespace path (e.g., "com.example.package")
            delimiter: The path delimiter
            
        Returns:
            The created namespace symbol
        """
        return self.add_new_namespace_from_path_sync(parent, path, delimiter)

    def add_new_namespace_from_path_sync(
        self, 
        parent: Optional[ScopedSymbol], 
        path: str, 
        delimiter: str = "."
    ) -> 'NamespaceSymbol':
        """
        Synchronously add a new namespace from a path string.
        
        Args:
            parent: The parent scope
            path: The namespace path (e.g., "com.example.package")
            delimiter: The path delimiter
            
        Returns:
            The created namespace symbol
        """
        parts = path.split(delimiter)
        current_parent = parent if parent else self
        
        for i, part in enumerate(parts):
            existing = current_parent.resolve(part, local_only=True)
            
            if existing:
                # Import locally to avoid circular imports
                from .namespace_symbol import NamespaceSymbol
                if not isinstance(existing, NamespaceSymbol):
                    raise ValueError(f"Symbol '{part}' exists but is not a namespace")
                current_parent = existing
            else:
                # Create new namespace
                from .namespace_symbol import NamespaceSymbol
                namespace = NamespaceSymbol(part)
                current_parent.add_symbol(namespace)
                current_parent = namespace
        
        return current_parent

    def get_all_symbols(self, symbol_type: Type[T], local_only: bool = False) -> List[T]:
        """
        Get all symbols of a specific type.
        
        Args:
            symbol_type: The type of symbols to retrieve
            local_only: If True, don't search dependencies
            
        Returns:
            List of symbols of the specified type
        """
        return self.get_all_symbols_sync(symbol_type, local_only)

    def get_all_symbols_sync(self, symbol_type: Type[T], local_only: bool = False) -> List[T]:
        """
        Synchronously get all symbols of a specific type.
        
        Args:
            symbol_type: The type of symbols to retrieve
            local_only: If True, don't search dependencies
            
        Returns:
            List of symbols of the specified type
        """
        result = self.get_nested_symbols_of_type(symbol_type)
        
        # Search dependencies if not local only
        if not local_only:
            for dependency in self._dependencies:
                result.extend(dependency.get_all_symbols_sync(symbol_type, local_only=True))
        
        return result

    def resolve(self, name: str, local_only: bool = False) -> Optional[BaseSymbol]:
        """
        Resolve a symbol by name, including dependencies.
        
        Args:
            name: The symbol name to resolve
            local_only: If True, don't search dependencies
            
        Returns:
            The resolved symbol or None if not found
        """
        # First try local resolution
        result = super().resolve(name, local_only=True)
        if result:
            return result
        
        # Search dependencies if not local only
        if not local_only:
            for dependency in self._dependencies:
                result = dependency.resolve(name, local_only=True)
                if result:
                    return result
        
        return None

    def symbol_with_context(self, context: 'ParseTree') -> Optional[BaseSymbol]:
        """
        Find a symbol associated with a parse tree context.
        
        Args:
            context: The parse tree context to search for
            
        Returns:
            The symbol associated with the context or None
        """
        return self.symbol_with_context_sync(context)

    def symbol_with_context_sync(self, context: 'ParseTree') -> Optional[BaseSymbol]:
        """
        Synchronously find a symbol associated with a parse tree context.
        
        Args:
            context: The parse tree context to search for
            
        Returns:
            The symbol associated with the context or None
        """
        # Search local symbols
        result = super().symbol_with_context(context)
        if result:
            return result
        
        # Search dependencies
        for dependency in self._dependencies:
            result = dependency.symbol_with_context_sync(context)
            if result:
                return result
        
        return None

    def clear(self) -> None:
        """Clear all symbols and dependencies."""
        super().clear()
        self._dependencies.clear()

    def __str__(self) -> str:
        """String representation of the symbol table."""
        return f"SymbolTable({self.name}, {len(self._children)} symbols, {len(self._dependencies)} dependencies)"