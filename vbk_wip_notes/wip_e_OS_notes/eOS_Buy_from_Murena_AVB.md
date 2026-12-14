# /e/OS: AVB keys and verified boot state of the "Buy from Murena" devices

**Analysis date:** 11 December 2026
**Subject:** check of a statement made by Murena = the devices Murena sells **new** with official /e/OS preinstalled all report the **green** verified boot state.
**Scope:** the devices labeled with "Buy from Murena" in the /e/OS list of official devices with a relockable bootloader (`https://doc.e.foundation/devices/?channel=official&verified-boot=yes`), except the Pixel 8, which is sold refurbished. /e/OS 4.5.1 builds, November 2026 system patch.

**Outcome in short:**
- **The images confirm the statement:** on all five devices the `vbmeta` key is also in the bootloader included in the package, so the expected state is **green**.
- **But green doesn't always mean secure.** The Volla Tablet is green with the **public AOSP test key**: the verified boot guarantee is void.
- The other four (Fairphone 6, Shift8, Gigaset GS6, Teracube 2s) use their own keys, not test keys. Fairphone 6 and Shift8 share the same /e/OS key.

---

## 1. Summary

| Device | Codename | Platform | Android | `vbmeta` key (SHA-256), i.e. the expected `verifiedBootKey` | Type | Key in the bootloader | Expected state | Result |
|---|---|---|---|---|---|---|---|:---:|
| Fairphone (Gen. 6) | `FP6` | Qualcomm | 16 | `9ba0f20d964e0c638028acdac09a7f4675f12f295861512ef88d9b11a3f45094` | RSA-4096, /e/OS key | included by Fairphone (observed in a real attestation) | **green** | ✅ |
| Shift8 | `otter` | Qualcomm | 14 | `9ba0f20d964e0c638028acdac09a7f4675f12f295861512ef88d9b11a3f45094` | RSA-4096, **same /e/OS key as FP6** | yes, in Shift's ABL (full AVB blob) | **green** | ✅ |
| Gigaset GS6 / GS6 Pro | `GS6_Venus` | MediaTek | 16 | `c31e6ae2f6860a3f73e0b7451790d1b9d53a6560ba5ae9e258fbed58b39691d7` | RSA-2048, own key | yes, in `lk` | **green** | ✅ |
| Teracube 2s | `sapphire` | MediaTek | 16 | `bf7cb6d5ea5327cba4ad35a5ae709131cfad52b318319c90e07a6e3be4dcb175` | RSA-2048, own key | yes, in `lk` | **green** | ✅ |
| Volla Tablet | `mimir` | MediaTek | 14 | `22de3994532196f61c039e90260d78a93a4c57362c7e789be928036e80b77c8c` | RSA-2048, **AOSP `testkey_rsa2048`** | yes, in `lk` | **green** | ❌ test key |

For FP6 the green state and the key are observed in a real attestation (ITW Att Auditor export). For the other four they are inferred from the images.

## 2. Packages and method

| Device | Package | SHA-256 of the supplied zip |
|---|---|---|
| Shift8 | `IMG-e-4.5.1-a14-202611-otter` | `1ab0a765754532280b9030550bce7379ab634a6ddfb89ad8db349a1d27718540` |
| Gigaset GS6 | `IMG-e-4.5.1-a16-202611-GS6_Venus` | `7b7deb5205eeec8b01d5ac0014055d8c11f3b7e264a19c54b84d97642d1f9cf8` |
| Teracube 2s | `IMG-e-4.5.1-a16-202611-sapphire` | `56099926287d95796ff6ab0c0d805d2b7fc491f1f1a963076ef542a222227793` |
| Fairphone 6 | analyses of 30 November and 10 December | `/home/user/FP6_eOS_AVB_verification/` |
| Volla Tablet | `IMG-e-4.5.1-a14-202611-mimir` (analysis of 11 December) | `/home/user/Volla_eOS_mimir_AVB/` |

I've downloaded the official /e/OS fastboot packages and supplied the extracted partitions to the check-scripts.

For each package:
1. `verifica_avb.py` (in `/home/user/FP6_eOS_AVB_verification/`): signatures of every vbmeta, chain partition keys, image hashes, vbmeta digest.
2. `avb_info.py` (same folder): keys, descriptors and build properties.
3. `cerca_chiave_bootloader.py` (in this folder): searches the bootloader images for the `vbmeta` key, as an AVB blob and as an RSA modulus, including inside the LZMA streams of the Qualcomm ABL.

All chains are **intact** (`RISULTATO: tutto coerente`). The scripts print their messages in Italian.

## 3. Per-device details

### 3.1 Shift8 (`otter`)

- **`vbmeta` and `vbmeta_system` key:** `9ba0f20d…5094`, the same /e/OS key as the Fairphone 6.
- **Bootloader:** the package includes Shift's Qualcomm firmware (`abl`, `xbl`, `xbl_config`, `devcfg`, `featenabler`, `keymaster`, `multiimgoem`), signed by SHIFTPHONES. The ABL holds the LinuxLoader compressed with LZMA. Once decompressed, it contains **the full AVB blob of the /e/OS key**, and its build path is Shift's (`/android/shiftphones/sos-6.x/…`). Shift has therefore included the /e/OS key as a trusted key in its own bootloader, like Fairphone on the FP6.
- **Verified hashes:** `boot`, `dtbo`, `vendor_boot`.
- **vbmeta digest:** `8089a6a7938eba0c818b836ca6e453ea2b1dbc9b120ae75c7a0ef3574a0b7541`.
- **Rollback index:** `vbmeta` 0, `vbmeta_system` 1793836800 (2026-11-05).
- **Fingerprint:** declares Shift's stock one, `SHIFT/otter/otter:14/SOS.6.7.20260712/20260712:user/release-keys`.
- **Patches:** `system` 2026-11-01; `vendor` and `boot` 2026-08-05.

### 3.2 Gigaset GS6 / GS6 Pro (`GS6_Venus`)

- **A single key** for `vbmeta`, `boot`, `vbmeta_system` and `vbmeta_vendor`: `c31e6ae2…91d7` (RSA-2048, SHA-1 `353cb7890270f4bea3140ae921dbe50a7b2fc8ef`). It is neither a test key nor a known key.
- **Bootloader:** `lk.img` contains the RSA modulus of this key, so the vbmeta boots in the green state.
- **Verified hashes:** `boot`, `init_boot`, `dtbo`, `vendor_boot`.
- **vbmeta digest:** `9c5661ceb60361175c24645ac479cfb7ff642f52e39b8786d5dc1c6e6d843771`.
- **Rollback index: 0 for every vbmeta**, so there is no protection against older builds.
- **Fingerprint:** declares Gigaset's stock one, **from Android 15**: `Gigaset/GS6_Venus_EEA/GS6_Venus:15/AP3A.240905.015.A2/1780974702:user/release-keys`, although the /e/OS build is based on Android 16.
- **Patches:** `system` 2026-11-01; `vendor` 2026-05-05.

### 3.3 Teracube 2s (`sapphire`)

- **A single key** for `vbmeta`, `boot`, `vbmeta_system` and `vbmeta_vendor`: `bf7cb6d5…b175` (RSA-2048, SHA-1 `bc9e932df0a601bb5503bf1a6478e9b80dfae0f3`). It is neither a test key nor a known key.
- **Bootloader:** `lk.img` contains the RSA modulus of this key.
- **Verified hashes:** `boot`, `dtbo`. `vendor_boot` is not in the package.
- **vbmeta digest:** `ac6f910455e8ffe3bb976ed1a8037d638b0a8669bc894af31169cf9e2e449b38`.
- **Rollback index: 0 for every vbmeta.**
- **Fingerprint:** the build's own, `Teracube/lineage_sapphire/sapphire:16/BP2A.250805.005/eng.root:user/release-keys`.
- **Patches:** `system` 2026-11-01; `vendor` 2026-03-05.

### 3.4 Fairphone 6 and Volla Tablet (previous analyses)

- **Fairphone 6:** /e/OS key `9ba0f20d…5094` for every vbmeta. The value is confirmed by a real attestation: green state, matching `verifiedBootKey` and `verifiedBootHash`. Rollback index 2026-11-05. Declares the stock Fairphone fingerprint. `vendor` patch 2026-10-05.
- **Volla Tablet:** `vbmeta` signed with `testkey_rsa2048`, whose modulus is in `lk`. Unknown chained keys. Rollback index 0. Declares the Volla fingerprint. `vendor` patch 2024-02-05.

## 4. Comparison

| | FP6 | otter | GS6 | sapphire | mimir |
|---|---|---|---|---|---|
| Different keys in the chain | no, a single one | no, a single one | no, a single one | no, a single one | yes, 4 |
| Rollback index | 2026-11-05 | `vbmeta_system` 2026-11-05 | **0** | **0** | **0** |
| Declared fingerprint | stock Fairphone | stock Shift (A14) | stock Gigaset (**A15**) | LineageOS build | Volla |
| `vendor` patch | 2026-10-05 | 2026-08-05 | 2026-05-05 | 2026-03-05 | **2024-02-05** |
| Test key blocklist | no | no | no | no | **yes** |

## 5. Conclusions

1. **Murena's statement about the state is correct:** all the devices sold new with official /e/OS preinstalled should report **green**. On all five, the `vbmeta` key is in the bootloader included in the package.
2. **But the green state doesn't tell a secure key from a test key.** The Volla Tablet is green with `testkey_rsa2048`, whose private key is public: anyone can sign an OS that the bootloader accepts as green. The problem lies in the Volla bootloader, not in /e/OS: it is the same scheme as VollaOS and as iodéOS on the Volla Phone Plinius.
3. **With our current checks:**
   - **Fairphone 6, Shift8, Gigaset GS6, Teracube 2s:** they would pass the io-wallet hardware key attestation fallback (green state, locked bootloader, non-test key), provided the device produces a hardware attestation with a Google root and an attest key. ITW Att Auditor labels them as stock OS, with no warning.
   - **Volla Tablet:** rejected by the io-wallet fallback for the AOSP test key, and flagged with a warning by ITW Att Auditor.
   - In every case Play Integrity shouldn't pass, because /e/OS doesn't have certified Google services.
4. **Weak points worth raising with Murena:**
   - **rollback index 0** on the Gigaset GS6, Teracube 2s and Volla Tablet: an older OS signed with the same key would be accepted;
   - **the same /e/OS key** on the Fairphone 6 and the Shift8: if it were compromised, both would be affected;
   - **declared stock fingerprints** (Fairphone, Shift, Gigaset, Volla) that don't match the real build; on the GS6 the fingerprint is even from Android 15 on an Android 16 build;
   - **outdated vendor firmware**, above all on the Volla Tablet (February 2024).
5. **This analysis says nothing about the yellow devices** in the list (for instance the Pixels): they were out of scope.

## 6. Limitations

- **State observed only for FP6.** For the other four, the green state and `verifiedBootKey` = SHA-256 of the key are inferred from the images. The inference assumes that the installed bootloader is the one in the package and that the devices are locked: this is the case for the devices sold by Murena, but it should be confirmed with real attestation exports.
- **Key in the bootloader:** I verified that the key's modulus or blob is present in the bootloader, not the code that uses it. On MediaTek, moreover, `lk` must be accepted by the preloader through the manufacturer's secure boot chain: I did not verify that.
- **Shift8:** the signing certificates of Shift's firmware carry "General Use Test Key (for testing only)" in the OU field. This is usually the default value of Qualcomm's signing tools and does not by itself indicate a test key, but it would be worth clarifying with Shift.

## 7. Reproduction

```bash
S=/home/user/FP6_eOS_AVB_verification
M=/home/user/Murena_relockable_AVB
for d in $M/images/IMG-* /home/user/Volla_eOS_mimir_AVB/images/IMG-*; do
  python3 -I $S/verifica_avb.py "$d"
  python3 -I $S/avb_info.py "$d"/vbmeta*.img
  python3 -I $M/cerca_chiave_bootloader.py "$d"
done
```

Script `cerca_chiave_bootloader.py`: SHA-256 `1bafd847ebef80a5b4b4425443bc50015de7f4b41e3f96f076719a6039ddfb65`.
