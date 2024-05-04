from typing import Any
import random, math

class TreeNode:
    def __init__(self, state: Any):
        self.state = state
        self.parent = None
        self.children = []
        self.visits = 0
        self.wins = 0

    # Propagate children list
    def expand(self):
        possible_states = self.state.get_possible_states()
        for state in possible_states:
            child_node = TreeNode(state, parent=self)
            self.children.append(child_node)

    # Select child to explore in MCTS with selection strategy (UCB1 in the future)
    def select_child(self):
        selected_child = None
        # implement exploration for child in self.children: 
        return selected_child
    
class MCTS:
    def __init__(self, state):
        self.root = TreeNode(state)

    # Conduct a search (all simulations)
    def search(self, num_iterations):
        for i in range(num_iterations):
            node = self.select(self.root)
            value = self.simulate_playout(node.state)
            self.back_propagate(node, value)

        best_child = self.best_child(self.root)
        return best_child.state

    # Calls select_child on root node
    def select_node_to_expand(self):
        node = self.root
        selected_node = node.select_child()
        return selected_node

    # Implement simulation strategy
    def simulate_playout(self, state):
        result = 0
        # Implement this
        return result

    # Back propagate all the way up
    def back_propagate(self, node, result):
        while node is not None:
            node.visits += 1
            node.wins += result
            node = node.parent

    # Return best move to agent
    def best_move(self):
        # Implement selection of the best child node
        return
    
    # Method to update the MCTS tree based on action
        # NEED TO:
            #1. SEARCH ALL CHILDREN NODES OF MCTS TREE TO FIND THE ONE WITH CORRESPONDING ACTION
            #2. MAKE THIS CHILD THE ROOT  
    def update_tree(self, action):
        # Search for the child node corresponding to the action
        for child in self.root.children:
            if child.state.action == action:
                self.root = child
                self.root.parent = None  # Make the child node the new root
                break
    
class State:
    tetronominoes = [] #implement
    board = {}

    def __init__(self, action):
        self.action = action
        #Put action into board dict

    # Called on TreeNode.expand
    def get_possible_states(self):
        # Generate all possible states resulting from valid placements
        possible_states = []
        for tetromino in self.tetronominoes:
            if self.valid_placement(tetromino):
                new_state = self.update_state(tetromino)
                possible_states.append(State(new_state))
        return possible_states


    # Check if tetronomino placement is valid
    def valid_placement(tetromino):
        #implement
        return


    # Logic to update the state with a new tetromino placement. Used to create children states in get_possible_states
    def update_state(self, placement):
        # Implement the removal of any rows/columns (__init__ handles the adding to board dictionary already)
        return self.state