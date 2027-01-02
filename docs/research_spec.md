# Project Logos — Research & Engineering Specification

> **Learning to discover, verify, compress and reuse executable intelligence.**

| Field | Value |
|---|---|
| GitHub repository | [Finyasy/project-logos](https://github.com/Finyasy/project-logos) |
| Python package | `logos` (local package; distribution name: `project-logos-ai`, subject to availability) |
| Owner / research engineer | Bryan Mogendi Bosire |
| Document version | 0.1.2 — discovery pilot |
| Original proposal date | 31 December 2026 |
| Status | v0.1.0 public pilot completed. The research hypotheses remain open. |
| Development target | MacBook Pro M4 Pro, 24 GB unified memory |
| Suggested license | Apache-2.0 for original code, subject to dependency and dataset licensing review |

**GitHub description:** An experimental neuro-symbolic learning framework for discovering, verifying, compressing and composing executable skills without retraining the underlying neural model.

**Suggested topics:** `neuro-symbolic-ai`, `program-synthesis`, `symbolic-regression`, `heuristic-learning`, `continual-learning`, `agentic-ai`, `machine-learning`, `knowledge-compression`.

**Pilot update.** [Decision 002](decisions/002-discovery-pilot.md) records the implemented grammar, search order, fitted parameters, negative controls and costs. Use [the experiment guide](../experiments/README.md) for working commands and [implementation status](implementation_status.md) to distinguish implemented features from the design targets below. The original proposal used v0.1 as a research milestone. The software version records a pilot release while independent locked evaluation remains open.

**Reading guide.** The [implementation status](implementation_status.md) describes the runnable prototype. Sections 5–11 describe planned capabilities. [Decision 001](decisions/001-symbolic-search.md) records the first budget diagnostic, proposed experimental controls and criteria for adopting new methods. The [original proposal](https://github.com/Finyasy/project-logos/blob/3e3f418554ce76856c8424982dace97e1114c605/docs/research_spec.md) remains available for comparison.

---

## 1. Abstract and motivation

Machine learning commonly fits numerical parameters inside a predefined function class. An alternative is to search for executable functions: mathematical expressions, symbolic rules, algorithms or compositions of existing skills. A neural model can guide that search while an independent environment provides feedback on whether a candidate works.

Project Logos investigates whether an agent can acquire **persistent, testable and transferable procedural knowledge** by generating and revising programs instead of updating its own neural weights. The project will compare parameter fitting with program discovery; measure accuracy, out-of-distribution generalization, storage, discovery cost and inference efficiency; and test whether acquired skills help solve new tasks.

The long-term motivation is a computational account of general intelligence as the coordinated acquisition and application of reusable cognitive primitives. The initial goal is much narrower and falsifiable: build a small research engine that learns an executable skill, verifies it on unseen cases, stores it and later reuses it with no LLM call on the execution path.

Logos is not a claim to have built AGI, nor a claim that all intelligence can be compressed into short code. It is a laboratory for testing when this kind of representation helps, where it fails and how it complements conventional ML.

## 2. Research questions and hypotheses

**Main question:** Can experience-driven program discovery create a continually improving skill library while holding a neural teacher's weights fixed, and can that library improve transfer and efficiency on new tasks?

| ID | Hypothesis | Test and falsifier |
|---|---|---|
| H1 | Explicit functions can match a fitted neural model on structured tasks and extrapolate better. | Compare held-out and shifted-domain error. Refuted for the selected tasks if matched-budget baselines consistently perform as well or better. |
| H2 | LLM-guided proposal search is more sample-efficient than unguided program search on some task families. | Compare evaluation calls, time and cost at a common quality threshold, under fixed budgets. |
| H3 | Stored verified skills improve later performance without increasing neural parameters. | Randomize task order and compare with a memory-disabled agent. Refuted if memory gives no net benefit or causes regressions. |
| H4 | Composing reusable abstractions is more effective than memorizing separate solutions. | Hold out new combinations of known primitives; compare compositional search, nearest-skill reuse, and from-scratch discovery. |
| H5 | Some task capabilities can be represented much more compactly in executable form than in fitted model artifacts. | Measure total deployable bytes at equivalent quality, including dependencies and required state. No claim of compressing all model capabilities. |
| H6 | A bounded process that improves its proposal strategy can reduce future discovery cost. | Freeze the evaluator; compare a revised search policy against its original version on unseen tasks. This is meta-learning, not evidence of open-ended recursive AGI. |

### Scope boundaries

- Version 0.1 uses synthetic, low-dimensional numerical problems and a restricted expression language.
- Version 0.2 expands to original grid-world and combinatorial tasks with deterministic or seeded simulators.
- Version 0.3 adds verified skill retrieval, transfer and composition.
- No autonomous access to private systems; no live browser control or arbitrary internet access for generated programs in the initial releases.
- No bank/customer data, production credit decisions or employer code in the public repository. A separate authorized, anonymized challenger study could be considered later.
- No training a frontier foundation model, no claim of matching a general chatbot, no unrestricted self-modification.

## 3. Intellectual foundations: fitting vs. discovering the function

### 3.1 Parameter-space learning

Given samples D = {(x_i, y_i)}, ordinary supervised learning chooses a function class f_theta and fits its parameters:

$$
\theta^* = \arg\min_\theta \frac{1}{n}\sum_{i=1}^n \ell(f_\theta(x_i), y_i).
$$

A ReLU network can approximate a broad range of continuous functions on compact domains under universal approximation assumptions. The theorem does not identify the correct generating mechanism, provide an efficient learning algorithm, or guarantee extrapolation.

### 3.2 Program-space learning

Instead of fixing a single functional form, choose a program skeleton or typed expression space $\mathcal P$ and search for a program:

$$
P^* = \arg\min_{P\in\mathcal P}
\left[
\widehat L_{\mathrm{dev}}(P) + \lambda\,\mathrm{Complexity}(P)
\right].
$$

Candidate programs may contain symbolic structure and optimized constants. This means symbolic discovery and parameter fitting are complementary rather than mutually exclusive.

Example: people can draw an approximately circular curve without formal geometry. A learned predictor could fit points on the circumference, while a symbolic learner could identify the invariant:

$$
(x-a)^2+(y-b)^2=r^2.
$$

The circle equation is compact and supports transformations and deductions. But many alternative formulas can fit any finite set of observed points; the correct abstraction cannot be inferred uniquely without inductive biases, adequate observations and assumptions. Program discovery is difficult because structures, operators and constants must be chosen jointly.

### 3.3 Planning versus learning

- **Planning:** choose an action sequence with an existing policy or world model.
- **Symbolic reasoning:** infer conclusions from explicit representations and rules.
- **Program discovery:** find a representation or algorithm that satisfies examples or constraints.
- **Heuristic learning (working definition):** repeatedly propose or revise executable policies using feedback and retain verified improvements.
- **Continual learning:** demonstrated durable changes in capabilities across a sequence of tasks, with retention and transfer measured. Merely storing text or executing rules does not establish continual learning.

### 3.4 Compression

Minimum description length (MDL) motivates selecting a concise explanation of observations:

$$
P^* = \arg\min_P \big[L(P) + L(D\mid P)\big].
$$

Here both terms are description lengths in bits under a specified coding scheme. A more practical engineering proxy uses AST node count, program bytes and validation error; it is not exact MDL unless a proper residual coding scheme is implemented.

Kolmogorov complexity is the shortest program that reproduces an object, relative to a reference universal machine. It is generally uncomputable. We therefore report measured representation sizes and achievable trade-offs, never a proof that we have discovered the shortest possible program.

A compact formula that predicts data accurately is not necessarily a lossless compressor of the original file. Lossless regeneration requires all inputs, initial conditions and residual noise, with byte-for-byte validation.

For the first comparison, use AST size plus a separate penalty per independent fitted constant. Compare penalties of 0, 1 and 3 on the same candidate archive. Track precision and storage separately. [Decision 001](decisions/001-symbolic-search.md) specifies parameter counting and the sensitivity analysis.

### 3.5 A bounded formalization of intelligent behaviour

Define a Logos agent:

$$
\mathcal A = (O,M,W,R,P,L,C,G,V,B)
$$

- $O$: observation adapter
- $M$: episodic records and procedural skill memory
- $W$: world model, if needed
- $R$: reasoning and task decomposition
- $P$: planner / search procedure
- $L$: candidate-learning operator
- $C$: abstraction and compression operator
- $G$: goal specification and constraints
- $V$: independent verification and evaluation
- $B$: resource budget and operational boundary

At step $t$, the agent's state contains a skill library $K_t$ and experience log $H_t$. A frozen generator $q_\phi$ proposes programs:

$$
p_t \sim q_\phi(\cdot \mid \tau, K_t, H_t, B_t),
\qquad \phi_{t+1}=\phi_t.
$$

The trusted evaluator runs $p_t$ against examples or an environment:

$$
e_t = V(p_t, \tau, D_{\mathrm{dev}}).
$$

A gated update changes the library, not the generator's neural weights:

$$
K_{t+1} =
\begin{cases}
\mathrm{Promote}(K_t,p_t), & \text{if the versioned development gate passes},\\
K_t,& \text{otherwise}.
\end{cases}
$$

Promotion is not equivalent to proof of correctness. A separate locked test measures the generalization of a frozen search procedure/library. Failed candidates produce experience records; they do not become trusted skills.

For a finite task suite, define an empirical efficiency index (all costs normalized against declared reference scales):

$$
I_B(\mathcal A)=\frac1N\sum_{i=1}^N S(\mathcal A,\tau_i;B)
-\lambda_1 c_{\mathrm{compute}}-\lambda_2 c_{\mathrm{bytes}}
-\lambda_3 c_{\mathrm{latency}}.
$$

This is an experimental task-suite score, not universal intelligence. Report each component and Pareto frontier in addition to any weighted scalar. Legg–Hutter universal intelligence motivates evaluating an agent across environments, but it is not directly implementable as a fully general exact benchmark [9].

### 3.6 Limits

A program may overfit, memorize examples or delegate work to an enormous library. Code is not automatically explainable; a compact program can be hard to understand. The space of programs grows combinatorially, and general termination and equivalence are undecidable. Verification, resource constraints, strong baselines and honest accounting are essential.

## 4. What we learn from Hugging Face PyBot

### 4.1 Documented evidence

PyBot [1] is a chatbot whose deployed implementation consists of Python code and data rather than a neural language model. Its README reports more than 1,000 participating development agents, over 5,000 evaluated revisions, approximately 640,000 lines of bot code and a rise from 0% to 26% on SmolTalkBench. The comparison to SmolLM-360M-Instruct is for the reported benchmark, not a general equivalence of capabilities.

The related swarm field report [2] describes coordination at large scale and reports a nine-day development run and over 8,500 merged pull requests. Treat these as author-reported results, not independent reproduction.

### 4.2 Architecture and selected source inspection

| PyBot component | Documented location | Implication for Logos |
|---|---|---|
| CLI | `pybot.py` | Keep interface and cognitive implementation separate. |
| Runtime | `bot.runtime` (imported by CLI) | Define one explicit task execution contract. |
| Understanding | `bot/understanding/` | Convert input into typed observations and task contracts. |
| Conversation memory | `bot/memory/` | Distinguish current context from durable acquired skills. |
| Knowledge | `bot/knowledge/` | Separate declarative facts from procedural capabilities. |
| Specialized modules | `bot/modules/` | Use typed skill plugins with explicit interfaces. |
| Selection | `bot/modules/arbiter.py` | Separate candidate proposal from trusted selection. |
| Composition | `bot/compose/` | Keep output presentation independent of evaluation. |

The published CLI source [3] exposes significant engineering choices: it loads the bot's runtime, passes text and a mutable memory object to a single-turn function, retrieves the answer and module attribution, and separately measures time. The inspected CLI maintains conversation state across interactive or piped turns and supports reset. A fallback reply on exception keeps the CLI usable; Logos should instead record typed failures in its evaluation trail and not quietly count fallbacks as success.

The README documents module arbitration; the full arbiter implementation and bot internals could not be retrieved in this review. The table above therefore maps published responsibilities, not an audited call graph. The field report was available in indexed text but its direct page returned an unpublished-status screen during this review. No PyBot benchmark was run here.

### 4.3 What not to copy

PyBot illustrates the scale at which coding agents can produce non-neural software, but its large source/knowledge footprint also raises questions about redundancy, maintenance, generalization, and the total cost of generating the system. Development-time swarm improvement is not proof that the deployed chatbot autonomously learns reusable programs.

Logos differs in four ways:

1. Prioritize **algorithmic abstraction** over accumulating conversational response patterns.
2. Treat the LLM as an optional discovery-time proposer rather than a required execution-time dependency.
3. Make persistent, verifiable, reusable skills the unit of learning.
4. Evaluate transfer, composition, costs, and performance on held-out tasks rather than only conversation quality.

### 4.4 A hands-on PyBot study (first week, optional micro-project)

In a separate directory:

```bash
git clone https://github.com/huggingface/pybot.git vendor/pybot
cd vendor/pybot
git rev-parse HEAD
python -m pybot --help
python -m pybot -v -s 42 -p "What is a prime number?"
python -m unittest discover -s tests
```

Record the checked-out SHA, environment, reply module, and latency. Trace a single conversation through the runtime, understanding, memory, module proposals, arbitration and output composer. Compare answers on 20 self-authored prompts, paraphrases and multi-turn cases. Count failures and inspect at least three examples. Do not treat your prompt set as a replication of SmolTalkBench.

Use a disposable environment when running unfamiliar code. Keep upstream source outside the Logos source tree by default; retain notices and attribution for anything intentionally reused.

## 5. Target architecture

```mermaid
flowchart TD
    U["Task contract + examples"] --> O["Task parser / orchestrator"]
    O --> R["Retrieve candidate skills"]
    R --> V{"Verified compatible skill?"}
    V -->|yes| X["Bounded skill executor"]
    V -->|no| G["Candidate generator: DSL / search / optional LLM"]
    G --> S["Static validation + isolated evaluation"]
    S --> E["Trusted metrics + counterexamples"]
    E --> A{"Development gate passed?"}
    A -->|no; budget remains| G
    A -->|yes| K["Versioned skill registry"]
    K --> R
    E --> H["Append-only experiment log"]
    A -->|budget exhausted| F["Best valid result or abstain"]
    X --> T["Result + provenance"]
    X --> H
    K -. frozen snapshot .-> Q["Independent locked-test suite"]
```

### Cognitive components and the order of implementation

| Component | V0.1 implementation | Later extension |
|---|---|---|
| Observation | Typed numerical examples | Structured simulation state, documents |
| Reasoning | Deterministic task routing | Optional frozen LLM proposer |
| Planning | Enumeration and budgeted search | A*, beam search, MCTS on suitable tasks |
| Learning | Fit constants and select expression trees | Evolutionary program search with feedback |
| Memory | SQLite task/skill records; hashed files | Typed dependency graph and semantic retrieval |
| Verification | Domain checks, unit tests, seeded validation | Property tests, restricted SMT proofs |
| Compression | AST complexity and canonical bytes | Common-subexpression extraction and learned DSL primitives |
| Arbiter | Deterministic eligibility then quality/complexity | Calibration, Pareto selection, routing uncertainty |

Separate the **control plane** (LLM, scheduler, retrieval, trusted evaluator) from the **execution plane** (restricted programs). Generated candidates cannot change evaluation code, budgets, permission policy, registry promotion rules or held-out data.

## 6. Repository layout

Start with a small package; introduce new modules only when a milestone needs them.

```text
project-logos/
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .github/workflows/ci.yml
├── docs/
│   ├── research_spec.md
│   ├── decisions/
│   └── experiments/
├── src/logos/
│   ├── cli.py
│   ├── contracts.py
│   ├── orchestrator.py
│   ├── dsl/
│   │   ├── ast.py
│   │   ├── interpreter.py
│   │   └── grammar.py
│   ├── search/
│   │   ├── enumerator.py
│   │   ├── constants.py
│   │   ├── evolutionary.py
│   │   └── llm_proposer.py
│   ├── evaluation/
│   │   ├── metrics.py
│   │   ├── runner.py
│   │   └── promotion.py
│   ├── memory/
│   │   ├── registry.py
│   │   └── retrieval.py
│   ├── environments/
│   │   ├── equations.py
│   │   └── gridworld.py
│   └── baselines/
│       ├── regression.py
│       ├── mlp.py
│       └── pysr_adapter.py
├── configs/
│   └── equation_v01.toml
├── benchmarks/
│   ├── public/
│   └── protocols/
├── tests/
│   ├── unit/
│   ├── property/
│   └── integration/
├── experiments/
│   ├── run_equations.py
│   └── run_transfer.py
└── artifacts/                  # ignored by Git except sample results
```

Locked test generators, secret seeds and private evaluation cases must live outside the candidate-authoring workspace and source repository accessible to agents. A public test set can be used for debugging, but it is not a hidden evaluation.

## 7. Technical specification and interfaces

### 7.1 Task and candidate contracts

The [current contracts](../src/logos/contracts.py) include `Sample`, `DevelopmentTask`, `Budget` and `QualityGate`. The following interfaces describe a future generalization. Keep the standard-library implementation for the pilot and introduce schema dependencies only when a concrete validation need arises.

```python
from dataclasses import dataclass
from typing import Any, Protocol, Mapping, Sequence

@dataclass(frozen=True)
class TaskSpec:
    task_id: str
    kind: str                 # initially: equation_regression
    input_schema: Mapping[str, Any]
    output_schema: Mapping[str, Any]
    objective: str
    constraints: tuple[str, ...]
    development_data_id: str
    version: str

@dataclass(frozen=True)
class Budget:
    max_evaluations: int
    max_wall_seconds: float
    max_candidate_nodes: int
    max_candidate_bytes: int
    max_llm_tokens: int
    max_cost_usd: float

@dataclass(frozen=True)
class Candidate:
    candidate_id: str
    expression: str           # JSON-formatted, restricted DSL; not Python
    parent_id: str | None
    generator: str
    dependencies: tuple[str, ...] = ()

@dataclass(frozen=True)
class EvalResult:
    valid: bool
    loss: float
    nrmse: float
    complexity_nodes: int
    artifact_bytes: int
    latency_ms: float
    failure_codes: tuple[str, ...]
    feedback: Mapping[str, Any]

class Proposer(Protocol):
    def propose(self, task: TaskSpec,
                feedback: Sequence[Mapping[str, Any]],
                parents: Sequence[Candidate],
                budget: Budget) -> Sequence[Candidate]: ...

class Evaluator(Protocol):
    def evaluate_development(self, task: TaskSpec,
                             candidate: Candidate) -> EvalResult: ...

class Registry(Protocol):
    def retrieve(self, task: TaskSpec) -> Sequence[Candidate]: ...
    def promote(self, task: TaskSpec,
                candidate: Candidate, result: EvalResult) -> str: ...
```

These are illustrative interfaces; implement schema validation, immutable content IDs and serialization explicitly. Do not expose final-test methods through the proposer API.

### 7.2 Restricted language first

The proposed grammar extends the current one-variable integer DSL. The illustration uses future variable names such as `x0`. The runnable tutorial accepts `x`.

```text
Expr := x0 | x1 | bounded_constant
      | add(Expr, Expr) | sub(Expr, Expr) | mul(Expr, Expr)
      | div(Expr, Expr) | square(Expr)
      | sin(Expr) | cos(Expr) | exp(Expr) | log(Expr)
```

- Begin with polynomial operators and progressively introduce nonlinearity.
- AST objects are JSON, parsed using a strict schema and interpreted by a trusted vectorized evaluator; never pass candidate text to Python `eval` or `exec`.
- Permit only declared variables, finite constants in a bounded range, bounded tree depth and node count. Reject invalid arity and unknown operators.
- Define valid numerical domains and fail on NaN, infinity, near-zero denominators, invalid logs or overflow. Do not silently redefine mathematics. If protected operators are studied, identify their semantics as part of the benchmark.
- Normalize commutative operations, serialize deterministically and cache exact duplicates under identical evaluation conditions. Numeric probes may prioritize candidates. Preserve every distinct parameterized structure unless equivalence is established. Evaluate bounded equality saturation only after measuring redundancy and checking domain and floating-point semantics.
- Fit on training data. Solve coefficients that enter linearly by least squares with bounds where needed. Compare bounded nonlinear optimization with optional automatic differentiation on the remaining parameters. Score structure on development validation. Include the constants in the deployed artifact and report solver cost and failure modes.
- No unbounded loops, recursion, arbitrary imports, file access or shell commands in v0.1.

Example candidate under the proposed grammar, for documentation only

```json
{"op":"add","args":[
  {"op":"mul","args":[{"const":3},{"op":"square","args":[{"var":"x0"}]}]},
  {"op":"add","args":[{"op":"mul","args":[{"const":2},{"var":"x0"}]},{"const":5}]}
]}
```

Normalize/serialize the tree, hash it, evaluate and record the outcome. Generate a standalone renderer (e.g., human-readable equation and equivalent trusted interpreter representation) only after validation.

### 7.3 Candidate search

Implement four strategies under the same interface:

1. **Enumeration:** systematic breadth-by-complexity search; deduplicate equivalent trees.
2. **Random search:** sample from identical grammar with identical bounds and constant-fitting budget.
3. **Evolutionary search:** maintain a diverse population, mutate or recombine trees, retain valid elites.
4. **LLM-guided search:** compare scalar training loss against signed training residuals under matched budgets. Send only approved training examples and DSL context. Keep development selection in the controller and locked evaluation separate. See the [feedback example and prompt](decisions/001-symbolic-search.md). A frozen teacher may propose existing methods, so success does not necessarily mean a novel discovery.

Use an archive rather than only a single incumbent because program quality and complexity can trade off. Support a Pareto frontier across deviation, complexity and runtime.

```python
# Pseudocode: trusted control plane, not a complete implementation.
def discover(task, proposer, evaluator, registry, budget, log, gate):
    archive = []
    feedback = []
    for seed_candidate in registry.retrieve(task):
        if budget.exhausted():
            break
        result = evaluator.evaluate_development(task, seed_candidate)
        budget.record_evaluation(result)
        log.record(task, seed_candidate, result)
        if result.valid:
            archive.append((seed_candidate, result))

    while not budget.exhausted():
        candidates = proposer.propose(
            task, feedback[-5:], select_parents(archive), budget)
        if not candidates:
            break
        for candidate in candidates:
            if budget.exhausted():
                break
            if not schema_is_valid(candidate):
                log.rejected(candidate, reason="schema")
                budget.record_rejected()
                continue
            result = evaluator.evaluate_development(task, candidate)
            budget.record_evaluation(result)
            log.record(task, candidate, result)
            feedback.append(training_feedback_only(task, candidate, result))
            if result.valid:
                archive = update_pareto_archive(archive, candidate, result)
    selected = select_eligible_best(archive, gate)
    if selected is None:
        return abstain(task)
    skill = registry.promote(task, *selected)
    return skill
```

The controller supplies the proposer with approved training inputs, filtered feedback and candidate expressions only. The proposer must have no access to validation files or scoring logs. The helper `training_feedback_only` constructs an allowlisted payload from training data. In this pseudocode, the mutable budget tracker is a trusted wrapper around the immutable Budget limits above. Count proposals, rejections, optimizer evaluations, model tokens, runtime and cost; enforce caps before calls and stop on exhaustion. Do not use locked-test performance to tune prompts, choose algorithms, or update the registry.

### 7.4 Skill registry and memory

Use SQLite for metadata and a content-addressed artifact directory for immutable candidate versions. Example schema:

| Field | Purpose |
|---|---|
| skill_id, version, content_hash | Identity and integrity |
| task_family, input_schema, output_schema | Typed retrieval and compatibility |
| artifact_path, representation, dependencies | Executable expression and closure |
| provenance | Search strategy, parent hashes, teacher ID, code revision |
| dev_metrics, verified_properties | Development evidence and documented scope |
| domains, known_failures | Applicability and caveats |
| status | candidate / accepted / deprecated / quarantined |
| created_at, supersedes | Version history |
| regression_suite_id | Required checks before replacement |

Example manifest:

```yaml
skill_id: polynomial_042
version: 1
representation: expression_ast
task_family: numeric_regression
inputs: {x0: float}
outputs: {y: float}
applicability: "Finite scalar inputs; validated ranges in run record"
content_hash: "<sha256>"
dependencies: []
status: candidate
provenance:
  run_id: "<run-id>"
  generator: enum-v1
  git_commit: "<sha>"
```

Store no credentials or proprietary data in logs. Maintain three memory layers:

- **Episodic:** attempts, failures, evidence and resource use.
- **Semantic:** concept descriptions, metadata and task families.
- **Procedural:** executable artifacts, validated constraints and dependency graphs.

Retrieval starts with exact signatures and domain checks; later add similarity retrieval. A retrieved skill is a hypothesis of applicability, not automatic permission to execute. Revalidate under new task contracts. For composition, construct typed acyclic graphs, bound recursion/dependency depth and test composed behavior, not just the individual functions.

For v0.3, expose compatible skills as typed, versioned calls in the grammar. Compare this with a second stage that mines reusable functions from accepted programs through anti-unification. Measure transfer and the cost of storing and executing dependencies. See [Decision 001](decisions/001-symbolic-search.md) for the four comparison arms.

### 7.5 Safe evaluation, verification and sandboxing

The current pilot uses a restricted in-process interpreter and checks elapsed time between candidates. The v0.1 design adds a separate worker with enforceable resource limits. Reject unexpected data types and oversized inputs. Record resource failures explicitly.

If v0.2 introduces generated Python:

- Run candidates in a disposable, dedicated isolated container or VM, non-root, no network, no secrets, no Docker socket, no host home or repository mounts.
- Provide only read-only candidate code and small approved input data; provide a bounded temporary scratch directory, CPU/memory/pid/time/output caps, drop privileges, and use platform-appropriate syscall restrictions.
- The evaluator and test secrets remain outside the worker; communicate using a narrow validated protocol. Do not let candidate code write scores or inspect scoring internals.
- Static checks are defense-in-depth, never a complete sandbox. Container limits alone are not proof of isolation; test escape attempts and use a stronger execution boundary if needed.
- Require explicit human review before any external action, deployment or changes to core guardrails; all acquired executable capabilities remain rollbackable.
- Test malformed ASTs, invalid math domains, timeouts, memory exhaustion, oversized output, attempted forbidden file/network access, and tampered metrics. Use trusted fixtures to test the defense without exposing sensitive systems.

Formal verification optional: use SymPy simplification and Z3 for bounded supported domains and properties. Numerical sampling does not prove equivalence; symbolic tools have assumptions and undecidable cases.

## 8. Experimental program

### Experiment 1 — Mathematical function discovery (first release)

Begin with [the search-order and constant-fitting protocol](decisions/001-symbolic-search.md). The public tutorial recovered the target at candidate position 1,267 in a complete run. The 1,000-candidate run abstained. Record first success, total work, termination reason and the best eligible candidate separately. Use a known-structure diagnostic arm to distinguish poor fitting from incomplete search.

Generate task families with random coefficients and distinct structures: linear, quadratic, polynomial, rational on safe domains, trigonometric, exponential and mixed low-dimensional functions. Include noise and deliberately misspecified grammar cases.

For tutorial purposes only, one target is $y=3x^2+2x+5$. Do not reveal target formula to the agent in a benchmark.

| Split | Purpose |
|---|---|
| Training samples | Fit constants/parameters; e.g. 128 points in [-2, 2]. |
| Development validation | Choose structure and tune discovery; independent points in [-2, 2]. |
| Locked interpolation | Independent inputs from the same domain, never shown to proposer. |
| Locked extrapolation | Inputs outside [-2, 2], e.g. [-4, -2.1] and [2.1, 4] after domain checks. |
| Held-out task families | New templates or compositions not used to tune the system. |

Use the same training information per method. For a pilot, 20 generated tasks per studied family across at least 3 search seeds, then expand based on observed variance. Store generated data and seed commitments; randomize coefficients and construct novel combinations to reduce memorization effects.

**Baselines:**

- Mean predictor and ordinary linear/polynomial regression.
- Small PyTorch MLP (e.g., 2 hidden layers of width 32, standardized inputs).
- PySR with declared operator set and configured budget.
- Random and enumerative DSL search.
- LLM one-shot proposal and feedback-guided proposal (same model).

**Metrics:** RMSE, NRMSE, MAE, symbolic equivalence where justified, failure rate, held-out extrapolation error, artifact bytes, AST nodes, fit/discovery time, inference latency and search cost. Report noise-free and noisy regimes separately.

**Acceptance for v0.1 (engineering targets, not result claims):** restricted interpreter passes its tests; at least one hidden noiseless quadratic with bounded small integer coefficients is recovered by the search (or to NRMSE <= 1e-6); accepted candidate can be reused offline after process restart; the runner generates a traceable baseline comparison report. If target recovery fails, publish the failure and diagnose search coverage rather than weakening evaluation.

### Experiment 2 — Policy discovery in a simulated world

Build a small original grid-navigation or resource-collection environment with procedurally generated layouts, obstacles and seeded dynamics. Express policy as a bounded function of observable state; no access to the simulator's hidden future.

- Example objective: maximize normalized reward while reaching the goal and avoiding invalid moves.
- Baseline: random valid moves, greedy distance heuristic, BFS/A* with the same available state, tabular Q-learning or DQN/PPO if the observation/action structure makes them appropriate.
- Allow LLM-guided policy proposals and evolutionary search with identical observation access.
- Assess mean return, success rate, steps, held-out layouts, layout sizes, observation noise, budget and policy artifact size.
- Separate fixed preprogrammed heuristics from heuristics genuinely modified by feedback.
- Include ablation on planning horizon and whether a transition model is available.

This isolates the idea from a complex browser, game assets or external APIs. A later browser environment may be introduced only with permission and a controlled offline benchmark.

### Experiment 3 — Compressing a learned capability

Train a small MLP teacher on a structured regression or control task. Sample public training inputs and teacher outputs to fit a symbolic/student program. Test on both teacher agreement and ground-truth target performance.

Compare:

1. Original MLP.
2. Quantized/pruned MLP or smaller distilled MLP.
3. Symbolic regression student.
4. Logos-generated program.

Measure compression **only at a declared quality tolerance**:

$$
\mathrm{Ratio} = \frac{\text{deployable baseline bytes}}{\text{deployable candidate bytes}}.
$$

Report model-only and complete deployable footprints, including weights, program, constants, required data and dependency closure. Compare marginal and full shared-runtime sizes separately; a function that calls a large library is not a free compression. Include teacher query cost and discovery compute. Report quality-versus-size and quality-versus-latency Pareto frontiers; include cases where compression fails.

### Experiment 4 — Continual acquisition and compositional transfer

Create a sequential curriculum:

1. Learn affine functions.
2. Learn multiplication and quadratic growth.
3. Learn periodic functions.
4. Learn transformed functions that combine prior primitives.
5. Learn a new task family, then revisit earlier tasks.

Use held-out tasks requiring new combinations, e.g., $a\sin(bx+c)+dx^2$. Do not give a complete solution in a prompt or memory entry. Compare memory on/off, flat skill retrieval versus explicit composition, and a fact/trace-only memory variant.

Define task quality $R_{i,j}\in[0,1]$ measured after learning tasks through stage $i$ on task $j$ using a fixed normalization. After $T$ stages:

$$
\mathrm{ACC}_T = \frac1T\sum_{j=1}^T R_{T,j},
\qquad
\mathrm{BWT} = \frac1{T-1}\sum_{j=1}^{T-1}(R_{T,j}-R_{j,j}).
$$

Backward transfer (BWT) quantifies average change in old-task performance. Also measure forgetting as the average decline from each old task's historical maximum, forward transfer relative to the fresh-agent baseline before first training on each new task, reuse rate, time/evaluations saved, and skill library growth.

Preferably freeze library snapshots for each stage and evaluate outside the learning loop; record transfer metrics without allowing agents to inspect hidden outcomes. Skill library growth without positive transfer is not sufficient evidence for H3/H4.

### Experiment 5 — Swarm-guided discovery and meta-learning (stretch)

Start with a single proposer. Once the evaluation engine is reliable, test two to four independent proposals per round, optionally with researcher, implementer, critic and optimizer roles simulated sequentially or in a small parallel pool. All roles submit candidate artifacts to the exact same trusted evaluator. Use multiple independent runs and compare against a single proposer using the same aggregate token/candidate budget.

Study whether diversity and feedback improve search yield rather than simply spending more compute. A bounded policy change (e.g., choosing search operators based on previous successes) may be tested against a fixed held-out task distribution. Do not permit self-modification of verification, permissions or infrastructure.

### Optional applied track — Banking-style tabular intelligence

Use synthetic credit-like variables and labels or appropriately licensed public tabular datasets. Compare a calibrated LR, XGBoost and compact symbolic risk-score challenger using AUC, Gini, KS, calibration, stability, complexity and inference cost. Separate training, development and out-of-time evaluation. Treat any relationship found as predictive, not causal. This is educational only, not a deployable banking model, and may not use employer data without formal authorization.

## 9. Reproducibility and scientific evaluation

### 9.1 Common protocol

1. Freeze task generators, splits, metrics, success criteria, operator grammar and computational budgets before confirmatory trials.
2. Run an exploratory development stage. Keep all locked test seeds and labels isolated.
3. Equalize comparable information access, candidate/simulation evaluations and resource ceilings. If equal budgets are impossible (e.g., GPU vs API teacher), report resource-performance curves and explicitly describe differences.
4. Record all attempts, not just successes.
5. Freeze the chosen implementation and skill snapshots. Perform independent locked evaluation without promoting skills from final-test feedback.
6. Report failures, effect sizes, paired bootstrap confidence intervals over independent tasks (account for repeated seeds), and descriptive compute statistics. Do not treat thousands of correlated observations within one task as independent tasks.
7. Version any new benchmark after exposure. Do not re-label a repeatedly inspected test as a fresh holdout.

### 9.2 Metric definitions

| Metric | Definition / convention |
|---|---|
| RMSE | Square root of mean squared prediction error |
| NRMSE | RMSE divided by target standard deviation on the relevant split, floored by a declared epsilon; report RMSE separately in nearly constant-target cases |
| Symbolic recovery | Proven equivalent under defined domain, or numerical agreement explicitly labeled empirical |
| Success rate | Fraction of tasks meeting predeclared quality and validity thresholds; count timeouts and abstentions separately and as non-success |
| Search efficiency | Evaluator calls / token count / elapsed time to first eligible result; censor unsuccessful runs at budget |
| Artifact size | Exact serialized bytes and complete dependency closure; document shared runtime accounting |
| Inference latency | Median and p95 over repeated warmed runs with same batch sizes, plus cold-start cost |
| Discovery cost | CPU time, actual token counts/API cost where available, energy estimates only if metered or assumptions stated |
| Transfer | Improvement versus fresh-agent and memory-disabled baselines for new tasks |
| Retention | ACC, BWT and forgetting on prior task suite |
| Verification quality | Required deterministic/property test pass rate and known domain limitations |

### 9.3 Run records

Use JSONL and SQLite locally before adopting MLflow. A run record should include:

```json
{
  "schema_version": 1,
  "run_id": "example-only",
  "task_suite": "equations-v01",
  "task_id": "synthetic-001",
  "git_sha": "<commit>",
  "seed": 42,
  "config_hash": "<sha256>",
  "data_hash": "<sha256>",
  "strategy": "enumeration",
  "teacher_model": null,
  "budget": {"max_evaluations": 1000, "max_wall_seconds": 120},
  "candidate_count": null,
  "valid": null,
  "dev_nrmse": null,
  "artifact_bytes": null,
  "latency_p50_ms": null,
  "wall_seconds": null,
  "accepted_skill_hash": null
}
```

This is a schema illustration, not executed results. Append locked test results under separate run IDs. Track software versions, OS/hardware, prompt hashes, cached-response status, observed teacher model IDs and dependency lock. Publish scripts and safe synthetic seeds. Keep secrets, untrusted code dumps and large binary artifacts out of Git.

### 9.4 Suggested experiment report table

| Method | Success (%) | ID NRMSE | OOD NRMSE | Size (B) | Discovery (s) | p95 latency (ms) | Calls / tokens / cost |
|---|---:|---:|---:|---:|---:|---:|---|
| Polynomial regression | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| MLP | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| PySR | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| DSL random search | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| Logos guided search | TBD | TBD | TBD | TBD | TBD | TBD | TBD |

Make plots for accuracy vs. size, convergence vs. evaluation budget, extrapolation across domains, discovery vs. execution cost, and continual-learning task-by-stage heatmaps.

## 10. Technology and laptop resource plan

| Layer | Initial choice | When to expand |
|---|---|---|
| Environment | Python 3.11/3.12, uv lockfile, pytest, Ruff | Type checking and packaging CI |
| Numerical | NumPy, SciPy, scikit-learn | PyTorch for MLP and RL experiments |
| Symbolic | Typed DSL, SymPy | PySR (Julia backend) after baseline harness works |
| Agent | Python protocol + deterministic proposer | Optional API or local model behind provider-agnostic adapter |
| Memory | SQLite, SHA-256 file store | Embeddings only if typed retrieval is inadequate |
| Game environment | Original seeded grid-world | Gymnasium adapter and Stable-Baselines3 |
| Verification | pytest, Hypothesis | Z3 for selected formal constraints |
| Experiment data | JSONL, CSV/Parquet, matplotlib | MLflow and Streamlit as needed |
| Execution boundary | Restricted interpreter, isolated worker | Dedicated hardened VM/container for generated code |

Use CPU first. The 24 GB Mac should be adequate for this pilot; PySR's first setup and Julia compilation may require patience. PyTorch CPU is the default reproducible baseline; optional Metal/MPS can be benchmarked if available. Start local quantized coding models only after measuring their actual memory footprint; use small models or a separately budgeted API if the local model is unsuitable. Avoid running heavy local inference, Julia, containers and training concurrently without checking memory. Pin dependencies after compatibility tests.

For the expanded grammar, proposed experimental limits per run include 1,000 structural candidates, 120 seconds for a small synthetic task, 32 AST nodes, a 4 KB canonical expression cap, bounded constant optimization (e.g., at most 50 residual evaluations per candidate), 3 seeds, and no paid calls by default. These settings are separate from the v0.0.1 demo defaults of 2,000 candidates and 30 seconds. Track residual calls, gradient evaluations, restarts and total wall time separately. Record changes in a new comparison group. The LLM variant should have an explicit user-approved token and spend cap, not open-ended calls.

## 11. Twelve-week implementation roadmap

The original sequence below estimates effort. The package, test runner, parser and finite enumerator already cover parts of weeks 1–3. Start new work from the [current backlog](roadmap.md).

| Week | Work | Deliverable / learning objective |
|---|---|---|
| 1 | Read PyBot CLI/architecture and FunSearch; create repository, task contracts and basic test suite | Understand neural-guided developers vs non-neural execution; commit reproducible setup |
| 2 | Implement DSL parser/interpreter, canonicalization, domain checks, synthetic suite | Formal representation, ASTs, trusted evaluation |
| 3 | Implement enumerator, constant fitting, random search | Program search and combinatorics; first validated expression |
| 4 | Add polynomial/MLP/PySR baselines and locked protocol | Fair comparison, function approximation vs discovery; v0.1 release |
| 5 | Introduce optional LLM proposer and feedback mechanism | Structured output, prompt management, experiment cost |
| 6 | Explore evolutionary search and policy learning in a tiny grid-world | Heuristic search, planning and RL baselines |
| 7 | Implement teacher distillation and storage/runtime accounting | Model compression and Pareto trade-offs |
| 8 | Implement SQLite skill registry, immutable manifests, reuse after restart | Procedural memory and provenance; v0.2 candidate |
| 9 | Implement signature-based retrieval and composition | Skill transfer and abstract primitives |
| 10 | Run sequential curriculum with memory ablations | Continual learning, forgetting and transfer |
| 11 | Compare small proposal ensembles under matched resource budgets | Swarm orchestration and meta-search |
| 12 | Freeze experiments, document negative results, release report | Research communication, reproducibility, v0.3 candidate |

Milestones depend on validated artifacts, not calendar deadlines. If a result fails, spend the next phase diagnosing and reporting it; do not expand architecture to hide basic errors.

## 12. The first milestone: get a real experiment working

### Run the existing prototype

Use the repository root of an existing clone. Commit or stash local edits before switching branches. For a first checkout, follow the [README](../README.md).

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m logos demo --seed 42
PYTHONPATH=src python -m logos skills list
```

The original public fixture exercises the expression interpreter, search, quality gate and replay. The next milestone adds independent evaluation and baselines.

### Original work packages and acceptance criteria

| Issue | Acceptance criteria |
|---|---|
| #1 — Scaffold Logos and define research contracts | Installable package, CI, lint, test runner, docs, deterministic seed convention. |
| #2 — Implement a safe expression language | JSON schema/parser, interpreter, canonical hash; tests for malformed trees, overflow and forbidden operators. |
| #3 — Generate a function-discovery benchmark | Reproducible tasks, train/dev protocol, held-out evaluator contract and config, no target formulas in discovery prompts. |
| #4 — Implement bounded program search | Constant fitting, enumeration and random baseline, cached evaluations, explicit failure/stop reasons. |
| #5 — Verify and persist the first learned skill | Save manifest and canonical AST, load in fresh process, execute offline and produce a machine-readable report. |

### Current research commands

```bash
python -m pip install -e '.[research]'
logos discover --family mixed --strategy residual
logos compare --family offgrid --refine --report artifacts/comparison.json
logos census --report artifacts/census.json
```

A separate investigator can score a frozen expression with `logos assess SKILL_ID holdout.csv`. The input and access controls belong to the investigator.

### First release definition of done

- [ ] Clean install in a fresh environment.
- [ ] Reproducible small numerical task suite.
- [ ] Restricted expression interpreter with passing safety/property tests.
- [ ] Search strategies respect budget and report failures.
- [ ] At least one expression demonstrably acquired through search and feedback, not hardcoded as the target.
- [ ] Baseline comparison on the same tasks, with distinct development and locked test sets.
- [ ] Persisted skill can be replayed after restart with no LLM call.
- [ ] README and experiment report clearly distinguish results from hypotheses.

## 13. Working together and engineering principles

The research engineer owns design decisions. AI coding assistants can support implementation, review and study. Use the following process for each feature.

1. Write a one-page design or architecture decision record.
2. Agree on the math, constraints, metric, and baseline before coding.
3. Implement the smallest working feature with unit and integration tests.
4. Run the experiment, inspect errors and record results in Markdown.
5. Commit only verified changes and update the research notebook/report.
6. Explain the implementation back in plain language, mathematics and code.

Suggested branch flow: `main`, short-lived `feat/dsl-interpreter`, `feat/benchmark-runner`, `feat/skill-registry`; reviewed PRs, deterministic CI, versioned release tags. Do not let agent-written changes automatically merge or alter evaluator gates.

Prioritize understanding over tool count. Avoid LangGraph, vector databases, a multi-agent swarm and a UI until the basic controlled experiments work. Use ordinary Python modules and explicit typed interfaces first.

## 14. Research references and study order

The following sources informed this specification. Links are for attribution and further study; the proposed Logos design, limits, thresholds and architecture are original planning choices, not results from these sources.

1. Hugging Face. [PyBot repository and README](https://github.com/huggingface/pybot). Published project architecture and reported benchmark; Apache-2.0.
2. Patiño, C. M., Tunstall, L., Burtenshaw, B., & von Werra, L. (2026). [Scaling Swarms to Thousands of Agents](https://huggingfaceswarms-scaling-swarms.hf.space/). Indexed field report dated 25 November 2026; direct page returned an unpublished screen at review time. Swarm coordination and evaluation economics.
3. Hugging Face. [PyBot CLI source, pybot.py](https://github.com/huggingface/pybot/blob/main/pybot.py). Selected source inspection: runtime interface, conversational memory, dispatch attribution and timings.
4. Weng, J. (2026). [Beating Neural Nets with Code](https://trinkle23897.github.io/beating-neural-nets/). Author-reported heuristic policy discovery experiments and speculative AGI motivation. Also [Learning Beyond Gradients](https://trinkle23897.github.io/learning-beyond-gradients/).
5. Cranmer, M. (2023). [Interpretable Machine Learning for Science with PySR and SymbolicRegression.jl](https://arxiv.org/abs/2305.01582); [PySR documentation](https://pysr.ai/). Symbolic expression search and constant optimization.
6. Romera-Paredes, B., et al. (2024, published online 2023). [Mathematical discoveries from program search with large language models](https://pmc.ncbi.nlm.nih.gov/articles/PMC10794145/). *Nature*. FunSearch: program database, LLM proposals and evaluation loops.
7. Google DeepMind (2025). [AlphaEvolve: A Gemini-powered coding agent for designing advanced algorithms](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/). Evolutionary algorithm discovery and verification feedback.
8. Wang, G., et al. (2023). [Voyager: An Open-Ended Embodied Agent with Large Language Models](https://arxiv.org/abs/2305.16291). Executable skills, curriculum and feedback-based improvement.
9. Legg, S., & Hutter, M. (2007). [Universal Intelligence: A Definition of Machine Intelligence](https://arxiv.org/abs/0712.3329). Formal motivation and limits of general intelligence measurement.
10. Ellis, K., et al. (2020 preprint). [DreamCoder: Growing generalizable, interpretable knowledge with wake-sleep Bayesian program learning](https://arxiv.org/abs/2006.08381). Program synthesis, learned abstractions and compositional expertise.
11. Minsky, M. (1986). *The Society of Mind*. Cognitive decomposition and interacting specialized processes.
12. Li, M. & Vitányi, P. *An Introduction to Kolmogorov Complexity and Its Applications*. Algorithmic information theory; read selectively for shortest-program and computability concepts.
13. Grünwald, P. D. (2007). *The Minimum Description Length Principle*. Statistical inference via description length.
14. Hutter, M. (2005). *Universal Artificial Intelligence: Sequential Decisions Based on Algorithmic Probability*. Idealized universal agents and resource limitations.

**Practical order:** PyBot → FunSearch → PySR → Voyager → DreamCoder → formal intelligence and MDL literature → AlphaEvolve and swarm research. Pair every reading with a small reproduction or ablation.

## 15. Risks and unresolved decisions

| Risk | Mitigation |
|---|---|
| Benchmark memorization / leakage | Novel stochastic task templates, separate locked evaluator, commit protocol, independent final assessment. |
| Reward hacking | Trusted scoring outside candidates, validate outputs against task constraints, independent tests. |
| Symbolic search explosion | Typed DSL, depth and budget limits, canonicalization, pruning, informed search. |
| Overstating abstraction | Verify equivalence only under stated assumptions; report empirical fits and reasons for failure. |
| False compression | Include constants, knowledge, dependencies, teacher discovery cost and quality; distinguish approximating vs lossless regeneration. |
| Fragile skill library | Immutable versions, test evidence, domain metadata, regression suite, rollback and abstention. |
| Untrusted generated code | Restricted language first, separate isolation and approval if expanded; no network or privileges. |
| Too much architecture too soon | One task family, one evaluator, one discovery loop; add modules based on measured need. |
| Local resource pressure / cost | CPU-first and serial execution, explicit search and spending budgets. |
| Project naming and license | Check namespace, attribution, third-party terms and dependency/data licenses before distribution. |

Open decisions include the expanded grammar, the versioned split protocol, the fitting backend after baseline measurements, the optional coding model and the release license.

## 16. Long-term vision

Logos could evolve from a simple symbolic regression laboratory into a modular system that acquires skills, abstracts reusable programs, composes them and studies which cognitive operations produce durable improvement. Its central claim must always remain proportional to measured evidence.

**Build the smallest verifiable learning system first. Let the experiments, including failures, determine whether a broader theory of executable intelligence is warranted.**
