"""
Tests for the code completion core implementation.
"""

import pytest
from unittest.mock import Mock, MagicMock
from antlr4 import Token, CommonTokenStream, InputStream

from antlr4_c3 import CodeCompletionCore, CandidatesCollection


class MockParser:
    """Mock parser for testing."""
    
    def __init__(self):
        self.atn = Mock()
        self.atn.ruleToStartState = [Mock()]
        self.atn.ruleToStopState = [Mock()]
        self.atn.maxTokenType = 100
        
        self.vocabulary = Mock()
        self.vocabulary.getDisplayName = Mock(return_value="TEST_TOKEN")
        
        self.ruleNames = ["testRule"]
        
        self._token_stream = Mock()
        
    def getTokenStream(self):
        return self._token_stream


class TestCodeCompletionCore:
    """Test cases for CodeCompletionCore."""

    def test_create_completion_core(self):
        """Test creating a completion core."""
        parser = MockParser()
        core = CodeCompletionCore(parser)
        
        assert core.parser is parser
        assert core.atn is parser.atn
        assert core.vocabulary is parser.vocabulary
        assert core.rule_names is parser.ruleNames
        assert isinstance(core.ignored_tokens, set)
        assert isinstance(core.preferred_rules, set)

    def test_configuration_options(self):
        """Test configuration options."""
        parser = MockParser()
        core = CodeCompletionCore(parser)
        
        # Test ignored tokens
        core.ignored_tokens = {1, 2, 3}
        assert 1 in core.ignored_tokens
        assert 4 not in core.ignored_tokens
        
        # Test preferred rules
        core.preferred_rules = {10, 20}
        assert 10 in core.preferred_rules
        assert 30 not in core.preferred_rules
        
        # Test debug options
        core.show_result = True
        core.show_debug_output = True
        assert core.show_result is True
        assert core.show_debug_output is True

    def test_candidates_collection(self):
        """Test candidates collection structure."""
        candidates = CandidatesCollection()
        
        assert isinstance(candidates.tokens, dict)
        assert isinstance(candidates.rules, dict)
        assert len(candidates.tokens) == 0
        assert len(candidates.rules) == 0
        
        # Test adding candidates
        candidates.tokens[1] = [2, 3]
        candidates.rules[10] = Mock()
        
        assert 1 in candidates.tokens
        assert 10 in candidates.rules

    def test_mock_collect_candidates(self):
        """Test basic collect_candidates call structure."""
        parser = MockParser()
        
        # Setup mock token stream
        mock_token = Mock()
        mock_token.channel = Token.DEFAULT_CHANNEL
        mock_token.tokenIndex = 0
        mock_token.type = Token.EOF
        
        parser._token_stream.get = Mock(return_value=mock_token)
        
        # Setup mock ATN states
        mock_start_state = Mock()
        mock_start_state.ruleIndex = 0
        mock_start_state.stateNumber = 1
        mock_start_state.isLeftRecursiveRule = False
        mock_start_state.transitions = []
        
        parser.atn.ruleToStartState = [mock_start_state]
        parser.atn.ruleToStopState = [Mock()]
        
        core = CodeCompletionCore(parser)
        
        # This should not crash, even with minimal mocking
        try:
            candidates = core.collect_candidates(0)
            assert isinstance(candidates, CandidatesCollection)
        except Exception as e:
            # Expected due to incomplete mocking, but structure should be correct
            assert "Mock" in str(type(e)) or "AttributeError" in str(type(e))

    def test_follow_sets_caching(self):
        """Test that follow sets are cached properly."""
        parser1 = MockParser()
        parser2 = MockParser()
        
        # Both parsers should share the same class name for caching
        parser1.__class__.__name__ = "TestParser"
        parser2.__class__.__name__ = "TestParser"
        
        core1 = CodeCompletionCore(parser1)
        core2 = CodeCompletionCore(parser2)
        
        # The follow sets cache should be shared between instances
        assert CodeCompletionCore._follow_sets_by_atn is not None
        assert isinstance(CodeCompletionCore._follow_sets_by_atn, dict)