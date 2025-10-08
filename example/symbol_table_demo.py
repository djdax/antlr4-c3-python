#!/usr/bin/env python3
"""
Symbol Table Demo - demonstrates the symbol table functionality without requiring ANTLR4.

This example shows how to use the symbol table components of the antlr4-c3 library.
"""

import sys
import os

# Add the src directory to the path so we can import antlr4_c3
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from antlr4_c3 import (
    SymbolTable, VariableSymbol, MethodSymbol, ClassSymbol, 
    NamespaceSymbol, SymbolKind
)


def create_sample_project():
    """Create a sample project structure with symbols."""
    print("Creating sample project structure...")
    
    # Create root symbol table
    project = SymbolTable("MyProject")
    
    # Create namespace structure: com.example.myapp
    app_namespace = project.add_new_namespace_from_path_sync(None, "com.example.myapp")
    
    # Create a class in the namespace
    user_class = ClassSymbol("User", "BaseEntity")
    user_class.add_interface("Serializable")
    app_namespace.add_symbol(user_class)
    
    # Add fields to the User class
    user_class.add_symbol(VariableSymbol("id", "int"))
    user_class.add_symbol(VariableSymbol("name", "string"))
    user_class.add_symbol(VariableSymbol("email", "string"))
    
    # Add methods to the User class
    constructor = MethodSymbol("__init__", "void")
    constructor.add_parameter("name", "string")
    constructor.add_parameter("email", "string")
    user_class.add_symbol(constructor)
    
    get_name = MethodSymbol("get_name", "string")
    user_class.add_symbol(get_name)
    
    set_name = MethodSymbol("set_name", "void")
    set_name.add_parameter("name", "string")
    user_class.add_symbol(set_name)
    
    # Create a service class
    service_class = ClassSymbol("UserService")
    app_namespace.add_symbol(service_class)
    
    # Add methods to the service
    find_user = MethodSymbol("find_user", "User")
    find_user.add_parameter("id", "int")
    service_class.add_symbol(find_user)
    
    save_user = MethodSymbol("save_user", "void")
    save_user.add_parameter("user", "User")
    service_class.add_symbol(save_user)
    
    # Add some global variables
    project.add_symbol(VariableSymbol("DEBUG", "bool"))
    project.add_symbol(VariableSymbol("VERSION", "string"))
    
    return project


def demonstrate_symbol_resolution(project):
    """Demonstrate symbol resolution capabilities."""
    print("\n=== Symbol Resolution Demo ===")
    
    # Resolve symbols by name
    test_cases = [
        "User",
        "UserService", 
        "DEBUG",
        "VERSION",
        "nonexistent"
    ]
    
    for name in test_cases:
        symbol = project.resolve(name)
        if symbol:
            print(f"✓ Resolved '{name}': {symbol} (qualified: {symbol.qualified_name})")
        else:
            print(f"✗ Could not resolve '{name}'")


def demonstrate_symbol_queries(project):
    """Demonstrate querying symbols by type."""
    print("\n=== Symbol Queries Demo ===")
    
    # Get all variables
    variables = project.get_all_symbols_sync(VariableSymbol)
    print(f"\nAll Variables ({len(variables)}):")
    for var in variables:
        print(f"  {var} (in {var.parent.qualified_name})")
    
    # Get all methods
    methods = project.get_all_symbols_sync(MethodSymbol)
    print(f"\nAll Methods ({len(methods)}):")
    for method in methods:
        print(f"  {method} (in {method.parent.qualified_name})")
    
    # Get all classes
    classes = project.get_all_symbols_sync(ClassSymbol)
    print(f"\nAll Classes ({len(classes)}):")
    for cls in classes:
        print(f"  {cls}")
        if cls.super_class:
            print(f"    extends: {cls.super_class}")
        if cls.interfaces:
            print(f"    implements: {', '.join(cls.interfaces)}")
    
    # Get all namespaces
    namespaces = project.get_all_symbols_sync(NamespaceSymbol)
    print(f"\nAll Namespaces ({len(namespaces)}):")
    for ns in namespaces:
        print(f"  {ns} (qualified: {ns.qualified_name})")


def demonstrate_scoped_access(project):
    """Demonstrate scoped symbol access."""
    print("\n=== Scoped Access Demo ===")
    
    # Navigate to the User class
    user_class = project.resolve("User")
    if user_class:
        print(f"Found User class: {user_class}")
        print(f"User class has {len(user_class.children)} members:")
        
        for child in user_class.children:
            if isinstance(child, VariableSymbol):
                print(f"  Field: {child}")
            elif isinstance(child, MethodSymbol):
                print(f"  Method: {child}")
        
        # Test local resolution within the class
        print(f"\nResolving 'name' within User class: {user_class.resolve('name', local_only=True)}")
        print(f"Resolving 'get_name' within User class: {user_class.resolve('get_name', local_only=True)}")


def demonstrate_namespace_navigation(project):
    """Demonstrate namespace navigation."""
    print("\n=== Namespace Navigation Demo ===")
    
    # Navigate through the namespace hierarchy
    com_ns = project.resolve("com")
    if com_ns:
        print(f"Found 'com' namespace: {com_ns}")
        
        example_ns = com_ns.resolve("example", local_only=True)
        if example_ns:
            print(f"Found 'example' namespace: {example_ns}")
            
            myapp_ns = example_ns.resolve("myapp", local_only=True)
            if myapp_ns:
                print(f"Found 'myapp' namespace: {myapp_ns}")
                print(f"Contents of myapp namespace:")
                for symbol in myapp_ns.children:
                    print(f"  {symbol}")


def print_project_statistics(project):
    """Print project statistics."""
    print("\n=== Project Statistics ===")
    info = project.info
    print(f"Total symbols: {info['symbol_count']}")
    print(f"Dependencies: {info['dependency_count']}")
    
    # Count by type
    variables = len(project.get_all_symbols_sync(VariableSymbol))
    methods = len(project.get_all_symbols_sync(MethodSymbol))
    classes = len(project.get_all_symbols_sync(ClassSymbol))
    namespaces = len(project.get_all_symbols_sync(NamespaceSymbol))
    
    print(f"Variables: {variables}")
    print(f"Methods: {methods}")
    print(f"Classes: {classes}")
    print(f"Namespaces: {namespaces}")


def main():
    """Main demonstration function."""
    print("ANTLR4-C3 Python Port - Symbol Table Demo")
    print("=" * 50)
    
    # Create sample project
    project = create_sample_project()
    
    # Run demonstrations
    demonstrate_symbol_resolution(project)
    demonstrate_symbol_queries(project)
    demonstrate_scoped_access(project)
    demonstrate_namespace_navigation(project)
    print_project_statistics(project)
    
    print("\n" + "=" * 50)
    print("Demo completed successfully!")
    print("\nThis demo shows the symbol table functionality.")
    print("For code completion features, you need to install antlr4-python3-runtime")
    print("and use the CodeCompletionCore with your ANTLR4 generated parser.")


if __name__ == "__main__":
    main()