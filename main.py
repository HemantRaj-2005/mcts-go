"""
Main game loop for MCTS Go with board state input support
"""

import sys
import numpy as np
from game.board import Board
from game.rules import Rules
from agents.mcts_agent import MCTSAgent
from utils.config import SIMULATIONS

def parse_board_input(board_str):
    """Parse board from string representation"""
    lines = board_str.strip().split('\n')
    board = Board()
    
    for i, line in enumerate(lines[:5]):  # Only first 5 lines
        line = line.strip()
        for j, char in enumerate(line[:5]):  # Only first 5 chars
            if char == 'B' or char == '●' or char == '1':
                board.board[i][j] = 1  # Black
            elif char == 'W' or char == '○' or char == '2':
                board.board[i][j] = 2  # White
            else:
                board.board[i][j] = 0  # Empty
    
    return board

def input_board_state():
    """Allow user to input custom board state"""
    print("\n" + "="*60)
    print("CUSTOM BOARD STATE INPUT")
    print("="*60)
    print("Enter board state (5 lines, 5 characters each):")
    print("Use: 'B' or '1' for Black, 'W' or '2' for White, '.' or '0' for empty")
    print("Example:")
    print("..B..")
    print(".BW..")
    print("..W..")
    print(".....")
    print(".....")
    print("\nEnter your board state:")
    
    board_lines = []
    for i in range(5):
        while True:
            line = input(f"Row {i}: ").strip()
            if len(line) >= 5:
                board_lines.append(line[:5])
                break
            else:
                print("Please enter at least 5 characters")
    
    # Ask for current player
    while True:
        player = input("Current player (B/W): ").strip().upper()
        if player in ['B', 'W', '1', '2']:
            break
        print("Please enter 'B' or 'W'")
    
    # Parse board
    board_str = '\n'.join(board_lines)
    board = parse_board_input(board_str)
    
    # Set current player
    if player in ['B', '1']:
        board.current_player = 1  # Black
    else:
        board.current_player = 2  # White
    
    # Ask for pass count
    while True:
        pass_input = input("Consecutive pass count (0, 1, or 2): ").strip()
        if pass_input in ['0', '1', '2']:
            board.pass_count = int(pass_input)
            break
    
    return board

def human_move(board: Board, rules: Rules) -> tuple:
    """Get move from human player"""
    while True:
        try:
            move_str = input("Enter your move as 'row col' or 'pass': ").strip()
            
            if move_str.lower() == 'pass':
                return (-1, -1)
            
            row, col = map(int, move_str.split())
            move = (row, col)
            
            if rules.is_legal_move(board, move):
                return move
            else:
                print("Illegal move. Try again.")
        except (ValueError, IndexError):
            print("Invalid input. Format: 'row col' or 'pass'")

def play_game(player1_type="human", player2_type="mcts", sim1=1000, sim2=1000, 
              initial_board=None):
    """Main game loop"""
    print("\n" + "="*50)
    print("5x5 GO GAME with MCTS Agent")
    print("="*50)
    
    # Initialize game
    if initial_board:
        board = initial_board
        print("Starting from custom board state:")
        board.display()
    else:
        board = Board()
    
    rules = Rules()
    
    # Initialize agents
    agents = {}
    
    if player1_type == "mcts":
        agents[1] = MCTSAgent(1, simulations=sim1)
    if player2_type == "mcts":
        agents[2] = MCTSAgent(2, simulations=sim2)
    
    # Game loop
    move_number = 0
    while not rules.is_terminal(board):
        print(f"\nMove {move_number + 1}")
        print("-"*30)
        board.display()
        
        current_player = board.current_player
        player_name = "Black" if current_player == 1 else "White"
        print(f"\n{player_name}'s turn")
        
        # Get move
        if current_player in agents:
            # MCTS agent move
            print(f"MCTS is thinking ({agents[current_player].simulations} simulations)...")
            agent = agents[current_player]
            move = agent.get_move(board)
            print(f"MCTS chooses: {move if move != (-1,-1) else 'pass'}")
        else:
            # Human move
            move = human_move(board, rules)
        
        # Apply move
        board = rules.apply_move(board, move)
        
        # Update other agent's tree if applicable
        opponent = 3 - current_player
        if opponent in agents:
            agents[opponent].update_root(move)
        
        move_number += 1
    
    # Game over
    print("\n" + "="*50)
    print("GAME OVER")
    print("="*50)
    board.display()
    
    winner = rules.get_winner(board)
    black_score, white_score = rules.get_score(board)
    
    print(f"\nFinal Score:")
    print(f"Black: {black_score}")
    print(f"White: {white_score}")
    
    if winner == 0:
        print("Result: Draw!")
    else:
        print(f"Winner: {'Black' if winner == 1 else 'White'}!")
    
    return winner

def analyze_position():
    """Analyze a specific board position with MCTS"""
    print("\n" + "="*60)
    print("BOARD POSITION ANALYSIS MODE")
    print("="*60)
    
    # Get board state
    board = input_board_state()
    
    # Get simulation count
    while True:
        sim_input = input("\nNumber of MCTS simulations (default 1000): ").strip()
        if sim_input == "":
            sims = 1000
            break
        try:
            sims = int(sim_input)
            if sims > 0:
                break
        except:
            print("Please enter a positive integer")
    
    # Create agent and analyze
    agent = MCTSAgent(board.current_player, simulations=sims)
    
    print("\nAnalyzing position...")
    print(f"Current player: {'Black' if board.current_player == 1 else 'White'}")
    print(f"Running {sims} MCTS simulations")
    
    # Get best move
    move = agent.get_move(board)
    
    print("\n" + "="*60)
    print("ANALYSIS RESULTS")
    print("="*60)
    
    board.display()
    print(f"\nRecommended move: {move if move != (-1,-1) else 'pass'}")
    
    # Show move statistics if available
    if agent.root:
        print("\nMove statistics:")
        for move, child in agent.root.children.items():
            move_str = "pass" if move == (-1,-1) else move
            win_rate = child.wins / child.visits if child.visits > 0 else 0
            print(f"  {move_str}: {child.visits} visits, {win_rate:.2%} win rate")
    
    # Ask if user wants to play from this position
    play = input("\nPlay from this position? (y/n): ").strip().lower()
    if play == 'y':
        while True:
            player_type = input("Play as human or MCTS? (h/m): ").strip().lower()
            if player_type in ['h', 'm']:
                break
        
        if player_type == 'h':
            play_game("human", "mcts", 1000, sims, initial_board=board)
        else:
            play_game("mcts", "mcts", sims, sims, initial_board=board)

def benchmark():
    """Benchmark MCTS with different simulation counts"""
    print("\nBenchmarking MCTS performance...")
    print("-"*40)
    
    # Test positions
    test_positions = [
        ("Empty board", Board()),
        ("Center occupied", lambda: parse_board_input(".....\n..B..\n.....\n.....\n.....")),
        ("Capture situation", lambda: parse_board_input(".B...\nBWB..\n.B...\n.....\n.....")),
    ]
    
    simulation_counts = [100, 500, 1000, 2000, 5000]
    
    for pos_name, pos_func in test_positions:
        print(f"\nTesting position: {pos_name}")
        print("-" * 30)
        
        for sims in simulation_counts:
            print(f"\n  {sims} simulations:")
            
            # Create board
            board = pos_func() if callable(pos_func) else pos_func.copy()
            
            # Time the search
            import time
            start = time.time()
            
            agent = MCTSAgent(board.current_player, simulations=sims)
            move = agent.get_move(board)
            
            elapsed = time.time() - start
            
            # Evaluate move quality (simplified)
            rules = Rules()
            if move != (-1, -1):
                new_board = rules.apply_move(board, move)
                # Simple evaluation: more stones = better
                player_stones = np.sum(new_board.board == board.current_player)
                opponent_stones = np.sum(new_board.board == (3 - board.current_player))
                score_diff = player_stones - opponent_stones
                
                print(f"    Move: {move if move != (-1,-1) else 'pass'}")
                print(f"    Time: {elapsed:.2f}s")
                print(f"    Score diff: {score_diff:+d}")
            else:
                print(f"    Move: pass")
                print(f"    Time: {elapsed:.2f}s")

if __name__ == "__main__":
    # Parse command line arguments
    import argparse
    
    parser = argparse.ArgumentParser(description="MCTS Go Game")
    parser.add_argument("--p1", choices=["human", "mcts"], default="human",
                       help="Player 1 type (human/mcts)")
    parser.add_argument("--p2", choices=["human", "mcts"], default="mcts",
                       help="Player 2 type (human/mcts)")
    parser.add_argument("--sim1", type=int, default=1000,
                       help="Simulations for player 1 (if MCTS)")
    parser.add_argument("--sim2", type=int, default=1000,
                       help="Simulations for player 2 (if MCTS)")
    parser.add_argument("--benchmark", action="store_true",
                       help="Run benchmark instead of game")
    parser.add_argument("--analyze", action="store_true",
                       help="Analyze a specific board position")
    parser.add_argument("--board", type=str,
                       help="Predefined board state (5x5 string with rows separated by commas)")
    
    args = parser.parse_args()
    
    if args.analyze:
        analyze_position()
    elif args.benchmark:
        benchmark()
    elif args.board:
        # Parse predefined board
        rows = args.board.split(',')
        if len(rows) == 5:
            board_str = '\n'.join(rows[:5])
            board = parse_board_input(board_str)
            board.current_player = 1  # Default to black
            play_game(args.p1, args.p2, args.sim1, args.sim2, initial_board=board)
        else:
            print("Error: Board must have exactly 5 rows separated by commas")
            print("Example: --board \"..B..,.BW..,..W..,.....,.....\"")
    else:
        play_game(args.p1, args.p2, args.sim1, args.sim2)