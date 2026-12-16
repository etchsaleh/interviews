# Notice

This folder is a copy of [requests](https://github.com/psf/requests) 2.34.2
(`src/` and `tests/`), licensed under the Apache License 2.0: the licence is in
`LICENSE` and the project's own notice in `NOTICE`.

Changes made for this practice kit:

- a file under `src/requests/` was modified to plant the bug described in
  `ISSUE.md` (which file is part of the exercise);
- the pytest settings in `pyproject.toml` add a 60-second per-test timeout and
  leave out four network-dependent tests;
- the documentation, release history and packaging extras were left out, and
  `README.md`, `ISSUE.md`, `NOTICE.md`, `requirements.txt` and `.gitignore` were
  added.

The tests in `tests/` and `requirements-dev.txt` (which some tests read) are
unchanged, except that two certificate folders that were symbolic links upstream
(`tests/certs/valid/ca` and `tests/certs/mtls/client/ca`, both pointing at
`tests/certs/expired/ca`) are plain copies here, so the kit survives being zipped.
