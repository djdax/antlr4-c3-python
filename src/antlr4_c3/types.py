"""
Type definitions and enums for the ANTLR4 C3 library.
"""

from enum import Enum
from typing import List, Dict, Set, Optional, Any, Union
from dataclasses import dataclass


class SymbolKind(Enum):
    """Enumeration of symbol kinds."""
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


TokenList = List[int]
RuleList = List[int]


@dataclass
class CandidateRule:
    """Information about a candidate rule."""
    start_token_index: int
    rule_list: RuleList


@dataclass
class RuleWithStartToken:
    """A rule with its starting token index."""
    start_token_index: int
    rule_index: int


RuleWithStartTokenList = List[RuleWithStartToken]


@dataclass
class FollowSetWithPath:
    """A follow set along with the path at which this set was found."""
    intervals: Any  # IntervalSet from antlr4
    path: RuleList
    following: TokenList


@dataclass
class FollowSetsHolder:
    """Container for follow sets data."""
    sets: List[FollowSetWithPath]
    combined: Any  # IntervalSet from antlr4
    is_exhaustive: bool


@dataclass
class PipelineEntry:
    """Entry in the ATN processing pipeline."""
    state: Any  # ATNState from antlr4
    token_list_index: int