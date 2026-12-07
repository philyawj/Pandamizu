"""Freeze the preregistered, two-budget worst-reply and mean contrast."""
from statistics import mean

from corpus import quality


def score(trajectories):
    return [[mean(quality(*s) for s in row["samples"]) for row in lines]
            for lines in trajectories]


def robust(row):
    scored = {move: score(replies) for move, replies in row.get("branches", {}).items()
              if replies}
    pairs = []
    for a, left in scored.items():
        for b, right in scored.items():
            if a == b:
                continue
            differences = [min(f(x) - f(y) for f in (mean, min)) for x, y in zip(left, right)]
            pairs.append((min(differences), a, b))
    if pairs:
        effect, high, low = max(pairs)
        if effect >= 1:
            return dict(high=high, low=low, effect=effect)
    return None
