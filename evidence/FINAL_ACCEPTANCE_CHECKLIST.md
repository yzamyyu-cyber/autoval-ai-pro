# Community release acceptance — AutoVal AI Pro v1.0.1

This checklist supersedes the **historical** no-API candidate checklist from the
course submission. Uploaded final source archive identifies the original commit
`8da5d23896dddadf7fc062b9d7d40cae0816396a`; archive SHA-256
`4470f6956df40c1a5dd0d4bebf82ae2422777bb139121076571e1c81794799fc`.
It was extracted into a new workspace, updated to software version **1.0.1** and
tested in a fresh virtual environment. This is **local candidate evidence**, not
a claim of a published tag or a fresh WorkSwarm execution.

| Requirement | Status | Evidence |
|---|---|---|
| Version in code, output, README, Skill and checklist | PASS (candidate) | 1.0.1, proposed tag v1.0.1 |
| Full dependency install in new environment | PASS (candidate) | `community_candidate/install.log`, `environment.txt` |
| Synthetic offline DEMO | PASS (candidate) | Bear $93.40, base $139.85, bull $215.17; `demo.log`, `analysis.json` |
| Independent CLI verification | PASS (candidate) | Three scenarios, scenario order, < $0.01/share; `verify.log`, `verification.json` |
| Seven self-contained fixture snapshots | PASS (candidate) | 91/91 comparison keys, zero failed or unavailable; `matrix.log` |
| Full deterministic regression suite | PASS (candidate) | 379 passed + 32 subtests passed; `pytest.log` |
| Peer-discovery mock corrected | PASS (candidate) | `tests/test_market_data_pipeline.py`; mock call asserted |
| Python-level offline network guard | PASS (candidate) | 0 external socket/DNS attempts across demo, verifier, fixture matrix and suite; loopback allowed; not a native-code firewall |
| Dependency / source-root instructions | PASS (candidate review) | README and Skill specify the exact release and WorkSwarm host path |
| Public tag, exact final commit and GitHub release | PENDING | Publisher must tag the tested merged commit and confirm CI |
| Clean checkout of tagged release | PENDING | Run `evidence/reproduce_release.sh` from fresh clone |
| WorkSwarm import + fresh offline execution | PENDING | Actual on-host UI, version, command transcript, output and screenshots needed |
| Browser and deployed site | NOT RE-RUN for candidate | Historical acceptance is not new release evidence |
| New live SEC, market or paid LLM tests | NOT EXECUTED | Not required for this offline contribution; historical evaluations preserved |
| Later holdout validated/approved recovery | NOT DEMONSTRATED historically | `UNSEEN_AI_EVALUATION.md`; no new recovery claim |

See [reproduction instructions and evidence](COMMUNITY_REPRODUCTION.md). No upstream
openJiuwen acceptance or merged contribution is claimed. Historical course report labels
and archived experiments have not been rewritten.
