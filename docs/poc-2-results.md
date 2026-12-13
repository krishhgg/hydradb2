# Reject Date desk

The [frozen run](../results/time-screen.json) covered 200 training questions on 53 articles. Of 160 with a nonempty target in a paragraph, the graph retrieved a target for 126. Dense search got 95, adjacent passages 80, closest year 133, flat date plus semantics 128 and shuffled links 117. The paired graph minus closest-year interval spans minus 11.0 to plus 2.6 points. The date shortcut won. No test inference authorized by this result.

A reviewer caught one false eligibility caused by joining passages. Requiring a contiguous target inside one paragraph reduced the denominator from 161 to 160 without changing any hit count. The corrected run reused passage embeddings and traversed HydraDB again. This is a string coverage screen. It cannot verify that a date applies to a particular role. Reproduce with `.venv/bin/python -m poc.screen time`.
