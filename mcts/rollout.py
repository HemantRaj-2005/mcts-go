"""
Rollout (simulation) policy for MCTS
"""

import random
from typing import Tuple
from game.board import Board
from game.rules import Rules
from utils.config import ROLLOUT_LIMIT, PASS_ACTION

class RolloutPolicy:
    def __init__(self, rules: Rules):
        self.rules = rules
    
    def random_rollout(self, state: Board) -> int:
        """
        Perform a random rollout from given state.
        Returns: winner (1=black, 2=white, 0=draw)
        """
        current_state = state.copy()
        moves_made = 0
        
        while not self.rules.is_terminal(current_state) and moves_made < ROLLOUT_LIMIT:
            # Get all legal moves
            legal_moves = self.rules.get_legal_moves(current_state)
            
            # Choose random move
            move = random.choice(legal_moves)
            
            # Apply move
            current_state = self.rules.apply_move(current_state, move)
            moves_made += 1
        
        # Determine winner
        return self.rules.get_winner(current_state) or 0
    
    def heuristic_rollout(self, state: Board) -> int:
        """
        Rollout with simple heuristics:
        - Prefer moves that capture stones
        - Prefer moves that have more liberties
        - Avoid self-atari
        """
        current_state = state.copy()
        moves_made = 0
        
        while not self.rules.is_terminal(current_state) and moves_made < ROLLOUT_LIMIT:
            legal_moves = self.rules.get_legal_moves(current_state)
            
            # Score each move with simple heuristics
            move_scores = []
            for move in legal_moves:
                score = 0
                
                if move == PASS_ACTION:
                    score = 0  # Pass only when necessary
                else:
                    # Check if move captures stones
                    temp_state = current_state.copy()
                    player = temp_state.current_player
                    x, y = move
                    temp_state.board[x][y] = player
                    
                    # Capture heuristic
                    captured = self.rules._get_captured_stones(temp_state, player, x, y)
                    if captured:
                        score += 2 * len(captured)
                    
                    # Liberty heuristic
                    liberties = 0
                    for dx, dy in [(1,0), (-1,0), (0,1), (0,-1)]:
                        nx, ny = x + dx, y + dy
                        if (0 <= nx < state.size and 0 <= ny < state.size and
                            temp_state.board[nx][ny] == 0):
                            liberties += 1
                    score += liberties * 0.1
                
                move_scores.append(score)
            
            # Choose move with probability proportional to score
            if sum(move_scores) > 0:
                # Normalize scores
                normalized = [max(0.1, s) for s in move_scores]  # Avoid zero probability
                total = sum(normalized)
                probabilities = [s/total for s in normalized]
                move = random.choices(legal_moves, weights=probabilities)[0]
            else:
                move = random.choice(legal_moves)
            
            # Apply move
            current_state = self.rules.apply_move(current_state, move)
            moves_made += 1
        
        return self.rules.get_winner(current_state) or 0