# Reproduce the discovery checks

These are the discovery changes from research iteration v3. The wallet case table retained in v8 matches the v3 summary digest. Later changes to transport configuration, signing and recovery are excluded. Both patches include tests.

Use fresh, disposable source trees at the exact commits below. Save the absolute path of this repository in `research` before moving to the checkouts. The examples assume sibling directories named `core` and `hwi` beside this repository.

```sh
research="$PWD"
```

## HWI

Base [Sjors/HWI #1](https://github.com/Sjors/HWI/pull/1) at [addbdd7](https://github.com/Sjors/HWI/tree/addbdd786949eda2e5063fe13f341ee3080793b5). Use Python 3.12 with typing_extensions 4.16.0 available. These tests mock enumeration inside the real patched Python adapter. They require no device, node or running IPC service.

```sh
cd "$research/../hwi"
test "$(git rev-parse HEAD)" = addbdd786949eda2e5063fe13f341ee3080793b5 || exit 1
git apply --check "$research/patches/hwi.patch" &&
git apply "$research/patches/hwi.patch" &&
python3 -B -m unittest -v test.test_ipc
```

Expected result is ten passing tests. Seven cover discovery, including both orderings of a mixed scan, legacy callers and device errors. Two of those seven are follow-up regressions: the same adapter instance refreshes its results across complete, incomplete and complete scans with a replacement device; and a complete scan preserves both signer identities for status-aware and legacy callers. Three tests check default path handling with mocked platforms.

## Bitcoin Core

Base [Sjors/bitcoin #126](https://github.com/Sjors/bitcoin/pull/126) at [c4c2fa6](https://github.com/Sjors/bitcoin/tree/c4c2fa605b5cccd28a184df243403c4a020b89f3).

```sh
cd "$research/../core"
test "$(git rev-parse HEAD)" = c4c2fa605b5cccd28a184df243403c4a020b89f3 || exit 1
git apply --check "$research/patches/core.patch" &&
git apply "$research/patches/core.patch"
```

Build this prototype with wallet, external signer and IPC support following its build documentation. Regenerate the Cap’n Proto bindings as part of the build. In an isolated functional test environment with the prototype’s test dependencies installed, the relevant tests are `rpc_signer.py`, `wallet_signer.py` and `wallet_signer_ipc.py`. Run them with the build’s functional test runner.

The release check verified the files before and after patching against saved hashes, checked reverse application and Python syntax, and ran the original eight HWI tests. A follow-up run on the same pinned HWI revision passed all ten tests, including the two new mock-adapter regressions. The 135 wallet checks are historical regtest evidence. This release check did not rebuild Core or run those three Core functional tests. IPC coverage used connected streams. A named listener, real devices and native Windows were outside the verified scope.

## What changed

- Existing callers get an error on incomplete or unconfirmed discovery. A complete scan keeps the previous RPC response shape.
- The optional `enumeratesigners` argument `include_incomplete=true` returns diagnostic rows and a status when discovery is incomplete or unknown. A row with a device error contributes no identity.
- The IPC request adds `supportsStatus`. An older caller gets no partial list from the patched service. An older service leaves the new status at its default, unknown. Automatic selection then requires a service upgrade.
- No signing retry follows a fresh scan. The caller must make a separate request.

See [Core’s copyright notice](Core-COPYING) and [HWI’s licence](HWI-LICENSE) for upstream terms.
