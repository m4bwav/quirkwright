# Long waits and background jobs

Checked: Claude Code 2.1.354, Git Bash, 2026-12-22.

| Quirk | Rule | Repro |
|---|---|---|
| A long foreground `sleep` is refused before 2.1.349. Since then it runs, and moves to the background when it reaches the call's time limit (120 s unless you set one). | Never spend a turn on a bare `sleep`: wait on the condition with `run_in_background`. | `sleep 130`: "moved to the background" after 120 s |
| A Monitor watch expires after `timeout_ms`: 5 minutes by default, 30 at most. | Set it, and re-arm on expiry; for one long wait run `qw.py wait` with `run_in_background`. | the Monitor tool's own description |
| A loop that matches only success hangs forever when the job fails (one such loop idled a GPU for 5 hours). | Match done OR failed, with a deadline about twice the expected time: `qw.py wait <log> --done RE --fail RE --deadline S`. On deadline, check the job's pid before waiting again. Never end a turn on one notice. | none (needs a failing job) |
| Old failure lines in a reused log wake the loop at once; grepping JSON for "fail" matches `"failed": []`. | `qw.py wait` counts failure lines at start and waits for growth; parse status JSON instead of grepping it. | `echo '{"failed": []}' \| grep -c fail` gives 1 |

Hand-written loop, when `qw.py` is not at hand:

```bash
base=$(grep -c FAILED job.log); end=$((SECONDS+3600))
until grep -q DONE job.log || [ "$(grep -c FAILED job.log)" -gt "$base" ] || [ $SECONDS -gt $end ]; do sleep 30; done
```
