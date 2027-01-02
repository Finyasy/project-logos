# 003 · Learning a single numeric parameter from saved skills

The existing subtree miner can recover the shared square in x² + 1, x² + 4
and x² + 9. We also want the whole rule x² + c. Start with a restricted
form of anti-unification that replaces one numeric leaf in a complete
expression. Require x, distinct source hashes and at least two distinct
values. Keep every other leaf exact, including fitted coefficients. Even
tiny differences elsewhere can prevent a match. Preserve operand order
except for addition and multiplication.

## Development workflow

Choose two to eight development skills from `logos skills list` and run
`logos skills templates ID1 ID2 [ID3 ...] --value 7`. Omit the value to
inspect patterns alone. The report pairs source IDs with observed values.
A parameter marker is descriptive JSON only. Binding produces a candidate
with a bounded fitted constant through the existing parser. No registry
writes, score inheritance or automatic injection occur. A valid expression
can still fail at evaluation time, for example through division by zero.

## Transfer experiment

Freeze source skills before sampling new tasks. Compare search from scratch,
exact skill reuse and template reuse on the same tasks and budgets. Fit any
new parameter using training samples alone. Never supply the target value
as a command argument in a measured trial. Count mining, fitting and failed
attempts, then measure first success, total time and held-out error including
unrelated tasks. Manual binding only tests representation. Transfer remains
an open question until the comparisons show a benefit.
