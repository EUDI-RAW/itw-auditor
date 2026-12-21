# io-wallet checks on Android OS without GMS/MADA certification

**Date:** 20 December 2026  
**Subject:** outcome that the io-wallet hardware key attestation fallback would give today, for each device officially supported by OS under review
**References:** [**ITW ATT Auditor pub/pvt feedbacks**](https://github.com/EUDI-RAW/itw-auditor/tree/main/samples) + [**20261214 OS ITW Audit**](https://github.com/EUDI-RAW/itw-auditor/tree/main/vbk_wip_notes/20261214_OS_ITW_Audit_results) + 20261220 review

-----

## Google Pixel devices

**Legend:**
- ✅ **allowed:** green state with a key not in the blocklist, or yellow state with a key in an m2m allowlist (GrapheneOS, iodéOS) and not in the blocklist;
- ⚠️ **needs an m2m allowlist:** yellow state with a key that is not in any allowlist today;
- ❌ **attestation proofs generation failure (under investigation):** app attest key supported, yellow state with a Qualcomm bootloader;
- ⛔ **key in the blocklist:** public AOSP or manufacturer test key;
- — device not supported: by the OS, or by io-wallet (no app attest key, i.e. a device launched before Android 12 with Keymaster instead of KeyMint, or a public AVB test key outside VollaOS).

| Device | Codename | CalyxOS | /e/OS | GrapheneOS | iodéOS | VollaOS |
|---|---|:---:|:---:|:---:|:---:|:---:|
| Google Pixel 3 | `blueline` | — | — | — | — | — |
| Google Pixel 4 | `flame` | — | — | — | — | — |
| Google Pixel 4a | `sunfish` | — | — | — | — | — |
| Google Pixel 4a (5G) | `bramble` | — | — | — | — | — |
| Google Pixel 5 | `redfin` | — | — | — | — | — |
| Google Pixel 5a (5G) | `barbet` | — | — | — | — | — |
| Google Pixel 6 | `oriole` | ⚠️ | — | ✅ | ✅ | — |
| Google Pixel 6 Pro | `raven` | ⚠️ | — | ✅ | ✅ | — |
| Google Pixel 6a | `bluejay` | ⚠️ | — | ✅ | ✅ | — |
| Google Pixel 7 | `panther` | ⚠️ |     ⚠️ [1] | ✅ | ✅ | — |
| Google Pixel 7 Pro | `cheetah` | ⚠️ | — | ✅ | ✅ | — |
| Google Pixel 7a | `lynx` | ⚠️ | — | ✅ | ✅ | — |
| Google Pixel 8 | `shiba` | ⚠️ |     ⚠️ [1] | ✅ | ✅ | — |
| Google Pixel 8 Pro | `husky` | ⚠️ | — | ✅ | ✅ | — |
| Google Pixel 8a | `akita` | ⚠️ | — | ✅ | ✅ | — |
| Google Pixel 9 | `tokay` | ⚠️ | — | ✅ | ✅ | — |
| Google Pixel 9 Pro | `caiman` | ⚠️ | — | ✅ | ✅ | — |
| Google Pixel 9 Pro Fold | `comet` | ⚠️ | — | ✅ | — | — |
| Google Pixel 9 Pro XL | `komodo` | ⚠️ | — | ✅ | ✅ | — |
| Google Pixel 9a | `tegu` | ⚠️ | — | ✅ | ✅ | — |
| Google Pixel 10 | `frankel` | — | — | ✅ | — | — |
| Google Pixel 10 Pro | `blazer` | — | — | ✅ | — | — |
| Google Pixel 10 Pro Fold | `rango` | — | — | ✅ | — | — |
| Google Pixel 10 Pro XL | `mustang` | — | — | ✅ | — | — |
| Google Pixel 10a | `stallion` | ⚠️ | — | ✅ | — | — |
| Google Pixel 11 | `cubs` | — | — |     ✅ [2] | — | — |
| Google Pixel 11 Pro | `grizzly` | — | — |     ✅ [2] | — | — |
| Google Pixel 11 Pro Fold | `yogi` | — | — |     ✅ [2] | — | — |
| Google Pixel 11 Pro XL | `kodiak` | — | — |     ✅ [2] | — | — |
| Google Pixel Fold | `felix` | ⚠️ | — | ✅ | — | — |
| Google Pixel Tablet | `tangorpro` | ⚠️ |     ⚠️ [1] | ✅ | — | — |
| **Total** ✅ / ⚠️ / ❌ / ⛔ | | 0 / 17 / 0 / 0 | 0 / 3 / 0 / 0 | 25 / 0 / 0 / 0 | 13 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
.
> **Notes:**
> 
> - **[1]** /e/OS on Pixels: the key to be loaded as avb_custom_key is not in the package but is published separately (images.ecloud.global/stable/pkmd_pixel.bin, = bf7cb6d5…); once relocked, the Pixel is yellow and needs the allowlist.
> - **[2]** Pixel 11: vbmeta signed with ML-DSA-65 (verifiedBootKey = SHA-256 of the AVB blob, already in the allowlist).

-------

## Devices other than Google Pixels

**Legend:**
- ✅ **allowed:** green state with a key not in the blocklist, or yellow state with a key in an m2m allowlist (GrapheneOS, iodéOS) and not in the blocklist;
- ⚠️ **needs an m2m allowlist:** yellow state with a key that is not in any allowlist today;
- ❌ **attestation proofs generation failure (under investigation):** app attest key supported, yellow state with a Qualcomm bootloader;
- ⛔ **key in the blocklist:** public AOSP or manufacturer test key;
- — device not supported: by the OS, or by io-wallet (no app attest key, i.e. a device launched before Android 12 with Keymaster instead of KeyMint, or a public AVB test key outside VollaOS).

| Device | Codename | CalyxOS | /e/OS | GrapheneOS | iodéOS | VollaOS |
|---|---|:---:|:---:|:---:|:---:|:---:|
| Fairphone 3/3+ | `FP3` | — | — | — | — | — |
| Fairphone 4 | `FP4` | — | — | — | — | — |
| Fairphone 5 | `FP5` |     ❌ [7] | ✅ | — |     ❌ [7] | — |
| Fairphone (Gen. 6 and Gen. 6+) | `FP6` |     ❌ [7] |     ✅ [5] | — |     ❌ [7] | — |
| Gigaset GS6 / GS6 PRO | `GS6_Venus` | — | ✅ | — | — | — |
| Motorola moto g 5G - 2024 | `fogo` |     ❌ [7] | — | — | — | — |
| Motorola moto g32 | `devon` |     ❌ [7] | — | — |     ❌ [7] | — |
| Motorola moto g34 5G and g45 5G | `fogos` |     ❌ [7] | — | — | — | — |
| Motorola moto g42 | `hawao` |     ❌ [7] | — | — |     ❌ [7] | — |
| Motorola moto g52 | `rhode` |     ❌ [7] | — | — |     ❌ [7] | — |
| Motorola moto g84 5G | `bangkk` |     ❌ [7] | — | — | — | — |
| Murena One | `one` | — | — | — | — | — |
| Murena Two | `two` | — | — | — | — | — |
| SHIFT6mq | `axolotl` | — | — | — | — | — |
| SHIFTphone 8 | `otter` | ✅ | ✅ | — |     ❌ [7] | — |
| Teracube 2e (2021) | `emerald` | — | — | — | — | — |
| Teracube 2s (2025) | `sapphire` | — |     ✅ [6] | — | — | — |
| Volla Phone | `yggdrasil` | — | — | — | — |     ⛔ [8] |
| Volla Phone 22 | `mimameid` | — | — | — | — |     ⛔ [8] |
| Volla Phone Plinius | `ansuz` | — | — | — | — |     ⛔ [8] |
| Volla Phone Quintus | `algiz` | — | — | — | — |     ⛔ [8] |
| Volla Phone X | `yggdrasilx` | — | — | — | — |     ⛔ [8] |
| Volla Phone X23 | `vidofnir` | — | — | — | — |     ⛔ [8] |
| Volla Tablet | `mimir` | — | — | — | — |     ⛔ [8] |
| **Total** ✅ / ⚠️ / ❌ / ⛔ | | 1 / 0 / 8 / 0 | 5 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 6 / 0 | 0 / 0 / 0 / 7 |
.
> **Notes:**
> 
> - **[5]** Green state confirmed by a real attestation (ITW ATT Auditor).
> - **[6]** OK sub judice: the same /e/OS AVB key (bf7cb6d5…) is used on the Murena One, Murena Two, Teracube 2e, Teracube 2s and on the 3 Google Pixels supported by /e/OS (Pixel 7, Pixel 8, Pixel Tablet, which still need the m2m allowlist because of their yellow state); the Murena One, Murena Two and Teracube 2e are not supported by io-wallet (no app attest key). To be assessed whether to approve it with further conditional checks (e.g. on the attested model) or to block it.
> - **[7]** Attestation proofs generation failure (under investigation): app attest key supported, but yellow state with a Qualcomm bootloader (hypothesis: TrustZone tamper fuses set by the ABL also in the yellow state).
> - **[8]** AOSP test key `testkey_rsa2048` trusted by the manufacturer's bootloader: green state, but the key is in the blocklist.