# IPC Contract

The Go CLI invokes `forkguard-rulegen process` as a subprocess. The toolkit writes registry artifacts to `--output-dir` and emits one-line JSON matching the pydantic `ProcessOutput` schema on stdout. Logs go to stderr so the Go side can parse stdout safely.

Canonical schema ownership lives in this repository and is copied to `Ozark-Security-Labs/forkguard` for validation.
