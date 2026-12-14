# GrapheneOS Auditor 93: Pixel 11, app pinning and intermediate certificates

Working note, updated on December 8, 2026.

## Sources

- Release: https://github.com/GrapheneOS/Auditor/releases/tag/93 (tag `93`, commit `909faea`, December 8, 2026), compared with version `92`.
- Signed list of the keys: https://grapheneos.org/attestation.json, checked on December 8, 2026.

The `93` tag is already signed with the **new GrapheneOS ECDSA P-521 key**: I verified it with `ssh-keygen -Y verify`, namespace `git`, and the new `allowed_signers` published on December 6.

## 1. Pixel 11 AVB keys: in the app, not yet in `attestation.json`

**Commit `128322d`** ("add support for GrapheneOS on 11th gen Pixels", Daniel Micay, December 8). It adds the GrapheneOS AVB keys of the 4 models to `AttestationProtocol.java`:

| Model | GrapheneOS AVB key |
| --- | --- |
| Pixel 11 | `3d107a0d540a4bc50c2f20835138d00b7e9738ad29b09c95d9a26f18e8a8aeb1` |
| Pixel 11 Pro | `56593d128a1b547b22f325ac8c032cfc14defaaf60d27d5fcf002496a8e80d14` |
| Pixel 11 Pro XL | `304c28314919ed32bf0aaccbe20b1c4ab88f5a46b3585ee09825946c8e74ef24` |
| Pixel 11 Pro Fold | `a9c30aad5ed07dbc8b0b0d2acba0285c511bdc86830ab78d49334fcfd15ad43a` |

- **Earlier commit `da09df3`** (August, by another contributor): it had already added the Pixel 11 with the keys of the **stock Google OS**. We don't need them: the stock OS is green and goes through no list.
- **`attestation.json` hasn't changed:** last modified on April 20, 2026, timestamp `1776709772`, 21 keys, none of the Pixel 11.
- **Blocklists:** none of the 4 keys is among the AVB test keys (AOSP or manufacturers) of io-wallet and of the auditor.

**What it means for us**

- Until GrapheneOS publishes the new `attestation.json`, a Pixel 11 running GrapheneOS is rejected by both io-wallet and ITW ATT Auditor: yellow state with a key not in the list.
- As soon as it is published, our backends fetch it within 24 hours, with no code changes.
- If the new file is signed with the P-521 key, as the `93` tag suggests, we are ready: the ECDSA support and both signer keys are already on the working branches of both repositories.

## 2. Intermediate certificates and app pinning

### Expiry of the last intermediate

**Commit `116908d`** ("avoid always enforcing expiry for last intermediate", November 28), in `verifyCertificateSignatures`:

| Check | Before (92) | Now (93) |
| --- | --- | --- |
| First pairing of the device | expiry checked on all the certificates but the root | unchanged |
| Later verifications (attest key already pinned) | expiry of the leaf **and of the last intermediate** | **leaf only** |
| Root | expiry never checked, only the self-signature | unchanged |

The comment in the code explains why: with RKP the intermediate certificates are short-lived, and after the pairing the chain is bound to the pinned attest key. The intermediates therefore expire as a matter of course.

### App pinning

**Commits `087f62b` and `80ba564`** (November 28):

- **Before:** the app variant (release, Play or debug) couldn't "go down" from the pinned one (`appVariant < pinned` → "App version downgraded"), and the pinned value was updated at each verification.
- **Now:** the variant must be **identical** to the pinned one (`!=` → "App variant mismatch") and it is no longer updated, as it can't change.
- The commit message says it adds no practical security: the OS and the hardware keystore already prevent the change, since the variants are signed with different keys. It is the intended behavior, though.

## 3. Comparison with our choices

### Expiry of the chain certificates

| Certificate | GrapheneOS Auditor 93 | io-wallet (fallback and standard flow) | ITW ATT Auditor |
| --- | --- | --- | --- |
| Root | never checked | never checked | checked |
| Leaf | always checked | never checked | checked |
| Intermediates | at the first pairing only | RKP chains only | always checked |

- **Root:** GrapheneOS, like io-wallet, doesn't check its expiry. The key matters, not the dates of the certificate sent by the device: this is the case of the legacy Google RSA root, expired in May 2026 but with the same key still valid.
- **Leaf:** GrapheneOS checks it, io-wallet doesn't. On Pixels the dates are reliable, on other manufacturers less so: WARDEN also ignores it by default (`ignoreLeafValidity = true`).
- **Intermediates:** GrapheneOS checks them at the first pairing only, then relies on the pinned attest key. It is the same situation as our fallback, where the fresh attestation must be signed by the registered attest key.

**Decision taken:** in io-wallet the chain checks stay PagoPA's original ones, also in the fallback. We don't add the WARDEN-style check of the factory chain intermediates either (`enforceFactoryProvisionedChainValidity`). This choice is consistent with GrapheneOS' logic. ITW ATT Auditor, which checks everything, is stricter than GrapheneOS' own Auditor.

### Binding to the app and to the device

| Aspect | GrapheneOS Auditor 93 | io-wallet (fallback) | ITW ATT Auditor |
| --- | --- | --- | --- |
| Binding to the device | attest key pinned at pairing | attest key pinned at registration | attest key pinned at registration |
| App identity | pinned variant, must stay identical | package and signing certificate digest among the configured ones (e.g. release and canary) | package and signing certificate digest among the configured ones |
| Device state at later verifications | several pinned values (app version, security level, patch levels, …) | boot state and AVB key equal to the registration | boot state and AVB key equal to the registration |

- Our app check accepts all the configured signing certificates, instead of pinning the one seen at the first verification. This is intended, as the same wallet instance can move, for example, from a canary version to the release. As GrapheneOS itself notes, the keystore prevents an app signed with another key from using the registered keys anyway.
- We don't pin, or compare over time, the app version and the patch levels: it is one of the "consistency at renewal" checks seen in D-YOU and left for later.
