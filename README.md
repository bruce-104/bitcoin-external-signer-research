# External signer discovery and recovery

What should a wallet do when one signer responds and another can’t be identified?

[Read the disclosure for Bitcoin Core #36138](36138.md) · [Full report](Disclosure.md) · [PDF](Bitcoin-External-Signer-Research.pdf)

A count of one is useful only if the caller knows how the list was made. In the mixed-device test, the patched wallet stopped before selecting a signer on both the command and IPC paths. A fresh, complete scan allowed a new signing request.

The [discovery patches and test instructions](patches/README.md) target the two proof-of-concept branches linked in the issue. They are experimental. The pair covers discovery only. The later experiments on lost replies, wallet receipts and restarts are documented separately in the report.

## Check the results

With Python 3.9 or later, run this from the repository root.

```sh
python3 -IBS check.py
```

The checker verifies file hashes and selected observations in the [saved results](EVIDENCE.md). It runs offline. To run real tests against the patched HWI adapter, follow the [reproduction steps](patches/README.md). The full wallet recovery harness and binaries are outside this release.

## Scope

Independent research using synthetic regtest payments and simulated signers. No real funds or hardware wallets were involved. The experiments did not establish a vulnerability in a released wallet. The scope excludes consensus changes and production deployment.

AI assisted implementation, testing, analysis and writing. The patches retain the upstream [Bitcoin Core](patches/Core-COPYING) and [HWI](patches/HWI-LICENSE) notices.
