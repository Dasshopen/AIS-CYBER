# Security policy

## Supported scope

The latest main branch is the development line. Security claims apply only to
controls that are explicitly listed as executed in
`documentation/validation.md`. A Compose validation or unit test is not a
deployment-security validation.

## Reporting a vulnerability

Do not open a public issue containing credentials, private keys, personal
information, active logs or backup contents. Contact the repository owner
privately through the security-reporting method configured on the future
hosting platform. Include:

- affected version or commit;
- reproducible steps using fictional data;
- expected and observed behavior;
- likely impact;
- suggested mitigation when available.

Do not test against systems outside your authorization.

## Secret handling

Never commit:

- `.env`, API tokens, private keys or password verifiers;
- backups, restoration archives or database dumps;
- active or archived logs;
- examination evidence, screenshots or personal information;
- runtime exercise results.

Run `python3 tool/check-publication.py` before staging and
`python3 tool/check-publication.py --staged` after staging. These are
heuristic checks and do not replace manual review.

## Deliberate teaching content

Optional resources under `training/` are fictional and local. Their flags are
not production secrets. The reference `compose.yaml` remains the secured
configuration; `compose.training.yaml` must be activated explicitly by an
operator.
