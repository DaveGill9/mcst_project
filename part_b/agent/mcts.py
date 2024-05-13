from referee.game import PlayerColor, Action, PlaceAction, Coord
import random, math

BOARD_SIZE = 11

class TreeNode:
    def __init__(self, state):
        self.state = state
        self.parent = None
        self.children = []
        self.visits = 0
        self.wins = 0

    # Propagate children list
    def expand(self):
        possible_states = self.state.get_possible_states(self.state.iterations)
        for state in possible_states:
            child_node = TreeNode(state)
            child_node.state.iterations = self.state.iterations
            child_node.parent = self
            self.children.append(child_node)

    # Select child to explore in MCTS with UCB1😼
    def select_child(self):
        if self.visits == 0:    #Can't take log(0). Never been down this path before, so randomly choose a child
            return random.choice(self.children)
        else:
            ucb1_values = []
            for child in self.children:
                if child.visits == 0:
                    ucb1_values.append(float('inf'))  # Set to infinity if child has not been visited yet
                else:
                    exploration_factor = 3  # Exploration constant for UCB1
                    exploitation_term = child.wins / child.visits
                    exploration_term = exploration_factor * math.sqrt(math.log(self.visits) / child.visits)
                    ucb1_value = exploitation_term + exploration_term
                    ucb1_values.append(ucb1_value)

            # Select the child with the highest UCB1 value
            selected_index = ucb1_values.index(max(ucb1_values))
            return self.children[selected_index]
    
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
    def search(self, num_iterations, sim):
        for i in range(num_iterations * sim):
            self.root.state.iterations = num_iterations
            end_node = self.simulate_playout()
            self.back_propagate(end_node)

        best_child = self.best_move()
        return best_child.state.action

    # Implement simulation strategy ⭐
    def simulate_playout(self):
        current_node = self.root
        while current_node.state.is_terminal == None:
            if not current_node.children:
                current_node.expand()
                # If no more children after expansion, game must be terminal set winner
                if len(current_node.children) == 0: 
                    # winner = current_node.state.count_colours()
                    winner = current_node.state.colour.opponent
                    current_node.state.is_terminal = winner
                    return current_node
            # Check if a child is terminal
            for child in current_node.children:
                if child.state.is_terminal != None:
                    return child
            current_node = current_node.select_child()
        return current_node

    # Back propagate all the way up ⭐
    def back_propagate(self, node):
        winner = node.state.is_terminal
        while node:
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
    
    # Method to update the MCTS tree based on action. Check for all orders of action ⭐
    def update_tree(self, action):
        # Search for the child node corresponding to the action
        for child in self.root.children:
            if child.state.action.coords == action.coords:
                self.root = child
                self.root.parent = None  # Make the child node the new root
                self.root.state.is_terminal = None # If this was a terminal state, reset so it isn't ⭐
                print(self.root.state.render_board(self.root.state.board, None, True))
                return
            
        # Can't find child node corresponding to action, so make new node (theoretically only ever happening once):
        board = self.root.state.board
        colour = self.root.state.colour
        new_node = TreeNode(State(board, action, colour).update_state(action.coords))
        new_node.state.is_terminal = None
        self.root = new_node
        print(self.root.state.render_board(self.root.state.board, None, True))
        
    
class State:

    def __init__(self, board, action, PlayerColor):
        self.board = board
        self.action = action
        self.colour = PlayerColor
        self.is_terminal = None 
        self.iterations = 0

    # Called on TreeNode.expand
    def get_possible_states(self, iterations):
        possible_states = set()
        curr_board = self.board
        board_items = list(curr_board.items())
        if len(board_items) <= 70:
            while len(possible_states) <= iterations:
                coord, coord_colour = random.choice(board_items)
                if (coord_colour != self.colour):
                    potential_placements = list(self.potential_placements(coord, curr_board))
                    test_coord = random.choice(potential_placements)
                    tetrominoes = Tetromino.get_all_tetrominos(test_coord)
                    tetromino = random.choice(tetrominoes)
                    if self.valid_placement(tetromino):
                        new_state = self.update_state(tetromino)
                        if new_state != None: 
                            possible_states.add(new_state)
            return possible_states
        else:
            for coord, coord_colour in curr_board.items():
                if (coord_colour != self.colour):
                    for test_coord in list(self.potential_placements(coord, curr_board)):
                        for tetromino in Tetromino.get_all_tetrominos(test_coord):
                            if self.valid_placement(tetromino):
                                new_state = self.update_state(tetromino)
                                if new_state != None: 
                                    possible_states.add(new_state)
                            if len(possible_states) == iterations:
                                return possible_states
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
    def valid_placement(self, tetromino: list):
        curr_board = self.board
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
                    if adj_coord in curr_board and curr_board[adj_coord] != self.colour:
                        adjacent = True
        return adjacent

    def count_colours(self):
        board = self.board
        colours_list = list(board.values())
        red_blocks = colours_list.count(PlayerColor.RED)
        blue_blocks = colours_list.count(PlayerColor.BLUE)
        if red_blocks > blue_blocks:
            return PlayerColor.RED
        elif blue_blocks > red_blocks:
            return PlayerColor.BLUE
        else:
            return self.colour

    # Logic to update the state with a new tetromino placement.
    def update_state(self, tetromino: list):
        rows_to_check = set()
        cols_to_check = set()

        # Prepare new state data
        new_board = self.board.copy()
        c1, c2, c3, c4 = tetromino
        action = PlaceAction(c1,c2,c3,c4)
        for coord in tetromino:
            rows_to_check.add(coord.r)
            cols_to_check.add(coord.c)
            new_board[coord] = self.colour.opponent
        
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
        "Z-V": [Coord(0, 0),
            Coord(0, 0).down(1),
            Coord(0, 0).down(1).left(1),
            Coord(0, 0).down(2).left(1)
        ],
        "Z-H": [
            Coord(0, 0),
            Coord(0, 0).left(1),
            Coord(0, 0).left(1).up(1),
            Coord(0, 0).left(2).up(1)
        ],
        "S-V": [
            Coord(0, 0),
            Coord(0, 0).up(1),
            Coord(0, 0).up(1).left(1),
            Coord(0, 0).up(2).left(1)
        ],
        "S-H": [
            Coord(0, 0),
            Coord(0, 0).right(1),
            Coord(0, 0).right(1).up(1),
            Coord(0, 0).right(2).up(1)
        ],
        "J-L": [
            Coord(0, 0),
            Coord(0, 0).up(1),
            Coord(0, 0).up(1).left(1),
            Coord(0, 0).up(1).left(2)
        ],
        "J-D": [
            Coord(0, 0),
            Coord(0, 0).left(1),
            Coord(0, 0).left(1).down(1),
            Coord(0, 0).left(1).down(2)
        ],
        "J-R": [
            Coord(0, 0),
            Coord(0, 0).down(1),
            Coord(0, 0).down(1).right(1),
            Coord(0, 0).down(1).right(2)
        ],
        "J-U": [
            Coord(0, 0),
            Coord(0, 0).right(1),
            Coord(0, 0).right(1).up(1),
            Coord(0, 0).right(1).up(2)
        ],
        "L-L": [
            Coord(0, 0),
            Coord(0, 0).down(1),
            Coord(0, 0).down(1).left(1),
            Coord(0, 0).down(1).left(2)
        ],
        "L-D": [
            Coord(0, 0),
            Coord(0, 0).right(1),
            Coord(0, 0).right(1).down(1),
            Coord(0, 0).right(1).down(2)
        ],
        "L-R": [
            Coord(0, 0),
            Coord(0, 0).up(1),
            Coord(0, 0).up(1).right(1),
            Coord(0, 0).up(1).right(2)
        ],
        "L-U": [
            Coord(0, 0),
            Coord(0, 0).left(1),
            Coord(0, 0).left(1).up(1),
            Coord(0, 0).left(1).up(2)
        ],
        "T-L": [
            Coord(0, 0),
            Coord(0, 0).left(1),
            Coord(0, 0).left(1).up(1),
            Coord(0, 0).left(1).down(1)
        ],
        "T-D": [
            Coord(0, 0),
            Coord(0, 0).down(1),
            Coord(0, 0).down(1).left(1),
            Coord(0, 0).down(1).right(1)
        ],
        "T-R": [
            Coord(0, 0),
            Coord(0, 0).right(1),
            Coord(0, 0).right(1).down(1),
            Coord(0, 0).right(1).up(1)
        ],
        "T-U": [
            Coord(0, 0),
            Coord(0, 0).up(1),
            Coord(0, 0).up(1).right(1),
            Coord(0, 0).up(1).left(1)
        ],
        "I-V": [
            Coord(0, 0),
            Coord(0, 0).down(1),
            Coord(0, 0).down(2),
            Coord(0, 0).down(3)
        ],
        "I-H": [
            Coord(0, 0),
            Coord(0, 0).right(1),
            Coord(0, 0).right(2),
            Coord(0, 0).right(3)
        ],
        "O": [
            Coord(0, 0),
            Coord(0, 0).right(1),
            Coord(0, 0).down(1),
            Coord(0, 0).right(1).down(1)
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