# /e/OS AVB keys: verification on the factory packages of 14 devices

**Analysis date:** 13 December 2026
**Subject:** AVB keys, expected verified boot state, rollback index and patch level of the /e/OS 4.5.1 factory packages (17 November 2026) for the 14 devices with an official build
**Summary:**
- /e/OS uses **three keys of its own**, each shared by several devices, and an **AOSP test key** on three models.
- **The Fairphone 3 and Fairphone 4 are green with the public test key `testkey_rsa4096`:** their bootloaders (the FP3 `aboot`, the FP4 ABL) hold it as a trusted key. On the FP3 the vbmeta also turns the hashtree off.
- Fairphone 5 and 6, SHIFTphone 8, Gigaset GS6, Murena One and Two, and Teracube 2e and 2s are green with an /e/OS key compiled into the bootloader.
- The Pixel packages don't include the key to be loaded as `avb_custom_key`: /e/OS publishes it separately (`pkmd_pixel.bin`), and it is the same `bf7cb6d5…` key as on the MediaTek devices. Once relocked, they are yellow.

---

## 1. Packages and method

- **Packages:** /e/OS 4.5.1 factory packages, listed with URL and SHA-256 in `/home/user/OS_firmware_references/eOS_firmware_download_EN.md` and `eOS_devices_20261213.json`, from the `images.ecloud.global` API.
- **Method:** `avb_firmware_audit.py` (`/home/user/OS_firmware_references/`), run with `--select all`.
  - The SHA-256 of every package was checked against the API value.
  - /e/OS does not publish its AVB keys, so there are no published values to compare with.
- **Results:**
  - `eOS_avb_audit_results_20261213.json`: first run, provided by the user;
  - `eOS_FP3_Pixel_results_20261213.json`: second run on FP3 and Pixels, with the fixed script (section 2.5);
  - `eOS_FP3_aboot_results_20261213.json`: third analysis, FP3 only, with the script that also extracts `aboot`. I ran it myself on `aboot.img`, `boot.img`, `lksecapp.img` and `vbmeta.img`, read from the official package with partial HTTP requests; these are the same files the script extracts from the zip;
  - `eOS_avb_audit_results_merged_20261213.json`: the merged results, with the latest values for FP3 and Pixels.
- **Script fixes after the first run** (section 2.5): the FP3 platform, the Pixel state and the extraction of the `aboot` bootloader. The fixes change neither the keys nor the signatures.

## 2. Results

All signatures are valid and all chained keys match the ones pinned by the top-level vbmeta.

| Device | Codename | Android | AVB key (`verifiedBootKey`) | Expected state | Basis | `system` / `vendor` patch | Rollback index | vbmeta digest (start) |
|---|---|---|---|---|---|---|---|---|
| Fairphone 3/3+ | `FP3` | 15 | **`testkey_rsa4096`** (AOSP) | **green with a test key**, hashtree disabled | key in the `aboot` | — / 2026-04-05 | 0 | cannot be computed |
| Fairphone 4 | `FP4` | 16 | **`testkey_rsa4096`** (AOSP) | **green with a test key** | modulus in the Fairphone `abl` | 2026-11-01 / 2026-08-05 | 0; `vbmeta_system` 2026-11-05 | `46428a660ef5a11a…` |
| Fairphone 5 | `FP5` | 15 | `9ba0f20d…5094` | green | key in the `abl` | 2026-11-01 / 2026-09-05 | 0; `vbmeta_system` 2026-11-05 | `7f95f95dd3e90fb6…` |
| The Fairphone (Gen. 6/Gen. 6+) | `FP6` | 16 | `9ba0f20d…5094` | green | key in the `abl` | 2026-11-01 / 2026-10-05 | 0; chained 2026-11-05 | `8a8eaa3480942a75…` |
| Gigaset GS6 / GS6 PRO | `GS6_Venus` | 16 | `c31e6ae2…91d7` | green | key in the `lk` | 2026-11-01 / 2026-05-05 | **0 everywhere** | `9c5661ceb6036117…` |
| Google Pixel 7 | `panther` | 15 | `bf7cb6d5…b175` | yellow if relocked | Google bootloader | 2026-11-01 / **2025-05-05** | 2026-11-01 | `9e5fd34b3b7afd76…` |
| Google Pixel 8 | `shiba` | 15 | `bf7cb6d5…b175` | yellow if relocked | Google bootloader | 2026-11-01 / 2026-11-01 | 2026-11-01 | `d95c04aee314ec1d…` |
| Google Pixel Tablet | `tangorpro` | 14 | `bf7cb6d5…b175` | yellow if relocked | Google bootloader | 2026-11-01 / **2024-09-05** | 2026-11-01 | `be4055e197f64ceb…` |
| Murena One | `one` | 15 | `bf7cb6d5…b175` | green | key in the `lk` | 2026-11-01 / **2022-06-05** | **0 everywhere** | `564e81396fb37fb2…` |
| Murena Two | `two` | 15 | `bf7cb6d5…b175` | green | key in the `lk` | 2026-11-01 / **2022-06-05** | **0 everywhere** | `dcdc679f90985e6b…` |
| SHIFTphone 8 | `otter` | 14 | `9ba0f20d…5094` | green | key in the `abl` | 2026-11-01 / 2026-08-05 | 0; `vbmeta_system` 2026-11-05 | `8089a6a7938eba0c…` |
| Teracube 2e (2021) | `emerald` | 16 | `bf7cb6d5…b175` | green | key in the `lk` | 2026-11-01 / 2026-03-05 | **0 everywhere** | `81b16798230059e4…` |
| Teracube 2s (2025) | `sapphire` | 16 | `bf7cb6d5…b175` | green | key in the `lk` | 2026-11-01 / 2026-03-05 | **0 everywhere** | `ac6f910455e8ffe3…` |
| Volla Tablet | `mimir` | 14 | **`testkey_rsa2048`** (AOSP) | **green with a test key** | modulus in the `lk` | 2026-11-01 / 2024-02-05 | **0 everywhere** | `52684487fd0e29bc…` |

### 2.1 Keys

| Key (SHA-256, `verifiedBootKey`) | SHA-1 | Type | Devices |
|---|---|---|---|
| `9ba0f20d964e0c638028acdac09a7f4675f12f295861512ef88d9b11a3f45094` | `218ab5fb…` | RSA-4096 | FP5, FP6, SHIFTphone 8 |
| `bf7cb6d5ea5327cba4ad35a5ae709131cfad52b318319c90e07a6e3be4dcb175` | `bc9e932d…` | RSA-2048 | Pixel 7, Pixel 8, Pixel Tablet, Murena One, Murena Two, Teracube 2e, Teracube 2s |
| `c31e6ae2f6860a3f73e0b7451790d1b9d53a6560ba5ae9e258fbed58b39691d7` | `353cb789…` | RSA-2048 | Gigaset GS6 |
| `7728e30f50bfa5cea165f473175a08803f6a8346642b5aa10913e9d9e6defef6` = **`testkey_rsa4096`** | `2597c218…` | RSA-4096 | FP3, FP4 |
| `22de3994532196f61c039e90260d78a93a4c57362c7e789be928036e80b77c8c` = **`testkey_rsa2048`** | `cdbb7717…` | RSA-2048 | Volla Tablet; also the FP4 `vbmeta_system` |

- **A key does not identify the device:** unlike GrapheneOS and CalyxOS, /e/OS uses the same key on several models. For `bf7cb6d5…` it is seven models from four manufacturers. An allowlist would therefore have to pair the key with the attested model.
- **Chains:** almost always one key for the whole chain. The exceptions are:
  - FP4: two test keys, `testkey_rsa4096` and `testkey_rsa2048` for `vbmeta_system`;
  - Volla Tablet: four keys, `testkey_rsa2048` plus the three VollaOS chained keys (see `VollaOS_AVB_analysis`).
- The three /e/OS keys are not shared with GrapheneOS, CalyxOS, iodéOS or VollaOS. `testkey_rsa2048`, on the other hand, is the same key used by VollaOS and by iodéOS on Volla devices.

### 2.2 Fairphone 4: green with `testkey_rsa4096`

- The FP4 top-level vbmeta is signed with `testkey_rsa4096`, the AOSP test key (`external/avb/test/data/testkey_rsa4096.pem`), whose private key is public.
- **The `testkey_rsa4096` modulus is in the `abl.img` shipped with /e/OS 4.5.1**, i.e. the Fairphone ABL bootloader. The script found it in the LZMA-compressed LinuxLoader, where the Qualcomm ABL keeps its trusted OEM keys. The same check found the /e/OS key `9ba0f20d…` in the FP5 and FP6 ABL.
- **This is consistent with the 2022 Fairphone forum thread** (note `AOSP_AVB_test_keys_EN.md`). According to the thread, the vbmeta was signed with `testkey_rsa4096` in the stock Fairphone OS for FP4 too, and /e/OS on FP4 showed no yellow warning. The FP4 bootloader therefore accepts the test key as a production key, and still does with the 2026 firmware.
- **Consequence:** anyone can sign with `testkey_rsa4096` an OS that an FP4 with a locked bootloader boots and attests as green. The verified boot guarantee is void, as on the Volla devices.
- **Limitation:** I checked that the modulus is present in the ABL, not the code that uses it. The final confirmation would be a real attestation from a locked FP4 running /e/OS, which should report a green `verifiedBootState` and `verifiedBootKey` = `7728e30f…`.

### 2.3 Fairphone 3: test key in the bootloader and hashtree disabled

- **Key:** the FP3 also signs its vbmeta with `testkey_rsa4096`.
- **The bootloader is in the package, but the script did not extract it:** the package contains `aboot.img`, 1,686,392 bytes, SHA-256 `80d9a792a2f6cdd56b83cde565324064baff52b4108c929fd511f589e5b07d1d`. It is the Qualcomm LK bootloader for msm8953, with libavb (`platform/msm_shared/avb/libavb/…`) and `avb_custom_key` support. The script only took `lk*`, `abl*`, `xbl*` and `bootloader*`; it now also takes `aboot` and `emmc_appsboot` (section 2.5).
- **`aboot.img` contains the full AVB blob of `testkey_rsa4096`**, the same key that signs the vbmeta: header, modulus and precomputed values, as libavb uses it. The expected state is therefore **green with a test key**, as on the FP4.
- **Flags = 1** (`HASHTREE_DISABLED`): the vbmeta turns off dm-verity on the partitions with a hashtree.
  - **libavb** does not reject this flag on the top-level vbmeta; it only rejects it on chained vbmeta images.
  - **Bootloader:** the `aboot` contains the message "The dm-verity is not started in enforcing mode and may not work properly" and the libavb code for `VERIFICATION_DISABLED`. I found no explicit rejection of the flags with a locked bootloader, but strings alone cannot rule it out.
  - **Consequence:** a locked FP3 running /e/OS would be green, with a test key and no integrity check of `system` at run time.
- **Chain and patch:** the vbmeta delegates directly to `system`, which the script does not extract. This is why the `system` patch level and the vbmeta digest are missing.
- **Platform:** the first run reported "MediaTek" for the FP3, because the script mistook `lksecapp.img` for a MediaTek `lk`. The FP3 is Qualcomm: the script is fixed and the second run reports "Qualcomm" (section 2.5).

### 2.4 Pixels

- **Key:** the same as the MediaTek devices, `bf7cb6d5…`, RSA-2048. Rollback index 2026-11-01.
- **State:** the package contains neither the Google bootloader nor the key to be loaded as `avb_custom_key`. The Google bootloader only treats Google keys as green, so:
  - **with the bootloader unlocked** the state is orange;
  - **to relock it**, the /e/OS install instructions say to download the key from `https://images.ecloud.global/stable/pkmd_pixel.bin` and load it with `fastboot flash avb_custom_key`; the state is then yellow.
- **Official instructions** ("Locking the bootloader" section, read on 14 December 2026), identical for the three models:
  - `https://doc.e.foundation/devices/panther/install/#locking-the-bootloader`
  - `https://doc.e.foundation/devices/shiba/install/#locking-the-bootloader`
  - `https://doc.e.foundation/devices/tangorpro/install/#locking-the-bootloader`

  The procedure is: download `pkmd_pixel.bin`, then `fastboot erase avb_custom_key`, `fastboot flash avb_custom_key pkmd_pixel.bin` and `fastboot flashing lock`. The pages warn that the bootloader can only be relocked with official builds, not with community builds.
- **`pkmd_pixel.bin` (checked on 14 December 2026):**
  - 520 bytes, `Last-Modified` 9 October 2024;
  - RSA-2048 AVB blob, SHA-256 `bf7cb6d5ea5327cba4ad35a5ae709131cfad52b318319c90e07a6e3be4dcb175`, SHA-1 `bc9e932d…`.

  **It matches the vbmeta key of the three Pixels.** It is a single file for all Pixels, because the key is the same on every model: also on the Murena One and Two and the Teracube 2e and 2s, where however it is compiled into the bootloader and the state is green.
- **Script:** `avb_firmware_audit.py` now has a table of `avb_custom_key` keys published outside the package, with this URL. For the /e/OS Pixels the notice says where to download the key, instead of saying to extract it by hand.

  The first run reported "unknown" because the script only recognised a Pixel from an FBPK bootloader in the package. It now also recognises it from the device name: the second run gives `yellow`, with the relocking notice.
- **Pixel Tablet:** the package contains `vbmeta_vendor.img`, but the top-level vbmeta does not delegate to it as a chained partition, unlike the Pixel 7 and 8.
- **`vendor` patch level:**
  - Pixel 7: **2025-05-05**, 18 months behind `system`;
  - Pixel Tablet: **2024-09-05**, 26 months behind, on Android 14 with the Google vendor fingerprint `AP2A.240905.003`;
  - Pixel 8: aligned, 2026-11-01.

### 2.5 Script fixes

- **`lksecapp`, `aboot` and `emmc_appsboot`** are now recognised as Qualcomm partitions. Before, any name starting with `lk` suggested MediaTek.
- **`aboot` and `emmc_appsboot` are extracted** and searched for the key, as `lk` and `abl` are. Before, they were not extracted, and the FP3 appeared to have no bootloader.
- **Pixels with no bootloader in the package:** they are recognised from the device name ("Google Pixel…"). The state is yellow, and a notice explains that without `avb_custom_key` the bootloader stays unlocked.
- **Regression:** on the 12 folders already analysed the results are identical to before.
- **Re-run on FP3 and Pixels** (`--select 1,6-8 --skip-download`, section 7): done by the user. It confirms the keys, signatures and chains of the first run. Only the FP3 platform (Qualcomm) and the Pixel state (`yellow`, with the notice) change.
- **FP3 with `aboot` extraction:** because `aboot` was not in the extracted folder.

### 2.6 Rollback index and patch level

- **`system` patch:** 2026-11-01 everywhere except the FP3, where it cannot be read (section 2.3).
- **Very old `vendor` patches:**
  - Murena One and Two: 2022-06-05, 53 months behind;
  - Volla Tablet: 2024-02-05;
  - Pixel Tablet: 2024-09-05;
  - Pixel 7: 2025-05-05.
- **Rollback index 0 on every vbmeta:** no downgrade protection on the GS6, Murena One and Two, Teracube 2e and 2s, Volla Tablet and FP3.
- **Fairphone 4, 5 and 6 and SHIFTphone 8:** the top-level vbmeta has rollback 0. The chained partitions have 2026-11-05, four days after the `system` patch level.
- **Pixels:** 2026-11-01 on the whole chain.

### 2.7 Build properties

- **`system` fingerprint:** LineageOS style, `…/lineage_<codename>/<codename>:<android>/<build ID>/eng.root:user/release-keys`. The exceptions are the devices where the fingerprint read is the manufacturer's vendor one:
  - FP6: `FP6.QREL.16.115.0`;
  - GS6: Android 15, `AP3A.240905.015.A2`;
  - SHIFTphone 8: `SOS.6.7.20260712`;
  - Pixel Tablet: `AP2A.240905.003`;
  - Volla Tablet: `AP2A.240905.003`.
- **All `release-keys`.** `eng.root` is the LineageOS local build number; it does not mean an `eng` build.
- **Bootloaders with test certificate strings:**
  - SHIFTphone 8 (`abl`, `xbl`, `xbl_config`) and FP3 (`aboot`, `lksecapp`): "General Use Test Key (for testing only)";
  - FP3: also "QPSA F4 TEST CA" (`aboot`) and "Generated Test Root CA" (`lksecapp`).

  These are the Qualcomm signing tool defaults, already seen in earlier analyses. They are not AVB keys.

## 3. Comparison on the Fairphone 6 and the other Fairphones

| Device | Fairphone OS | /e/OS 4.5.1 | iodéOS | CalyxOS 8.0.6.20 |
|---|---|---|---|---|
| FP6 | `c8677eb0…` green | `9ba0f20d…` **green** (key in the ABL) | `e66cd00d…` yellow | `ffdbda58…` yellow |
| FP5 | not analysed | `9ba0f20d…` **green** (key in the ABL) | not analysed | `ac125959…` yellow |
| FP4 | `testkey_rsa4096` according to the forum (2022) | **`testkey_rsa4096` green** (modulus in the ABL) | not analysed | `be58b051…` yellow |
| FP3 | not analysed | **`testkey_rsa4096` green** (key in the `aboot`), hashtree disabled | not analysed | not supported |

## 4. Conclusions

1. **/e/OS is green on 11 of the 14 devices**, thanks to keys compiled into the bootloader by the manufacturers: Fairphone, SHIFT, Gigaset, Murena, Teracube and Volla. The three Pixels are yellow if relocked.
2. **On three of them the trusted key is an AOSP test key:**
   - FP3 green with `testkey_rsa4096`, with the hashtree also disabled;
   - FP4 green with `testkey_rsa4096`;
   - Volla Tablet green with `testkey_rsa2048`.

   On these devices the green state gives no guarantee at all.
3. **The FP3 and FP4 problem lies with the Fairphone bootloaders, not with /e/OS:** `aboot` and ABL should accept as green any OS signed with `testkey_rsa4096`, including the stock Fairphone OS if it is still signed that way. On the FP3, turning the hashtree off is still an /e/OS choice.
4. **In our checks:**
   - **io-wallet:** the hardware key attestation fallback rejects FP3, FP4 and the Volla Tablet, because `testkey_rsa4096` and `testkey_rsa2048` are in the blocklist, which also applies to the green state. In the checks diagram, the green branch "Fairphone with /e/OS" therefore only covers **FP5 and FP6** (key `9ba0f20d…`).
   - **Shared keys:** `9ba0f20d…` covers three models and `bf7cb6d5…` seven. Any /e/OS allowlist would have to tie the key to the models. For example, `bf7cb6d5…` is always yellow on a Pixel, while it is green on Murena and Teracube devices.
   - **ITW Att Auditor:** AOSP test key warning on FP3, FP4 and the Volla Tablet.
5. **To ask Fairphone:** why the FP3 and FP4 bootloaders still accept `testkey_rsa4096` as a trusted key, and whether a fix is planned.
6. **To ask /e/OS:** why the FP3 vbmeta has the hashtree disabled.

## 5. Limitations

- The bootloader keys were searched for as the byte sequence of the RSA modulus. I did not check the code that uses them, nor that the bootloader is the one actually running on the device.
- The states are inferred from the packages, except for the FP6 (real attestation already seen). Real attestations are needed for FP3, FP4, FP5 and the Pixels. On the FP3 it would also be worth checking how the locked bootloader handles the disabled hashtree.
- `system`, `vendor` and `product` were not extracted: the hashtrees were not recomputed, and the FP3 chain remains incomplete.

## 6. Reproduction

```bash
python3 -I /home/user/OS_firmware_references/avb_firmware_audit.py \
  /home/user/OS_firmware_references/eOS_devices_20261213.json --select all \
  --workdir eOS_avb_audit --out eOS_avb_audit/eOS_avb_audit_results.json
```

## 7. Re-run for FP3 and Pixels (already extracted folders)

```bash
python3 -I /home/user/OS_firmware_references/avb_firmware_audit.py \
  /home/user/OS_firmware_references/eOS_devices_20261213.json --select 1,6-8 --skip-download \
  --workdir eOS_avb_audit --out eOS_avb_audit/eOS_FP3_Pixel_results.json
```

For the FP3 with `aboot` extraction the package has to be downloaded again (no `--skip-download`):

```bash
python3 -I /home/user/OS_firmware_references/avb_firmware_audit.py \
  /home/user/OS_firmware_references/eOS_devices_20261213.json --select 1 \
  --workdir eOS_avb_audit --out eOS_avb_audit/eOS_FP3_aboot_results.json
```
