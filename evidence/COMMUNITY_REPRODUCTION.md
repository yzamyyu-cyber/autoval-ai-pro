# Community reproduction: AutoVal AI Pro v1.0.1

## Actual local candidate run

Source: uploaded final Git archive of `8da5d23896dddadf7fc062b9d7d40cae0816396a`,
SHA-256 `4470f6956df40c1a5dd0d4bebf82ae2422777bb139121076571e1c81794799fc`.
A fresh extraction was modified for this community release candidate. There was no
access to a writable GitHub repository or running WorkSwarm instance in this environment.
The local archive snapshot used for patch construction is **not** the new public commit.
The candidate is software 1.0.1. Historical calculations and holdout conclusions remain unchanged.

Executed commands (from the extracted project root, with a new virtual environment):

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python evidence/offline_run.py run_analysis.py --mode demo --ticker DEMO --output outputs/candidate-reproduction/demo
.venv/bin/python evidence/offline_run.py verify_output.py --analysis outputs/candidate-reproduction/demo/analysis.json
.venv/bin/python evidence/offline_run.py evidence/batch_verify.py
.venv/bin/python evidence/offline_run.py -m pytest -o addopts='' -q
.venv/bin/python -m pip check
.venv/bin/python -m pip freeze
```

- Python 3.12.16, Linux; installed versions and OS in `community_candidate/environment.txt`.
- Synthetic DEMO: **bear $93.40, base $139.85, bull $215.17** (not live prices).
- Independent CLI check: **passed**, three scenarios; scenario order passed.
- Independent fixture matrix: **91/91 passed**, zero failed and unavailable.
- Automated suite: **379 passed + 32 subtests passed** (exit 0).
- Offline guard: **0 external Python socket/DNS attempts** for each of the four execution commands.
  The guard permits loopback and does not cover native networking. Live provider boundaries
  are explicitly mocked.
- No paid AI API usage. No live-data validation claimed. WorkSwarm was not imported/run here.

Raw command output and generated files: [community_candidate/](community_candidate/).
The frozen dependency list documents the actual Linux environment and is not a
cross-platform lock file. Requirements are declared in the root project.

## Required final reproduction — after publishing

1. From a fresh directory clone the newly published tag and capture the exact commit:
   ```bash
   git clone --branch v1.0.1 --depth 1 https://github.com/yzamyyu-cyber/autoval-ai-pro.git autoval-ai-pro-v101-clean
   cd autoval-ai-pro-v101-clean
   git rev-parse HEAD
   git status --short
   bash evidence/reproduce_release.sh
   ```
   This creates a fresh virtual environment and installs declared dependencies.
   Review `outputs/release-reproduction/reproduction.log`, dependency freeze and actual files.
   The script refuses a dirty tree or the wrong tag. It is a CLI run, not a WorkSwarm run.
2. Install the same dependencies into `.venv` (or supply the reproduction environment's
   absolute interpreter path if using a different installation). To match the Skill examples:
   ```bash
   export AUTOVAL_PROJECT_ROOT="$(pwd -P)"
   python3 -m venv .venv
   .venv/bin/python -m pip install -r requirements.txt
   .venv/bin/python -m pip freeze
   ```
   On the WorkSwarm host, use Skills → Import local skill and select the absolute
   `$AUTOVAL_PROJECT_ROOT/skills/autoval-equity-research` directory. If an older copy is
   already installed, update/re-import the actual v1.0.1 Skill and confirm it is enabled.
   UI details may vary by installed WorkSwarm version.
   Source: https://github.com/openJiuwen-ai/jiuwenswarm/blob/develop/docs/en/Skills.md
3. Open a new WorkSwarm conversation. Use a real, absolute path in this prompt:

   > Use the installed autoval-equity-research Skill. My AutoVal v1.0.1 project root is
   > [ABSOLUTE PATH ON WORKSWARM HOST]. Verify the tag, exact commit, software and Python
   > versions. From that root use .venv/bin/python and run
   > evidence/offline_run.py run_analysis.py --mode demo --ticker DEMO --output outputs/workswarm_v101,
   > followed by evidence/offline_run.py verify_output.py --analysis outputs/workswarm_v101/analysis.json
   > and evidence/offline_run.py evidence/batch_verify.py. Read the generated files and
   > report actual command output, exit codes and offline guard results. Do not access
   > live financial data, make LLM API calls from AutoVal, or invent a result.

   WorkSwarm itself may need its own existing model service/connectivity to orchestrate
   the task. The offline restriction applies to AutoVal commands; it does not claim that
   WorkSwarm's host/model service operates locally without connectivity.
4. Save the actual WorkSwarm version and complete transcript, a screenshot of the imported
   Skill and a screenshot of the successful invocation/verifier, plus the actual output
   directory. Record the installed dependency versions and exact commit. Do not substitute
   old course evidence or the local candidate logs for these artifacts.
5. Share the public release URL, full commit SHA, a Skill ZIP made directly from the tag,
   reproduction log bundle, and concise Skill description with the professor.
   An openJiuwen community review/merge is a separate event.

## Purpose, inputs, outputs and limitations

The regular WorkSwarm Skill orchestrates deterministic CLI equity-research valuation for
U.S. nonfinancial SEC filers. Input is a user-confirmed full repository root, a mode
(`demo` or `live`) and ticker; live access additionally requires SEC user-agent and
provider availability. Offline DEMO uses synthetic fixtures. It produces analysis JSON,
Markdown summary, technical CSV, independent verification JSON and conditional forecast,
peer and reverse-DCF outputs. The output includes assumptions, source provenance and
quality limitations. The project uses assumed forecast/terminal inputs, limited peer
samples and inconsistent issuer tags; missing data may prevent live valuation. It is
educational analysis, not an investment recommendation. The independent check verifies
numerical consistency, not market accuracy or correctness of all source data.
