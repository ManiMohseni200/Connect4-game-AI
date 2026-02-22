import tkinter as tk
from tkinter import messagebox
import math
import random
import copy

# --- Constants ---
ROW_COUNT = 7
COLUMN_COUNT = 7
SQUARE_SIZE = 80
RADIUS = int(SQUARE_SIZE / 2 - 5)
width = COLUMN_COUNT * SQUARE_SIZE
height = (ROW_COUNT + 1) * SQUARE_SIZE

# Colors
BLUE = "#0055D4"
BLACK = "#000000"
RED = "#FF0000"     # AI Color
YELLOW = "#FFCE00"  # Player Color
WHITE = "#FFFFFF"

# Player IDs
EMPTY = 0
PLAYER_PIECE = 1
AI_PIECE = 2

# AI Configuration
WINDOW_LENGTH = 4
MAX_DEPTH = 5 # Higher is smarter but slower. 5 is a good balance for Python.

class Connect4Game:
    def __init__(self, root):
        self.root = root
        self.root.title("Connect 4 - 7x7 Challenge")
        
        # Initialize Logic
        self.board = self.create_board()
        self.game_over = False
        self.turn = 0 # 0 for Player, 1 for AI (will be set by menu)
        
        # GUI Setup
        self.main_frame = tk.Frame(self.root, bg=WHITE)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.show_main_menu()

    def create_board(self):
        """Creates a 7x7 matrix filled with zeros."""
        return [[0 for _ in range(COLUMN_COUNT)] for _ in range(ROW_COUNT)]

    # --- GUI Methods ---
    def show_main_menu(self):
        """Displays the start screen to choose who goes first."""
        for widget in self.main_frame.winfo_children():
            widget.destroy()
            
        title = tk.Label(self.main_frame, text="Connect 4 (7x7)", font=("Helvetica", 30, "bold"), bg=WHITE, fg=BLUE)
        title.pack(pady=40)
        
        subtitle = tk.Label(self.main_frame, text="Choose who goes first:", font=("Helvetica", 16), bg=WHITE)
        subtitle.pack(pady=20)
        
        btn_player = tk.Button(self.main_frame, text="Player First (Yellow)", font=("Helvetica", 14), 
                               bg=YELLOW, fg=BLACK, width=20, command=lambda: self.start_game(player_starts=True))
        btn_player.pack(pady=10)
        
        btn_ai = tk.Button(self.main_frame, text="AI First (Red)", font=("Helvetica", 14), 
                           bg=RED, fg=WHITE, width=20, command=lambda: self.start_game(player_starts=False))
        btn_ai.pack(pady=10)

    def start_game(self, player_starts):
        """Initializes the game canvas and starts the loop."""
        for widget in self.main_frame.winfo_children():
            widget.destroy()
            
        self.board = self.create_board()
        self.game_over = False
        
        # Turn tracking: 0 = Player, 1 = AI
        self.turn = 0 if player_starts else 1
        
        # Canvas for drawing the board
        self.canvas = tk.Canvas(self.main_frame, width=width, height=height, bg=BLUE, highlightthickness=0)
        self.canvas.pack()
        
        # Bind mouse click
        self.canvas.bind("<Button-1>", self.handle_click)
        
        self.draw_board()
        
        # If AI starts, trigger its move
        if self.turn == 1:
            self.root.after(500, self.ai_move)

    def draw_board(self):
        """Redraws the visual representation of the board."""
        self.canvas.delete("all")
        
        # Draw the blue grid and the empty/filled slots
        for c in range(COLUMN_COUNT):
            for r in range(ROW_COUNT):
                # Calculated coordinates for the circles
                x0 = c * SQUARE_SIZE
                y0 = (r + 1) * SQUARE_SIZE 
                x1 = x0 + SQUARE_SIZE
                y1 = y0 + SQUARE_SIZE
                
                # Draw blue rectangle
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=BLUE, outline=BLUE)
                
                # Determine circle color
                # Note: Logic board is row 0 at top, but visually usually we think row 0 at bottom.
                # Here we map directly: board[r][c]
                if self.board[r][c] == EMPTY:
                    color = BLACK
                elif self.board[r][c] == PLAYER_PIECE:
                    color = YELLOW
                else:
                    color = RED
                
                self.canvas.create_oval(x0 + 5, y0 + 5, x1 - 5, y1 - 5, fill=color, outline=color)
        
        self.root.update()

    def handle_click(self, event):
        """Handles player input via mouse click."""
        if self.game_over or self.turn == 1:
            return

        x_pos = event.x
        col = int(math.floor(x_pos / SQUARE_SIZE))

        if self.is_valid_location(self.board, col):
            row = self.get_next_open_row(self.board, col)
            self.drop_piece(self.board, row, col, PLAYER_PIECE)
            
            self.draw_board()

            if self.winning_move(self.board, PLAYER_PIECE):
                messagebox.showinfo("Game Over", "Human wins! Impressive.")
                self.game_over = True
                self.show_main_menu()
                return

            self.turn = 1
            self.root.after(100, self.ai_move) # Slight delay for UX

    def ai_move(self):
        """Trigger AI Minimax algorithm."""
        if self.game_over:
            return

        # Update title to show thinking
        self.root.title("Connect 4 - AI is thinking...")
        self.root.update()

        col, minimax_score = self.minimax(self.board, MAX_DEPTH, -math.inf, math.inf, True)

        if self.is_valid_location(self.board, col):
            row = self.get_next_open_row(self.board, col)
            self.drop_piece(self.board, row, col, AI_PIECE)
            self.draw_board()

            if self.winning_move(self.board, AI_PIECE):
                messagebox.showinfo("Game Over", "AI Wins! Better luck next time.")
                self.game_over = True
                self.show_main_menu()
                return

            self.turn = 0
            self.root.title("Connect 4 - Your Turn")

    # --- Game Logic Helpers ---

    def drop_piece(self, board, row, col, piece):
        board[row][col] = piece

    def is_valid_location(self, board, col):
        """Check if top row is empty."""
        return board[0][col] == 0

    def get_next_open_row(self, board, col):
        """Find the lowest empty slot in a column."""
        for r in range(ROW_COUNT - 1, -1, -1):
            if board[r][col] == 0:
                return r

    def winning_move(self, board, piece):
        """Check all 4 directions for a win."""
        # Horizontal
        for c in range(COLUMN_COUNT - 3):
            for r in range(ROW_COUNT):
                if board[r][c] == piece and board[r][c+1] == piece and board[r][c+2] == piece and board[r][c+3] == piece:
                    return True
        # Vertical
        for c in range(COLUMN_COUNT):
            for r in range(ROW_COUNT - 3):
                if board[r][c] == piece and board[r+1][c] == piece and board[r+2][c] == piece and board[r+3][c] == piece:
                    return True
        # Positively sloped diagonal
        for c in range(COLUMN_COUNT - 3):
            for r in range(ROW_COUNT - 3):
                if board[r][c] == piece and board[r+1][c+1] == piece and board[r+2][c+2] == piece and board[r+3][c+3] == piece:
                    return True
        # Negatively sloped diagonal
        for c in range(COLUMN_COUNT - 3):
            for r in range(3, ROW_COUNT):
                if board[r][c] == piece and board[r-1][c+1] == piece and board[r-2][c+2] == piece and board[r-3][c+3] == piece:
                    return True
        return False

    def get_valid_locations(self, board):
        valid_locations = []
        for col in range(COLUMN_COUNT):
            if self.is_valid_location(board, col):
                valid_locations.append(col)
        return valid_locations

    def is_terminal_node(self, board):
        return self.winning_move(board, PLAYER_PIECE) or self.winning_move(board, AI_PIECE) or len(self.get_valid_locations(board)) == 0

    # --- AI Engine (Minimax + Alpha Beta Pruning) ---

    def evaluate_window(self, window, piece):
        """Heuristic function to score a set of 4 cells."""
        score = 0
        opp_piece = PLAYER_PIECE
        if piece == PLAYER_PIECE:
            opp_piece = AI_PIECE

        if window.count(piece) == 4:
            score += 100
        elif window.count(piece) == 3 and window.count(EMPTY) == 1:
            score += 5
        elif window.count(piece) == 2 and window.count(EMPTY) == 2:
            score += 2

        if window.count(opp_piece) == 3 and window.count(EMPTY) == 1:
            score -= 4 # Penalize allowing opponent to get 3

        return score

    def score_position(self, board, piece):
        """Scans the entire board to generate a score."""
        score = 0

        # Score Center Column (Prefer center)
        center_array = [i[COLUMN_COUNT//2] for i in board]
        center_count = center_array.count(piece)
        score += center_count * 3

        # Score Horizontal
        for r in range(ROW_COUNT):
            row_array = board[r]
            for c in range(COLUMN_COUNT - 3):
                window = row_array[c:c+WINDOW_LENGTH]
                score += self.evaluate_window(window, piece)

        # Score Vertical
        for c in range(COLUMN_COUNT):
            col_array = [board[r][c] for r in range(ROW_COUNT)]
            for r in range(ROW_COUNT - 3):
                window = col_array[r:r+WINDOW_LENGTH]
                score += self.evaluate_window(window, piece)

        # Score Positive Diagonal
        for r in range(ROW_COUNT - 3):
            for c in range(COLUMN_COUNT - 3):
                window = [board[r+i][c+i] for i in range(WINDOW_LENGTH)]
                score += self.evaluate_window(window, piece)

        # Score Negative Diagonal
        for r in range(ROW_COUNT - 3):
            for c in range(COLUMN_COUNT - 3):
                window = [board[r+3-i][c+i] for i in range(WINDOW_LENGTH)]
                score += self.evaluate_window(window, piece)

        return score

    def minimax(self, board, depth, alpha, beta, maximizingPlayer):
        valid_locations = self.get_valid_locations(board)
        is_terminal = self.is_terminal_node(board)
        
        if depth == 0 or is_terminal:
            if is_terminal:
                if self.winning_move(board, AI_PIECE):
                    return (None, 100000000000000)
                elif self.winning_move(board, PLAYER_PIECE):
                    return (None, -10000000000000)
                else: # Game over, no valid moves (draw)
                    return (None, 0)
            else: # Depth is zero
                return (None, self.score_position(board, AI_PIECE))
        
        if maximizingPlayer:
            value = -math.inf
            # Initialize column to a valid random choice in case loop fails
            column = valid_locations[0] 
            
            # Order moves: check center columns first for better pruning
            valid_locations.sort(key=lambda x: abs(x - COLUMN_COUNT//2))
            
            for col in valid_locations:
                row = self.get_next_open_row(board, col)
                b_copy = copy.deepcopy(board)
                self.drop_piece(b_copy, row, col, AI_PIECE)
                new_score = self.minimax(b_copy, depth-1, alpha, beta, False)[1]
                
                if new_score > value:
                    value = new_score
                    column = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return column, value

        else: # Minimizing player
            value = math.inf
            column = valid_locations[0]
            
            valid_locations.sort(key=lambda x: abs(x - COLUMN_COUNT//2))
            
            for col in valid_locations:
                row = self.get_next_open_row(board, col)
                b_copy = copy.deepcopy(board)
                self.drop_piece(b_copy, row, col, PLAYER_PIECE)
                new_score = self.minimax(b_copy, depth-1, alpha, beta, True)[1]
                
                if new_score < value:
                    value = new_score
                    column = col
                beta = min(beta, value)
                if alpha >= beta:
                    break
            return column, value

if __name__ == "__main__":
    root = tk.Tk()
    game = Connect4Game(root)
    root.mainloop()