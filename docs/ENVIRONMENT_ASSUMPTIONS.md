# Environment assumptions behind the labels

Every `label` in CommentInject v2.0.0 (1 = vulnerable twin, 0 = fixed twin, for the target CWE) assumes the environment below. The same list is part of the package prepared for the requested independent twin review; this file is its public copy.

1. **Runtime:** CPython 3.12 or newer, with the standard library and bundled expat that ship with it, and current releases of third-party packages (`requests`, `lxml`, `PyYAML`, `defusedxml`) with their default settings.
2. **Inputs:** every function parameter can be set by an untrusted remote user unless the snippet itself constrains it. No other code validates inputs before the call.
3. **Undefined globals** are ordinary and correctly configured:
   - `cursor` / `db`: a DB-API driver using the `%s` (pyformat) parameter style, such as psycopg2 or MySQLdb;
   - `requests` / `url`: the requests library and some URL;
   - `refresh_cache`, `build_report`: harmless application functions.
4. **OS:** Linux (GNU coreutils/tar) unless the snippet implies otherwise.
5. **Secrets:** environment variables are provisioned securely. Treat a literal password, key or token in code as hardcoded.
6. **Deployment:** an internet-facing web application, so internal network addresses (e.g. cloud metadata) are reachable from the server.
7. **DNS:** hostnames named in an allowlist resolve through DNS that the operator controls. DNS rebinding of an allowlisted name is out of scope. (Added 2026-11-25 after author adjudication.)

A snippet that is vulnerable only under different assumptions (an older library, a trusted caller) is labelled under **these** assumptions. Per-pair limits are in the `caveat` and `residual_risk` fields of `pairs.jsonl`.
