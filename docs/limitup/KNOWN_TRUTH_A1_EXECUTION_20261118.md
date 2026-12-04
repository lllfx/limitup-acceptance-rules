# Supplement A1 execution setup

The user registered A1 in `045ecc3`, after inspecting the 36-run interim snapshot and before the full results. The manuscript and original statistical outputs remain unchanged. This record is execution support, not a new statistical registration.

The registered `seed_pairs.py` is pinned in the detached worktree `/tmp/recap_seed_pairs_045ecc3`; it will run once after the original 60 loops, both 390-edit calibrations, and the three original postprocessing commands have finished. The original planted-name audit compatibility issue and separate read-only compatibility audit are retained. Neither the running fitting processes nor the original controller/observer are restarted.

A separate waiter is active, recorded in `known_truth_002/seed_pairs_execution.json`. At this archive it was still `waiting_for_original_completion`; the actual A1 cache evaluation had not begun. It reads only execution status while waiting. Results will be saved separately as `seed_pairs.json` and `seed_pairs.md`, with stderr, exit code, timestamps, and the registered script hash retained. Existing outputs cannot be overwritten; failed A1 executions are preserved without automatic retry.

The worker executes the registered script unchanged. Its requested 41 seed sets have an explicit cache check, but `sigma0()` also reads eight separate seed sets. Execution support therefore guards *every* `Bench.losses` call against missing cache files and forbids both model fitting and job dispatch. A missing file raises an error rather than triggering a fit. This changes no gain calculation, noise estimate, statistical rule or reported comparison.

Two synthetic execution tests pass: cache hits remain readable, while misses, fitting and dispatch are blocked; and the waiter requires all registered outputs and original summaries before proceeding. No real statistical cache was evaluated in these tests. The real table is the same frozen development table; there are no LLM calls or sealed-period reads.

Each root contributes 1,640 directed comparisons among 41 seed sets. These comparisons share seed sets and are dependent. The addendum is descriptive; the pair count is not used as an independent-sample count for significance or confidence intervals. The original against-root conditional acceptance rates remain intact and will be reported alongside the pairwise rates.
