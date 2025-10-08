# API Reference

## Core Classes

### CodeCompletionCore

The main class for performing code completion analysis.

```python
class CodeCompletionCore:
    def __init__(self, parser: Parser)
    def collect_candidates(self, caret_token_index: int, context: Optional[ParserRuleContext] = None) -> CandidatesCollection
```

#### Configuration Properties

- `ignored_tokens: Set[int]` - Token types to ignore in completion results
- `preferred_rules: Set[int]` - Parser rules to prefer over their constituent tokens
- `translate_rules_top_down: bool` - Direction for rule translation
- `show_result: bool` - Enable result debugging output
- `show_debug_output: bool` - Enable detailed debugging output

### CandidatesCollection

Container for completion candidates.

```python
@dataclass
class CandidatesCollection:
    tokens: Dict[int, TokenList] = field(default_factory=dict)
    rules: Dict[int, CandidateRule] = field(default_factory=dict)
```

## Symbol Table Classes

### SymbolTable

Root container for all symbols with dependency management.

```python
class SymbolTable(ScopedSymbol):
    def __init__(self, name: str = "Global", options: Optional[SymbolTableOptions] = None)
    def add_dependencies(self, *tables: 'SymbolTable') -> None
    def add_new_namespace_from_path_sync(self, parent: Optional[ScopedSymbol], path: str, delimiter: str = ".") -> 'NamespaceSymbol'
    def get_all_symbols_sync(self, symbol_type: Type[T], local_only: bool = False) -> List[T]
```

### BaseSymbol

Base class for all symbols.

```python
class BaseSymbol:
    def __init__(self, name: str = "", kind: Optional[SymbolKind] = None)
    
    @property
    def qualified_name(self) -> str
    
    def set_attribute(self, key: str, value: Any) -> None
    def get_attribute(self, key: str, default: Any = None) -> Any
```

### ScopedSymbol

Symbols that can contain other symbols.

```python
class ScopedSymbol(BaseSymbol):
    def add_symbol(self, symbol: BaseSymbol) -> None
    def resolve(self, name: str, local_only: bool = False) -> Optional[BaseSymbol]
    def get_symbols_of_type(self, symbol_type: Type[T], local_only: bool = False) -> List[T]
```

### VariableSymbol

Represents variables with type information.

```python
class VariableSymbol(BaseSymbol):
    def __init__(self, name: str, var_type: Optional[str] = None, value: Any = None)
    
    var_type: Optional[str]
    value: Any
    is_const: bool
    is_static: bool
```

### MethodSymbol

Represents methods/functions with parameters and return types.

```python
class MethodSymbol(ScopedSymbol):
    def __init__(self, name: str, return_type: Optional[str] = None)
    def add_parameter(self, param_name: str, param_type: Optional[str] = None) -> None
    
    @property
    def signature(self) -> str
    
    return_type: Optional[str]
    parameters: List[str]
    is_static: bool
    visibility: str
```

### ClassSymbol

Represents classes with inheritance and interface support.

```python
class ClassSymbol(ScopedSymbol):
    def __init__(self, name: str, super_class: Optional[str] = None)
    def add_interface(self, interface_name: str) -> None
    
    super_class: Optional[str]
    interfaces: List[str]
    is_abstract: bool
    visibility: str
```

### NamespaceSymbol

Represents namespaces/packages.

```python
class NamespaceSymbol(ScopedSymbol):
    def __init__(self, name: str)
```

## Enums

### SymbolKind

```python
class SymbolKind(Enum):
    TERMINAL = "terminal"
    NONTERMINAL = "nonterminal"
    VARIABLE = "variable"
    METHOD = "method"
    FUNCTION = "function"
    CLASS = "class"
    INTERFACE = "interface"
    NAMESPACE = "namespace"
    FIELD = "field"
    PARAMETER = "parameter"
    LITERAL = "literal"
    ARRAY = "array"
    FUNDAMENTAL_TYPE = "fundamental_type"
    TYPE_ALIAS = "type_alias"
    ROUTINE = "routine"
    BLOCK = "block"
```

## Type Definitions

```python
TokenList = List[int]
RuleList = List[int]

@dataclass
class CandidateRule:
    start_token_index: int
    rule_list: RuleList

@dataclass
class RuleWithStartToken:
    start_token_index: int
    rule_index: int
```