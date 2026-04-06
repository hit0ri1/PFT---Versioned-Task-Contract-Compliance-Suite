# PFT - Versioned Task Contract Compliance Suite

Minimal Post Fiat prototype for canonical, versioned JSON contracts across a task lifecycle. It gives downstream marketplace, validator, task-node, and verifier builders a concrete contract surface before the SDK exists.

## Contract Surface

The package defines four schema families, each with explicit `schema_family` and `schema_version` fields plus shared metadata fields:

- `task_issuance`
- `node_capability_declaration`
- `deliverable_manifest`
- `verification_verdict`

Shared metadata convention:

- `schema_family`: canonical payload family name
- `schema_version`: payload family version
- `contract_id`: unique payload identifier
- `created_at`: ISO 8601 timestamp
- `producer`: emitting component or service

Current prototype versioning policy is intentionally tight:

- every family ships a canonical `1.0` schema
- compatibility requires referenced versions to match exactly
- future versions should be added as new schema documents rather than mutating `v1`

## Layout

- `src/pft_task_contract_suite/schema_data/`: canonical JSON Schema files
- `src/pft_task_contract_suite/fixtures/`: positive and negative fixtures for each family
- `src/pft_task_contract_suite/cli.py`: validation, compatibility, and demo entry point
- `src/pft_task_contract_suite/compat.py`: lifecycle compatibility logic

## Install

```bash
pip install -e .
```

## CLI Usage

Validate a payload against one schema family:

```bash
pft-contract validate task_issuance src/pft_task_contract_suite/fixtures/task_issuance/valid_task_issuance_v1.json
```

Check lifecycle compatibility across adjacent payloads:

```bash
pft-contract compat \
  src/pft_task_contract_suite/fixtures/task_issuance/valid_task_issuance_v1.json \
  src/pft_task_contract_suite/fixtures/node_capability_declaration/valid_node_capability_declaration_v1.json \
  src/pft_task_contract_suite/fixtures/deliverable_manifest/valid_deliverable_manifest_v1.json \
  src/pft_task_contract_suite/fixtures/verification_verdict/valid_verification_verdict_v1.json
```

Run the bundled demo flows:

```bash
pft-contract demo all
```

The demo includes:

- one passing chain from issuance to verdict
- one controlled rejection where the deliverable manifest references the wrong task issuance version

## Fixtures

Each schema family includes at least:

- one valid fixture for positive compliance tests
- one invalid fixture for negative compliance tests

Families and fixture directories:

- `task_issuance`
- `node_capability_declaration`
- `deliverable_manifest`
- `verification_verdict`

These files are meant to be copied into downstream integration tests so builders can validate field shape and version behavior without reverse-engineering ad hoc payloads.

## Introducing New Versions

When adding `2.0` or later:

1. Add a new schema file instead of editing the existing `v1` contract.
2. Keep old schema files loadable so existing integrations remain testable.
3. Extend the CLI registry to expose the new family version.
4. Add positive and negative fixtures for the new version.
5. Update compatibility rules explicitly. Do not assume forward compatibility by default.

That approach preserves deterministic contract checks while allowing marketplace, validator, and verification tooling to migrate version-by-version rather than guessing cross-version behavior.
