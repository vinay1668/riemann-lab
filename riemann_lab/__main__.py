"""Run with python3 -m riemann_lab from the project directory."""

import argparse
from dataclasses import asdict
from fractions import Fraction
import json
from pathlib import Path

from .primality import fixed_base_screen, miller_grh


def _nonnegative(value: str) -> int:
    number = int(value)
    if number < 0:
        raise argparse.ArgumentTypeError("Must be nonnegative")
    return number


def _positive(value: str) -> int:
    number = _nonnegative(value)
    if number == 0:
        raise argparse.ArgumentTypeError("Must be positive")
    return number


def main() -> None:
    from .proof_compare import DEFAULT_PROOF, PAIRS, compare

    parser = argparse.ArgumentParser(description="Riemann Lab: evidence before claims")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="Inspect one integer")
    check.add_argument("n", type=int)
    check.add_argument("--bound", choices=("conservative", "rational"), default="rational")
    check.add_argument("--max-bases", type=_nonnegative, default=25_000)
    experiment = commands.add_parser("experiment", help="Run reproducible benchmark suites")
    experiment.add_argument("--samples", type=_positive, default=3, help="Per generated category and bit size")
    experiment.add_argument("--repeats", type=_positive, default=3)
    experiment.add_argument("--seed", type=_nonnegative, default=20261128)
    experiment.add_argument("--output", type=Path, help="A new or empty results directory")
    roots = commands.add_parser("sqrt", help="Find square roots for a shared prime modulus")
    roots.add_argument("prime", type=int)
    roots.add_argument("values", nargs="+", type=int)
    comparison = commands.add_parser("proof-compare", help="Compare paired Lean declarations")
    comparison.add_argument("topic", help=f"Declaration name or topic: {', '.join(PAIRS)}")
    comparison.add_argument("--proof", type=Path, default=DEFAULT_PROOF, help="Path to the two-edition checkout")
    comparison.add_argument("--modules", action="store_true", help="List the local imports transitively")
    budget = commands.add_parser("span-budget", help="Bound independent directions covered under IsSpread")
    budget.add_argument("--source-dim", type=_positive, required=True)
    budget.add_argument("--target-dim", type=_positive, required=True)
    budget.add_argument("--spread", required=True, help="Assumed spread error, e.g. 3/100")
    budget.add_argument("--maps", type=_nonnegative, required=True, help="Maximum number of maps to select")
    size = commands.add_parser("lcm-size", help="Bound packed bytes for lcm(1, ..., n)")
    size.add_argument("n", type=_positive)
    size.add_argument("--bytes", type=_nonnegative, help="Available unsigned payload bytes")
    args = parser.parse_args()
    if args.command == "lcm-size":
        from .lcm_size import size_report

        print(json.dumps(size_report(args.n, args.bytes), indent=2))
        return
    if args.command == "proof-compare":
        try:
            print(compare(args.proof, args.topic, args.modules))
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
        return
    if args.command == "span-budget":
        from .span_budget import rank_floor

        try:
            rank = rank_floor(args.source_dim, args.target_dim, Fraction(args.spread), args.maps)
        except (ValueError, ZeroDivisionError) as exc:
            parser.error(str(exc))
        print(f"Assuming IsSpread with error {args.spread}, a choice of at most {args.maps} maps "
              f"spans at least {rank} of {args.target_dim} independent directions.")
        return
    if args.command == "sqrt":
        from .square_roots import PrimeField

        try:
            print(json.dumps(PrimeField(args.prime).sqrt_many(args.values)))
        except ValueError as exc:
            parser.error(str(exc))
        return
    if args.command == "check":
        from sympy import isprime

        reference = {
            "algorithm": "sympy.isprime",
            "classified_as_prime": bool(isprime(args.n)),
            "guarantee": "definitive below 2**64" if args.n < 2**64 else "probable-prime reference only above 2**64",
        }
        print(json.dumps({
            "grh_test": {**asdict(miller_grh(args.n, bound=args.bound, max_bases=args.max_bases)), "n": str(args.n)},
            "fast_screen": {**asdict(fixed_base_screen(args.n)), "n": str(args.n)},
            "reference": reference,
            "note": "Python implementation tested empirically; no end-to-end formal verification in this project.",
        }, indent=2))
    else:
        from .experiment import run

        try:
            output = run(samples=args.samples, repeats=args.repeats, seed=args.seed, output=args.output)
        except (ValueError, FileExistsError) as exc:
            parser.exit(2, f"Experiment not started: {exc}\n")
        print(f"\nRead {output / 'REPORT.md'}")


if __name__ == "__main__":
    main()
