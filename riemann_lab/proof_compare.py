"""Compare reviewed source locations in the two editions of the Dirichlet GRH proof."""

from dataclasses import dataclass
from pathlib import Path
import re


@dataclass(frozen=True)
class Location:
    module: str
    name: str


@dataclass(frozen=True)
class Pair:
    readable: Location
    compact: Location
    interpretation: str


PAIRS = {
    "few-translates": Pair(
        Location("New.Spanning.SecondMoment.FewTranslates", "IsSpread.exists_few_le_finrank_iSup_range"),
        Location("New.Heights.OneDeterminant", "exists_few_translates"),
        "Both give a small family of maps whose images span much of the target. "
        "At the same spread error η = 3ε/2, the readable coverage floor is 1 − 32η/3 "
        "and the compact floor is 1 − 4η. The family-size bounds also differ.",
    ),
    "main-inequality": Pair(
        Location("New.Reduction.MainInequality", "star_inequality"),
        Location("New.Main", "star_inequality"),
        "Both bound a weighted remainder. The readable statement writes the error budget "
        "as f·a·logB⁵. The compact statement factors it as logB²·budget. Each edition "
        "supplies its own definitions of data and remainder.",
    ),
    "one-sided": Pair(
        Location("New.Reduction.OneSidedBound", "eventually_primeRemainder_le_rpow"),
        Location("New.Main", "eventually_primeError_le_rpow"),
        "The readable result exposes the modulus and prime and uses exponent −1/2 + ε. "
        "The compact result bundles the parameters and uses −1/2 + 8ε with ε < 1/100.",
    ),
}

PIN = "72fead102f663d5c7a407964a13dc0cf9d977207"
DEFAULT_PROOF = Path(__file__).resolve().parents[2] / "riemann-proof"


def source_path(src: Path, module: str) -> Path:
    return src.joinpath(*module.split(".")).with_suffix(".lean")


def imports(lines: list[str]):
    """Read the simple import headers used by this snapshot."""
    for line in lines:
        code = line.partition("--")[0].strip()
        if not code:
            continue
        if not code.startswith("import "):
            break
        yield from code.split()[1:]


def footprint(src: Path, module: str) -> tuple[set[str], int]:
    pending = [module]
    visited = set()
    line_count = 0
    while pending:
        current = pending.pop()
        if current in visited:
            continue
        visited.add(current)
        lines = source_path(src, current).read_text(encoding="utf-8").splitlines()
        line_count += len(lines)
        for dependency in imports(lines):
            if dependency.split(".")[0] != "Mathlib":
                pending.append(dependency)
    return visited, line_count


def signature(path: Path, name: str) -> tuple[int, str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    pattern = re.compile(rf"^(?:lemma|theorem) {re.escape(name)}(?=\s|:)")
    starts = [index for index, line in enumerate(lines) if pattern.match(line)]
    if len(starts) != 1:
        raise ValueError(f"Expected one declaration of {name} in {path}, found {len(starts)}")
    start = starts[0]
    for end in range(start, len(lines)):
        if ":=" in lines[end]:
            statement = [*lines[start:end], lines[end].partition(":=")[0].rstrip()]
            return start + 1, "\n".join(statement).rstrip()
    raise ValueError(f"Incomplete declaration of {name} in {path}")


def compare(proof: Path, query: str, show_modules: bool = False) -> str:
    match = next(((key, pair) for key, pair in PAIRS.items()
                  if query in (key, pair.readable.name, pair.compact.name)), None)
    if match is None:
        raise ValueError(f"Unknown comparison {query!r}. Available topics: {', '.join(PAIRS)}")
    topic, pair = match
    report = [topic, pair.interpretation, f"Pairing reviewed at {PIN}"]
    for edition, location in (("grh", pair.readable), ("grh-compact", pair.compact)):
        src = proof.resolve() / edition / "src"
        path = source_path(src, location.module)
        line, statement = signature(path, location.name)
        modules, count = footprint(src, location.module)
        report.extend(["", f"{path}:{line}", statement,
                       f"Local import footprint including this file: {len(modules)} modules, "
                       f"{count:,} source lines (including comments and whitespace)."])
        if show_modules:
            report.extend(sorted(modules))
    report.extend(["", "Counts stop at Mathlib. They describe whole-file imports. "
                   "The displayed headers omit surrounding section variables."])
    return "\n".join(report)
