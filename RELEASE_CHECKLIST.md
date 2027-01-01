# Release candidate checklist

Status: **local public candidate, not approved for publication**. Version: v0.9.7-dev.

## Evidence

- [Project status](PROJECT_STATUS.md) and [Stage 7 verification](docs/STAGE7_VALIDATION.md).
- [Security](SECURITY.md) and [Evaluation](docs/EVALUATION.md).
- The public-candidate manifest hashes each selected file except itself; it is an integrity inventory, not a digital signature. Verify the exact candidate, including the manifest, using the external final scan before staging it.

## Before publication

- [ ] Owner confirms authorization to publish source, AI-assisted original brand mark, demonstration fixtures, documentation and aggregate research results under the stated terms.
- [ ] Verify that private corpus files, raw external data, review sessions, credentials, caches, weights, generated audit logs and virtual environments are absent. Dataset hashes and provenance notes are metadata only.
- [ ] Verify the exact file manifest and run secret detection and the public suite on this clean candidate. Repeat verification after edits.
- [ ] Configure a private vulnerability reporting channel before making a public repository available.
- [ ] Owner explicitly approves repository name, visibility and publication. Start with a private repository if desired, and verify hosted CI before making public claims about it.
- [ ] Check the actual Git index against the reviewed inventory before commit/push. Do not use the private working directory for publication.

## Known limits

The four held-back historical fixtures remain excluded pending redistribution review, as do external raw MQM inputs. Sample files are small purpose-built demonstrations; independent annotation and broader data provenance review remain incomplete. The project is a local research prototype, not a hosted production service. Public CI jobs are defined but hosted GitHub execution remains pending. No perfect-accuracy or vulnerability-free claim is made.
