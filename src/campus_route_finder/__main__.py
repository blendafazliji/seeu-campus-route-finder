"""Command line:  python -m campus_route_finder J01 N05  [--edges edges_test.csv]"""
import argparse

from .data import load_campus
from .routing import compare_all


def main(argv=None):
    p = argparse.ArgumentParser(description="Find walking routes on the SEEU campus.")
    p.add_argument("start", nargs="?", default="J01", help="start location ID (default J01)")
    p.add_argument("goal", nargs="?", default="N05", help="destination ID (default N05)")
    p.add_argument("--edges", default=None, help="edges file in data/ (default edges.csv)")
    args = p.parse_args(argv)

    g = load_campus(args.edges)
    for a, b, reason in g.skipped:
        print(f"Skipped walkway {a}-{b}: {reason}")
    message, results = compare_all(g, args.start, args.goal)
    if message:
        print(f"{args.start} -> {args.goal}: {message}")
        return
    for r in results:
        print(r["algorithm"])
        print("Route:", " -> ".join(g.names[n] for n in r["path"]))
        print(f"Distance: {r['distance_m']:.0f} m | Walking: {r['minutes']} min | "
              f"Walkways: {r['walkways']} | Expanded: {r['expanded']}\n")


if __name__ == "__main__":
    main()
