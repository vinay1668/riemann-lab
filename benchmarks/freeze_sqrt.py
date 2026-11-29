"""Freeze fresh prime moduli and uniform input batches before measurement."""
import json
from pathlib import Path
from random import Random
from sympy import isprime

def corpus(seed):
    rng = Random(seed)
    cases = []
    for bits in (16, 32, 63):
        for s in (1, 2, 4, 8):
            while True:
                odd = rng.getrandbits(bits - s) | 1 | (1 << (bits - s - 1))
                p = (odd << s) + 1
                if isprime(p):
                    break
            cases.append(dict(p=p, s=s, inputs=[rng.randrange(p) for _ in range(64)]))
    return cases

if __name__ == '__main__':
    with Path('benchmarks/sqrt_inputs.json').open('x') as out:
        json.dump(corpus(574031), out, indent=1)
