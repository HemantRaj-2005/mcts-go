"""
Core MCTS algorithm implementation
"""

import math
import random
from typing import Tuple, Optional
from game.board import Board
from game.rules import Rules
from mcts.node import Node
from mcts.rollout import RolloutPolicy
from utils.config import UCB_C

class MCTS:
    def __init__(self, rules: Rules, simulations: int = 1000,
                 exploration_weight: float = UCB_C):
        self.rules = rules
        self.simulations = simulations
        self.exploration_weight = exploration_weight
        self.rollout_policy = RolloutPolicy(rules)
    
    def search(self, initial_state: Board) -> Node:
        """Perform MCTS search from initial state"""
        root = Node(initial_state)
        
        for _ in range(self.simulations):
            node = self._select(root)
            winner = self._simulate(node)
            self._backpropagate(node, winner)
        
        return root
    
    def _select(self, node: Node) -> Node:
        """Selection phase: traverse tree using UCB1"""
        while not node.is_terminal():
            if not node.is_fully_expanded():
                return self._expand(node)
            else:
                node = node.best_child(self.exploration_weight)
        return node
    
    def _expand(self, node: Node) -> Node:
        """Expansion phase: add a new child node"""
        # Get an untried move
        move = node.get_untried_move()
        if move is None:
            return node  # Should not happen if not fully expanded
        
        # Apply the move to get new state
        new_state = self.rules.apply_move(node.state, move)
        
        # Add child node
        return node.add_child(move, new_state)
    
    def _simulate(self, node: Node) -> int:
        """Simulation phase: play out game from node"""
        # Use heuristic rollout for better performance
        return self.rollout_policy.heuristic_rollout(node.state)
    
    def _backpropagate(self, node: Node, winner: int):
        """Backpropagation phase: update statistics"""
        # Update all nodes from leaf to root
        while node is not None:
            # Determine if this node's parent would consider this a win
            if node.parent:
                # If node's parent is same player as winner, it's a win
                parent_player = node.parent.state.current_player
                result = 1 if winner == parent_player else 0
            else:
                result = 0
            
            node.update(result)
            node = node.parent
    
    def best_move(self, root: Node) -> Tuple[int, int]:
        """Get best move from root based on visit counts"""
        if not root.children:
            return (-1, -1)  # Pass
        
        # Choose move with highest visit count
        best_move = max(root.children.items(), 
                       key=lambda item: item[1].visits)[0]
        return best_move
    
    def get_move_distribution(self, root: Node) -> dict:
        """Get visit counts for all possible moves"""
        distribution = {}
        for move, child in root.children.items():
            distribution[move] = child.visits
        return distribution