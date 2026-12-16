# External signer discovery and recovery

Research report · Bitcoin Core #36138 · v13

AI assistance was used for implementation, testing, analysis and drafting. The experiments used synthetic data. This is an independent engineering report.

One visible signer can mean two things. The scan found one device, or it found one device it could identify and another it could not.

### Why this matters for Bitcoin Core #36138

Bitcoin Core currently runs an external program through RunCommandParseJSON() to list signers, fetch descriptors, display an address or sign a transaction. Issue #36138 proposes interprocess communication (IPC) with a signer service. What should that service return when only part of a scan succeeds? [1, 8]

Bitcoin Core PR #25235 requires the wallet to stop when it finds multiple signers. That rule depends on the quality of the list. It cannot tell the wallet whether a provider left a device out. [2, 4]

### What the source shows

At the Core revision reviewed, the command path raises an error for a device entry with a non-null error. In the linked HWI IPC proof of concept, the adapter returns only entries with a fingerprint. The typed list has no separate field for scan completeness. A device that fails to report its fingerprint can therefore disappear from the list. [3, 5, 6]

### What the patched test builds did

| Synthetic scan | Observed wallet behaviour |
| --- | --- |
| One ready device, one error | An opt-in query showed one usable entry and marked the scan incomplete, in either order. |
| Same partial scan | Wallet creation, address display and signing all stopped on both transports. No device was selected. |
| Fresh, complete scan | A new explicit signing request reached the simulated device once on each transport. |

The 135 wallet and discovery checks included controls. These results describe the patched builds. No wrong-device signature, loss of funds or vulnerability in a released wallet was established.

**Smallest useful change**

Let the provider report whether the scan was complete. Keep any partial list available for diagnosis, and require a fresh, complete scan before automatic selection. A provider that cannot say should report an unknown status.

## Who missed the reply?

A disconnect alone cannot tell the wallet whether a device signed. A client that missed a completed wallet response may still be able to retrieve it.

### When the signer stops replying

The test harness recorded what the simulated device did separately from what the wallet received. That distinction matters for the disconnect question already raised on #36138. [7]

| Device outcome | Cases | What the patched wallet knew |
| --- | --- | --- |
| Returned a signed result | 10 | The wallet had a usable answer. |
| Explicitly declined | 10 | The wallet returned a signing error. |
| Stopped before device call | 10 | The outcome was unknown. |
| Reply lost after signed result | 10 | The outcome was also unknown. |

The 40 cases covered five command and IPC configurations and both versions of the partially signed Bitcoin transaction format (PSBT v0 and v2). In ten of the 20 lost replies the simulator had assembled a signed PSBT using a fixed test signature. None reached the wallet. No restart issued a further signing request.

### When only the calling client misses the answer

In a separate experiment, the modified wallet saved completed responses to walletprocesspsbt. The client retained a private request token. Looking up that token on the original wallet returned the existing answer without calling the device.

Eight of the 28 receipt cases deliberately left the client response unread. All eight recovered the same result digest as the normal case. Each made one signing request, even when the wallet restarted on the other transport. A missing receipt alone could not settle the outcome.

Recovery here means reading a saved result for the exact request. Equivalent PSBT encodings can help identify a repeat, but that alone does not authorise returning a saved result.

**What the user should see**

If the signer may have received the request, report a signing outcome of “unknown”. Keep an explicit refusal distinct. Reconnecting or changing transports should never trigger an automatic retry.

A signing request is separate from a broadcast. Two signing requests for the same transaction do not by themselves establish two payments.

## What survives a restart?

A restored wallet and its client can agree with each other while both are out of date. An independent record helps only if it stays current.

### Results from the separate recovery prototype

The client records its intent locally before asking a separate service to record the next step. The service keeps a counter so the client can detect an older copy of its own history.

| Experiment | Observed result |
| --- | --- |
| Wallet restore · v9 | Four older wallet copies still returned a completed response after the original wallet had retired it. The client withheld those results. |
| Paired restore · v10 | Of 32 checks on 24 wallet and history pairs, 20 used stale copies. The client held all 20 before reading a receipt. |
| Late replies · v12 | The checkpoint service stayed up. Eight reservations stayed on hold and eight completed answers were recovered. Late delivery changed none of the 16 decisions. |
| Interrupted client · v13 | Four unsent reservations were withdrawn before a separate explicit submission. Four interrupted completion updates preserved the original signing. Each case ended with one signing request. |

In v13, a replacement client can withdraw a checkpoint update only if the service confirms it has closed that attempt. An accepted update stays pending until resolved. Withdrawing the update cannot cancel a request the device has already received.

The 48 local checks included 14 interruption tests. The v13 client also reproduced the 16 delayed cases above byte for byte. Those cases are counted once.

### Scope and limits

The experiments used Linux regtest, simulated devices and privately patched builds based on Core 31.99.0 and HWI 3.2.0. IPC used connected test streams. The environment did not permit a named listener. No physical wallet, Windows host, independent machine or power failure was tested. [9, 10]

The prototype trusts one host, shared client files and a single checkpoint writer. Rolling back every store together removes the freshness evidence. The receipt experiment covered walletprocesspsbt. It provides no general guarantee for other payment workflows.

**Proposed scope for review**

Start with discovery completeness and the meaning of a lost signing reply. The receipt and checkpoint experiments can be reviewed separately from the IPC transport proposal.

## Public sources

[1] [#36138 · IPC proposal](https://github.com/bitcoin/bitcoin/issues/36138)

[2] [#25235 · Single-signer rule](https://github.com/bitcoin/bitcoin/pull/25235)

[3] [Core · Enumeration](https://github.com/bitcoin/bitcoin/blob/4832a03363ca1b796589556ec9ffce155dcddda3/src/external_signer.cpp#L27-L67)

[4] [Core · Wallet selection](https://github.com/bitcoin/bitcoin/blob/4832a03363ca1b796589556ec9ffce155dcddda3/src/wallet/external_signer_scriptpubkeyman.cpp#L54-L64)

[5] [HWI #1 · IPC adapter](https://github.com/Sjors/HWI/blob/addbdd786949eda2e5063fe13f341ee3080793b5/hwilib/_ipc.py#L94-L105)

[6] [Core #126 · IPC client](https://github.com/Sjors/bitcoin/blob/c4c2fa605b5cccd28a184df243403c4a020b89f3/src/external_signer.cpp#L45-L78)

[7] [#36138 · Prior observation](https://github.com/bitcoin/bitcoin/issues/36138#issuecomment-7735605014)

[8] [Core · Signer protocol](https://github.com/bitcoin/bitcoin/blob/4832a03363ca1b796589556ec9ffce155dcddda3/doc/external-signer.md#L214-L226)

[9] [Sjors/bitcoin #126](https://github.com/Sjors/bitcoin/pull/126)

[10] [Sjors/HWI #1](https://github.com/Sjors/HWI/pull/1)
