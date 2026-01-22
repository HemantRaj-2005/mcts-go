"""
Board representation for 5x5 Go game
"""

import numpy as np
from typing import Tuple, List, Optional
from copy import deepcopy

class Board:
    def __init__(self, size: int = 5):
        self.size = size
        self.board = np.zeros((size, size), dtype=int)  # 0=empty, 1=black, 2=white
        self.current_player = 1  # Black starts
        self.pass_count = 0
        self.history = []  # For tracking moves (optional)
        self.last_move = None
    
    def copy(self) -> 'Board':
        """Create a deep copy of the board"""
        new_board = Board(self.size)
        new_board.board = self.board.copy()
        new_board.current_player = self.current_player
        new_board.pass_count = self.pass_count
        new_board.last_move = self.last_move
        return new_board
    
    def get_player_char(self, player: int) -> str:
        """Convert player number to character"""
        if player == 0:
            return '.'
        elif player == 1:
            return '●'  # Black
        else:
            return '○'  # White
    
    def display(self):
        """Print the board state"""
        print(f"Current player: {'Black' if self.current_player == 1 else 'White'}")
        print("  " + " ".join(str(i) for i in range(self.size)))
        
        for i in range(self.size):
            row_display = []
            for j in range(self.size):
                row_display.append(self.get_player_char(self.board[i][j]))
            print(f"{i} " + " ".join(row_display))
    
    def switch_player(self):
        """Switch to the other player"""
        self.current_player = 3 - self.current_player  # Switches 1↔2
    
    def is_on_board(self, pos: Tuple[int, int]) -> bool:
        """Check if position is on board"""
        x, y = pos
        return 0 <= x < self.size and 0 <= y < self.size
    
    def get_empty_positions(self) -> List[Tuple[int, int]]:
        """Get all empty positions on the board"""
        empty = []
        for i in range(self.size):
            for j in range(self.size):
                if self.board[i][j] == 0:
                    empty.append((i, j))
        return empty
    
    def __eq__(self, other):
        if not isinstance(other, Board):
            return False
        return (np.array_equal(self.board, other.board) and 
                self.current_player == other.current_player)
    
    def __hash__(self):
        """Make board hashable for use in dictionaries"""
        return hash((self.board.tobytes(), self.current_player, self.pass_count))