# COMP30024 Artificial Intelligence, Semester 1 2024
# Project Part B: Game Playing Agent

from referee.game import PlayerColor, Action, PlaceAction, Coord
from .mcts import MCTS, State

class Agent:
    """
    This class is the "entry point" for your agent, providing an interface to
    respond to various Tetress game events.`
    """

    def __init__(self, color: PlayerColor, **referee: dict):
        """
        This constructor method runs when the referee instantiates the agent.
        Any setup and/or precomputation should be done here.
        """
        self._color = color
        self.counter = 0
        match color:
            case PlayerColor.RED:
                print("Testing: I am playing as RED")
            case PlayerColor.BLUE:
                print("Testing: I am playing as BLUE")
        
        self.mcts = MCTS() 

    def action(self, **referee: dict) -> Action:
        print('taking action')
        """
        This method is called by the referee each time it is the agent's turn
        to take an action. It must always return an action object. 
        """

        if self.counter < 2:
            match self._color:
                case PlayerColor.RED:
                    print("Testing: RED is playing a PLACE action")
                    return PlaceAction(
                        Coord(9, 1), 
                        Coord(9, 2), 
                        Coord(8, 2), 
                        Coord(8, 3)
                    )
                case PlayerColor.BLUE:
                    print("Testing: BLUE is playing a PLACE action")
                    board = self.mcts.root.state.board
                    action = PlaceAction(Coord(9, 1), Coord(9, 2), Coord(8, 2), Coord(8, 3))
                    for coord in action.coords:
                        if coord in board:        
                            return PlaceAction(
                                        Coord(2, 7), 
                                        Coord(2, 8), 
                                        Coord(1, 8),
                                        Coord(1, 9)
                                    )
                        else:
                            return action

        # Run MCTS to select the best action
        board_pieces = len(self.mcts.root.state.board)
        if board_pieces <= 24:
            iteration = 30
            sim = 1
        elif board_pieces <= 30:
            iteration = 35
            sim = 2
        elif board_pieces <= 49:
            iteration = 37
            sim = 2
        elif board_pieces <= 84:
            iteration = 40
            sim = 3
        elif board_pieces <= 92:
            iteration = 60
            sim = 5
        else:
            iteration = 100
            sim = 5
        selected_action = self.mcts.search(iteration, sim)


        print(referee["time_remaining"], iteration)
        return selected_action

    def update(self, color: PlayerColor, action: Action, **referee: dict):
        print("updating", self._color)
        """
        This method is called by the referee after an agent has taken their
        turn. You should use it to update the agent's internal game state. 
        """

        # There is only one action type, PlaceAction
        place_action: PlaceAction = action
        self.counter += 1
        if self.counter <= 2:
            self.mcts.start(place_action.coords, color)    
            c1, c2, c3, c4 = place_action.coords
            print(f"Testing: {color} played PLACE action: {c1}, {c2}, {c3}, {c4}")
        else:
            self.mcts.update_tree(action)
        




        

