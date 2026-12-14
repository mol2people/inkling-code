# AGENTS.md

Instructions for coding agents (Pi, OpenCode) working in this repository.

## Python environment

Use the dedicated micromamba environment `inkling` for all Python work in
agent sessions. The system `python3` on PATH is Apple's 3.9.6 and is not a
project environment.

- Interpreter: `/Users/bulat/micromamba/envs/inkling/bin/python` (Python 3.12)
- Run: `micromamba run -n inkling python ...`
- Activate (interactive shells): `micromamba activate inkling`
- Install packages only with: `micromamba run -n inkling python -m pip install PACKAGE`

Never install anything into any other environment. This is a hard rule:

- No `pip install` into `inkling-pi`, `base`, or any other micromamba env,
  and no `pip install --user`. If a task seems to require it, stop and ask.
- Do not modify, upgrade or remove packages in `inkling-pi` (it runs the Pi
  CLI itself) or in the other envs on this machine (`mlx`, `ecg`,
  `datenspende`, ...). They belong to other projects.
- `micromamba install|remove|update -n ANYTHING` is out of bounds unless the
  target env is `inkling` and the user asked for it.
- Creating additional environments is not allowed without an explicit request.

## Local model endpoint

The Splash server on `http://127.0.0.1:8090/v1` (model alias `inkling-pi`)
serves the local Inkling weights for Pi sessions. It is started manually with
`./serve.sh` in this directory and is not always running. See
[README.md](README.md) for the session lifecycle and
[IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) for the remaining work.

## Bench result hygiene

Before attributing a benchmark result to a specific run, check the answer
file's `ts=` / mtime against the run that is claimed to have produced it.
Resumable runners skip existing answers, so "the current run produced X" is
guilty until the timestamp proves it. Report what a run computed, not what
was already on disk.
