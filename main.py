#!/usr/bin/env python3
"""
Complete Chess GUI with Pygame.
Choose between Two Players or vs AI.
All official chess rules included.
"""

import pygame
import sys
import copy
import random
from typing import List, Tuple, Optional

# ------------------------------------------------------------
# Chess Engine
# ------------------------------------------------------------

COLORS = ('w', 'b')
PIECE_TYPES = ('p', 'n', 'b', 'r', 'q', 'k')
PIECE_VALUES = {'p': 100, 'n': 320, 'b': 330, 'r': 500, 'q': 900, 'k': 20000}

UNICODE_PIECES = {
    'wp': '♙', 'wn': '♘', 'wb': '♗', 'wr': '♖', 'wq': '♕', 'wk': '♔',
    'bp': '♟', 'bn': '♞', 'bb': '♝', 'br': '♜', 'bq': '♛', 'bk': '♚',
}

PAWN_TABLE = [
    [0,  0,  0,  0,  0,  0,  0,  0],
    [50, 50, 50, 50, 50, 50, 50, 50],
    [10, 10, 20, 30, 30, 20, 10, 10],
    [5,  5, 10, 25, 25, 10,  5,  5],
    [0,  0,  0, 20, 20,  0,  0,  0],
    [5, -5,-10,  0,  0,-10, -5,  5],
    [5, 10, 10,-20,-20, 10, 10,  5],
    [0,  0,  0,  0,  0,  0,  0,  0]
]
KNIGHT_TABLE = [
    [-50,-40,-30,-30,-30,-30,-40,-50],
    [-40,-20,  0,  0,  0,  0,-20,-40],
    [-30,  0, 10, 15, 15, 10,  0,-30],
    [-30,  5, 15, 20, 20, 15,  5,-30],
    [-30,  0, 15, 20, 20, 15,  0,-30],
    [-30,  5, 10, 15, 15, 10,  5,-30],
    [-40,-20,  0,  5,  5,  0,-20,-40],
    [-50,-40,-30,-30,-30,-30,-40,-50]
]
BISHOP_TABLE = [
    [-20,-10,-10,-10,-10,-10,-10,-20],
    [-10,  5,  0,  0,  0,  0,  5,-10],
    [-10, 10, 10, 10, 10, 10, 10,-10],
    [-10,  0, 10, 10, 10, 10,  0,-10],
    [-10,  5,  5, 10, 10,  5,  5,-10],
    [-10,  0,  5, 10, 10,  5,  0,-10],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-20,-10,-10,-10,-10,-10,-10,-20]
]
ROOK_TABLE = [
    [0,  0,  0,  0,  0,  0,  0,  0],
    [5, 10, 10, 10, 10, 10, 10,  5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [0,  0,  0,  5,  5,  0,  0,  0]
]
QUEEN_TABLE = [
    [-20,-10,-10, -5, -5,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0,  5,  5,  5,  5,  0,-10],
    [-5,  0,  5,  5,  5,  5,  0, -5],
    [0,  0,  5,  5,  5,  5,  0, -5],
    [-10,  5,  5,  5,  5,  5,  0,-10],
    [-10,  0,  5,  0,  0,  0,  0,-10],
    [-20,-10,-10, -5, -5,-10,-10,-20]
]
KING_TABLE = [
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-20,-30,-30,-40,-40,-30,-30,-20],
    [-10,-20,-20,-20,-20,-20,-20,-10],
    [20, 20,  0,  0,  0,  0, 20, 20],
    [20, 30, 10,  0,  0, 10, 30, 20]
]
PIECE_TABLES = {
    'p': PAWN_TABLE,
    'n': KNIGHT_TABLE,
    'b': BISHOP_TABLE,
    'r': ROOK_TABLE,
    'q': QUEEN_TABLE,
    'k': KING_TABLE,
}

def square_to_coord(sq: str) -> Tuple[int, int]:
    file = ord(sq[0]) - ord('a')
    rank = 8 - int(sq[1])
    return (rank, file)

def coord_to_square(row: int, col: int) -> str:
    file = chr(col + ord('a'))
    rank = 8 - row
    return f"{file}{rank}"

def is_on_board(row: int, col: int) -> bool:
    return 0 <= row < 8 and 0 <= col < 8

class Move:
    def __init__(self, from_sq: str, to_sq: str, promotion: Optional[str] = None,
                 capture: bool = False, en_passant: bool = False, castle: bool = False):
        self.from_sq = from_sq
        self.to_sq = to_sq
        self.promotion = promotion
        self.capture = capture
        self.en_passant = en_passant
        self.castle = castle

    def __eq__(self, other):
        if not isinstance(other, Move):
            return False
        return (self.from_sq == other.from_sq and self.to_sq == other.to_sq and
                self.promotion == other.promotion)

    def __hash__(self):
        return hash((self.from_sq, self.to_sq, self.promotion))

    def __repr__(self):
        return f"Move({self.from_sq}->{self.to_sq}, prom={self.promotion})"

class Board:
    def __init__(self):
        self.board = [[None]*8 for _ in range(8)]
        self.turn = 'w'
        self.castling_rights = {'w': {'k': True, 'q': True}, 'b': {'k': True, 'q': True}}
        self.en_passant_target = None
        self.halfmove_clock = 0
        self.fullmove_number = 1
        self.history = []          # list of Move
        self.fen_history = []      # list of FEN strings for repetition

    def set_fen(self, fen: str):
        parts = fen.split()
        board_part = parts[0]
        turn_part = parts[1] if len(parts) > 1 else 'w'
        castling_part = parts[2] if len(parts) > 2 else 'KQkq'
        en_passant_part = parts[3] if len(parts) > 3 else '-'
        halfmove_part = int(parts[4]) if len(parts) > 4 else 0
        fullmove_part = int(parts[5]) if len(parts) > 5 else 1

        rows = board_part.split('/')
        for i, row_str in enumerate(rows):
            col = 0
            for ch in row_str:
                if ch.isdigit():
                    col += int(ch)
                else:
                    color = 'w' if ch.isupper() else 'b'
                    piece_type = ch.lower()
                    self.board[i][col] = (color, piece_type)
                    col += 1

        self.turn = turn_part
        self.castling_rights = {'w': {'k': False, 'q': False}, 'b': {'k': False, 'q': False}}
        if castling_part != '-':
            for ch in castling_part:
                if ch == 'K': self.castling_rights['w']['k'] = True
                elif ch == 'Q': self.castling_rights['w']['q'] = True
                elif ch == 'k': self.castling_rights['b']['k'] = True
                elif ch == 'q': self.castling_rights['b']['q'] = True
        self.en_passant_target = en_passant_part if en_passant_part != '-' else None
        self.halfmove_clock = halfmove_part
        self.fullmove_number = fullmove_part

    def get_fen(self) -> str:
        board_str = ''
        for row in range(8):
            empty = 0
            for col in range(8):
                piece = self.board[row][col]
                if piece is None:
                    empty += 1
                else:
                    if empty:
                        board_str += str(empty)
                        empty = 0
                    color, ptype = piece
                    ch = ptype.upper() if color == 'w' else ptype.lower()
                    board_str += ch
            if empty:
                board_str += str(empty)
            if row < 7:
                board_str += '/'
        turn_str = self.turn
        castling_str = ''
        if self.castling_rights['w']['k']: castling_str += 'K'
        if self.castling_rights['w']['q']: castling_str += 'Q'
        if self.castling_rights['b']['k']: castling_str += 'k'
        if self.castling_rights['b']['q']: castling_str += 'q'
        if not castling_str: castling_str = '-'
        ep = self.en_passant_target if self.en_passant_target else '-'
        return f"{board_str} {turn_str} {castling_str} {ep} {self.halfmove_clock} {self.fullmove_number}"

    def get_piece(self, row: int, col: int):
        return self.board[row][col]

    def find_king(self, color: str):
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece and piece[0] == color and piece[1] == 'k':
                    return (row, col)
        return None

    def is_attacked(self, row: int, col: int, by_color: str) -> bool:
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece is None or piece[0] != by_color:
                    continue
                ptype = piece[1]
                if ptype == 'p':
                    direction = 1 if by_color == 'w' else -1
                    if r + direction == row and (c - 1 == col or c + 1 == col):
                        return True
                elif ptype == 'n':
                    for dr, dc in [(2,1),(2,-1),(-2,1),(-2,-1),(1,2),(1,-2),(-1,2),(-1,-2)]:
                        if (r+dr, c+dc) == (row, col):
                            return True
                elif ptype == 'b':
                    for dr, dc in [(1,1),(1,-1),(-1,1),(-1,-1)]:
                        nr, nc = r+dr, c+dc
                        while is_on_board(nr, nc):
                            if (nr, nc) == (row, col):
                                return True
                            if self.board[nr][nc] is not None:
                                break
                            nr += dr; nc += dc
                elif ptype == 'r':
                    for dr, dc in [(1,0),(-1,0),(0,1),(0,-1)]:
                        nr, nc = r+dr, c+dc
                        while is_on_board(nr, nc):
                            if (nr, nc) == (row, col):
                                return True
                            if self.board[nr][nc] is not None:
                                break
                            nr += dr; nc += dc
                elif ptype == 'q':
                    for dr, dc in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
                        nr, nc = r+dr, c+dc
                        while is_on_board(nr, nc):
                            if (nr, nc) == (row, col):
                                return True
                            if self.board[nr][nc] is not None:
                                break
                            nr += dr; nc += dc
                elif ptype == 'k':
                    for dr, dc in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
                        if (r+dr, c+dc) == (row, col):
                            return True
        return False

    def in_check(self, color: str) -> bool:
        king = self.find_king(color)
        if not king:
            return False
        enemy = 'b' if color == 'w' else 'w'
        return self.is_attacked(king[0], king[1], enemy)

    def generate_pseudo_legal_moves(self) -> List[Move]:
        moves = []
        color = self.turn
        enemy = 'b' if color == 'w' else 'w'
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece is None or piece[0] != color:
                    continue
                ptype = piece[1]
                from_sq = coord_to_square(row, col)
                if ptype == 'p':
                    direction = -1 if color == 'w' else 1
                    start_row = 6 if color == 'w' else 1
                    nr, nc = row + direction, col
                    if is_on_board(nr, nc) and self.board[nr][nc] is None:
                        if nr == 0 or nr == 7:
                            for promo in ['q','r','b','n']:
                                moves.append(Move(from_sq, coord_to_square(nr, nc), promotion=promo))
                        else:
                            moves.append(Move(from_sq, coord_to_square(nr, nc)))
                        if row == start_row:
                            nr2 = row + 2*direction
                            if self.board[nr2][nc] is None:
                                moves.append(Move(from_sq, coord_to_square(nr2, nc)))
                    for dc in [-1, 1]:
                        nc = col + dc
                        if is_on_board(nr, nc):
                            target = self.board[nr][nc]
                            if target is not None and target[0] == enemy:
                                if nr == 0 or nr == 7:
                                    for promo in ['q','r','b','n']:
                                        moves.append(Move(from_sq, coord_to_square(nr, nc), promotion=promo, capture=True))
                                else:
                                    moves.append(Move(from_sq, coord_to_square(nr, nc), capture=True))
                            if self.en_passant_target == coord_to_square(nr, nc):
                                moves.append(Move(from_sq, coord_to_square(nr, nc), capture=True, en_passant=True))
                elif ptype == 'n':
                    for dr, dc in [(2,1),(2,-1),(-2,1),(-2,-1),(1,2),(1,-2),(-1,2),(-1,-2)]:
                        nr, nc = row+dr, col+dc
                        if is_on_board(nr, nc):
                            target = self.board[nr][nc]
                            if target is None or target[0] == enemy:
                                moves.append(Move(from_sq, coord_to_square(nr, nc), capture=(target is not None)))
                elif ptype == 'b':
                    for dr, dc in [(1,1),(1,-1),(-1,1),(-1,-1)]:
                        nr, nc = row+dr, col+dc
                        while is_on_board(nr, nc):
                            target = self.board[nr][nc]
                            if target is None:
                                moves.append(Move(from_sq, coord_to_square(nr, nc)))
                            else:
                                if target[0] == enemy:
                                    moves.append(Move(from_sq, coord_to_square(nr, nc), capture=True))
                                break
                            nr += dr; nc += dc
                elif ptype == 'r':
                    for dr, dc in [(1,0),(-1,0),(0,1),(0,-1)]:
                        nr, nc = row+dr, col+dc
                        while is_on_board(nr, nc):
                            target = self.board[nr][nc]
                            if target is None:
                                moves.append(Move(from_sq, coord_to_square(nr, nc)))
                            else:
                                if target[0] == enemy:
                                    moves.append(Move(from_sq, coord_to_square(nr, nc), capture=True))
                                break
                            nr += dr; nc += dc
                elif ptype == 'q':
                    for dr, dc in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
                        nr, nc = row+dr, col+dc
                        while is_on_board(nr, nc):
                            target = self.board[nr][nc]
                            if target is None:
                                moves.append(Move(from_sq, coord_to_square(nr, nc)))
                            else:
                                if target[0] == enemy:
                                    moves.append(Move(from_sq, coord_to_square(nr, nc), capture=True))
                                break
                            nr += dr; nc += dc
                elif ptype == 'k':
                    for dr, dc in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
                        nr, nc = row+dr, col+dc
                        if is_on_board(nr, nc):
                            target = self.board[nr][nc]
                            if target is None or target[0] == enemy:
                                moves.append(Move(from_sq, coord_to_square(nr, nc), capture=(target is not None)))
                    # Castling
                    if self.castling_rights[color]['k'] and not self.in_check(color):
                        king_row = 7 if color == 'w' else 0
                        if (self.board[king_row][5] is None and self.board[king_row][6] is None and
                            not self.is_attacked(king_row, 5, enemy) and
                            not self.is_attacked(king_row, 6, enemy)):
                            moves.append(Move(coord_to_square(king_row, 4), coord_to_square(king_row, 6), castle=True))
                    if self.castling_rights[color]['q'] and not self.in_check(color):
                        king_row = 7 if color == 'w' else 0
                        if (self.board[king_row][1] is None and self.board[king_row][2] is None and
                            self.board[king_row][3] is None and
                            not self.is_attacked(king_row, 3, enemy) and
                            not self.is_attacked(king_row, 2, enemy)):
                            moves.append(Move(coord_to_square(king_row, 4), coord_to_square(king_row, 2), castle=True))
        return moves

    def generate_legal_moves(self) -> List[Move]:
        pseudo = self.generate_pseudo_legal_moves()
        legal = []
        for move in pseudo:
            board_copy = copy.deepcopy(self)
            board_copy._make_move_raw(move)
            if not board_copy.in_check(self.turn):
                legal.append(move)
        return legal

    def _make_move_raw(self, move: Move) -> None:
        from_row, from_col = square_to_coord(move.from_sq)
        to_row, to_col = square_to_coord(move.to_sq)
        piece = self.board[from_row][from_col]
        if move.capture and move.en_passant:
            ep_row, ep_col = square_to_coord(self.en_passant_target)
            self.board[ep_row][ep_col] = None
        self.board[to_row][to_col] = piece
        self.board[from_row][from_col] = None
        if move.promotion:
            self.board[to_row][to_col] = (piece[0], move.promotion)
        if move.castle:
            king_row, king_col = from_row, from_col
            if move.to_sq == coord_to_square(king_row, 6):
                rook_from = (king_row, 7); rook_to = (king_row, 5)
            else:
                rook_from = (king_row, 0); rook_to = (king_row, 3)
            self.board[rook_to[0]][rook_to[1]] = self.board[rook_from[0]][rook_from[1]]
            self.board[rook_from[0]][rook_from[1]] = None

    def make_move(self, move: Move) -> None:
        from_row, from_col = square_to_coord(move.from_sq)
        to_row, to_col = square_to_coord(move.to_sq)
        piece = self.board[from_row][from_col]
        self.history.append(copy.deepcopy(move))
        self.en_passant_target = None

        if move.capture and move.en_passant:
            direction = -1 if self.turn == 'w' else 1
            captured_row = to_row - direction
            captured_col = to_col
            self.board[captured_row][captured_col] = None

        self.board[to_row][to_col] = piece
        self.board[from_row][from_col] = None
        if move.promotion:
            self.board[to_row][to_col] = (piece[0], move.promotion)

        if move.castle:
            king_row, king_col = from_row, from_col
            if move.to_sq == coord_to_square(king_row, 6):
                rook_from = (king_row, 7); rook_to = (king_row, 5)
            else:
                rook_from = (king_row, 0); rook_to = (king_row, 3)
            self.board[rook_to[0]][rook_to[1]] = self.board[rook_from[0]][rook_from[1]]
            self.board[rook_from[0]][rook_from[1]] = None

        if piece[1] == 'p' and abs(to_row - from_row) == 2:
            ep_row = (from_row + to_row) // 2
            ep_col = from_col
            self.en_passant_target = coord_to_square(ep_row, ep_col)

        if piece[1] == 'k':
            self.castling_rights[self.turn]['k'] = False
            self.castling_rights[self.turn]['q'] = False
        if piece[1] == 'r':
            if from_row == 7 and from_col == 0 and self.turn == 'w':
                self.castling_rights['w']['q'] = False
            elif from_row == 7 and from_col == 7 and self.turn == 'w':
                self.castling_rights['w']['k'] = False
            elif from_row == 0 and from_col == 0 and self.turn == 'b':
                self.castling_rights['b']['q'] = False
            elif from_row == 0 and from_col == 7 and self.turn == 'b':
                self.castling_rights['b']['k'] = False
        if move.capture:
            to_row, to_col = square_to_coord(move.to_sq)
            if to_row == 7 and to_col == 0 and self.turn == 'b':
                self.castling_rights['w']['q'] = False
            elif to_row == 7 and to_col == 7 and self.turn == 'b':
                self.castling_rights['w']['k'] = False
            elif to_row == 0 and to_col == 0 and self.turn == 'w':
                self.castling_rights['b']['q'] = False
            elif to_row == 0 and to_col == 7 and self.turn == 'w':
                self.castling_rights['b']['k'] = False

        if piece[1] == 'p' or move.capture:
            self.halfmove_clock = 0
        else:
            self.halfmove_clock += 1
        if self.turn == 'b':
            self.fullmove_number += 1
        self.turn = 'b' if self.turn == 'w' else 'w'

        # Store FEN for repetition
        self.fen_history.append(self.get_fen())

    def is_checkmate(self) -> bool:
        return self.in_check(self.turn) and len(self.generate_legal_moves()) == 0

    def is_stalemate(self) -> bool:
        return not self.in_check(self.turn) and len(self.generate_legal_moves()) == 0

    def is_insufficient_material(self) -> bool:
        pieces = []
        for row in range(8):
            for col in range(8):
                p = self.board[row][col]
                if p and p[1] != 'k':
                    pieces.append(p)
        if len(pieces) == 0:
            return True
        if len(pieces) == 1 and pieces[0][1] in ('b','n'):
            return True
        if len(pieces) == 2:
            p1, p2 = pieces
            if p1[1] == 'b' and p2[1] == 'b':
                pos1 = pos2 = None
                for row in range(8):
                    for col in range(8):
                        p = self.board[row][col]
                        if p and p[1] == 'b':
                            if pos1 is None:
                                pos1 = (row, col)
                            else:
                                pos2 = (row, col)
                if pos1 and pos2:
                    if (pos1[0]+pos1[1]) % 2 != (pos2[0]+pos2[1]) % 2:
                        return True
        return False

    def is_threefold_repetition(self) -> bool:
        # Count the current FEN in history (excluding the last entry? we just pushed)
        # We need to count occurrences of the current position.
        current_fen = self.get_fen()
        # Remove the last entry if it matches current (we just added it after move)
        # Better: count in history including current
        count = 0
        for fen in self.fen_history:
            if fen == current_fen:
                count += 1
        # Also count the current position itself (not yet in history? we added after move, so it's in there)
        # If we count occurrences in full history, we should have at least 1.
        # Threefold means >= 3 occurrences.
        return count >= 3

    def is_draw(self) -> bool:
        if self.is_stalemate(): return True
        if self.is_insufficient_material(): return True
        if self.halfmove_clock >= 100: return True
        if self.is_threefold_repetition(): return True
        return False

# ------------------------------------------------------------
# AI Evaluation
# ------------------------------------------------------------

def evaluate_board(board: Board, ai_color: str) -> float:
    score = 0
    for row in range(8):
        for col in range(8):
            piece = board.board[row][col]
            if piece is None:
                continue
            color, ptype = piece
            value = PIECE_VALUES[ptype]
            table = PIECE_TABLES[ptype]
            table_row = row if color == 'w' else 7 - row
            table_col = col
            table_val = table[table_row][table_col]
            if color == ai_color:
                score += value + table_val
            else:
                score -= value + table_val
    return score

def get_ai_move(board: Board, ai_color: str) -> Optional[Move]:
    legal = board.generate_legal_moves()
    if not legal:
        return None
    best_move = None
    best_score = -float('inf')
    for move in legal:
        board_copy = copy.deepcopy(board)
        board_copy.make_move(move)
        score = evaluate_board(board_copy, ai_color)
        # Add randomness for variety
        if score > best_score or (score == best_score and random.random() < 0.2):
            best_score = score
            best_move = move
    return best_move

# ------------------------------------------------------------
# Pygame GUI
# ------------------------------------------------------------

class ChessGUI:
    def __init__(self):
        pygame.init()
        self.square_size = 70
        self.board_size = 8 * self.square_size
        self.margin = 40
        self.width = self.board_size + 2 * self.margin
        self.height = self.board_size + 2 * self.margin + 80
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Chess")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 18)
        self.big_font = pygame.font.SysFont("Arial", 30, bold=True)
        self.piece_font = pygame.font.SysFont("Segoe UI Symbol", self.square_size - 10)

        self.board = Board()
        self.board.set_fen("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
        self.mode = None          # 'ai' or 'two_player'
        self.player_color = 'w'   # always white if vs AI, but we could let choose
        self.ai_color = 'b'
        self.selected_sq = None
        self.legal_moves_for_selected = []
        self.game_over = False
        self.status_text = ""
        self.promotion_pending = False
        self.promotion_move = None
        self.last_move = None      # (from_sq, to_sq) for highlighting

        # Colors
        self.light = (240, 217, 181)
        self.dark = (181, 136, 99)
        self.highlight = (255, 255, 100, 100)
        self.move_highlight = (200, 200, 0, 100)
        self.bg = (50, 50, 50)

        self.show_start_menu()

    def show_start_menu(self):
        """Display start menu: Two Players or vs AI."""
        self.screen.fill(self.bg)
        title = self.big_font.render("Chess", True, (255, 255, 255))
        self.screen.blit(title, (self.width//2 - title.get_width()//2, 40))
        btn_w, btn_h = 200, 60
        spacing = 30
        x = self.width//2 - btn_w//2
        y = 150
        self.ai_btn = pygame.Rect(x, y, btn_w, btn_h)
        self.two_btn = pygame.Rect(x, y + btn_h + spacing, btn_w, btn_h)

        pygame.draw.rect(self.screen, (100, 200, 100), self.ai_btn)
        pygame.draw.rect(self.screen, (100, 150, 255), self.two_btn)
        ai_text = self.font.render("Play vs AI", True, (0,0,0))
        two_text = self.font.render("Two Players", True, (0,0,0))
        self.screen.blit(ai_text, (self.ai_btn.x + btn_w//2 - ai_text.get_width()//2,
                                   self.ai_btn.y + btn_h//2 - ai_text.get_height()//2))
        self.screen.blit(two_text, (self.two_btn.x + btn_w//2 - two_text.get_width()//2,
                                    self.two_btn.y + btn_h//2 - two_text.get_height()//2))
        pygame.display.flip()

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    x, y = event.pos
                    if self.ai_btn.collidepoint(x, y):
                        self.mode = 'ai'
                        self.player_color = 'w'
                        self.ai_color = 'b'
                        return
                    if self.two_btn.collidepoint(x, y):
                        self.mode = 'two_player'
                        self.player_color = 'w'  # white starts, both human
                        self.ai_color = None
                        return

    def draw_board(self):
        self.screen.fill(self.bg)
        ox, oy = self.margin, self.margin

        # Draw squares
        for row in range(8):
            for col in range(8):
                color = self.light if (row + col) % 2 == 0 else self.dark
                rect = pygame.Rect(ox + col*self.square_size, oy + row*self.square_size,
                                   self.square_size, self.square_size)
                pygame.draw.rect(self.screen, color, rect)

        # Highlight last move
        if self.last_move:
            for sq in self.last_move:
                r, c = square_to_coord(sq)
                rect = pygame.Rect(ox + c*self.square_size, oy + r*self.square_size,
                                   self.square_size, self.square_size)
                s = pygame.Surface((self.square_size, self.square_size), pygame.SRCALPHA)
                s.fill((255, 255, 0, 60))
                self.screen.blit(s, rect)

        # Highlight selected piece and legal moves
        if self.selected_sq:
            row, col = self.selected_sq
            rect = pygame.Rect(ox + col*self.square_size, oy + row*self.square_size,
                               self.square_size, self.square_size)
            s = pygame.Surface((self.square_size, self.square_size), pygame.SRCALPHA)
            s.fill((255, 255, 0, 100))
            self.screen.blit(s, rect)

        for move in self.legal_moves_for_selected:
            to_row, to_col = square_to_coord(move.to_sq)
            rect = pygame.Rect(ox + to_col*self.square_size, oy + to_row*self.square_size,
                               self.square_size, self.square_size)
            s = pygame.Surface((self.square_size, self.square_size), pygame.SRCALPHA)
            if move.capture:
                pygame.draw.circle(s, (0, 255, 0, 80), (self.square_size//2, self.square_size//2),
                                   self.square_size//2 - 5)
            else:
                pygame.draw.circle(s, (0, 255, 0, 100), (self.square_size//2, self.square_size//2), 12)
            self.screen.blit(s, rect)

        # Draw pieces
        for row in range(8):
            for col in range(8):
                piece = self.board.board[row][col]
                if piece:
                    symbol = UNICODE_PIECES[piece[0] + piece[1]]
                    text = self.piece_font.render(symbol, True, (0,0,0) if piece[0]=='w' else (30,30,30))
                    x = ox + col*self.square_size + (self.square_size - text.get_width())//2
                    y = oy + row*self.square_size + (self.square_size - text.get_height())//2
                    self.screen.blit(text, (x, y))

        # Labels
        for i in range(8):
            file_label = chr(ord('a') + i)
            rank_label = str(8 - i)
            f_text = self.font.render(file_label, True, (255,255,255))
            r_text = self.font.render(rank_label, True, (255,255,255))
            x = ox + i*self.square_size + self.square_size//2 - f_text.get_width()//2
            y = oy + self.board_size + 5
            self.screen.blit(f_text, (x, y))
            x = ox - 25
            y = oy + i*self.square_size + self.square_size//2 - r_text.get_height()//2
            self.screen.blit(r_text, (x, y))

        # Status
        status_y = oy + self.board_size + 40
        if self.game_over:
            color = (255, 100, 100)
        else:
            color = (255, 255, 255)
        status = self.status_text if self.status_text else f"{self.board.turn.upper()}'s turn"
        text = self.big_font.render(status, True, color)
        self.screen.blit(text, (self.width//2 - text.get_width()//2, status_y))

        if not self.game_over and self.board.in_check(self.board.turn):
            check_text = self.font.render("CHECK!", True, (255, 50, 50))
            self.screen.blit(check_text, (self.width//2 - check_text.get_width()//2, status_y + 35))

    def get_square_from_click(self, pos):
        x, y = pos
        ox, oy = self.margin, self.margin
        if x < ox or x > ox + self.board_size or y < oy or y > oy + self.board_size:
            return None
        col = (x - ox) // self.square_size
        row = (y - oy) // self.square_size
        return (row, col)

    def handle_promotion(self):
        options = ['q', 'r', 'b', 'n']
        labels = ['♕', '♖', '♗', '♘']
        btn_w, btn_h = 60, 60
        spacing = 10
        total_w = 4*btn_w + 3*spacing
        start_x = self.width//2 - total_w//2
        y = self.height//2 - btn_h//2
        buttons = []
        for i, label in enumerate(labels):
            rect = pygame.Rect(start_x + i*(btn_w+spacing), y, btn_w, btn_h)
            buttons.append((rect, options[i]))

        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        for rect, opt in buttons:
            pygame.draw.rect(self.screen, (200,200,200), rect)
            pygame.draw.rect(self.screen, (0,0,0), rect, 2)
            text = self.piece_font.render(labels[options.index(opt)], True, (0,0,0))
            self.screen.blit(text, (rect.x + (btn_w - text.get_width())//2,
                                    rect.y + (btn_h - text.get_height())//2))
        pygame.display.flip()

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    x, y = event.pos
                    for rect, opt in buttons:
                        if rect.collidepoint(x, y):
                            return opt
                if event.type == pygame.KEYDOWN:
                    key = event.unicode.lower()
                    if key in options:
                        return key

    def run(self):
        running = True
        while running:
            self.clock.tick(60)

            # AI move
            if not self.game_over and self.mode == 'ai' and self.board.turn == self.ai_color:
                pygame.time.wait(200)
                move = get_ai_move(self.board, self.ai_color)
                if move is None:
                    self.game_over = True
                    self.status_text = "AI has no moves"
                else:
                    self.board.make_move(move)
                    self.last_move = (move.from_sq, move.to_sq)
                    self.selected_sq = None
                    self.legal_moves_for_selected = []
                    self.check_game_end()
                continue

            # Events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and not self.game_over:
                    if self.promotion_pending:
                        continue
                    if self.mode == 'ai' and self.board.turn != self.player_color:
                        break  # not player's turn
                    pos = pygame.mouse.get_pos()
                    sq = self.get_square_from_click(pos)
                    if sq is None:
                        continue
                    row, col = sq

                    if self.selected_sq:
                        # Try to move
                        from_row, from_col = self.selected_sq
                        target_move = None
                        for move in self.legal_moves_for_selected:
                            to_row, to_col = square_to_coord(move.to_sq)
                            if (to_row, to_col) == (row, col):
                                target_move = move
                                break
                        if target_move:
                            # Check promotion
                            piece = self.board.board[from_row][from_col]
                            if piece and piece[1] == 'p' and (row == 0 or row == 7):
                                self.promotion_pending = True
                                self.promotion_move = target_move
                                promo = self.handle_promotion()
                                if promo:
                                    target_move.promotion = promo
                                    self.board.make_move(target_move)
                                    self.last_move = (target_move.from_sq, target_move.to_sq)
                                    self.promotion_pending = False
                                    self.promotion_move = None
                                    self.selected_sq = None
                                    self.legal_moves_for_selected = []
                                    self.check_game_end()
                                continue
                            else:
                                self.board.make_move(target_move)
                                self.last_move = (target_move.from_sq, target_move.to_sq)
                                self.selected_sq = None
                                self.legal_moves_for_selected = []
                                self.check_game_end()
                                continue
                        else:
                            # Clicked on another own piece?
                            piece = self.board.board[row][col]
                            if piece and piece[0] == (self.player_color if self.mode == 'ai' else self.board.turn):
                                self.selected_sq = (row, col)
                                legal = self.board.generate_legal_moves()
                                self.legal_moves_for_selected = [m for m in legal if square_to_coord(m.from_sq) == (row, col)]
                            else:
                                self.selected_sq = None
                                self.legal_moves_for_selected = []
                    else:
                        # Select piece
                        piece = self.board.board[row][col]
                        if piece and piece[0] == (self.player_color if self.mode == 'ai' else self.board.turn):
                            self.selected_sq = (row, col)
                            legal = self.board.generate_legal_moves()
                            self.legal_moves_for_selected = [m for m in legal if square_to_coord(m.from_sq) == (row, col)]

            self.draw_board()
            pygame.display.flip()

        pygame.quit()
        sys.exit()

    def check_game_end(self):
        if self.board.is_checkmate():
            self.game_over = True
            loser = self.board.turn
            winner = 'White' if loser == 'b' else 'Black'
            self.status_text = f"Checkmate! {winner} wins!"
        elif self.board.is_stalemate():
            self.game_over = True
            self.status_text = "Stalemate! Draw."
        elif self.board.is_draw():
            self.game_over = True
            self.status_text = "Draw by rule."
        else:
            self.status_text = ""

# ------------------------------------------------------------
# Main
# ------------------------------------------------------------

if __name__ == "__main__":
    gui = ChessGUI()
    gui.run()
    