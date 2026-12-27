# Synchronization and release workflow

The sites remain the source of truth. This repository's research directory is a versioned projection of an explicit public artifact set. The artefact register records the exact canonical URL, rights disposition, byte count and hash for each file.

Run the frozen verifier locally with `python research/verify.py`. Add `--online` to compare each pinned artifact with its current canonical URL. A changed canonical response produces a nonzero result and never writes to the repository. This verifier can run in the existing publication pipeline after deployment or against a release candidate.

For a new snapshot, update only the reviewed allowlist projection and its hashes. Review the diff for methodological changes, attribution, rights, evidence scope and omissions. Keep the existing gameplay event dates, set the new GitHub release version and date in the citation, and run offline and online checks. Archive the reviewed commit under a new research tag. Earlier tags preserve the exact previous snapshot.

The site build already produces the public JSON and provenance files. A future pipeline job can export those same approved outputs to a candidate diff and run this check. A public release still needs an explicit scope and rights review. This workflow introduces no credentials, deployment or cross-repository scheduler.
