# Development Guide

## Setting up the Development Environment

1. **Clone the repository:**
   ```bash
   git clone https://github.com/mike-lischke/antlr4-c3.git
   cd antlr4-c3/ports/python
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   pip install -e .  # Install in development mode
   ```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=antlr4_c3 --cov-report=html

# Run specific test file
pytest tests/test_symbol_table.py -v
```

## Code Quality

```bash
# Format code
black src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/
```

## Building and Publishing

```bash
# Build package
python setup.py sdist bdist_wheel

# Check package
twine check dist/*

# Upload to PyPI (test)
twine upload --repository-url https://test.pypi.org/legacy/ dist/*

# Upload to PyPI (production)
twine upload dist/*
```

## Project Structure

```
ports/python/
├── src/antlr4_c3/           # Main package
│   ├── __init__.py          # Package initialization
│   ├── types.py             # Type definitions
│   ├── base_symbol.py       # Base symbol class
│   ├── scoped_symbol.py     # Scoped symbol class
│   ├── symbol_table.py      # Symbol table implementation
│   ├── variable_symbol.py   # Variable symbol
│   ├── method_symbol.py     # Method symbol
│   ├── class_symbol.py      # Class symbol
│   ├── namespace_symbol.py  # Namespace symbol
│   └── code_completion_core.py  # Main completion engine
├── tests/                   # Test files
├── example/                 # Example usage
├── README.md               # Main documentation
├── setup.py                # Package setup
├── pyproject.toml          # Build configuration
└── requirements.txt        # Dependencies
```

## Implementation Notes

### Symbol Table
- The symbol table is implemented as a tree structure
- Supports nested scopes and symbol resolution
- Compatible with the original TypeScript implementation

### Code Completion Core
- Requires antlr4-python3-runtime
- Walks the ATN (Augmented Transition Network) to find completion candidates
- Supports preferred rules and ignored tokens
- Caches follow sets for performance

### Python-Specific Adaptations
- Uses snake_case naming convention instead of camelCase
- Leverages Python's type hints for better IDE support
- Uses dataclasses for structured data
- Follows Python logging conventions for debug output

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## Compatibility

This port maintains API compatibility with the original TypeScript implementation while following Python conventions. The main differences are:

- Method names use snake_case (e.g., `collect_candidates` instead of `collectCandidates`)
- Python-specific data structures (dict, set, list instead of Map, Set, Array)
- Type hints for better IDE support
- Python logging instead of console output