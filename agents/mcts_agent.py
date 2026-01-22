"""
MCTS Agent implementation
"""

from typing import Tuple
import time
from game.board import Board
from game.rules import Rules
from mcts.mcts import MCTS
from utils.config import SIMULATIONS

class MCTSAgent:
    def __init__(self, player: int, simulations: int = SIMULATIONS,
                 time_limit: float = None):
        self.player = player  # 1 for black, 2 for white
        self.simulations = simulations
        self.time_limit = time_limit  # seconds
        self.rules = Rules()
        self.mcts = None
        self.root = None
    
    def get_move(self, board: Board) -> Tuple[int, int]:
        """Get best move for current board state"""
        # Reuse existing tree if possible
        if self.root and self.root.children:
            # Find child node matching current state
            for child in self.root.children.values():
                if child.state == board:
                    self.root = child
                    self.root.parent = None  # Prune tree
                    break
            else:
                # State not in tree, start new search
                self.root = None
        
        if self.root is None:
            self.root = None
        
        # Create new MCTS instance
        self.mcts = MCTS(self.rules, self.simulations)
        
        # Perform search with time limit if specified
        if self.time_limit:
            move = self._time_limited_search(board)
        else:
            # Fixed number of simulations
            self.root = self.mcts.search(board)
            move = self.mcts.best_move(self.root)
        
        return move
    
    def _time_limited_search(self, board: Board) -> Tuple[int, int]:
        """Perform MCTS search with time limit"""
        root = Node(board)
        start_time = time.time()
        simulations_done = 0
        
        while time.time() - start_time < self.time_limit:
            node = self.mcts._select(root)
            winner = self.mcts._simulate(node)
            self.mcts._backpropagate(node, winner)
            simulations_done += 1
        
        print(f"Performed {simulations_done} simulations in {self.time_limit:.1f}s")
        self.root = root
        return self.mcts.best_move(root)
    
    def update_root(self, move: Tuple[int, int]):
        """Update root after opponent's move"""
        if self.root and move in self.root.children:
            self.root = self.root.children[move]
            self.root.parent = None
        else:
            self.root = None