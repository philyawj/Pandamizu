"""Measure peak RSS in a fresh subprocess for each thread count."""
import argparse
from pathlib import Path
import resource
import subprocess
import sys

import chess.engine

parser = argparse.ArgumentParser()
parser.add_argument("binary", type=Path)
parser.add_argument("threads", type=int, nargs="?")
args = parser.parse_args()
if args.threads is None:
    for threads in (1, 2):
        subprocess.run([sys.executable, __file__, str(args.binary), str(threads)], check=True)
else:
    with chess.engine.SimpleEngine.popen_uci(str(args.binary)) as e:
        e.configure({"Threads": args.threads, "Hash": 32})
        info = e.analyse(chess.Board(), chess.engine.Limit(time=0.75))
        e.quit()
    rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    print(args.threads, rss, info["depth"], info["nodes"], flush=True)
    if rss > 64 * 1024 * 1024:
        raise RuntimeError("HCE RSS ceiling exceeded")
