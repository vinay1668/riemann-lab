# Working in Riemann Lab

Read README.md and docs/NOTEBOOK.md first. The user is a software engineer who
wants substantial research progress with short explanations of the purpose,
findings, and next decision. Avoid teaching every implementation detail.

Keep the scientific record useful:

- Consult primary sources and record the exact theorem, domain, version, and
  assumptions in docs/SOURCES.md. Separate reported verification from checks
  actually run here. Do not broaden RH to arbitrary versions of GRH.
- Preserve the distinction between composite evidence, primality under an
  inherited assumption, a probable-prime screen, and an inconclusive result.
- Keep mathematical derivations, implementation validation, and empirical
  performance claims separate. Existing algorithms and elementary engineering
  improvements are not new mathematical discoveries.
- Run `python3 -m unittest discover -s tests -v` after relevant code changes.
- Save experiment inputs, raw measurements, environment, parameters, and code
  hashes. Never overwrite a nonempty results folder. Freeze new held-out inputs
  before tuning, and do not call a reused public dataset fresh held-out evidence.
- Update docs/NOTEBOOK.md when a milestone yields a finding or changes direction.
  A negative result is useful when it makes the next decision clearer.
- Prefer bounded local experiments. The existing CLI makes no model calls.
  Any future agent controller must explicitly expose its budget, checkpoints,
  and stopping conditions and must not silently introduce billable API use.

The next milestone is recorded in docs/NOTEBOOK.md. Preserve prior experiment
artifacts while investigating it.
