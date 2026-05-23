# Registry Format

The rule registry is a signed on-disk directory format written by ForkGuard Rulegen and consumed by the Go CLI. The canonical schema is `schemas/registry-v1.json`. A Go-side copy is published at `api/registry-schema.json` for `Ozark-Security-Labs/forkguard#34`. The schema is a union over every v1 document type, so `manifest.json`, per-upstream `index.json`, advisory metadata, rule metadata, and validation reports all share one versioned contract.

## Version

Registry schema version `1.0.0` is exposed by `REGISTRY_FORMAT_VERSION` in `src/forkguard_rulegen/registry/format.py`. Breaking changes require a new parallel schema version rather than in-place mutation.

## Layout

```text
registry/
├── manifest.json
├── manifest.json.sig
└── <upstream_name>/
    ├── index.json
    ├── index.json.sig
    └── <advisory_id>/
        ├── advisory.json
        ├── rules/
        └── validation/
```

## Model contract

- `Manifest` is the top-level registry index. It records schema version, generation time, upstream index paths, advisory count, and rule count.
- `UpstreamIndex` lists all advisories for one upstream.
- `AdvisoryEntry` stores per-advisory rule metadata, validation reports, manual-review status, and errors.
- `RuleMetadata` describes one generated Semgrep rule file, including layer, language, validation status, optional validation report path, checksum, and size.
- `ValidationReport` records validation status, criteria results, evidence, and generation time.

All registry pydantic models reject unknown fields so the Python writer and Go reader fail closed on unexpected schema drift. Schema version fields are constrained to `1.0.0`.

Registry-local path fields are normalized relative paths. Absolute paths, `.` / `..` segments, backslashes, and control characters are rejected to prevent traversal-sensitive consumers from accepting unsafe registry metadata.
