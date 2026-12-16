# External signer discovery and recovery

This independent research extract accompanies the editable [report](Disclosure.md). The source links in the report pin the code reviewed. The results below come from privately modified Linux regtest builds and simulated devices. The v8 to v13 labels refer to research iterations. AI assisted the implementation, testing, analysis and writing.

## Check the evidence offline

From the extracted directory, use Python 3.9 or later. The checker needs only the standard library and makes no network calls.

```sh
python3 -IBS check.py
```

A successful run prints six summaries and exits with status 0. The checker compares file hashes against SHA256SUMS and checks selected claims against the saved rows. The manifest detects changes against this copy. It does not establish authorship. The extract includes the discovery patches. It omits the later recovery implementation, binaries and full wallet test harness. Checking the rows does not rerun Core or independently attest the original experiments.

## How to read the tables

| File under results/ | Coverage | Useful comparison |
| --- | --- | --- |
| 01-discovery.csv | v8 · 135 checks, including controls | Filter group=new. Compare mixed and mixed-reversed, partial-create/display/sign and explicit-sign-after-rescan on each route. |
| 02-signing.csv | v8 · 40 cases | Two PSBT versions × five configurations × four outcomes. Compare signature_produced with returned_to_wallet for before and after. |
| 03-receipts.csv | v8 · 28 checks | Compare each unread case to normal for its original route and PSBT version. The reply column records the signer side. The client missed the wallet response. |
| 04-wallet-restore.csv | v9 · 36 probes | Look for older_than_retirement with a complete wallet receipt. |
| 05-paired-restore.csv | v10 · 32 checks on 24 saved pairs | When saved is below current, check decision and receipt_reads. |
| 06-delays.csv | v12 · 16 cases | Check service_restarts, recovery_provider_calls and receipt state before and after late delivery. The v13 regression repeats this matrix. |
| 07-withdrawals.csv | v13 · 8 cases | Compare initial_signing_before_stop and explicit_new_submission. Only an unsent reservation required a new submission. |

The three v13 logs record 26 unit, 8 live-service and 14 interruption checks. “Live” means a local service process. Counts describe different stages, overlapping tests and controls. Adding them would overstate coverage. A blank field means no separate value was recorded for that check.

In table 02 the five configurations were bitcoind using a command, plus a regtest peer using command, explicit IPC, automatic selection or the test default. The last three used IPC. These settings belong to the experiment. A provider request may end before a device call. The simulator used a fixed test signature. A signed fixture response does not imply the wallet received it or that anyone broadcast a payment.

## Minimal independent test design

Use an isolated wallet fixture and a simulated signer on each transport. Record enumeration status, the number of visible signers, wallet errors and signing calls separately.

1. Check a complete scan with one usable device and a complete scan with two. Only the first permits automatic selection.
2. Supply one usable entry and one device error in both orders. An interface exposing partial results should indicate incompleteness in both orders. Failing the scan outright also prevents selection.
3. With the partial scan still in effect, check wallet creation, address display and PSBT signing. Expect all three to stop before automatic selection.
4. Return a fresh complete scan with one usable entry. Confirm that a new explicit signing request reaches the simulator once. Reconnection alone should never initiate signing.

The test design is independent of the prototype’s optional diagnostic query, receipt storage and checkpoint service. A legacy provider that cannot attest completeness needs an explicit compatibility decision.
