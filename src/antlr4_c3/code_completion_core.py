"""
Main code completion core implementation.
"""

import logging
from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass, field

from antlr4 import (
    Parser, ParserRuleContext, Token, TokenStream, Vocabulary,
    IntervalSet, ATN, ATNState, Transition, RuleTransition,
    PredicateTransition, PrecedencePredicateTransition, RuleStartState
)

from .types import (
    TokenList, RuleList, CandidateRule, RuleWithStartToken,
    RuleWithStartTokenList, FollowSetWithPath, FollowSetsHolder,
    PipelineEntry
)


logger = logging.getLogger(__name__)


@dataclass
class CandidatesCollection:
    """
    All the candidates which have been found. Tokens and rules are separated.
    Token entries include a list of tokens that directly follow them.
    Rule entries include the index of the starting token within the evaluated rule,
    along with a call stack of rules found during evaluation.
    """
    tokens: Dict[int, TokenList] = field(default_factory=dict)
    rules: Dict[int, CandidateRule] = field(default_factory=dict)


class CodeCompletionCore:
    """The main class for doing the collection process."""
    
    _follow_sets_by_atn: Dict[str, Dict[int, FollowSetsHolder]] = {}
    
    _atn_state_type_map = [
        "invalid", "basic", "rule start", "block start", "plus block start",
        "star block start", "token start", "rule stop", "block end",
        "star loop back", "star loop entry", "plus loop back", "loop end"
    ]

    def __init__(self, parser: Parser):
        """Initialize the code completion core with a parser."""
        self.parser = parser
        self.atn = parser.atn
        self.vocabulary = parser.vocabulary
        self.rule_names = parser.ruleNames
        
        # Configuration options
        self.ignored_tokens: Set[int] = set()
        self.preferred_rules: Set[int] = set()
        self.translate_rules_top_down = False
        
        # Debug options
        self.show_result = False
        self.show_debug_output = False
        self.debug_output_with_transitions = False
        self.show_rule_stack = False
        
        # Internal state
        self._tokens: List[Token] = []
        self._precedence_stack: List[int] = []
        self._token_start_index = 0
        self._states_processed = 0
        self._shortcut_map: Dict[int, Dict[int, Set[int]]] = {}
        self._candidates = CandidatesCollection()

    def collect_candidates(
        self, 
        caret_token_index: int, 
        context: Optional[ParserRuleContext] = None
    ) -> CandidatesCollection:
        """
        Main entry point for collecting completion candidates.
        
        Args:
            caret_token_index: The index of the token at the caret position
            context: Optional parser rule context to limit the search space
            
        Returns:
            Collection of completion candidates
        """
        self._shortcut_map.clear()
        self._candidates.rules.clear()
        self._candidates.tokens.clear()
        self._states_processed = 0
        self._precedence_stack = []

        self._token_start_index = context.start.tokenIndex if context and context.start else 0
        token_stream: TokenStream = self.parser.getTokenStream()

        self._tokens = []
        offset = self._token_start_index
        
        while True:
            token = token_stream.get(offset)
            offset += 1
            
            if token is None:
                break
                
            if token.channel == Token.DEFAULT_CHANNEL:
                self._tokens.append(token)
                
                if token.tokenIndex >= caret_token_index or token.type == Token.EOF:
                    break
                    
            if token.type == Token.EOF:
                break

        call_stack: RuleWithStartTokenList = []
        start_rule = context.getRuleIndex() if context else 0
        self._process_rule(
            self.atn.ruleToStartState[start_rule], 
            0, 
            call_stack, 
            0, 
            0
        )

        if self.show_result:
            self._print_results()

        return self._candidates

    def _process_rule(
        self,
        start_state: RuleStartState,
        token_list_index: int,
        call_stack: RuleWithStartTokenList,
        precedence: int,
        indentation: int
    ) -> Set[int]:
        """
        Walks the ATN for a single rule and returns possible token stream positions.
        
        Returns:
            Set of token stream indexes for possible paths
        """
        # Check for shortcut (memoization)
        position_map = self._shortcut_map.get(start_state.ruleIndex)
        if position_map is None:
            position_map = {}
            self._shortcut_map[start_state.ruleIndex] = position_map
        elif token_list_index in position_map:
            if self.show_debug_output:
                logger.debug("=====> shortcut")
            return position_map[token_list_index]

        result: Set[int] = set()

        # Get or compute follow sets
        parser_class_name = self.parser.__class__.__name__
        sets_per_state = self._follow_sets_by_atn.get(parser_class_name)
        if sets_per_state is None:
            sets_per_state = {}
            self._follow_sets_by_atn[parser_class_name] = sets_per_state

        follow_sets = sets_per_state.get(start_state.stateNumber)
        if follow_sets is None:
            stop_state = self.atn.ruleToStopState[start_state.ruleIndex]
            follow_sets = self._determine_follow_sets(start_state, stop_state)
            sets_per_state[start_state.stateNumber] = follow_sets

        # Get starting token index
        start_token_index = self._tokens[token_list_index].tokenIndex

        call_stack.append(RuleWithStartToken(
            start_token_index=start_token_index,
            rule_index=start_state.ruleIndex
        ))

        # Handle caret position
        if token_list_index >= len(self._tokens) - 1:
            if start_state.ruleIndex in self.preferred_rules:
                self._translate_stack_to_rule_index(call_stack)
            else:
                # Process follow sets
                for follow_set in follow_sets.sets:
                    full_path = call_stack.copy()
                    
                    follow_set_path = [
                        RuleWithStartToken(
                            start_token_index=start_token_index,
                            rule_index=path_rule
                        )
                        for path_rule in follow_set.path
                    ]
                    
                    full_path.extend(follow_set_path)
                    
                    if not self._translate_stack_to_rule_index(full_path):
                        for symbol in follow_set.intervals.toArray():
                            if symbol not in self.ignored_tokens:
                                if self.show_debug_output:
                                    logger.debug(f"=====> collected: {self.vocabulary.getDisplayName(symbol)}")
                                
                                if symbol not in self._candidates.tokens:
                                    self._candidates.tokens[symbol] = follow_set.following
                                else:
                                    # Multiple following lists for same symbol
                                    if self._candidates.tokens[symbol] != follow_set.following:
                                        self._candidates.tokens[symbol] = []

            if not follow_sets.is_exhaustive:
                result.add(token_list_index)

            call_stack.pop()
            return result

        else:
            # Check if we can process this rule
            current_symbol = self._tokens[token_list_index].type
            if follow_sets.is_exhaustive and not follow_sets.combined.contains(current_symbol):
                call_stack.pop()
                return result

        # Handle left recursive rules
        if start_state.isLeftRecursiveRule:
            self._precedence_stack.append(precedence)

        # Process the rule using pipeline
        state_pipeline: List[PipelineEntry] = []
        state_pipeline.append(PipelineEntry(
            state=start_state,
            token_list_index=token_list_index
        ))

        while state_pipeline:
            current_entry = state_pipeline.pop()
            self._states_processed += 1

            current_symbol = self._tokens[current_entry.token_list_index].type
            at_caret = current_entry.token_list_index >= len(self._tokens) - 1

            if self.show_debug_output:
                self._print_debug_info(indentation, current_entry, current_symbol)

            # Handle rule stop state
            if current_entry.state.stateType == ATNState.RULE_STOP:
                result.add(current_entry.token_list_index)
                continue

            # Process transitions
            for transition in current_entry.state.transitions:
                self._process_transition(
                    transition, 
                    current_entry, 
                    call_stack, 
                    state_pipeline, 
                    at_caret, 
                    indentation
                )

        # Clean up
        if start_state.isLeftRecursiveRule:
            self._precedence_stack.pop()

        call_stack.pop()
        position_map[token_list_index] = result
        return result

    def _process_transition(
        self,
        transition: Transition,
        current_entry: PipelineEntry,
        call_stack: RuleWithStartTokenList,
        state_pipeline: List[PipelineEntry],
        at_caret: bool,
        indentation: int
    ) -> None:
        """Process a single ATN transition."""
        if transition.transitionType == Transition.RULE:
            rule_transition = transition
            end_status = self._process_rule(
                transition.target,
                current_entry.token_list_index,
                call_stack,
                rule_transition.precedence,
                indentation + 1
            )
            
            for position in end_status:
                state_pipeline.append(PipelineEntry(
                    state=rule_transition.followState,
                    token_list_index=position
                ))
                
        elif transition.transitionType == Transition.PREDICATE:
            if self._check_predicate(transition):
                state_pipeline.append(PipelineEntry(
                    state=transition.target,
                    token_list_index=current_entry.token_list_index
                ))
                
        elif transition.transitionType == Transition.PRECEDENCE:
            pred_transition = transition
            if (pred_transition.precedence >= 
                self._precedence_stack[-1] if self._precedence_stack else 0):
                state_pipeline.append(PipelineEntry(
                    state=transition.target,
                    token_list_index=current_entry.token_list_index
                ))
                
        elif transition.transitionType == Transition.WILDCARD:
            if at_caret:
                if not self._translate_stack_to_rule_index(call_stack):
                    for token in range(Token.MIN_USER_TOKEN_TYPE, self.atn.maxTokenType + 1):
                        if token not in self.ignored_tokens:
                            self._candidates.tokens[token] = []
            else:
                state_pipeline.append(PipelineEntry(
                    state=transition.target,
                    token_list_index=current_entry.token_list_index + 1
                ))
                
        else:
            # Handle epsilon and labeled transitions
            if transition.isEpsilon:
                state_pipeline.append(PipelineEntry(
                    state=transition.target,
                    token_list_index=current_entry.token_list_index
                ))
            else:
                label_set = transition.label
                if label_set and len(label_set) > 0:
                    if transition.transitionType == Transition.NOT_SET:
                        label_set = label_set.complement(
                            Token.MIN_USER_TOKEN_TYPE, 
                            self.atn.maxTokenType
                        )
                    
                    if at_caret:
                        if not self._translate_stack_to_rule_index(call_stack):
                            for symbol in label_set.toArray():
                                if symbol not in self.ignored_tokens:
                                    following = self._get_following_tokens(transition)
                                    if symbol not in self._candidates.tokens:
                                        self._candidates.tokens[symbol] = following
                                    elif self._candidates.tokens[symbol] != following:
                                        self._candidates.tokens[symbol] = []
                    else:
                        current_symbol = self._tokens[current_entry.token_list_index].type
                        if label_set.contains(current_symbol):
                            state_pipeline.append(PipelineEntry(
                                state=transition.target,
                                token_list_index=current_entry.token_list_index + 1
                            ))

    def _check_predicate(self, transition: PredicateTransition) -> bool:
        """Check if a predicate transition evaluates to true."""
        try:
            return transition.getPredicate().evaluate(self.parser, ParserRuleContext.EMPTY)
        except:
            return True  # Default to true if evaluation fails

    def _translate_stack_to_rule_index(self, rule_stack: RuleWithStartTokenList) -> bool:
        """
        Convert rule stack to preferred rule index if possible.
        
        Returns:
            True if any stack entry was converted to a preferred rule
        """
        if not self.preferred_rules:
            return False

        if self.translate_rules_top_down:
            # Process from lowest to highest rule level
            for i in range(len(rule_stack) - 1, -1, -1):
                if self._translate_to_rule_index(i, rule_stack):
                    return True
        else:
            # Process from highest to lowest rule level
            for i in range(len(rule_stack)):
                if self._translate_to_rule_index(i, rule_stack):
                    return True

        return False

    def _translate_to_rule_index(self, i: int, rule_stack: RuleWithStartTokenList) -> bool:
        """
        Check if a specific rule in the stack matches preferred rules.
        
        Returns:
            True if the rule was added to candidates
        """
        rule_info = rule_stack[i]
        rule_index = rule_info.rule_index
        
        if rule_index in self.preferred_rules:
            path = [entry.rule_index for entry in rule_stack[:i]]
            
            # Check for duplicates
            add_new = True
            for existing_rule_index, existing_rule in self._candidates.rules.items():
                if (existing_rule_index == rule_index and 
                    len(existing_rule.rule_list) == len(path) and
                    existing_rule.rule_list == path):
                    add_new = False
                    break

            if add_new:
                self._candidates.rules[rule_index] = CandidateRule(
                    start_token_index=rule_info.start_token_index,
                    rule_list=path
                )
                
                if self.show_debug_output:
                    logger.debug(f"=====> collected: {self.rule_names[rule_index]}")

            return True

        return False

    def _get_following_tokens(self, transition: Transition) -> List[int]:
        """Get tokens that directly follow the given transition."""
        result = []
        pipeline = [transition.target]

        while pipeline:
            state = pipeline.pop()
            
            for outgoing in state.transitions:
                if outgoing.transitionType == Transition.ATOM:
                    if not outgoing.isEpsilon:
                        label_list = outgoing.label.toArray()
                        if len(label_list) == 1 and label_list[0] not in self.ignored_tokens:
                            result.append(label_list[0])
                            pipeline.append(outgoing.target)
                    else:
                        pipeline.append(outgoing.target)

        return result

    def _determine_follow_sets(self, start: ATNState, stop: ATNState) -> FollowSetsHolder:
        """Determine follow sets for the given ATN states."""
        sets = []
        state_stack = []
        rule_stack = []
        
        is_exhaustive = self._collect_follow_sets(start, stop, sets, state_stack, rule_stack)

        # Combine all sets for quick hit tests
        combined = IntervalSet()
        for follow_set in sets:
            combined.addSet(follow_set.intervals)

        return FollowSetsHolder(
            sets=sets,
            combined=combined,
            is_exhaustive=is_exhaustive
        )

    def _collect_follow_sets(
        self,
        state: ATNState,
        stop_state: ATNState,
        follow_sets: List[FollowSetWithPath],
        state_stack: List[ATNState],
        rule_stack: List[int]
    ) -> bool:
        """Recursively collect follow sets."""
        if state in state_stack:
            return True

        state_stack.append(state)

        if state == stop_state or state.stateType == ATNState.RULE_STOP:
            state_stack.pop()
            return False

        is_exhaustive = True
        
        for transition in state.transitions:
            if transition.transitionType == Transition.RULE:
                rule_transition = transition
                if rule_transition.target.ruleIndex in rule_stack:
                    continue

                rule_stack.append(rule_transition.target.ruleIndex)
                rule_exhaustive = self._collect_follow_sets(
                    transition.target, stop_state, follow_sets, state_stack, rule_stack
                )
                rule_stack.pop()

                if not rule_exhaustive:
                    next_exhaustive = self._collect_follow_sets(
                        rule_transition.followState, stop_state, follow_sets, state_stack, rule_stack
                    )
                    is_exhaustive = is_exhaustive and next_exhaustive

            elif transition.transitionType == Transition.PREDICATE:
                if self._check_predicate(transition):
                    next_exhaustive = self._collect_follow_sets(
                        transition.target, stop_state, follow_sets, state_stack, rule_stack
                    )
                    is_exhaustive = is_exhaustive and next_exhaustive

            elif transition.isEpsilon:
                next_exhaustive = self._collect_follow_sets(
                    transition.target, stop_state, follow_sets, state_stack, rule_stack
                )
                is_exhaustive = is_exhaustive and next_exhaustive

            elif transition.transitionType == Transition.WILDCARD:
                follow_set = FollowSetWithPath(
                    intervals=IntervalSet.of(Token.MIN_USER_TOKEN_TYPE, self.atn.maxTokenType),
                    path=rule_stack.copy(),
                    following=[]
                )
                follow_sets.append(follow_set)

            else:
                label = transition.label
                if label and len(label) > 0:
                    if transition.transitionType == Transition.NOT_SET:
                        label = label.complement(Token.MIN_USER_TOKEN_TYPE, self.atn.maxTokenType)
                    
                    follow_set = FollowSetWithPath(
                        intervals=label,
                        path=rule_stack.copy(),
                        following=self._get_following_tokens(transition)
                    )
                    follow_sets.append(follow_set)

        state_stack.pop()
        return is_exhaustive

    def _print_results(self) -> None:
        """Print debug results."""
        print(f"States processed: {self._states_processed}")
        print("\n\nCollected rules:\n")
        
        for rule_index, rule_info in self._candidates.rules.items():
            path = " ".join(self.rule_names[r] for r in rule_info.rule_list)
            print(f"{self.rule_names[rule_index]}, path: {path}")

        sorted_tokens = set()
        for token_type, following in self._candidates.tokens.items():
            value = self.vocabulary.getDisplayName(token_type) or ""
            for follow_token in following:
                value += " " + self.vocabulary.getDisplayName(follow_token)
            sorted_tokens.add(value)

        print("\n\nCollected tokens:\n")
        for symbol in sorted(sorted_tokens):
            print(symbol)
        print("\n\n")

    def _print_debug_info(self, indentation: int, entry: PipelineEntry, symbol: int) -> None:
        """Print debug information about current processing state."""
        indent = "  " * indentation
        state_type = self._atn_state_type_map[entry.state.stateType]
        print(f"{indent}State: {entry.state.stateNumber} ({state_type}), token: {symbol}")