# Test Bench Response Multiplexer

A technician gets the right result for each synthetic bench call, even when replies arrive in reverse order. A late reply to an expired call leaves the next call untouched.

[Run and verify the demo](#run-and-verify-the-demo).

## Run and verify the demo

Use CPython 3.12.x and a POSIX shell with `mktemp` and `diff`. Verified on Linux with CPython 3.12.3. In a Bash shell, start in the repository root.
The zipapp is installed as an executable in a temporary directory, and the
demo calls it from that directory.

```bash
set -euo pipefail
project=$(pwd)
demo_dir=$(mktemp -d)
trap 'rm -rf -- "$demo_dir"' EXIT
tool="$demo_dir/test-bench-response-mux"
python3.12 -B -m zipapp src -p '/usr/bin/env python3.12' -o "$tool"
cd "$demo_dir"
"$tool" demo | diff -u "$project/examples/expected.json" -
cd "$project"
python3.12 -B -m unittest discover -s tests -v
```

The comparison prints nothing. A and B get their own replies, the timed-out call remains timed out, and there are zero pending entries after C completes.

## Why each call has a separate correlation ID

Arrival order can differ from call order. The [dispatcher](src/mux.py) looks up a response by correlation ID and removes the future on completion, cancellation, or timeout. IDs increase for the lifetime of the local dispatcher. The [tests](tests/test_cli.py) exercise the installed demo and a cancelled call.
