# Changelog

## [3.4.3] - 2024-12-10

### Added
- Initial Python port of antlr4-c3 library
- Complete symbol table implementation with support for:
  - Variables, methods, classes, and namespaces
  - Nested scopes and symbol resolution
  - Qualified name generation
  - Symbol queries by type
- Code completion core implementation compatible with ANTLR4 Python runtime
- Support for preferred rules and ignored tokens
- Debug output capabilities
- Comprehensive test suite
- Example applications demonstrating usage
- Type hints for better IDE support

### Features
- **SymbolTable**: Root symbol container with dependency management
- **BaseSymbol**: Base class for all symbols with attribute support
- **ScopedSymbol**: Symbols that can contain other symbols
- **VariableSymbol**: Represents variables with type information
- **MethodSymbol**: Represents methods/functions with parameters and return types
- **ClassSymbol**: Represents classes with inheritance and interface support
- **NamespaceSymbol**: Represents namespaces/packages
- **CodeCompletionCore**: Main completion engine for ANTLR4 parsers

### Python-Specific Adaptations
- Snake_case naming convention (e.g., `collect_candidates` vs `collectCandidates`)
- Python data structures (dict, set, list)
- Type hints for better IDE support
- Python logging framework for debug output
- Dataclasses for structured data
- Optional antlr4 dependency (symbol table works without it)

### Compatibility
- Compatible with Python 3.8+
- Requires antlr4-python3-runtime for code completion features
- API compatible with original TypeScript implementation
- Maintains same core algorithms and behavior