# 014 · Stress testing ambiguous memory routes

The previous suite admitted at most one route on every task. Preserve
the screen and deliberately create overlapping predictions on its first
eight probes. Keep the normal training, development and assessment
domains wide enough to distinguish the routes.

## Shared memory and tasks

Use the Decision 010 noise regimes, gates and five families. Keep the
four original source skills and their mined square-plus-offset template.
Add four affine skills of the form 2x + b with source offsets 0.76, 0.88,
1.12 and 1.24. Estimate each intercept from independent clean source
samples with slope 2 fixed, then verify it on disjoint source development
inputs. Freeze these four as replay candidates and composition inputs
only. Mine templates from the original four skills. All arms receive
the same library and retain their normal queue policies.

For the composition family, draw b from the four added offsets and
sample c uniformly in [2, 3.5] in the target (2x + b)² + c. Give its eight
routing probes distinct x values in [-0.125, 0.125]. The other 56
training points and the 32 development and 32 interpolation inputs use
the original wide domain. Extrapolation uses the usual shifted domain.
All splits use disjoint inputs. Keep the other four families on their
ordinary sampling protocol as controls. The narrow probe distribution
is a deliberate stress condition. Keep the same probe order for all
policies and pair inputs and latent targets across noise regimes.

## Separate tuning and local lock

Tune K over 1, 2, 3 and 4 on six draws per family with development seed
85623. Retain the Decision 013 tie-break, router and template-only robust
factor 2.0. Compare ranked E, current estimated-noise E and D on 16 fresh
private draws per family across all seven paired observation conditions.
Keep the same 20 proposals and five-second cap. Charge all probe and
fitting work. Freeze all 1,680 search outcomes before grading. Keep
private inputs and seeds out of Studio.

Report how often the screen admits multiple candidates, how many tasks
try a later route, and how many are solved after that route. Compare the
ambiguous composition family with the controls. D uses fixed order
with a larger library, so its memory proposals can leave less of its
budget for ordinary basis search. The locked comparison evaluates the
configured policies. Per-cap tuning records isolate the cap on the
separate development suite.
