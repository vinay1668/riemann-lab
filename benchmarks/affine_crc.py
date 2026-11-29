"""Run from the lab folder with python3 -m benchmarks.affine_crc."""
import hashlib
import json
from pathlib import Path
import platform
import random
import zlib

from riemann_lab.affine_fixtures import select_fixtures


def crc_bitwise(payload, polynomial=0xedb88320):
    state = 0xffffffff
    for byte in payload:
        state ^= byte
        for _ in range(8):
            state = (state >> 1) ^ (polynomial if state & 1 else 0)
    return state ^ 0xffffffff


def run():
    rng = random.Random(46129)
    fixtures = [i.to_bytes(2, 'big') for i in rng.sample(range(65536), 256)]
    selected = select_fixtures(fixtures, 2)
    if len(selected) != 17:
        raise AssertionError("Fixture set does not span the entire domain")
    # Independent rank audit: enumerate all XORs of offsets from the first point.
    base = int.from_bytes(selected[0], 'big')
    span = {base}
    for data in selected[1:]:
        direction = int.from_bytes(data, 'big') ^ base
        span.update([x ^ direction for x in span])
    if len(span) != 65536:
        raise AssertionError("Selected fixtures fail the independent span check")
    def mistakes(fn, inputs):
        return sum(fn(x) != zlib.crc32(x) for x in inputs)
    def exceptional(x):
        return crc_bitwise(x) ^ int(x == bytes.fromhex("ffff"))
    methods = {'bitwise': crc_bitwise, 'changed_polynomial': lambda x: crc_bitwise(x, 0x82f63b78),
               'exception_at_ffff': exceptional}
    outcomes = {name: {'basis': mistakes(fn, selected), 'domain': mistakes(fn, (
        i.to_bytes(2, 'big') for i in range(65536)))} for name, fn in methods.items()}
    files = [Path(__file__), Path('riemann_lab/affine_fixtures.py')]
    print(json.dumps(dict(seed=46129, python=platform.python_version(), fixtures=[x.hex() for x in fixtures],
        selected=[x.hex() for x in selected], span=len(span), mismatches=outcomes,
        sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}), indent=2))


if __name__ == '__main__':
    run()
