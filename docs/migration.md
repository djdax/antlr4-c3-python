# Migration Guide

## From TypeScript/JavaScript

If you're migrating from the original TypeScript implementation, here are the key differences:

### Naming Conventions

| TypeScript | Python |
|------------|--------|
| `collectCandidates()` | `collect_candidates()` |
| `ignoredTokens` | `ignored_tokens` |
| `preferredRules` | `preferred_rules` |
| `showResult` | `show_result` |
| `showDebugOutput` | `show_debug_output` |
| `translateRulesTopDown` | `translate_rules_top_down` |

### Data Structures

| TypeScript | Python |
|------------|--------|
| `Map<number, TokenList>` | `Dict[int, TokenList]` |
| `Set<number>` | `Set[int]` |
| `Array<T>` | `List[T]` |

### Example Migration

**TypeScript:**
```typescript
let core = new CodeCompletionCore(parser);
core.ignoredTokens = new Set([
    ExprLexer.WS,
    ExprLexer.COMMENT
]);
core.preferredRules = new Set([
    ExprParser.RULE_variableRef,
    ExprParser.RULE_functionRef
]);

let candidates = core.collectCandidates(caretPosition);
```

**Python:**
```python
core = CodeCompletionCore(parser)
core.ignored_tokens = {
    ExprLexer.WS,
    ExprLexer.COMMENT
}
core.preferred_rules = {
    ExprParser.RULE_variableRef,
    ExprParser.RULE_functionRef
}

candidates = core.collect_candidates(caret_position)
```

## From Java

### Class Names and Methods

| Java | Python |
|------|--------|
| `CodeCompletionCore` | `CodeCompletionCore` |
| `CandidatesCollection` | `CandidatesCollection` |
| `collectCandidates()` | `collect_candidates()` |
| `getIgnoredTokens()` | `ignored_tokens` (property) |
| `setIgnoredTokens()` | `ignored_tokens = ...` |

### Example Migration

**Java:**
```java
CodeCompletionCore core = new CodeCompletionCore(parser);
Set<Integer> ignoredTokens = new HashSet<>();
ignoredTokens.add(ExprLexer.WS);
core.setIgnoredTokens(ignoredTokens);

CandidatesCollection candidates = core.collectCandidates(caretPosition, null);
```

**Python:**
```python
core = CodeCompletionCore(parser)
core.ignored_tokens = {ExprLexer.WS}

candidates = core.collect_candidates(caret_position)
```

## From C#

### Naming and Structure

| C# | Python |
|----|--------|
| `CodeCompletionCore` | `CodeCompletionCore` |
| `CollectCandidates()` | `collect_candidates()` |
| `IgnoredTokens` | `ignored_tokens` |
| `PreferredRules` | `preferred_rules` |

### Example Migration

**C#:**
```csharp
var core = new CodeCompletionCore(parser);
core.IgnoredTokens = new HashSet<int> { ExprLexer.WS };
core.PreferredRules = new HashSet<int> { ExprParser.RULE_variableRef };

var candidates = core.CollectCandidates(caretPosition);
```

**Python:**
```python
core = CodeCompletionCore(parser)
core.ignored_tokens = {ExprLexer.WS}
core.preferred_rules = {ExprParser.RULE_variableRef}

candidates = core.collect_candidates(caret_position)
```

## Symbol Table Migration

The symbol table API is largely consistent across implementations, with naming convention differences:

### Method Names

| Other Languages | Python |
|----------------|--------|
| `addSymbol()` | `add_symbol()` |
| `resolveSync()` | `resolve()` |
| `getAllSymbolsSync()` | `get_all_symbols_sync()` |
| `symbolWithContextSync()` | `symbol_with_context_sync()` |

### Example

**TypeScript/Java/C#:**
```
symbolTable.addSymbol(new VariableSymbol("myVar", "int"));
Symbol resolved = symbolTable.resolveSync("myVar");
```

**Python:**
```python
symbol_table.add_symbol(VariableSymbol("my_var", "int"))
resolved = symbol_table.resolve("my_var")
```

## Common Patterns

### Error Handling

**Other Languages:**
```
try {
    // code
} catch (Exception e) {
    // handle
}
```

**Python:**
```python
try:
    # code
except Exception as e:
    # handle
```

### Null Checking

**Other Languages:**
```
if (symbol != null) {
    // use symbol
}
```

**Python:**
```python
if symbol is not None:
    # use symbol
```

### Optional Parameters

**Other Languages:**
```
collectCandidates(position, null)
```

**Python:**
```python
collect_candidates(position)  # context is optional
```