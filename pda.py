# Pushdown automata implementation
import sys

from transition_function import start_stack, start_state, transition_function

# Each character is one recursive call, so allow longer inputs
sys.setrecursionlimit(20000)

# Function to run the transition function table
# The top of the stack is the END of the list
def transition(curr_state, text, stack):
    if not text:
        return not stack
    if not stack:
        return False

    top = stack[-1]
    transitions = transition_function.get((curr_state, text[0], top))
    if transitions is None:
        transitions = transition_function.get((curr_state, "ε", top), [])

    for next_state, next_top in transitions:
        next_stack = stack[:-1]
        if next_top != "ε":
            next_stack.extend(reversed(next_top))
        if transition(next_state, text[1:], next_stack):
            return True

    return False

# Check a whole input from the start
def check(text):
    return transition(start_state, text, list(reversed(start_stack)))