import random
import chess

rng = random.Random(2026120504)
for i in range(200):
    board = chess.Board.from_chess960_pos(rng.randrange(960)) if i % 2 else chess.Board()
    for ply in range(85):
        if board.is_game_over():
            break
        print(int(board.chess960), board.fen(shredder=board.chess960, en_passant="fen"))
        moves = sorted(board.legal_moves, key=chess.Move.uci)
        board.push(rng.choice(moves))
