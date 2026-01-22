"""
Go game rules implementation
"""

from typing import Tuple, List, Set, Optional
import numpy as np
from .board import Board
from utils.config import PASS_ACTION, KOMI

class Rules:
    def __init__(self, board_size: int = 5):
        self.board_size = board_size
    
    def get_legal_moves(self, board: Board) -> List[Tuple[int, int]]:
        """Get all legal moves including pass"""
        legal_moves = []
        
        # Pass is always legal
        legal_moves.append(PASS_ACTION)
        
        # Check each empty position
        for i in range(self.board_size):
            for j in range(self.board_size):
                if board.board[i][j] == 0 and self.is_legal_move(board, (i, j)):
                    legal_moves.append((i, j))
        
        return legal_moves
    
    def is_legal_move(self, board: Board, move: Tuple[int, int]) -> bool:
        """Check if a move is legal (Ko rule simplified)"""
        if move == PASS_ACTION:
            return True
        
        x, y = move
        if not (0 <= x < self.board_size and 0 <= y < self.board_size):
            return False
        if board.board[x][y] != 0:
            return False
        
        # Create a temporary board to check captures
        temp_board = board.copy()
        player = temp_board.current_player
        
        # Place the stone
        temp_board.board[x][y] = player
        
        # Check if the move captures any stones
        captured = self._get_captured_stones(temp_board, player, x, y)
        if captured:
            # Move is legal if it captures stones
            return True
        
        # Check if the placed stone has liberties
        if self._has_liberties(temp_board, x, y, player, set()):
            return True
        
        return False
    
    def _has_liberties(self, board: Board, x: int, y: int, player: int, 
                      visited: Set[Tuple[int, int]]) -> bool:
        """Check if a stone or group has liberties"""
        if (x, y) in visited:
            return False
        visited.add((x, y))
        
        # Check all adjacent positions
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nx, ny = x + dx, y + dy
            
            if 0 <= nx < self.board_size and 0 <= ny < self.board_size:
                if board.board[nx][ny] == 0:
                    return True
                elif board.board[nx][ny] == player:
                    if self._has_liberties(board, nx, ny, player, visited):
                        return True
        
        return False
    
    def _get_captured_stones(self, board: Board, player: int, 
                            x: int, y: int) -> List[Tuple[int, int]]:
        """Get all stones captured by placing a stone at (x, y)"""
        captured = []
        opponent = 3 - player
        
        # Check adjacent opponent stones
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nx, ny = x + dx, y + dy
            
            if 0 <= nx < self.board_size and 0 <= ny < self.board_size:
                if board.board[nx][ny] == opponent:
                    # Check if this group has liberties
                    if not self._group_has_liberties(board, nx, ny, opponent):
                        group = self._get_group(board, nx, ny, opponent)
                        captured.extend(group)
        
        return captured
    
    def _group_has_liberties(self, board: Board, x: int, y: int, player: int) -> bool:
        """Check if a group has liberties"""
        visited = set()
        return self._has_liberties(board, x, y, player, visited)
    
    def _get_group(self, board: Board, x: int, y: int, 
                  player: int) -> List[Tuple[int, int]]:
        """Get all stones connected to (x, y)"""
        stack = [(x, y)]
        group = []
        visited = set()
        
        while stack:
            cx, cy = stack.pop()
            if (cx, cy) in visited:
                continue
            
            visited.add((cx, cy))
            group.append((cx, cy))
            
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                nx, ny = cx + dx, cy + dy
                
                if (0 <= nx < self.board_size and 0 <= ny < self.board_size and
                    board.board[nx][ny] == player and (nx, ny) not in visited):
                    stack.append((nx, ny))
        
        return group
    
    def apply_move(self, board: Board, move: Tuple[int, int]) -> Board:
        """Apply a move to the board and return new board"""
        new_board = board.copy()
        
        if move == PASS_ACTION:
            new_board.pass_count += 1
            new_board.last_move = PASS_ACTION
        else:
            x, y = move
            player = new_board.current_player
            
            # Place the stone
            new_board.board[x][y] = player
            new_board.last_move = move
            new_board.pass_count = 0
            
            # Capture opponent stones
            captured = self._get_captured_stones(new_board, player, x, y)
            for cx, cy in captured:
                new_board.board[cx][cy] = 0
        
        # Switch player
        new_board.switch_player()
        return new_board
    
    def is_terminal(self, board: Board) -> bool:
        """Check if game is over (both players passed consecutively)"""
        return board.pass_count >= 2
    
    def get_winner(self, board: Board) -> Optional[int]:
        """Calculate winner based on stones on board + komi"""
        if not self.is_terminal(board):
            return None
        
        black_count = np.sum(board.board == 1)
        white_count = np.sum(board.board == 2) + KOMI
        
        if black_count > white_count:
            return 1  # Black wins
        elif white_count > black_count:
            return 2  # White wins
        else:
            return 0  # Draw
    
    def get_score(self, board: Board) -> Tuple[float, float]:
        """Get scores for both players"""
        black_count = np.sum(board.board == 1)
        white_count = np.sum(board.board == 2) + KOMI
        return black_count, white_count