# Clean Reproduction Log

> Historical course-project record; not the v1.0.1 community release acceptance. See [current checklist](FINAL_ACCEPTANCE_CHECKLIST.md) and [community reproduction](COMMUNITY_REPRODUCTION.md).

Historical WorkSwarm local archive test (checkpoint `72e2aac`); not a confirmed public commit. The uploaded source baseline is `665f614`. Software version `0.1.0`.

## Offline numerical verification from a clean ZIP extraction

```bash
# extract the historical local source archive into a fresh temp dir
CC=$(mktemp -d) && cd "$CC"
unzip -q autoval_ai_pro_source_72e2aac.zip && cd autoval-ai-pro

# run the offline verification with stdlib python3 (no .venv, no SEC_USER_AGENT, no network)
/usr/bin/python3 evidence/batch_verify.py
```

Output:

```
total=91 passed=91 failed=0 unavailable=0 max_diff=0.000000
EXIT=0
```

## Historical full regression suite (in the dev environment)

```
.venv/bin/python -m pytest
# 367 passed, 32 subtests passed
```

## Notes

- The 91/91 numerical checks run entirely offline from the source ZIP (7 self-contained
  snapshots under `evidence/snapshots/`), with portable relative paths and a nonzero exit code
  on FAIL/UNAVAILABLE.
- AI-assisted unseen evaluation consumed 4 LLM calls (MRK abstained) — within the 10-call
  authorization. See `evidence/UNSEEN_AI_EVALUATION.md`.

The final candidate requires a clean public Git checkout after publication. The current offline acceptance results are recorded in `NO_API_RELEASE_VERIFICATION.md`.
