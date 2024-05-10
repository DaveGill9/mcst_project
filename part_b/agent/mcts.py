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
            child_node = TreeNode(state)
            child_node.parent = self
            self.children.append(child_node)

    # Select child to explore in MCTS with random selection strategy (UCB1 in the future) 😼
    def select_child(self):
        return random.choice(self.children)
    
class MCTS:
    def __init__(self):
        self.root = None

    def start(self, action, colour):
        if self.root == None:
            board = {}
            for coord in action:
                board[coord] = colour
            self.root = TreeNode(State(board, action, colour))
        else:
            curr_state = self.root.state
            curr_state.action = action
            curr_state.colour = colour
            for coord in action:
                curr_state.board[coord] = colour


    # Conduct a search (all simulations) ⭐
    def search(self, num_iterations):
        for i in range(num_iterations):
            # node = self.select_node_to_expand() # DELETE THIS I THINK
            end_node = self.simulate_playout(self.root)
            self.back_propagate(end_node)

        best_child = self.best_child(self.root)
        return best_child.state

    #DELETE THIS AS WELL I THINK
    # # Calls select_child on root node
    # def select_node_to_expand(self):
    #     node = self.root
    #     selected_node = node.select_child()
    #     return selected_node

    # Implement simulation strategy ⭐
    def simulate_playout(self, node):
        current_node  = node
        while not current_node.state.is_terminal: #GOTTA MAKE THIS ATTRIBUTE. Ok so make it an attribute, that's normally None  but is set to playercolor red/blue in update_state if a line/colum ngets removed. and if the node becomes root node,  set it back to None. :D
            if current_node.children == []:
                current_node.expand()
            current_node = current_node.select_child()
        return current_node

    # Back propagate all the way up ⭐
    def back_propagate(self, node):
        winner = node.state.is_terminal
        while node is not None:
            node.visits += 1
            if node.state.colour == winner: # Not necessarily be true for even for the terminal state
                node.wins += 1
            node = node.parent

    # Return best move to agent by finding child node with best win percentage ⭐
    def best_move(self):
        best_child = None
        best_win_rate = -1
        for child in self.root.children:
            # Calculate win rate for child node
            if child.visits > 0:
                win_rate = child.wins / child.visits
            else:
                # If the child has not been visited, consider win rate as 0
                win_rate = 0

            if win_rate > best_win_rate:
                best_child = child
                best_win_rate = win_rate
        return best_child
    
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
                self.root.state.is_terminal = None # If this was a terminal state, reset so it isn't ⭐
                break
    
class State:

    def __init__(self, board, action, PlayerColor):
        self.board = board
        self.action = action
        self.colour = PlayerColor
        self.is_terminal = None 

    # Called on TreeNode.expand
    def get_possible_states(curr_state):
        possible_states = []
        curr_board = curr_state.board
        for coord, coord_colour in curr_board.items():
            if (coord_colour != curr_state.colour):
                for test_coord in list(curr_state.potential_placements(coord, curr_board)):
                    # Tetromino is just a list of 4 coordinates
                    for tetromino in Tetromino.get_all_tetrominos(test_coord):
                        if curr_state.valid_placement(tetromino, curr_state):
                            new_state = curr_state.update_state(tetromino)
                            if new_state != None: 
                                possible_states.append(new_state)
        return possible_states

    # get all possible placement coords
    def potential_placements(self, coord: Coord, curr_board: dict):
        coord_list = set()
        for r_offset in range(-4, 4 + 1):
            for c_offset in range(-4, 4 + 1):
                if abs(r_offset) + abs(c_offset) <= 4:
                    new_coord = Coord((coord.r + r_offset) % BOARD_SIZE, (coord.c + c_offset) % BOARD_SIZE)
                    if new_coord not in curr_board:
                        coord_list.add(new_coord)
        return coord_list

    # Check if tetronomino placement is valid
    def valid_placement(self, tetromino: list, curr_state):
        curr_board = curr_state.board
        adjacent = False
        for coord in tetromino:
            # If coord already occupied on board return false
            if coord in curr_board:
                return False
            
            # Check if any valid adjacent blocks 
            if not adjacent:
                adjacent_list = [
                    Coord(0, 0).up(1).__add__(coord), 
                    Coord(0, 0).down(1).__add__(coord), 
                    Coord(0, 0).left(1).__add__(coord),
                    Coord(0, 0).right(1).__add__(coord)
                ]
                for adj_coord in adjacent_list:
                    if adj_coord in curr_board and curr_board[adj_coord] != curr_state.colour:
                        adjacent = True
        return adjacent


    # Logic to update the state with a new tetromino placement.
    def update_state(self, tetromino: list):
        rows_to_check = set()
        cols_to_check = set()
        # Debug
        print("Old:", self.colour)
        print(self.render_board(self.board, None, True))

        # Prepare new state data
        new_board = self.board.copy()
        c1, c2, c3, c4 = tetromino
        action = PlaceAction(c1,c2,c3,c4)
        for coord in tetromino:
            rows_to_check.add(coord.r)
            cols_to_check.add(coord.c)
            new_board[coord] = self.colour.opponent
        
        # Debug
        print("New:")
        print(self.render_board(new_board, None, True))
        
        # Check rows & cols of added tetromino for complete lines
        rows_to_remove = rows_to_check.copy()
        cols_to_remove = cols_to_check.copy()
        for row in rows_to_check:
            for c in range(BOARD_SIZE):
                if Coord(row,c) not in new_board:
                    rows_to_remove.remove(row)
                    break 
        for col in cols_to_check:
            for r in range(BOARD_SIZE):
                if Coord(r,col) not in new_board:
                    cols_to_remove.remove(col) 
                    break
        
        # Removes lines from new board
        colours_removed = {PlayerColor.RED: 0, PlayerColor.BLUE: 0}
        for row in rows_to_remove:
            for c in range(BOARD_SIZE):
                if c not in cols_to_remove:
                    colours_removed[new_board[Coord(row, c)]] += 1
                    new_board.pop(Coord(row, c))
        for col in cols_to_remove:
            for r in range(BOARD_SIZE):
                colours_removed[new_board[Coord(r, col)]] += 1
                new_board.pop(Coord(r, col))

        new_state = State(new_board, action, self.colour.opponent)

        if len(rows_to_remove) != 0 or len(cols_to_remove) != 0:
            if colours_removed[PlayerColor.RED] == colours_removed[PlayerColor.BLUE]:
                new_state.is_terminal = self.colour.opponent
            else:
                new_state.is_terminal = min(colours_removed, key=colours_removed.get)

        return new_state
    
    def apply_ansi(
        self,
        text: str, 
        bold: bool = True, 
        color: str | None = None
    ):

        bold_code = "\033[1m" if bold else ""
        color_code = ""
        if color == "r":
            color_code = "\033[31m"
        if color == "b":
            color_code = "\033[34m"
        return f"{bold_code}{color_code}{text}\033[0m"
    
    def render_board(
        self,
        board: dict[Coord, PlayerColor], 
        target: Coord | None = None,
        ansi: bool = False
    ) -> str:

        output = ""
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if board.get(Coord(r, c), None):
                    is_target = target is not None and Coord(r, c) == target
                    color = board[Coord(r, c)]
                    color = "r" if color == PlayerColor.RED else "b"
                    text = f"{color}" if not is_target else f"{color.upper()}"
                    if ansi:
                        output += self.apply_ansi(text, bold = False, color=color)
                    else:
                        output += text
                else:
                    output += "."
                output += " "
            output += "\n"
        return output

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

    def get_all_tetrominos(coord: Coord):
        shape_list = []
        for tetromino in Tetromino.variations.values():
            return_shape = []
            for pos in tetromino:
                return_shape.append(coord.__add__(pos))
            shape_list.append(return_shape)
        return shape_list