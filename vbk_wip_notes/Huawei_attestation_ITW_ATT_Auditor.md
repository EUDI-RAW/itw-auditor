# Huawei: hardware attestation and integrity checks

Working note, updated on December 9, 2026.

## Preliminary note: press samples

Both devices tested are **press samples provided directly by Huawei**. We don't know whether the units sold to Italian users, e.g. on the Huawei online store, behave the same way: firmware, bootloader state and keystore configuration may differ. The conclusions on the attestation chain still hold as long as the Android keystore uses the AOSP software key (see below).

## Devices and tests

| | Huawei Pura 80 Ultra | Huawei MatePad (2024) |
| --- | --- | --- |
| Model | `LMU-LX9` (`HWLMU`, product `LMU-L29`) | `MRO-W09` (`HWMRO`) |
| OS | EMUI 15, Android 12 base (API 31) | HarmonyOS 4.3, Android 12 base (API 31) |
| Build | `104.3.1.187C432` | `104.2.0.198C432` |
| Reported Android security patch | 2021-10-05 | 2021-10-05 |
| Google services | no (not Google certified) | no (not Google certified) |
| Attest key / StrongBox | not supported / missing | not supported / missing |
| ITW ATT Auditor tests | November 18: 2 registrations, 2 local tests | November 22: 1 registration, 1 local test |
| Registration result | KO, HTTP 422 "Certificates expired or not yet valid" | KO, HTTP 422 "Certificates expired or not yet valid" |

The reported Android security patch (October 2021) is the one of the AOSP base. Huawei ships its own security updates for EMUI and HarmonyOS, which the Android field doesn't reflect.

## The attestation chain

All 6 chains, registrations and local tests, have 3 certificates with consistent signatures, and the same root:

| Certificate | Subject | Validity |
| --- | --- | --- |
| `cert_0` | `CN=Android Keystore Key` (attested key) | from the test date to **January 8, 2026**: it expires before being issued |
| `cert_1` | "Android Keystore Software Attestation Intermediate" | January 11, 2016 → **January 8, 2026 (expired)** |
| `cert_2` | "Android Keystore Software Attestation Root" | January 11, 2016 → January 6, 2036 |

**It is the AOSP software chain, whose private key is public.** I verified it against the AOSP sources (`platform/system/keymaster`, `contexts/soft_attestation_cert.cpp`, `main` branch):

- the intermediate and the root of the Huawei chains are **byte for byte identical** to `kEcAttestCert` (SHA-256 `b98b2d687c24434b0ffa20eb889e180fe2d514883d695484ebb4ff83a6639b9b`) and `kEcAttestRootCert` (SHA-256 `51d496ad4664190fbdaf1ad987278efa35d6fbf52e50a9c34ded8395477ede5c`);
- the same file contains the **private key** of the intermediate in clear (`kEcAttestKey`), and its public key matches the one of the intermediate which signs the attestations of both devices.

**Consequence:** anyone can produce an identical chain with any content. **No field of these attestations can be trusted**, even if they report the `TrustedEnvironment` level. It is the AOSP software implementation of the keystore: devices without Google certification don't receive Google's attestation keys, and the Android keystore falls back on it.

## Reported content (not verifiable)

| Field | Pura 80 Ultra | MatePad |
| --- | --- | --- |
| Keymaster / attestation version | 3 / 2 | 3 / 2 |
| Reported security level | `TrustedEnvironment` | `TrustedEnvironment` |
| Bootloader | **unlocked** | **locked** |
| Boot state | **Unverified (orange)** | **Verified (green)** |
| AVB key | empty | `5341e6b2646979a70e57653007a1f310169421ec9bdd9f1a5648f75ade005af1` |
| OS version / patch | `120000` / `202110` | `120000` / `202110` |

- The **Pura** reports an unlocked bootloader: plausible for a press sample, but the chain doesn't allow to confirm it.
- The **MatePad** reports a locked bootloader and a green state, with an AVB key that appears in none of the known lists: AOSP and manufacturers' test keys, Volla, CalyxOS, GrapheneOS. With the software root these values prove nothing either.
- **Keymaster 3:** no attest key. It is a KeyMint feature, the keystore introduced with Android 12, and without Google certification there is no obligation to adopt it.

## Result with our backends

| Check | ITW ATT Auditor | io-wallet (Wallet Provider) |
| --- | --- | --- |
| First failed check | certificate expiry (the intermediate is expired) | root not from Google |
| Other rejection reasons | root not from Google, unlocked bootloader (Pura), Keymaster 3 without attest key | without Google services there is no Play Integrity token, and the hardware attestation fallback requires a registered attest key |
| AVB test key warning | none: the MatePad key is not in the lists | not applicable |

The auditor's `huawei-sysintegrity` branch, on standby, explicitly detects the AOSP software root and answers with a dedicated message instead of "Certificates expired".

## Huawei alternatives

| Mechanism | What it proves | Root | Usable by an Android app? |
| --- | --- | --- | --- |
| **Android Key Attestation** (Android keystore) | nothing: AOSP software root, public private key | AOSP software root | yes, but useless |
| **SysIntegrity** (HMS Core Safety Detect) | Huawei server verdict on the system integrity (`basicIntegrity`), app package and certificate, nonce | HUAWEI CBG Root CA (RSA 4096, 2017-2042), leaf `sysintegrity.platform.hicloud.com` | yes, with HMS Core and the app registered on AppGallery Connect |
| **HUKS** (Universal Keystore Kit) | real hardware attestation: key generated in the TEE, challenge, app identity | Huawei CBG ECC Device Attestation Root CA 1 (P-384, 2023-2073) | **no**: HarmonyOS NEXT API (ArkTS / NDK), not available to Android apps |

- [**SysIntegrity**](https://developer.huawei.com/consumer/en/doc/Security-Guides/dysintegritydevelopment-0000001050156331) is Huawei's equivalent of Play Integrity: a JWS signed by the Huawei server, with the PS256 (`sysIntegrity(SysIntegrityRequest)`) or RS256 (`sysIntegrity(nonce, appId)`) algorithm. It doesn't bind the verdict to a key and doesn't prove that the keys are in hardware. Its root is useless for the Android Key Attestation: the keystore chains never reach it. The auditor's `huawei-sysintegrity` branch implements this verification (enabled only with `HUAWEI_SYSINTEGRITY=true`), but it has never been tested with real responses of the Huawei servers.

- [**HUKS**](https://developer.huawei.com/consumer/en/doc/harmonyos-guides/huks-kit) is the only real hardware proof, but it requires a native HarmonyOS app. The MatePad's HarmonyOS 4.3 is still based on AOSP and runs Android apps. The HUKS APIs described in the Huawei documentation and codelab are instead HarmonyOS NEXT ones. Moreover:
  - the documented claims don't include the bootloader or boot state;
  - the anonymous attestation requires the Huawei servers;
  - there is no equivalent of the attest key to bind the later attestations to the same device.

### Huawei roots and check on the chains

Roots referenced by Huawei in its documentation:

| Root | Use | Validity | SHA-256 |
| --- | --- | --- | --- |
| Huawei CBG Root CA (`C=CN, O=Huawei, OU=Huawei CBG`, RSA 4096) | SysIntegrity | August 21, 2017 → August 15, 2042 | `3A:A8:1A:D7:B0:8F:01:58:FF:D2:AD:D7:60:2F:A1:B0:27:E4:91:D0:63:C8:42:37:2C:D3:FB:DA:9D:6B:8D:A0` |
| Huawei CBG ECC Device Attestation Root CA 1 (`O=Huawei CBG`, ECDSA P-384) | HUKS | November 30, 2023 → November 30, 2073 | `08:A6:2A:11:53:0D:7C:7F:1D:05:67:DE:89:FD:45:98:03:7B:2F:D0:87:36:BE:63:EC:A2:64:F8:0E:51:E6:FA` |

Sources:
- Huawei CBG Root CA: archive referenced in the SysIntegrity documentation (`communityfile-drcn.op.hicloud.com`);
- Huawei CBG ECC Device Attestation Root CA 1: https://pki.consumer.huawei.com/ca/cer/Huawei_CBG_ECC_Device_Attestation_Root_CA.cer

**Result of the check:** I checked all the certificates of the 6 chains, 4 of the Pura 80 Ultra and 2 of the MatePad, both registrations and local tests. **None is signed by either Huawei root, nor has either of them as issuer.** Even for the MatePad, which reports a locked bootloader and a green state, the Android keystore uses no Huawei key: the bootloader and boot state are reported inside an attestation signed with the public AOSP software key, and there is nothing to verify with a Huawei root.

The two roots serve other purposes:
- **Huawei CBG Root CA:** to verify the SysIntegrity response (JWS signed by the Huawei server), as the `huawei-sysintegrity` branch does;
- **ECC Device Attestation Root:** to verify a HUKS attestation, produced only by a native HarmonyOS NEXT app.

## Conclusion

- **With the Android hardware attestation** these Huawei devices can't be verified. They fall into the "no hardware chain" case of the Murena guide and must be rejected, as io-wallet and ITW ATT Auditor already do.
- **Supporting them** would require an explicit policy decision: trusting the Huawei server verdict (SysIntegrity) as Google's one today, without a hardware proof on the keys; or a native HarmonyOS app for HUKS, out of the current scope.
- **Units on sale in Italy:** to know whether the picture is the same, an ITW ATT Auditor **Local attestation** export from a retail unit is enough. If the root is still the AOSP software one, the conclusion doesn't change. If a different chain shows up, e.g. with a Huawei root, it has to be reassessed.
