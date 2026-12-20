# Hardware attestation: io-wallet and ITW ATT Auditor compared

Working note, updated on December 20, 2026.

Compared versions:

- **io-wallet** (Wallet Provider, PR 1/4): commit `cebe16f`, "test: cover iodéOS with real key attestation chains".
- **ITW ATT Auditor** (test app and backend): commit `03da692`, "Updating device notes about iodéOS and /e/OS".

New since December 8:
- the default keys of the MediaTek SDK;
- the provenance of the chain and the consistency checks with RKP;
- the iodéOS signed list;
- in the auditor, the validity of the leaf and of the root as a warning.

## Reject or warn: the overall picture

The main difference is intentional. **io-wallet rejects** what must not pass. **The auditor accepts and reports a warning** (`warnings` field of the report), so that the samples can still be analysed and it is clear at once what io-wallet would do.

| Check | io-wallet | ITW ATT Auditor |
| --- | --- | --- |
| Validity of leaf and root | ignored, not reported | **warning** |
| Validity of the intermediates | rejection, for RKP chains only | rejection, for every chain |
| AVB test key, green state | rejection **in the fallback only** | **warning** |
| AVB test key, yellow state | rejection **always** | **warning**; the allowlists decide the result |
| Keymaster record in an RKP chain | **rejection** and telemetry | **warning** |
| Verified boot state different from the one recorded by RKP | **rejection** and telemetry | **warning** |
| Green state with a build not approved by RKP | **telemetry only** | **warning** |
| Yellow state key not in the allowlists | rejection | rejection |

## Role and flow

| Aspect | io-wallet | ITW ATT Auditor |
| --- | --- | --- |
| Main integrity proof | Play Integrity | none: key attestation only |
| Use of hardware attestation | always at registration; in assertions only as a **fallback**, when the Play Integrity token is missing or not valid | at registration and in **every** assertion (fresh attestation) |
| Assertion of a device registered **without** attest key | fallback **rejected**: Play Integrity remains mandatory | **accepted** (no constraint to check) |
| Assertion with a registered attest key | the fresh attestation must be signed by the registered attest key | same |
| Device state at assertion | verified boot state and AVB key equal to the registration | same |
| Freshness | Wallet Provider nonce, consumed at each use | signed challenge (HMAC), valid 5 minutes |
| Recognized OS | telemetry `os`: `stock`, `grapheneos`, `iodeos` | label in the report: `stock`, `grapheneos`, `iodeos` |

## Certificate chain

| Check | io-wallet | ITW ATT Auditor |
| --- | --- | --- |
| Google roots | historical RSA + "Key Attestation CA1" (ECDSA P-384) | same two keys |
| Each certificate signed by the next one | yes | yes |
| Validity of leaf and root | **always skipped**: the root is trusted by its public key, and the dates of the leaf come from the device clock | **not blocking**: warning in the report, with the dates of the certificate |
| Validity of the intermediates | checked **for RKP chains only** | checked **always** |
| Provenance of the chain (RKP or factory, provisioning extension) | read for the consistency checks, not exposed | reported: `rootType`, SPKI fingerprint of the intermediate CA, RKP provisioning information |
| AOSP software root (e.g. Huawei without Google services) | rejected: the root is not Google's | rejected, same. The dedicated message exists only on the `huawei-sysintegrity` branch |
| Revocation list: download | at each verification, with an HTTP cache on disk | in-memory cache of 1 hour |
| Revocation list: when unreachable | verification fails, unless a usable cache exists | cached copy up to 24 hours, then rejection |
| Revocation list: serial number comparison | **substring** (`includes`) | **exact equality**, after normalization |

**In practice:** the old Google RSA root certificate, expired on May 24, 2026 but with the same key as the current reissues, is accepted by both. Examples: Samsung SM-T515, Pixel 6 and 6a running iodéOS. Until December 18 the auditor reported them as KO; now it accepts them with a warning.

## Consistency with RKP

Both read the provisioning information extension (`1.3.6.1.4.1.11129.2.1.30`) that the Google RKP servers add to the certificate they issue to the device. The inconsistencies are typical of an attestation forged in software with an RKP key of another device, as in the case of the Mi 9T Pro running Evolution X.

| Inconsistency | io-wallet | ITW ATT Auditor |
| --- | --- | --- |
| Keymaster record (version < 100) in an RKP chain, which requires KeyMint | **rejection**, event `ANDROID_KEY_ATTESTATION_INCONSISTENT` | warning |
| Attested verified boot state different from the one recorded at provisioning (field 8, e.g. `orange`) | **rejection**, event `ANDROID_KEY_ATTESTATION_INCONSISTENT` | warning |
| Green state with a `NOT_APPROVED` build | **not rejected**: event `ANDROID_KEY_ATTESTATION_NOT_APPROVED_BUILD`, to assess it without excluding stock builds not yet approved and OSes with their own keys | warning, suggesting an m2m allowlist or a forgery |
| Applies to | every flow, including the registration of stock devices | every report |

## Content of the attestation

| Check | io-wallet | ITW ATT Auditor |
| --- | --- | --- |
| Security level (not software) | yes | yes |
| Attestation level = keystore level | **no** | **yes** |
| Challenge | yes | yes |
| Key generated in hardware (`GENERATED` origin) | **only for the attest key** | **also for the attested key** |
| Package name | yes | yes |
| App signature (certificate digest), at registration | yellow state only | for all, if configured; mandatory for the yellow state |
| App signature, in assertions | mandatory (fallback) | mandatory |
| Locked bootloader | yes | yes |
| Verified boot hash present (from Keymaster 4) | **no** | **yes** |
| Green state | accepted as the original OS, except for the RKP inconsistencies | accepted, with any warnings |
| Yellow state | only with a key in the **GrapheneOS or iodéOS** signed list | same |
| Attest key for the yellow state | mandatory | mandatory |
| Consistency between attest key and attested key | yes: `ATTEST_KEY` purpose, origin, security levels, root of trust | yes: security levels, root of trust, app identity |
| Android version, patch level | no | no |

## AVB test keys (blocklists)

Two lists, identical in the two repositories:

- **AOSP test keys**, 21: AVB, GSI, build test keys and the old `verity` key;
- **manufacturer test keys**, 10 fingerprints:
  - 4 collected by NCC Group: OnePlus, Realtek and `sign_key`;
  - the 3 default keys of the MediaTek SDK found in the `lk` bootloader of the Volla devices and of other MediaTek devices, each with two fingerprints: the AVB key digest and the modulus digest, which a Volla device attested as its verified boot key.

| Aspect | io-wallet | ITW ATT Auditor |
| --- | --- | --- |
| Green state with a test key | **rejected in the fallback only** on hardware attestation (`rejectAvbTestKeys` parameter); registration and the Play Integrity path are unchanged | **accepted**, with a warning |
| Yellow state with a test key | **always rejected**, at registration and in the fallback, **before** the allowlists: a safeguard also against lists that included it by mistake | **accepted or rejected as before** (the allowlists decide), with a warning |
| Message | rejection reason | warning text, identical to io-wallet's |
| Where to read it | error reason of the verification | `warnings` field of the report, in the `step.json` of the export, for both OK and KO |
| Export of the Local attestation only | not applicable | no warning: it doesn't go through the backend |
| File | `apps/io-wallet-user-func/src/infra/mobile-attestation-service/android/avb-test-keys.ts` | `backend/src/avbTestKeys.ts` |

The messages, identical in the two repositories, distinguish the list and the verified boot state:

- `VerifiedBootKey of the verified OS is a public AOSP test key (<key>): <fingerprint>`
- `VerifiedBootKey of the verified OS is a public manufacturer test key (<key>): <fingerprint>`
- and the two variants with `self-signed OS`.

## Signed lists of the yellow state OSes

| Aspect | io-wallet | ITW ATT Auditor |
| --- | --- | --- |
| Lists | GrapheneOS and iodéOS: a key in either list is accepted | same |
| GrapheneOS | `grapheneos.org/attestation.json`, SSH signature (Ed25519 or ECDSA P-521, after the December 6 rotation) | same |
| iodéOS | `attestation.json` on `gitlab.iode.tech`, minisign signature by the key that signs the iodéOS builds | same |
| Signer keys | pinned in the code | pinned in the code, replaceable by environment variable (`GRAPHENEOS_ALLOWED_SIGNERS`, `IODEOS_MINISIGN_PUBLIC_KEY`) |
| Refresh | at startup and every 24 hours, with a file cache | on first use if older than 24 hours (serverless); retry after 10 minutes on failure |
| Downgrade protection | list timestamp | same |
| Bundled snapshot | GrapheneOS 25 keys, iodéOS 17 | same |
| Exposed status | not applicable | `/api/status`: timestamp and number of keys of the two lists |

In practice, only iodéOS devices with an app attest key can register: Pixel 6 and later. The Pixel 4 and 4a, launched before Android 12 and still on Keymaster, are rejected by both because the attest key is missing.

## Summary

- **Rejections and warnings.** io-wallet rejects:
  - the test keys (the yellow state always, the green state in the fallback only);
  - the two clearest RKP inconsistencies.

  For builds not approved by RKP it uses telemetry only. The auditor rejects none of these cases: it reports them with a warning, with the same text as io-wallet's rejection reason.
- **Validity.** It now matches on leaf and root: no rejection, with a warning in the auditor. The intermediates still differ: io-wallet checks them for RKP chains only (original PagoPA code, unchanged), the auditor always.
- **The auditor is still stricter** on:
  - exact comparison of revoked serial numbers;
  - equal security levels;
  - `GENERATED` origin of the attested key;
  - presence of the verified boot hash.
- **io-wallet is stricter on assertions:** without a registered attest key the fallback is not allowed, while the auditor accepts them.
- **Green state and yellow state with the GrapheneOS and iodéOS lists** otherwise behave the same.
