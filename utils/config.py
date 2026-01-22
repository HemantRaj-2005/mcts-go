"""
Configuration settings for the MCTS Go game
"""

BOARD_SIZE = 5
SIMULATIONS = 1000  # Default number of simulations
UCB_C = 1.41  # Exploration parameter (√2)
ROLLOUT_LIMIT = 50  # Max moves in rollout to prevent infinite games
KOMI = 0.5  # Komi for white player
PASS_ACTION = (-1, -1)  # Special action for passing