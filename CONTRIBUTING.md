# Contributing

Contributions must preserve the value of Aegis Industries as a secured SME
information system. A training feature needs a professional scenario and must
remain optional.

## Before changing code

1. Read the business, architecture, security and validation documentation.
2. State the business need and affected trust boundary.
3. Keep changes scoped to AIS resources.
4. Never run global Docker cleanup commands.
5. Do not change host services, active volumes or the six reference networks
   without explicit authorization.

## Development

- Use Kali WSL2 or Linux for project commands.
- Keep secrets in ignored runtime files.
- Use fictional names and `aegis.example` addresses.
- Do not give players Docker, sudo, firewall or administrator credentials.
- Keep exercise statements, hints and solutions separate.
- Record commands and actual results in the implementation and validation logs.

## Required checks

```bash
python3 -m compileall -q infrastructure tool tests
find infrastructure security tool tests training -type f -name '*.sh' -exec bash -n {} \;
docker compose config --quiet
docker compose -f compose.yaml -f compose.training.yaml config --quiet
python3 -m unittest -v tests.test_training
python3 tool/check-publication.py
```

Application tests require Flask and psycopg2. Run them in an isolated
environment; the validation record gives the tested command. Full builds and
deployment tests require a Docker engine independent from the operational AIS
instance.

## Git and review

Stage explicit paths, inspect `git diff --cached`, run the staged publication
check, and use focused commits. Do not rewrite shared history or push without
the repository owner's authorization.

Pull requests should describe the trigger, resulting behavior, security
impact, tests actually run and known limitations.
