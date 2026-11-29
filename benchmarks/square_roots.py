"""Run from the lab root: python3 -m benchmarks.square_roots NEW_OUTPUT_DIR"""
from hashlib import sha256
import json
from pathlib import Path
import platform
from random import Random
from statistics import median
import sys
from time import perf_counter_ns

import sympy
from riemann_lab.square_roots import PrimeField


def census():
    # Sieve is independent of the field constructor and its primality check.
    limit = 65536
    composite = bytearray(limit)
    for k in range(2, 256):
        if not composite[k]:
            for multiple in range(k*k, limit, k):
                composite[multiple] = 1
    histogram = {}
    examples = {}
    for p in range(5, limit, 4):
        if composite[p]:
            continue
        z = 2
        while pow(z, (p-1)//2, p) != p-1:
            z += 1
        histogram[z] = histogram.get(z, 0) + 1
        examples.setdefault(z, p)
    largest = max(histogram)
    p = examples[largest]
    # Independently enumerate the squares for the extremal example.
    residues = {x*x % p for x in range(p)}
    assert all(a in residues for a in range(1, largest)) and largest not in residues
    return dict(primes=sum(histogram.values()), histogram=histogram, maximum=largest, example=p)


def run(output):
    corpus = Path('benchmarks/sqrt_inputs.json')
    cases = json.loads(corpus.read_text())
    results = []
    totals = {}
    rng = Random(5712)
    for case in cases:
        p, values = case['p'], case['inputs']
        reference = [sympy.sqrt_mod(a, p) for a in values]
        ctx = PrimeField(p)
        methods = {
            'setup': lambda: PrimeField(p),
            'warm_batch': lambda: ctx.sqrt_many(values),
            'cold_batch': lambda: PrimeField(p).sqrt_many(values),
            'fresh_per_input': lambda: [PrimeField(p).sqrt(a) for a in values],
            'sympy': lambda: [sympy.sqrt_mod(a, p) for a in values],
        }
        timings = {name: [] for name in methods}
        for _ in range(5):
            names = list(methods)
            rng.shuffle(names)
            for name in names:
                start = perf_counter_ns()
                answer = methods[name]()
                timings[name].append(perf_counter_ns() - start)
                if name != 'setup' and answer != reference:
                    raise ValueError(f'Root disagreement at {p} in {name}')
        results.append(dict(p=p, raw_ns=timings))
        for name, samples in timings.items():
            totals[name] = totals.get(name, 0) + median(samples)
    files = [corpus, Path(__file__), Path('riemann_lab/square_roots.py'), Path('benchmarks/freeze_sqrt.py')]
    record = dict(python=platform.python_version(), machine=platform.machine(), platform=platform.platform(),
                  sympy=sympy.__version__, sha256={f.name: sha256(f.read_bytes()).hexdigest() for f in files},
                  cases=results, sum_of_medians_ns=totals, census=census(), input_seed=574031, order_seed=5712)
    output.mkdir(parents=True, exist_ok=False)
    (output/'measurements.json').write_text(json.dumps(record, indent=2)+'\n')
    print(totals, record['census'])
    print('Per-field ratios (SymPy / cold batch)', [round(median(r['raw_ns']['sympy']) / median(r['raw_ns']['cold_batch']), 2) for r in results])

if __name__ == '__main__':
    run(Path(sys.argv[1]))
