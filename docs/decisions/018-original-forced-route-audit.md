# 018 · Force the ten previously rejected Decision 015 routes

This retrospective audit uses the original adaptive-cap run. It follows
the [post-hoc audit](../adaptive_memory_results.md#post-hoc-routing-audit)
and answers a different question from the fresh Decision 017 development
control. The ten tasks were selected after looking at held-out outcomes.
Treat their results as diagnostic.

## Selection and provenance

Match the saved trace to its sealed local manifest by commitment.
Verify both input partition digests and the frozen candidate digest
before use. Match tasks by family, noise condition and draw. Start
from the 15 paired instances that D solved and Adaptive E missed.
Find D's accepted memory proposal and its corresponding original
Adaptive E probe using the template and composed expression. Include
exactly the ten for which centered residual spread exceeded the
original eligibility threshold. Verify the selected route and original
candidate identity before running any forced fit.

## Forced fit and assessment

For each selected route, bypass eligibility, queue ranking and fallback.
Run the existing bounded template fitter on the original training rows.
Use Adaptive E's original template-only Soft L1 configuration: loss scale
2.0 times the saved noise estimate, floored at 0.005, with the ordinary
fit fallback when the original estimate was absent or below 0.005.
Use the original template initialization and composition input. Verify
that the fitting, expression, template and scoring implementations match
the archived source digests. Preserve the original RMSE thresholds:
require both training and development passes before grading held-out
interpolation and extrapolation separately. Freeze all ten fit outcomes
before computing the new assessment scores.

Report fit failures, development gate failures, held-out gate failures
and full passes. Include per-split RMSE and optimizer call counts.
Do not change the original outcomes or use these original locked
labels to tune routing. Keep raw partitions and the private seed out
of the report and the Studio. This measures recovery conditional on
forcing the exact known routes in isolation. It gives no estimate of
what a revised search policy would recover on new data.
