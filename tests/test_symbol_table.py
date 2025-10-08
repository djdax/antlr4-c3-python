"""
Tests for the symbol table implementation.
"""

import pytest
from antlr4_c3 import (
    SymbolTable, VariableSymbol, MethodSymbol, ClassSymbol, 
    NamespaceSymbol, SymbolKind
)


class TestSymbolTable:
    """Test cases for SymbolTable."""

    def test_create_symbol_table(self):
        """Test creating a symbol table."""
        table = SymbolTable("TestTable")
        assert table.name == "TestTable"
        assert table.kind == SymbolKind.NAMESPACE
        assert len(table.children) == 0

    def test_add_variable_symbol(self):
        """Test adding a variable symbol."""
        table = SymbolTable()
        var = VariableSymbol("test_var", "int")
        table.add_symbol(var)
        
        assert len(table.children) == 1
        assert var.parent is table
        assert table.resolve("test_var") is var

    def test_add_method_symbol(self):
        """Test adding a method symbol."""
        table = SymbolTable()
        method = MethodSymbol("test_method", "void")
        method.add_parameter("param1", "int")
        method.add_parameter("param2", "string")
        table.add_symbol(method)
        
        assert len(table.children) == 1
        assert method.parent is table
        assert table.resolve("test_method") is method
        assert len(method.parameters) == 2

    def test_add_class_symbol(self):
        """Test adding a class symbol."""
        table = SymbolTable()
        cls = ClassSymbol("TestClass", "BaseClass")
        cls.add_interface("ITestInterface")
        table.add_symbol(cls)
        
        assert len(table.children) == 1
        assert cls.parent is table
        assert table.resolve("TestClass") is cls
        assert cls.super_class == "BaseClass"
        assert "ITestInterface" in cls.interfaces

    def test_namespace_from_path(self):
        """Test creating namespace from path."""
        table = SymbolTable()
        ns = table.add_new_namespace_from_path_sync(None, "com.example.package")
        
        assert ns.name == "package"
        assert ns.parent.name == "example"
        assert ns.parent.parent.name == "com"
        assert ns.parent.parent.parent is table

    def test_get_symbols_of_type(self):
        """Test getting symbols of specific type."""
        table = SymbolTable()
        
        var1 = VariableSymbol("var1", "int")
        var2 = VariableSymbol("var2", "string")
        method1 = MethodSymbol("method1", "void")
        
        table.add_symbol(var1)
        table.add_symbol(var2)
        table.add_symbol(method1)
        
        variables = table.get_symbols_of_type(VariableSymbol)
        methods = table.get_symbols_of_type(MethodSymbol)
        
        assert len(variables) == 2
        assert len(methods) == 1
        assert var1 in variables
        assert var2 in variables
        assert method1 in methods

    def test_duplicate_symbol_error(self):
        """Test that duplicate symbols raise an error."""
        table = SymbolTable()
        var1 = VariableSymbol("duplicate", "int")
        var2 = VariableSymbol("duplicate", "string")
        
        table.add_symbol(var1)
        
        with pytest.raises(ValueError, match="Duplicate symbol"):
            table.add_symbol(var2)

    def test_symbol_dependencies(self):
        """Test symbol table dependencies."""
        main_table = SymbolTable("Main")
        dep_table = SymbolTable("Dependency")
        
        # Add symbol to dependency table
        dep_var = VariableSymbol("dep_var", "int")
        dep_table.add_symbol(dep_var)
        
        # Add dependency
        main_table.add_dependencies(dep_table)
        
        # Should be able to resolve from dependency
        resolved = main_table.resolve("dep_var")
        assert resolved is dep_var
        
        # Should find in get_all_symbols
        all_vars = main_table.get_all_symbols_sync(VariableSymbol)
        assert dep_var in all_vars

    def test_qualified_names(self):
        """Test qualified name generation."""
        table = SymbolTable("Root")
        ns = table.add_new_namespace_from_path_sync(None, "com.example")
        var = VariableSymbol("test_var", "int")
        ns.add_symbol(var)
        
        assert var.qualified_name == "Root.com.example.test_var"

    def test_symbol_info(self):
        """Test symbol table info."""
        table = SymbolTable()
        table.add_symbol(VariableSymbol("var1", "int"))
        table.add_symbol(MethodSymbol("method1", "void"))
        
        info = table.info
        assert info['symbol_count'] >= 2
        assert info['dependency_count'] == 0