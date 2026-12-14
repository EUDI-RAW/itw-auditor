# io-wallet checks on Android OS without GMS/MADA certification

**Date:** 14 December 2026  
**Subject:** outcome that the io-wallet hardware key attestation fallback would give today, for each device officially supported by OS under review

-----

## Google Pixel devices

**Legend:**
- ✅ **allowed:** green state with a key not in the blocklist, or yellow state with a key in the allowlist (GrapheneOS) and not in the blocklist
- ⚠️ **needs an m2m allowlist:** yellow state with a key that is not in any allowlist today
- ⛔ **key in the blocklist:** public AOSP or manufacturer test key
- — device not supported by the OS

| Device | Codename | CalyxOS | /e/OS | GrapheneOS | iodéOS | VollaOS |
|---|---|:---:|:---:|:---:|:---:|:---:|
| Google Pixel 3 | `blueline` | — | — | — | ⚠️ | — |
| Google Pixel 4 | `flame` | — | — | — | ⚠️ | — |
| Google Pixel 4a | `sunfish` | — | — | — | ⚠️ | — |
| Google Pixel 5 | `redfin` | — | — | — | ⚠️ | — |
| Google Pixel 6 | `oriole` | ⚠️ | — | ✅ | ⚠️ | — |
| Google Pixel 6 Pro | `raven` | ⚠️ | — | ✅ | ⚠️ | — |
| Google Pixel 6a | `bluejay` | ⚠️ | — | ✅ | ⚠️ | — |
| Google Pixel 7 | `panther` | ⚠️ |     ⚠️ [1] | ✅ | ⚠️ | — |
| Google Pixel 7 Pro | `cheetah` | ⚠️ | — | ✅ | ⚠️ | — |
| Google Pixel 7a | `lynx` | ⚠️ | — | ✅ | ⚠️ | — |
| Google Pixel 8 | `shiba` | ⚠️ |     ⚠️ [1] | ✅ | ⚠️ | — |
| Google Pixel 8 Pro | `husky` | ⚠️ | — | ✅ | ⚠️ | — |
| Google Pixel 8a | `akita` | ⚠️ | — | ✅ | ⚠️ | — |
| Google Pixel 9 | `tokay` | ⚠️ | — | ✅ | ⚠️ | — |
| Google Pixel 9 Pro | `caiman` | ⚠️ | — | ✅ | ⚠️ | — |
| Google Pixel 9 Pro Fold | `comet` | ⚠️ | — | ✅ | — | — |
| Google Pixel 9 Pro XL | `komodo` | ⚠️ | — | ✅ | ⚠️ | — |
| Google Pixel 9a | `tegu` | ⚠️ | — | ✅ | ⚠️ | — |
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
| **Total** ✅ / ⚠️ / ⛔ | | 0 / 17 / 0 | 0 / 3 / 0 | 25 / 0 / 0 | 0 / 17 / 0 | 0 / 0 / 0 |
.
**Notes:**

- **[1]** /e/OS on Pixels: the key to be loaded as avb_custom_key is not in the package but is published separately (images.ecloud.global/stable/pkmd_pixel.bin, = bf7cb6d5…); once relocked, the Pixel is yellow and needs the allowlist.

- **[2]** Pixel 11: vbmeta signed with ML-DSA-65 (verifiedBootKey = SHA-256 of the AVB blob, already in the allowlist).

-------

## Devices other than Google Pixels

**Legend:**
- ✅ **allowed:** green state with a key not in the blocklist, or yellow state with a key in the allowlist (GrapheneOS) and not in the blocklist;
- ⚠️ **needs an m2m allowlist:** yellow state with a key that is not in any allowlist today;
- ⛔ **key in the blocklist:** public AOSP or manufacturer test key;
- — device not supported by the OS.

| Device | Codename | CalyxOS | /e/OS | GrapheneOS | iodéOS | VollaOS |
|---|---|:---:|:---:|:---:|:---:|:---:|
| Fairphone 3/3+ | `FP3` | — |        ⛔ [3][4] | — |        ⛔ [3][4] | — |
| Fairphone 4 | `FP4` | ⚠️ |     ⛔ [3] | — | ⚠️ | — |
| Fairphone 5 | `FP5` | ⚠️ | ✅ | — | ⚠️ | — |
| Fairphone (Gen. 6 and Gen. 6+) | `FP6` | ⚠️ |     ✅ [5] | — | ⚠️ | — |
| Gigaset GS6 / GS6 PRO | `GS6_Venus` | — | ✅ | — | — | — |
| Motorola moto g32 | `devon` | — | — | — | ⚠️ | — |
| Motorola moto g42 | `hawao` | — | — | — | ⚠️ | — |
| Motorola moto g52 | `rhode` | — | — | — | ⚠️ | — |
| Murena One | `one` | — |     ✅ [6] | — | — | — |
| Murena Two | `two` | — |     ✅ [6] | — | — | — |
| SHIFT6mq | `axolotl` | — | — | — | ⚠️ | — |
| SHIFTphone 8 | `otter` | — | ✅ | — | ⚠️ | — |
| Teracube 2e (2021) | `emerald` | — |     ✅ [6] | — | — | — |
| Teracube 2s (2025) | `sapphire` | — |     ✅ [6] | — | — | — |
| Volla Phone | `yggdrasil` | — | — | — | — |     ⛔ [7] |
| Volla Phone 22 | `mimameid` | — | — | — | — |     ⛔ [7] |
| Volla Phone Plinius | `ansuz` | — | — | — |     ⛔ [7] |     ⛔ [7] |
| Volla Phone Quintus | `algiz` | — | — | — | — |     ⛔ [7] |
| Volla Phone X | `yggdrasilx` | — | — | — | — |     ⛔ [7] |
| Volla Phone X23 | `vidofnir` | — | — | — | — |     ⛔ [7] |
| Volla Tablet | `mimir` | — |     ⛔ [7] | — | — |     ⛔ [7] |
| **Total** ✅ / ⚠️ / ⛔ | | 0 / 3 / 0 | 8 / 0 / 3 | 0 / 0 / 0 | 0 / 8 / 2 | 0 / 0 / 7 |
.
**Notes:**

- **[3]** AOSP test key `testkey_rsa4096` trusted by the manufacturer's bootloader: green state, but the key is in the blocklist.

- **[4]** Fairphone 3: besides the test key, the vbmeta has the hashtree disabled (flags = 1).

- **[5]** Green state confirmed by a real attestation (ITW ATT Auditor).

- **[6]** OK sub judice: the same /e/OS AVB key (bf7cb6d5…) is used on the Murena One, Murena Two, Teracube 2e, Teracube 2s and on the 3 Google Pixels supported by /e/OS (Pixel 7, Pixel 8, Pixel Tablet, which still need the m2m allowlist because of their yellow state). To be assessed whether to approve it with further conditional checks (e.g. on the attested model) or to block it.

- **[7]** AOSP test key `testkey_rsa2048` trusted by the manufacturer's bootloader: green state, but the key is in the blocklist.

------------

> **Data sources:**
> - JSON output of `avb_firmware_audit.py` on the official factory packages: CalyxOS 8.0.6.20, /e/OS 4.5.1, GrapheneOS 2026121000/2026113000, iodéOS 8.0/7.11/6.21, VollaOS (UBports Installer).
> - io-wallet allowlist and blocklist (`grapheneos-allowlist.ts`, 25 keys; `avb-test-keys.ts`, 25 keys).
> - The states are inferred from the packages: key in the bootloader = green; `avb_custom_key` or Google bootloader = yellow.
>
> **Limitations:**
> - The table only assesses the key and the verified boot state. The flow also checks the rest of the attestation (certificate chain, revocations, challenge, app signature, attest key for GrapheneOS), which is assumed valid here.
> - The device must be locked. With an unlocked bootloader the state is orange and the attestation is always rejected.
> - The standard Play Integrity flow is not considered: none of these OSes has certified Google services.