# Working on Project Logos

Read `docs/research_spec.md`, `docs/implementation_status.md` and `docs/architecture.md` before adding a research feature.

- Keep the smallest verifiable experiment working. Do not claim AGI or published results from toy tasks.
- Distinguish development from locked evaluation. Proposed skills must never control their score, access test secrets, edit evaluation gates, or execute arbitrary Python.
- Prefer typed contracts and a bounded JSON AST. For new execution environments, document isolation, resource limits and tests before accepting generated code.
- Start CPU-first and offline. Adding paid model calls requires a configured explicit spend limit and opt-in.
- Log all search attempts, timeouts and failures; record seed, config, dependencies and commit in confirmatory trials.
- Never add customer, employer, credential or private evaluation data to this public repository.
- Write tests before declaring functionality complete. Use `PYTHONPATH=src python -m unittest discover -s tests -v`.
- Update implementation status and research documentation when assumptions, metrics or interfaces change.
- Preserve original research specification as a historical proposal; record substantive changes in Markdown decisions.
