# SPDX-License-Identifier: Apache-2.0
"""Enumerate an illustrative disclosure model exactly. No sampling or patient data."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import prod

PRIORS = {"A": F(1, 10), "B": F(1, 5)}
HIGH = {0: F(1, 4), 1: F(3, 4)}
SCORES = (11, 14)
DEFAULT = (14, 11, 14, 11, 14)


def rounded(score, step):
    """Nearest integer multiple of step, with half steps rounded up."""
    if step not in (1, 5, 10):
        raise ValueError("Resolution must be 1, 5 or 10 percentage points")
    return step * ((2 * score + step) // (2 * step))


def conditional(n, step, hidden):
    """P(released transcript | hidden, background) after merging rounded outcomes."""
    if not 1 <= n <= 5:
        raise ValueError("Use one to five releases")
    mass = defaultdict(F)
    p = HIGH[hidden]
    for raw in product(SCORES, repeat=n):
        key = tuple(rounded(s, step) for s in raw)
        mass[key] += prod(p if s == 14 else 1 - p for s in raw)
    return dict(mass)


def posterior(prior, evidence, step):
    if not 0 < prior < 1 or any(x not in SCORES for x in evidence):
        raise ValueError("Expected a nondegenerate prior and raw scores of 11 or 14")
    key = tuple(rounded(x, step) for x in evidence)
    yes = prior * conditional(len(key), step, 1)[key]
    no = (1 - prior) * conditional(len(key), step, 0)[key]
    return yes / (yes + no)


def auc(n, step):
    """Exact within-group AUROC. Rank by likelihood ratio and split ties equally."""
    pos, neg = (conditional(n, step, h) for h in (1, 0))
    rank = {k: pos[k] / neg[k] for k in pos}
    return sum(px * ny * (1 if rank[x] > rank[y] else F(1, 2) if rank[x] == rank[y] else 0)
               for x, px in pos.items() for y, ny in neg.items())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", choices=PRIORS, default="A")
    parser.add_argument("--scores", type=int, choices=SCORES, nargs=5, default=DEFAULT)
    args = parser.parse_args()
    prior = PRIORS[args.group]
    print("SPDX-License-Identifier: CC0-1.0")
    print("ILLUSTRATIVE MODEL ONLY | no clinical forecasts or participant records")
    print("P(H=1 | A)=1/10, P(H=1 | B)=1/5. Given H, annual scores are independent.")
    print("P(14 | H=1)=3/4, P(14 | H=0)=1/4. All other scores equal 11.")
    print(f"Group {args.group} | prior {float(prior):.1%} | raw scores {list(args.scores)}")
    for step in (1, 5, 10):
        print(f"\nResolution {step} percentage point(s)")
        print("Year  Shared   Latest alone   All to date   Change vs prior   AUROC to date")
        for year in range(1, 6):
            seq = args.scores[:year]
            latest = posterior(prior, seq[-1:], step)
            post = posterior(prior, seq, step)
            print(f"{year:4}  {rounded(seq[-1],step):5}%   {float(latest):12.2%}   "
                  f"{float(post):11.2%}   {float(post-prior)*100:+12.2f} pp   "
                  f"{float(auc(year,step)):13.4f}")
    print("\nAUROC averages over all possible transcripts within this group.")


if __name__ == "__main__":
    main()
