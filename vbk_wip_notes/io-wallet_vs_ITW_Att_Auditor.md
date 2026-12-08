# Hardware attestation: io-wallet and ITW ATT Auditor compared

Working note, updated on December 8, 2026.

Compared versions :

- **io-wallet** (Wallet Provider, PR 1/4): commit `e6c7edc`, "feat: reject an OS signed with a public AVB test key";
- **ITW ATT Auditor** (test app and backend): commit `84f96e4`, "feat(backend): warn about an OS signed with a public AVB test key".

## Role and flow

| Aspect | io-wallet | ITW ATT Auditor |
| --- | --- | --- |
| Main integrity proof | Play Integrity | none: key attestation only |
| Use of the hardware attestation | always at registration; in the assertions only as a **fallback** when the Play Integrity token is missing or not valid | at registration and in **every** assertion (fresh attestation) |
| Assertion of a device registered **without** an attest key | fallback **rejected**: Play Integrity stays mandatory | **accepted** (no binding to check) |
| Assertion with a registered attest key | the fresh attestation must be signed by the registered attest key | same |
| Device state at the assertion | boot state and AVB key equal to the registration | same |
| Freshness | Wallet Provider nonce, consumed at each use | signed challenge (HMAC), valid for 5 minutes |

## Certificate chain

| Check | io-wallet | ITW ATT Auditor |
| --- | --- | --- |
| Google roots | legacy RSA + "Key Attestation CA1" (ECDSA P-384) | same two keys |
| Each certificate signed by the next one | yes | yes |
| Leaf and root expiry | **always skipped** | **checked** |
| Intermediate expiry | checked for RKP chains only | always checked |
| AOSP software root (e.g. Huawei without Google services) | rejected: the root is not Google's | rejected as well. The dedicated message only exists on the `huawei-sysintegrity` branch |
| Revocation list: download | at each verification, with an HTTP cache on disk | in-memory cache of 1 hour |
| Revocation list: when unreachable | verification fails, unless a usable cache exists | cached copy for up to 24 hours, then rejection |
| Revocation list: serial number match | **substring** (`includes`) | **exact match**, after normalization |

## Attestation content

| Check | io-wallet | ITW ATT Auditor |
| --- | --- | --- |
| Security level (not software) | yes | yes |
| Attestation security level = keystore security level | **no** | **yes** |
| Challenge | yes | yes |
| Key generated in hardware (`GENERATED` origin) | **attest key only** | **also the attested key** |
| Package name | yes | yes |
| App signature (certificate digest), at registration | yellow state only (GrapheneOS) | for all, when configured; mandatory for the yellow state |
| App signature, in the assertions | mandatory (fallback) | mandatory |
| Locked bootloader | yes | yes |
| Verified boot hash present (from Keymaster 4) | **no** | **yes** |
| Green state | accepted as stock OS | same |
| Yellow state | only with a key in the signed GrapheneOS list | same |
| Attest key for the yellow state | mandatory | mandatory |
| Consistency between attest key and attested key | yes: `ATTEST_KEY` purpose, origin, security levels, root of trust | yes: security levels, root of trust, app identity |
| Android version, patch level, RKP-only chains | no | no |

## AVB test keys (blocklists)

Two lists, identical in both repositories:

- **AOSP test keys**, 21: AVB, GSI, build test keys and the legacy `verity` key;
- **manufacturers' test keys**, 4: OnePlus, Realtek and `sign_key`, collected by NCC Group.

| Aspect | io-wallet | ITW ATT Auditor |
| --- | --- | --- |
| Green state with a test key | **rejected in the hardware attestation fallback only** (`rejectAvbTestKeys` parameter); registration and the Play Integrity path are unchanged | **accepted**, with a warning in the report |
| Yellow state with a test key | **always rejected**, at registration and in the fallback, **before** the allowlist: also a safeguard against third-party lists which included it by mistake | **accepted or rejected as before** (the GrapheneOS list decides), with a warning in the report |
| Message | reason of the rejection | warning text, identical to io-wallet's |
| Where it shows | reason of the verification error | `warnings` field of the report, in the `step.json` of the export, for both OK and KO |
| Local attestation only export | not applicable | no warning: it doesn't go through the backend |
| File | `apps/io-wallet-user-func/src/infra/mobile-attestation-service/android/avb-test-keys.ts` | `backend/src/avbTestKeys.ts` |

The messages, the same in both repositories, tell the list and the boot state apart:

- `VerifiedBootKey of the verified OS is a public AOSP test key (<key>): <digest>`
- `VerifiedBootKey of the verified OS is a public manufacturer test key (<key>): <digest>`
- and the two variants with `self-signed OS`.

The OS labels in the auditor responses (`stock`, `grapheneos`) don't change. The warning is only added when needed.

## GrapheneOS list

| Aspect | io-wallet | ITW ATT Auditor |
| --- | --- | --- |
| Refresh | at startup and every 24 hours, with a file cache | at first use when older than 24 hours (serverless); retry after 10 minutes on failure |
| Signature and downgrade protection | SSH signature (Ed25519 or ECDSA P-521) and timestamp | same |
| Signer keys | pinned in the code (Ed25519 and P-521, after the December 6 rotation) | pinned in the code, can be overridden by an environment variable |

## Summary

- **The auditor is stricter on the chain:** leaf, root and intermediate expiry, and exact match of the revoked serial numbers. In io-wallet the chain verification is PagoPA's original code, shared with the standard flow, and stays unchanged. For example, a device with the legacy expired RSA root (Samsung SM-T515) is KO in the auditor but not in io-wallet.
- **The auditor is also stricter on three content checks:** equal security levels, `GENERATED` origin of the attested key, verified boot hash present.
- **io-wallet is stricter on the assertions:** without a registered attest key the fallback is not allowed, while the auditor accepts them.
- **AVB test keys:**
  - io-wallet rejects the green state in the fallback only, and the yellow state always;
  - the auditor rejects nothing and flags them with a warning, so the samples stay analyzable and show at once what io-wallet would do.
- **Green state and yellow state with the GrapheneOS list** otherwise behave the same way.
