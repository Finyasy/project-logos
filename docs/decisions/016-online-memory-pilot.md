# 016 · Proposed pilot for online memory and amortization

This is a development proposal after the [joint roadmap review](../roadmap_review.md).
The aim is to measure whether growing memory pays for itself on a task
stream using the existing bounded expression language.

## First implementation

Run the same deterministic stream with three policies. Scratch starts every
task without memory. Online replay starts empty and can promote development-
accepted concrete expressions after solving a task. Online template reuse
additionally mines the existing one-slot patterns from the accepted library
every five newly accepted tasks. Keep fixed versioned caps on the number of
stored skills, templates and attempts. Log insertion, eviction and policies
along with the content IDs of eligible expressions. Use the same underlying
least-squares basis search and the 20-proposal, five-second cooperative
per-task budget across the three policies.

Build the first stream with affine, quadratic, periodic and composition
tasks followed by revisits. Include a fixed archive of past tasks for
revisit measurements. Use separate streams and order permutations in later
runs to distinguish transfer from order effects. The learner may inspect
each task's training and development data after it arrives. Grade frozen
snapshots and target outputs externally, and keep those scores unavailable
to the learner. Templates re-enter search as candidates and must pass the
regular gate for the new task.

## Measurements

- Count search, promotion, retrieval and mining in whole-stream wall time.
  Report cumulative held-out successes beside cumulative cost at every
  prefix. Use repeated timing runs before describing a break-even
  horizon. An earlier time crossover with lower coverage is not a
  quality-matched speedup.
- With a frozen task archive, track revisit success and the specification's
  ACC and BWT. Declare whether the revisit exposes training samples to the
  policy. Frozen replay without fitting measures retention under a
  different contract from relearning under the original budget.
- Measure the bytes of each library snapshot and the bytes of an equivalent
  archive stored independently. Count the template, bindings and dependency
  encodings in any compression comparison. Use structural filters to keep
  the first miner bounded. Reserve the term MDL for an explicit code and
  avoid treating a node count as a full byte-closure measurement.
- Persist attempt and source lineage in versioned JSON first. Treat SQLite
  storage, automatic demotion, multi-slot mining and 2D execution as
  separate changes so the first pilot can attribute changes in outcome.

A useful first milestone is a reproducible CPU-only stream with a visible
success and cost comparison, including zero-transfer or negative-transfer
cases. This protocol remains proposed until the runner and tests exist.

## Frozen pilot configuration

Run three paired streams of 40 noise-free tasks each. Use independent
input draws from a fresh sealed seed. Each stream has eight tasks per
stage. Shuffle the order within each stage and rotate the execution
order of policies. Use exact affine, quadratic-offset, periodic and
transformed-periodic targets. The composition stage includes both a
periodic skill squared plus a new offset and an affine skill squared
plus a new offset. The last stage revisits two targets per preceding
stage with fresh train, development and assessment inputs. Use the
existing 64/32/32/32 split sizes and 1e-8 RMSE gate on all splits.

All policies use residual-guided least-squares basis search, 20 proposals,
five seconds and first acceptance. Online replay uses strict training
probes for known concrete expressions. Online template reuse uses
the existing estimated-noise ranked screen with multiplier 2.0,
gap ratio 0.15 and hard cap four, with ordinary least-squares fitting
throughout. It may compose mined templates around stored skills.
Keep eight concrete skills by FIFO insertion. Every five distinct
accepted insertions, replace the template snapshot with the first four
templates in the existing deterministic miner order. Each template
contains a self-contained pattern and historical source IDs. It may
outlive an evicted source.

For memory promotion only, round fitted constants to ten decimal
places before rechecking both training and development gates. The
rounding permits stable structural grouping of nearly identical
floating-point estimates. Store the original tree if rounding fails
the gate. Score the original accepted candidate on the locked split.
Keep a content hash and log every promotion, duplicate and eviction.
Store the capped memory in the worker and export frozen JSON snapshots.
No up-front library acquisition is charged because all libraries start
empty. Promotion and mining time are charged as they occur.

The worker sees each task's train and development inputs only. It
receives no stage name, target formula, revisit mapping or locked input.
The evaluator grades the frozen outputs when the worker completes.
Between-stage retention measures exact replay only. From each snapshot,
use the original archive task's development split to select the first
passing stored expression in FIFO order, then use locked splits to
grade it. Compute replay ACC across four earlier stage cohorts and
BWT across the first three against their stage-end replay score. Score
fresh revisit searches separately. Compare serialized snapshot payload
bytes against a cumulative independent expression archive, with
independent scopes documented. Neither is a runtime-closure metric.

Sum per-task elapsed time within each policy stream. Include lookup,
search, promotion, mining and snapshot serialization. Exclude evaluator
work and report I/O. Report paired cumulative solves and elapsed cost,
without declaring a break-even horizon from one timing pass per stream.
