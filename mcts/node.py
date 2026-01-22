"""
MCTS Node implementation
"""

from typing import Optional, List, Dict, Any
import math
from game.board import Board
from game.rules import Rules
from utils.config import UCB_C

class Node:
    def __init__(self, state: Board, parent: Optional['Node'] = None, 
                 move: Optional[tuple] = None):
        self.state = state
        self.parent = parent
        self.move = move  # Move that led to this state
        self.children: Dict[tuple, Node] = {}  # move -> Node
        self.visits = 0
        self.wins = 0  # From perspective of node's parent
        self.untried_moves = None
        
        # Initialize rules
        self.rules = Rules(state.size)
    
    def is_fully_expanded(self) -> bool:
        """Check if all legal moves have been tried"""
        if self.untried_moves is None:
            self.untried_moves = self.rules.get_legal_moves(self.state)
        
        return len(self.untried_moves) == 0
    
    def is_terminal(self) -> bool:
        """Check if node is terminal state"""
        return self.rules.is_terminal(self.state)
    
    def best_child(self, exploration_weight: float = UCB_C) -> 'Node':
        """Select best child using UCB1 formula"""
        best_score = -float('inf')
        best_child = None
        
        for child_node in self.children.values():
            if child_node.visits == 0:
                score = float('inf')  # Prioritize unvisited nodes
            else:
                # UCB1 formula
                exploitation = child_node.wins / child_node.visits
                exploration = exploration_weight * math.sqrt(
                    math.log(self.visits) / child_node.visits
                )
                score = exploitation + exploration
            
            if score > best_score:
                best_score = score
                best_child = child_node
        
        return best_child
    
    def add_child(self, move: tuple, child_state: Board) -> 'Node':
        """Add a new child node"""
        child_node = Node(state=child_state, parent=self, move=move)
        self.children[move] = child_node
        
        # Remove from untried moves
        if move in self.untried_moves:
            self.untried_moves.remove(move)
        
        return child_node
    
    def update(self, result: float):
        """Update node statistics"""
        self.visits += 1
        self.wins += result
    
    def get_untried_move(self):
        """Get an untried move"""
        if self.untried_moves is None:
            self.untried_moves = self.rules.get_legal_moves(self.state)
        
        if self.untried_moves:
            return self.untried_moves.pop()
        return None
    
    def __repr__(self):
        return f"Node(move={self.move}, visits={self.visits}, wins={self.wins})"