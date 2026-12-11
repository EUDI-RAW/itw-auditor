# iodéOS AVB keys: Fairphone 6, Shift8, Pixel 9a, Volla Phone Plinius

**Analysis date:** 11 December 2026
**Subject:** AVB keys of the latest official iodéOS fastboot packages for four devices
**Outcome in short:**
- **Fairphone 6, Shift8, Pixel 9a:** iodé uses **a different key for each device**, and ships it in the package as `avb_custom_key-<codename>.bin`, to be loaded into the bootloader. None of these keys is a public test key, and none matches a key we already know. The locked OS should report the **yellow** state (custom key).
- **Volla Phone Plinius:** the `vbmeta` is signed with the **public AOSP test key `testkey_rsa2048`**, the same as VollaOS, and the `lk` bootloader contains it as a trusted key. The device should report **green** with a test key (section 10).

---

## 1. Analysed packages

The packages come from iodé's official list of fastboot packages (`https://gitlab.iode.tech/ota/ota`). I've downloaded them, extracted the partitions and supplied them in three zips to the analysis scripts.

| Device | Codename | Build | SHA-256 of the supplied zip |
|---|---|---|---|
| Fairphone (Gen. 6) | `FP6` | iodéOS 7.11, 20261205 | `fe285e0f0bc455c85f7d5a61b82bf8b3de5f073e5a56643a2ce0be39cc4ac20d` |
| Shift8 | `otter` | iodéOS 8.0, 20261204 | `39f013e3d7ff9b6a5129bf5869370ffa59e2d98b5579234bc5285a533796f36c` |
| Google Pixel 9a | `tegu` | iodéOS 8.0, 20261204 | `8db045e41761627b06fbf9eb04a7958744ae767016afc12011c5a7c8257df4da` |
| Volla Phone Plinius | `ansuz` | iodéOS 7.11, 20261204 | `21bf4f942010770f7de51ed2cc72f3c3de6180ff0628a6c8a2e41120ac3df084` |

Zip contents:
- **FP6:** `vbmeta`, `vbmeta_system`, `boot`, `init_boot`, `recovery`, `vendor_boot`, `keymaster`, `avb_custom_key-FP6.bin`;
- **otter:** `vbmeta`, `vbmeta_system`, `boot`, `vendor_boot`, `keymaster`, `avb_custom_key-otter.bin`;
- **tegu:** `vbmeta`, `vbmeta_system`, `vbmeta_vendor`, `boot`, `init_boot`, `vendor_boot`, `bootloader-tegu-tegu-17.0-15819938.img`, `avb_custom_key-tegu.bin`.

- **ansuz:** `vbmeta`, `vbmeta_system`, `vbmeta_vendor`, `boot`, `init_boot`, `vendor_boot`, `lk`, `preloader`, `tee`. **No `avb_custom_key` file.**

iodé sells the Volla Phone Plinius with iodéOS preinstalled, and it is not among the devices on which users can install the free packages themselves, but its fastboot package is in the same list. Sections 3-7 cover FP6, otter and tegu; the Volla is covered in section 10.

## 2. Method

I used the same scripts as for /e/OS and the stock Fairphone 6 build (`/home/user/FP6_eOS_AVB_verification/`):
- `verifica_avb.py`: signatures of every vbmeta, chain partition keys, hashes of the images with a footer, vbmeta digest;
- `avb_info.py`: descriptors, build properties and key fingerprints.

I also checked the hashes of the images protected directly by the top-level vbmeta (`vendor_boot`, and `boot` for otter) against their descriptors.

## 3. Keys

### 3.1 Main key (the one attested as `verifiedBootKey`)

| Device | SHA-256 of the `vbmeta` key | SHA-1 (`avbtool info_image`) | = `avb_custom_key-*.bin` |
|---|---|---|:---:|
| FP6 | `e66cd00d637be4ce39a1f0e52b05e36bcc889bf81da059b79a3ae3c7950f3713` | `add1d13a520a2c1e5a19d3fece2168aa18977627` | ✅ |
| otter | `14f54fd21859936cc8b8eeb6bf64a34114daaaf93e1be94c02eb744c1f60e95b` | `5c4c9eeb093b1656fbdac2b1f9d7f5bd25a38272` | ✅ |
| tegu | `33b29752910008d03c544e8af36c13868b40aac1e9168bb52d8069a2caedb53d` | `082708e29981d34218722e93ff8a3432f9f355e2` | ✅ |

- All keys are RSA-4096 (`SHA256_RSA4096`, 1,032-byte blob).
- Each package's `avb_custom_key-<codename>.bin` file is **byte for byte** the public key that signs that model's `vbmeta`. It is the file loaded into the bootloader with `fastboot flash avb_custom_key` before relocking it.
- The SHA-256 of that file is the value the device should attest as `verifiedBootKey`. This is the case on Pixels; on the Qualcomm bootloaders of Fairphone and Shift it is very likely, but a real sample is needed to confirm it.

### 3.2 Secondary key (not attested)

Like Fairphone in its stock build, iodé signs the system vbmeta images with a **second key**, different for each device:

| Device | Partitions | SHA-256 of the key |
|---|---|---|
| FP6 | `vbmeta_system` | `9fb5a4e995ce776105e6db4aceca198e1039959e2da78a22c2ae17047fc0f935` |
| otter | `vbmeta_system` | `57973fd96afd6af473e436a1bb5c0ff60965d8abf3ee012873784d7b1fb014cf` |
| tegu | `vbmeta_system`, `vbmeta_vendor` | `c30e05f3f87727ee50a1b9dad463faa67e4a860bb6aa52da8d13dbfe58f2685b` |

This key is pinned in the chain descriptor of the top-level `vbmeta` and does not appear in the attestation.

### 3.3 Comparison with known keys

None of the six keys appears in:
- the 25 fingerprints of the AVB test key blocklists (AOSP, GSI and manufacturers), in io-wallet and ITW Att Auditor;
- the keys we already know: the GrapheneOS allowlist (25), CalyxOS (20 devices, FP6 included: `ffdbda58…2744`), /e/OS FP6 (`9ba0f20d…5094`), stock Fairphone OS FP6 (`c8677eb0…8177`), Volla.

## 4. Chain verification

`verifica_avb.py` reports **RISULTATO: tutto coerente** (all consistent) for all three packages.

| | FP6 | otter | tegu |
|---|---|---|---|
| `vbmeta` signature | ✅ | ✅ | ✅ |
| Chain partitions (rollback index location) | `boot` (3), `init_boot` (4), `recovery` (1), `vbmeta_system` (2) | `vbmeta_system` (2) | `boot` (2), `init_boot` (4), `vbmeta_system` (1), `vbmeta_vendor` (3) |
| Chain partition signatures and keys | ✅ | ✅ | ✅ |
| Hashes of the supplied images | `boot`, `init_boot`, `recovery`, `vendor_boot` ✅ | `boot`, `vendor_boot` ✅ | `boot`, `init_boot`, `vendor_boot` ✅ |
| Rollback index | 1788566400 (2026-09-05) | 1796428800 (2026-12-05) | 1793491200 (2026-11-01) |
| vbmeta digest (expected `verifiedBootHash`) | `174cc89928ae59681e331a36278186b7ecc3a5f9178fcb34a05de555821786ae` | `f2ccb074a7e50cd9f14e54956b748e8b1c7e6558af42de5192baff57a20263ca` | `01ebc705d51b867492471cb18f1fbc888b361a00be852da215466ba28b36bab7` |
| Signing tool | `avbtool 1.3.0` | `avbtool 1.4.0` | `avbtool 1.4.0` |

I did not recompute `dtbo`, `pvmfw`, `vendor_kernel_boot` or the hashtree partitions (`system`, `vendor` and so on), because they were not in the supplied packages. Their hashes are still covered by the vbmeta signatures.

## 5. Build properties

| | FP6 | otter | tegu |
|---|---|---|---|
| Fingerprint | `Fairphone/lineage_FP6/FP6:16/BP4A.251205.006/eng.androi:user/release-keys` | `SHIFT/lineage_otter/otter:17/CP2A.260605.016/eng.androi:user/release-keys` | `google/lineage_tegu/tegu:17/CP2A.260605.016/eng.androi:user/release-keys` (for `system`: `google/generic_system_google/generic:17/…`) |
| Android | 16 | 17 | 17 |
| `system` security patch | 2026-11-01 | 2026-11-01 | 2026-11-01 |
| `vendor` security patch | 2026-09-05 | 2026-12-05 | 2026-10-05 |
| `boot` security patch | 2026-09-05 | 2026-12-05 | — |

- **They are LineageOS-based builds** (product `lineage_<codename>`).
- **Unlike /e/OS on the Fairphone 6, iodé does not declare the stock build fingerprint.** /e/OS 4.5.1 uses `Fairphone/FP6/FP6:16/FP6.QREL.16.115.0/WS1R:user/release-keys`.

## 6. Other images in the packages

- **`keymaster.img` (FP6 and otter):** it is Qualcomm's KeyMint/Keymaster trusted app running in the TEE (aarch64 ELF). The strings of its signing certificates name the manufacturers (`Fairphone BV1`, `SHIFTPHONES1`). It is therefore manufacturer firmware that iodé includes in the package, presumably to keep its version aligned with the OS. It is not an iodé modification: attestations are still produced by the manufacturer's TEE.
- **`bootloader-tegu-tegu-17.0-15819938.img` (tegu):** it is Google's official Pixel 9a bootloader, in `FBPK` format, in the version required by the Android 17-based build. It is signed by Google and cannot be modified by iodé.

## 7. Conclusions

1. **One AVB key per device, supplied as `avb_custom_key`.** Once relocked, the device should attest as `verifiedBootKey` the SHA-256 of its model's key (section 3.1).
2. **Expected state: yellow (SelfSigned) on all three models.** The device boots an OS signed with a key loaded by the user, not with the manufacturer's key. This is the main difference from /e/OS on the Fairphone 6, which is green thanks to the agreement with Fairphone.
3. **No test keys.** The io-wallet and ITW Att Auditor blocklists neither block nor flag these devices.
4. **With our current checks**, a locked iodéOS device in the yellow state **would be rejected**, because its keys are not in a verified m2m allowlist, and today only the GrapheneOS one exists. A list signed by iodé would be needed: this is the request in the follow-up message.
5. **FP6, rollback index:** the iodéOS 7.11 build has rollback index 2026-09-05, lower than those of the stock FP6.QREL.16.115.0 build (2026-10-05) and of /e/OS 4.5.1 (2026-11-05). If the device has already booted locked with one of those builds, after relocking the bootloader might reject the iodé build until a newer version is released. The exact behaviour of the Fairphone bootloader has not been verified.

## 8. Limitations

- **Package origin:** I've supplied the partitions as extracted from the official packages.
- **Attested values:** the yellow state and `verifiedBootKey` = SHA-256 of `avb_custom_key` are expected, not observed. Confirming them needs a Local attestation or Key Attestation export from a locked iodéOS device, for each model.
- **Published keys:** iodé does not publish its key fingerprints. The comparison only shows which keys sign the analysed packages.

## 9. Reproduction

The images are extracted in `/home/user/iodeOS_AVB_analysis/images/<package>/`. Both scripts print their messages in Italian.

```bash
S=/home/user/FP6_eOS_AVB_verification
for d in /home/user/iodeOS_AVB_analysis/images/iode-*; do
  python3 -I $S/verifica_avb.py "$d"
  python3 -I $S/avb_info.py "$d"/vbmeta*.img
  ls "$d"/avb_custom_key-*.bin >/dev/null 2>&1 && sha256sum "$d"/avb_custom_key-*.bin
done
```

## 10. Volla Phone Plinius (`ansuz`)

A MediaTek device. `verifica_avb.py` reports **RISULTATO: tutto coerente** (all consistent): signatures are valid, chained keys match, and the hashes of `boot`, `init_boot` and `vendor_boot` match.

### 10.1 Keys

| Role | Partitions | SHA-256 of the key | Notes |
|---|---|---|---|
| **Main** (expected `verifiedBootKey`) | `vbmeta` | `22de3994532196f61c039e90260d78a93a4c57362c7e789be928036e80b77c8c` | **AOSP `testkey_rsa2048`** (`external/avb/test/data/testkey_rsa2048.pem`), RSA-2048, SHA-1 `cdbb77177f731920bbe0a0f94f84d9038ae0617d`: its private key is public |
| Chain | `boot` | `0f6bdad7e8e418f9070d2319fa91985b467162cca834e0d974a58e4b0fcea461` | unknown |
| Chain | `vbmeta_system`, `vbmeta_vendor` | `59209ef42e61e84d1d6628d6f8e29c9add3a428e6d45c1a2089f2eff7d30b1d0` | unknown |

| | Value |
|---|---|
| vbmeta digest (expected `verifiedBootHash`) | `7d07c2e7eda72e0b16337ad5dddb99560c40858dace69cd4990ac1669b0286ab` |
| Rollback index | `boot` 0; `vbmeta_system` and `vbmeta_vendor` 1793491200 (2026-11-01) |
| Fingerprint | `volla/lineage_ansuz/ansuz:16/BP4A.251205.006/eng.androi:user/release-keys` |
| Security patch | `system` 2026-11-01, `vendor` **2025-05-05**, `init_boot` **2024-04-05** |

### 10.2 Why there is no `avb_custom_key`

On MediaTek devices the trusted AVB key is compiled into the `lk` bootloader, instead of being loaded into a partition as on Pixels and on the Qualcomm devices of Fairphone and Shift.

- **The `lk.img` file of the package contains the RSA modulus of `testkey_rsa2048`.** The bootloader therefore treats the test key as a trusted key and boots this build in the **green** state.
- The strings of `lk.img` confirm it: `androidboot.verifiedbootstate=green` and the MediaTek bootloader unlock prompt.
- It is the same scheme as VollaOS: in the Volla registry, 44 builds out of 45 are signed with `testkey_rsa2048` and are green (note `AVB_test_keys/AOSP_AVB_test_keys_EN.md`).
- `tee.img` is MediaTek's ARM Trusted Firmware (`atf`) and `preloader.img` is the first boot stage (`UFS_BOOT`). They do not contain the AVB key.
- The images don't tell whether `lk` is Volla's original one or a rebuilt version. Its strings don't mention iodé.

### 10.3 Consequences

1. **The Volla running iodéOS should attest the green state with `verifiedBootKey` = `22de3994…77c8c`**, i.e. a public test key.
2. **The verified boot guarantee is void.** Anyone can sign with that key a `vbmeta` that the bootloader accepts in the green state, even with a locked bootloader. It is the same problem as Volla devices running VollaOS.
3. **Our checks handle it as follows:**
   - **io-wallet:** the hardware key attestation fallback **rejects** it, because the key is in the AOSP blocklist and the fallback applies it to the green state too. The standard flow relies on Play Integrity: a device running iodéOS doesn't have certified Google services, so the verdict shouldn't pass.
   - **ITW Att Auditor:** reports an AOSP test key warning.
4. **Outdated firmware:** the `vendor` patch is from May 2025 and the `init_boot` one from April 2024.
5. **Worth raising with iodé**, together with the m2m list request: this model should be signed with its own key, like FP6, otter and tegu.
