from typing import Any
from referee.game import PlayerColor, Action, PlaceAction, Coord
import random, math

BOARD_SIZE = 11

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

    def __init__(self, board, action, PlayerColor):
        self.board = board
        self.action = action
        self.colour = PlayerColor
        #Put action into board dict

    # Called on TreeNode.expand
    def get_possible_states(curr_state):
        possible_states = []
        curr_board = curr_state.board
        for coord, coord_colour in curr_board.items():
            if (coord_colour == curr_state.colour):
                for test_coord in curr_state.potential_placements(coord, curr_board):
                    # Tetromino is just a list of 4 coordinates
                    for tetromino in Tetromino.get_all_tetrominos(test_coord):
                        if curr_state.valid_placement(tetromino, curr_state):
                            new_state = curr_state.update_state(tetromino)
                            possible_states.append(State(new_state))
        return possible_states

    # get all possible placement coords
    def potential_placements(coord: Coord, curr_board: dict):
        coord_list = set()
        for r_offset in range(-4, 4 + 1):
            for c_offset in range(-4, 4 + 1):
                if abs(r_offset) + abs(c_offset) <= 4:
                    new_coord = Coord((coord.r + r_offset) % BOARD_SIZE, (coord.c + c_offset) % BOARD_SIZE)
                    if new_coord not in curr_board:
                        coord_list.add(new_coord)
        return coord_list

    # Check if tetronomino placement is valid
    def valid_placement(tetromino: list, curr_state):
        curr_board = curr_state.board
        adjacent = False
        for coord in tetromino:
            # If coord already occupied on board return false
            if coord in curr_board:
                return False
            
            # Check if any valid adjacent blocks 
            if not adjacent:
                adjacent_list = [
                    coord.copy().up(1), 
                    coord.copy().down(1), 
                    coord.copy().left(1),
                    coord.copy().right(1)
                ]
                for adj_coord in adjacent_list:
                    if adj_coord in curr_board and curr_board[adj_coord] == curr_state.color:
                        adjacent = True
        return adjacent


    # Logic to update the state with a new tetromino placement. Used to create children states in get_possible_states
    def update_state(tetromino: list, curr_state):
        new_board = curr_state.board.copy()
        for c1, c2, c3, c4 in tetromino:
            action = PlaceAction(c1,c2,c3,c4)
        for coord in tetromino:
            if coord not in new_board:
                new_board[coord] = curr_state.colour
        # remove line code here
        return State(new_board, action, curr_state.colour)
    
class Tetromino:

    variations = {
        "O": [
            Coord(0, 0),
            Coord(0, 0).right(1),
            Coord(0, 0).down(1),
            Coord(0, 0).right(1).down(1)
        ],
        "I-H": [
            Coord(0, 0),
            Coord(0, 0).right(1),
            Coord(0, 0).right(2),
            Coord(0, 0).right(3)
        ],
        "I-V": [
            Coord(0, 0),
            Coord(0, 0).down(1),
            Coord(0, 0).down(2),
            Coord(0, 0).down(3)
        ],
        "T-U": [
            Coord(0, 0),
            Coord(0, 0).up(1),
            Coord(0, 0).up(1).right(1),
            Coord(0, 0).up(1).left(1)
        ],
        "T-R": [
            Coord(0, 0),
            Coord(0, 0).right(1),
            Coord(0, 0).right(1).down(1),
            Coord(0, 0).right(1).up(1)
        ],
        "T-D": [
            Coord(0, 0),
            Coord(0, 0).down(1),
            Coord(0, 0).down(1).left(1),
            Coord(0, 0).down(1).right(1)
        ],
        "T-L": [
            Coord(0, 0),
            Coord(0, 0).left(1),
            Coord(0, 0).left(1).up(1),
            Coord(0, 0).left(1).down(1)
        ],
        "L-U": [
            Coord(0, 0),
            Coord(0, 0).left(1),
            Coord(0, 0).left(1).up(1),
            Coord(0, 0).left(1).up(2)
        ],
        "L-R": [
            Coord(0, 0),
            Coord(0, 0).up(1),
            Coord(0, 0).up(1).right(1),
            Coord(0, 0).up(1).right(2)
        ],
        "L-D": [
            Coord(0, 0),
            Coord(0, 0).right(1),
            Coord(0, 0).right(1).down(1),
            Coord(0, 0).right(1).down(2)
        ],
        "L-L": [
            Coord(0, 0),
            Coord(0, 0).down(1),
            Coord(0, 0).down(1).left(1),
            Coord(0, 0).down(1).left(2)
        ],
        "J-U": [
            Coord(0, 0),
            Coord(0, 0).right(1),
            Coord(0, 0).right(1).up(1),
            Coord(0, 0).right(1).up(2)
        ],
        "J-R": [
            Coord(0, 0),
            Coord(0, 0).down(1),
            Coord(0, 0).down(1).right(1),
            Coord(0, 0).down(1).right(2)
        ],
        "J-D": [
            Coord(0, 0),
            Coord(0, 0).left(1),
            Coord(0, 0).left(1).down(1),
            Coord(0, 0).left(1).down(2)
        ],
        "J-L": [
            Coord(0, 0),
            Coord(0, 0).up(1),
            Coord(0, 0).up(1).left(1),
            Coord(0, 0).up(1).left(2)
        ],
        "S-H": [
            Coord(0, 0),
            Coord(0, 0).right(1),
            Coord(0, 0).right(1).up(1),
            Coord(0, 0).right(2).up(1)
        ],
        "S-V": [
            Coord(0, 0),
            Coord(0, 0).up(1),
            Coord(0, 0).up(1).left(1),
            Coord(0, 0).up(2).left(1)
        ],
        "Z-H": [
            Coord(0, 0),
            Coord(0, 0).left(1),
            Coord(0, 0).left(1).up(1),
            Coord(0, 0).left(2).up(1)
        ],
        "Z-V": [Coord(0, 0),
            Coord(0, 0).down(1),
            Coord(0, 0).down(1).left(1),
            Coord(0, 0).down(2).left(1)
        ]
    }

    def get_all_tetrominos(self, coord: Coord):
        return_shape = []
        for tetromino in Tetromino.variations.values():
            for pos in tetromino:
                return_shape.append(coord.__add__(pos))