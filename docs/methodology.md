# Methodology
Eight scripted requests compare a simulated service allowlist against resource/action policy decisions. Labels are manually defined and aligned with the policy, so results are implementation checks rather than independent evidence of AI safety. Report unauthorized block rate, false block rate, legitimate action allow rate and decision-only latency. Rates are fractions from 0 to 1. Latency from a tiny run is noisy.

Future experiments should use held-out tasks, independently labeled outcomes, actual agent trajectories, repeated trials, monitor-only and combined baselines, and task completion measurements. Use only simulated targets.
