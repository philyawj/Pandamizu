"""Descriptive referee-PV measurements on the preregistered strata."""
from collections import Counter
import json
from pathlib import Path
import chess

HERE = Path('benchmarks/session-5')


def material(board, side):
    return sum(w*(len(board.pieces(p,side))-len(board.pieces(p,not side)))
               for p,w in enumerate((0,1,3,3,5,9,0)) if w)


def weaknesses(board, side):
    pawns = [chess.square_file(s) for s in board.pieces(chess.PAWN,side)]
    return sum(max(0,n-1) for n in Counter(pawns).values()), sum(
        f-1 not in pawns and f+1 not in pawns for f in pawns)


def active(board, side):
    enemy = board.pieces(chess.PAWN,not side)
    def relative(s):
        return chess.square_rank(s) if side else 7-chess.square_rank(s)
    passed = any(relative(s)>=4 and not any(abs(chess.square_file(s)-chess.square_file(t))<=1
                 and relative(t)>relative(s) for t in enemy) for s in board.pieces(chess.PAWN,side))
    return passed or any(relative(s)>=4 and not board.pawns & chess.BB_FILES[chess.square_file(s)]
                         for s in board.pieces(chess.ROOK,side))


def main():
    refs = {r['fen']:r['base'] for r in map(json.loads,(HERE/'labels.jsonl').open())}
    for name,split in [('development','dev'),('final','final')]:
        moves = {r['fen']:r['move'] for r in map(json.loads,Path('.local/session5',name+'.jsonl').open())
                 if r['style']=='Zen'}
        counts = Counter()
        for r in json.loads((HERE/'probe.json').read_text()):
            if r['split']!=split:
                continue
            b = chess.Board(r['fen'],chess960=r['chess960'])
            side = b.turn
            old = weaknesses(b,side)
            chosen = chess.Move.from_uci(moves[r['fen']])
            if b.piece_type_at(chosen.from_square)==chess.PAWN:
                child = b.copy(stack=False)
                child.push(chosen)
                new = weaknesses(child,side)
                counts['pawn moves']+=1
                counts['new doubled']+=max(0,new[0]-old[0])
                counts['new isolated']+=max(0,new[1]-old[1])
            candidates = refs[r['fen']]
            selected = next((x for x in candidates if x['move']==chosen.uci()),None)
            if selected is None:
                continue
            counts['chosen move referee top three']+=1
            before = material(b,side)
            values,activity = [],[]
            for ply,s in enumerate(selected['pv'].split()):
                b.push_uci(s)
                values.append(material(b,side)-before)
                if ply%2==0:
                    activity.append(active(b,side))
            if r['stratum'] in ('quiet','pressure') and len(activity)>=4:
                counts['four own turns observed']+=1
                counts['activity all four']+=all(activity[:4])
            if len(values)>=5:
                counts['sacrifice classifiable']+=1
                if any(max(values[i:i+4])<=-1 for i in range(1,len(values)-3)):
                    counts['sustained investment']+=1
                    counts['investment within 10 referee cp']+=candidates[0]['cp']-selected['cp']<=10
            if r['stratum']=='exchange' and len(values)>=2:
                start=chess.Board(r['fen'],chess960=r['chess960'])
                if candidates[0]['cp']>=150:
                    counts['advantage >=150, two plies']+=1
                    first, second=selected['pv'].split()[:2]
                    capture=start.is_capture(start.parse_uci(first))
                    start.push_uci(first)
                    counts['first capture and recapture']+=capture and start.is_capture(start.parse_uci(second)) and first[2:4]==second[2:4]
        print(json.dumps({'split':split,'counts':counts}))


if __name__=='__main__':
    main()
