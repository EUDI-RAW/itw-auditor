# iodéOS AVB keys: verification on the fastboot packages of 27 devices

**Analysis date:** 14 December 2026
**Subject:** AVB keys, expected verified boot state, rollback index and patch level of the latest iodéOS fastboot packages for the 27 devices of the download note (relockable bootloader, Android ≥ 12)
**Summary:**
- **25 of the 27 devices are yellow:** iodé signs the vbmeta with its own RSA-4096 key and ships it in the package as `avb_custom_key-<codename>.bin`.
- **The keys are not one per device but one per hardware family:** the Pixel 6, 7, 8 and 9 share the key within each generation (3, 3, 3 and 4 models). The other 13 models each have their own key.
- **Two devices are green with an AOSP test key:**
  - **Fairphone 3:** `testkey_rsa4096` in the `aboot` bootloader, with the hashtree disabled, exactly as with /e/OS. The `aboot` is byte-for-byte identical to the /e/OS one;
  - **Volla Phone Plinius:** `testkey_rsa2048` in the `lk`, already seen.
- The four models already analysed by hand (FP6, otter, tegu, ansuz) give the same values as the note `iodeOS_AVB_keys_EN.md`.

---

## 1. Packages and method

- **Packages:** official iodéOS fastboot packages, listed in `/home/user/OS_firmware_references/iodeOS_firmware_download_EN.md` and `iodeOS_devices_20261213.json`, with `gitlab.iode.tech` URLs and SHA-256 taken from the Git LFS oid. The versions are:
  - 8.0 (Android 17) for 21 devices;
  - 7.11 (Android 16) for FP6 and ansuz;
  - 6.21 (Android 15) for FP3, Pixel 3 and SHIFT6mq.
- **Method:** `avb_firmware_audit.py` (`/home/user/OS_firmware_references/`, the version with `aboot` extraction), run with `--select all`.
  - The SHA-256 of every package was checked.
  - The `avb` field exists only for `ansuz`, and it matches.
- **Preliminary check:** before the run I read, with partial HTTP requests, the file list of four packages (FP3, Pixel 3, moto g32, SHIFT6mq), to make sure the script would extract their bootloaders and keys.
- **FP3:** I read the `aboot.img` of the iodéOS package with partial HTTP requests and compared it with the /e/OS one (section 2.3).
- **Results:** `iodeOS_avb_audit_results_20261213.json`.

## 2. Results

All signatures are valid. All chained keys match the ones pinned by the top-level vbmeta. On every yellow model the `avb_custom_key-<codename>.bin` file equals the vbmeta key.

| Device | Codename | iodéOS (Android) | AVB key (`verifiedBootKey`) | Expected state | Basis | `system` / `vendor` patch | Rollback index | Keys in the chain | vbmeta digest (start) |
|---|---|---|---|---|---|---|---|:---:|---|
| Fairphone 3 | `FP3` | 6.21 (15) | **`testkey_rsa4096`** (AOSP) | **green with a test key**, hashtree disabled | key in the `aboot` | — / 2026-04-05 | 0 | 1 | cannot be computed |
| Fairphone 4 | `FP4` | 8.0 (17) | `833fa695…92a5` | yellow | `avb_custom_key` | 2026-11-01 / 2026-10-05 | 0; 2026-10-05 | 2 | `7862863e80c0b0db…` |
| Fairphone 5 | `FP5` | 8.0 (17) | `4f41ac66…7d7c` | yellow | `avb_custom_key` | 2026-11-01 / 2026-11-05 | 0; 2026-11-05 | 2 | `31e8fef3b1569401…` |
| Fairphone 6 | `FP6` | 7.11 (16) | `e66cd00d…3713` | yellow | `avb_custom_key` | 2026-11-01 / 2026-09-05 | 0; 1; 2026-09-05 | 2 | `174cc89928ae5968…` |
| Google Pixel 3 | `blueline` | 6.21 (15) | `385e42ec…1430` | yellow | `avb_custom_key` | 2026-11-01 / **2021-10-05** | 2026-11-01 | 1 | `f5613bf5e0969c1e…` |
| Google Pixel 4 | `flame` | 8.0 (17) | `0ad3a51f…4e31` | yellow | `avb_custom_key` | 2026-11-01 / **2022-10-05** | 2026-11-01 | 2 | `114120fe7552cf55…` |
| Google Pixel 4a | `sunfish` | 8.0 (17) | `7e1085c7…cea7` | yellow | `avb_custom_key` | 2026-11-01 / **2023-09-05** | 2026-11-01 | 2 | `40a63bb08f7cc24b…` |
| Google Pixel 5 | `redfin` | 8.0 (17) | `b7ae0c44…b870` | yellow | `avb_custom_key` | 2026-11-01 / **2023-11-05** | 2026-11-01 | 2 | `d9554731cfd80ce7…` |
| Google Pixel 6 | `oriole` | 8.0 (17) | `84458722…517a` | yellow | `avb_custom_key` | 2026-11-01 / 2026-10-05 | 2026-11-01 | 2 | `445c9e9a1f6e0f12…` |
| Google Pixel 6 Pro | `raven` | 8.0 (17) | `84458722…517a` | yellow | `avb_custom_key` | 2026-11-01 / 2026-10-05 | 2026-11-01 | 2 | `7b30813f3d618438…` |
| Google Pixel 6a | `bluejay` | 8.0 (17) | `84458722…517a` | yellow | `avb_custom_key` | 2026-11-01 / 2026-10-05 | 2026-11-01 | 2 | `a16a9b3de349b766…` |
| Google Pixel 7 | `panther` | 8.0 (17) | `05f85879…3a3c` | yellow | `avb_custom_key` | 2026-11-01 / 2026-10-05 | 2026-11-01 | 2 | `92d5d4ffcd5d45a1…` |
| Google Pixel 7 Pro | `cheetah` | 8.0 (17) | `05f85879…3a3c` | yellow | `avb_custom_key` | 2026-11-01 / 2026-10-05 | 2026-11-01 | 2 | `210ecf57c21356c0…` |
| Google Pixel 7a | `lynx` | 8.0 (17) | `05f85879…3a3c` | yellow | `avb_custom_key` | 2026-11-01 / 2026-10-05 | 2026-11-01 | 2 | `40630dbfed9b06f4…` |
| Google Pixel 8 | `shiba` | 8.0 (17) | `c7bc39d3…4018` | yellow | `avb_custom_key` | 2026-11-01 / 2026-10-05 | 2026-11-01 | 3 | `3f68c350b99e3623…` |
| Google Pixel 8 Pro | `husky` | 8.0 (17) | `c7bc39d3…4018` | yellow | `avb_custom_key` | 2026-11-01 / 2026-10-05 | 2026-11-01 | 3 | `8f042b5e22b90fd0…` |
| Google Pixel 8a | `akita` | 8.0 (17) | `c7bc39d3…4018` | yellow | `avb_custom_key` | 2026-11-01 / 2026-10-05 | 2026-11-01 | 3 | `a860fd62c43bf2ca…` |
| Google Pixel 9 | `tokay` | 8.0 (17) | `33b29752…b53d` | yellow | `avb_custom_key` | 2026-11-01 / 2026-10-05 | 2026-11-01 | 2 | `81fdad735f923285…` |
| Google Pixel 9 Pro | `caiman` | 8.0 (17) | `33b29752…b53d` | yellow | `avb_custom_key` | 2026-11-01 / 2026-10-05 | 2026-11-01 | 2 | `31345dfc521af0bc…` |
| Google Pixel 9 Pro XL | `komodo` | 8.0 (17) | `33b29752…b53d` | yellow | `avb_custom_key` | 2026-11-01 / 2026-10-05 | 2026-11-01 | 2 | `cb359c044229f614…` |
| Google Pixel 9a | `tegu` | 8.0 (17) | `33b29752…b53d` | yellow | `avb_custom_key` | 2026-11-01 / 2026-10-05 | 2026-11-01 | 2 | `01ebc705d51b8674…` |
| Motorola moto g32 | `devon` | 8.0 (17) | `c4f18977…bab2` | yellow | `avb_custom_key` | 2026-11-01 / 2025-08-01 | 29 | 2 | `310c0c107ae5e8e2…` |
| Motorola moto g42 | `hawao` | 8.0 (17) | `0eb86a41…843f` | yellow | `avb_custom_key` | 2026-11-01 / 2025-06-01 | 25 | 2 | `9a99c3f815545498…` |
| Motorola moto g52 | `rhode` | 8.0 (17) | `6817191d…c856` | yellow | `avb_custom_key` | 2026-11-01 / 2025-03-01 | 24 | 2 | `e5dd1637ea99a46b…` |
| SHIFT6mq | `axolotl` | 6.21 (15) | `ec37f5ec…510d` | yellow | `avb_custom_key` | 2026-11-01 / 2024-07-05 | 0; 2026-11-01 | 2 | `eb0c1f14a624be8e…` |
| SHIFT8 | `otter` | 8.0 (17) | `14f54fd2…e95b` | yellow | `avb_custom_key` | 2026-11-01 / 2026-12-05 | 0; 2026-12-05 | 2 | `f2ccb074a7e50cd9…` |
| Volla Phone Plinius | `ansuz` | 7.11 (16) | **`testkey_rsa2048`** (AOSP) | **green with a test key** | key in the `lk` | 2026-11-01 / 2025-05-05 | 0; 2026-11-01 | 3 | `7d07c2e7eda72e0b…` |

### 2.1 Top-level keys

| Key (SHA-256, `verifiedBootKey`) | SHA-1 | Type | Devices |
|---|---|---|---|
| `833fa6950038e15213fea1a4acb356d963f88aa148b9f1860a68c1a1272992a5` | `001dbf8f…` | RSA-4096 | FP4 |
| `4f41ac660ff96d722adfda083750da32bbd4dbbbb96eb6904cbd094be7577d7c` | `ba869ade…` | RSA-4096 | FP5 |
| `e66cd00d637be4ce39a1f0e52b05e36bcc889bf81da059b79a3ae3c7950f3713` | `add1d13a…` | RSA-4096 | FP6 |
| `385e42ecf1bbe42b63d2f4a6424d17622d35392e6d760f7af663bf4885561430` | `0e9e3664…` | RSA-4096 | Pixel 3 |
| `0ad3a51fcc54cff6b660e5898d5ee9008d3f51aa0311a68872413c8689484e31` | `f30185c5…` | RSA-4096 | Pixel 4 |
| `7e1085c7580d916a44e213c647381e79f6c8bdc844901c9aac9f1f4975a0cea7` | `4be11348…` | RSA-4096 | Pixel 4a |
| `b7ae0c44374f4e794edd18d4a18782eb5dac386ede71feb43cc1f721e650b870` | `10a24c6b…` | RSA-4096 | Pixel 5 |
| `84458722b6e381871deb3b1fc303e7f2b477c95c1e77db651d8025ad3d4c517a` | `54defdd9…` | RSA-4096 | **Pixel 6, 6 Pro, 6a** |
| `05f85879b594d19e05729e5e64987a13630fe52bf5bd70dae123787482093a3c` | `1db1e076…` | RSA-4096 | **Pixel 7, 7 Pro, 7a** |
| `c7bc39d31150927d919145a8a9d153300be75253061afb0cd03e0644ce504018` | `cfc5431a…` | RSA-4096 | **Pixel 8, 8 Pro, 8a** |
| `33b29752910008d03c544e8af36c13868b40aac1e9168bb52d8069a2caedb53d` | `082708e2…` | RSA-4096 | **Pixel 9, 9 Pro, 9 Pro XL, 9a** |
| `c4f18977a18bb05e917135c520e67ae1205194818e458d64bb0328c402a0bab2` | `a6aa692a…` | RSA-4096 | moto g32 |
| `0eb86a41fc84f6baad5797387748eb89e6876b22cd1ec8670e6aa625104e843f` | `10f56a7f…` | RSA-4096 | moto g42 |
| `6817191dd338e7a113e8f19c09c5729d61d4ff61c416690ed1922a899f8bc856` | `09423f77…` | RSA-4096 | moto g52 |
| `ec37f5ec8403281727de64b0f01bdf62c2214b5de598fcaa2ac125cf3fed510d` | `8fdfa16a…` | RSA-4096 | SHIFT6mq |
| `14f54fd21859936cc8b8eeb6bf64a34114daaaf93e1be94c02eb744c1f60e95b` | `5c4c9eeb…` | RSA-4096 | SHIFT8 |
| `7728e30f50bfa5cea165f473175a08803f6a8346642b5aa10913e9d9e6defef6` = **`testkey_rsa4096`** | `2597c218…` | RSA-4096 | FP3 |
| `22de3994532196f61c039e90260d78a93a4c57362c7e789be928036e80b77c8c` = **`testkey_rsa2048`** | `cdbb7717…` | RSA-2048 | Volla Phone Plinius |

- **16 keys of its own, plus two test keys.** From the Pixel 6 onwards the key is per generation, i.e. per Tensor SoC and shared device tree:
  - gs101: Pixel 6;
  - gs201: Pixel 7;
  - zuma: Pixel 8;
  - zumapro: Pixel 9.

  The other models each have their own key.
- **Correction to the four-device note:** there I wrote "a different key for each device". That was true for FP6, otter and tegu taken one by one, but the Pixel 9a key is shared with the Pixel 9, 9 Pro and 9 Pro XL.
- **Consequence for an allowlist:** as with /e/OS, the key alone does not identify the model within a Pixel generation. It has to be paired with the attested model, if the model matters.
- **No key shared with GrapheneOS, CalyxOS, /e/OS or VollaOS**, except the two test keys, which /e/OS uses on the same devices (FP3 and the Volla devices).

### 2.2 Chained keys

Each model uses a second, non-attested key for `vbmeta_system` (and `vbmeta_vendor` where present). These also follow the families:
- Pixel 6: `81be8356…`, for `vbmeta_system` and `vbmeta_vendor`;
- Pixel 9: `c30e05f3…`;
- **Pixel 7 and 8 share the `vbmeta_vendor` key** (`5cac3483…`). The Pixel 8 models then have a third key for `vbmeta_system` (`7be25d09…`), which is why their chain has three keys.
- The Pixel 3 has no chained partitions: a single vbmeta.

The chained keys are not part of the attestation.

### 2.3 Fairphone 3: the same case as /e/OS

- **Key and chain:** the vbmeta is signed with `testkey_rsa4096`, has **flags = 1** (`HASHTREE_DISABLED`) and delegates directly to `system`. The package has no `avb_custom_key`.
- **Bootloader:** the `aboot.img` of the iodéOS package has SHA-256 `80d9a792a2f6cdd56b83cde565324064baff52b4108c929fd511f589e5b07d1d`. **It is identical to the /e/OS 4.5.1 one**, so it is the Fairphone bootloader, and it contains the `testkey_rsa4096` AVB blob.
- **Expected state:** green with a test key, with the hashtree disabled.
- **A common cause:** the test key and the disabled hashtree appear identically in /e/OS and iodéOS, both based on LineageOS for the FP3. They therefore most likely come from the shared device configuration rather than from choices of the two OSes. The same was true in 2022, according to the Fairphone forum thread.
- **The FP4 with iodéOS is yellow instead,** with its own key `833fa695…`. The FP4 bootloader accepts `testkey_rsa4096` (/e/OS note), but iodé does not use it.

### 2.4 Patch level and rollback index

- **`system` patch:** 2026-11-01 everywhere except the FP3, where it cannot be read because it sits in the `system` vbmeta.
- **Very old `vendor` patches on Pixels out of Google support:**
  - Pixel 3: 2021-10-05, 61 months behind;
  - Pixel 4: 2022-10-05;
  - Pixel 4a: 2023-09-05;
  - Pixel 5: 2023-11-05.

  This is Google's final firmware: iodé updates the OS, but cannot update `vendor` and firmware.
- **Other lagging `vendor` patches:** Motorola (2025-03 – 2025-08), SHIFT6mq (2024-07-05), Volla Phone Plinius (2025-05-05).
- **Rollback index:**
  - Pixels: the patch level date (2026-11-01) on the whole chain;
  - Fairphone and SHIFT: 0 on the top-level vbmeta, with a date on the chained partitions;
  - **Motorola:** integer counters (moto g32: 29, g42: 25, g52: 24) instead of a date, the same on the whole chain;
  - FP3: 0 everywhere.
- **SHIFT8:** the `vendor` patch (2026-12-05) is newer than the `system` one (2026-11-01).

### 2.5 Build properties

- **Fingerprint:** `…/lineage_<codename>/<codename>:<android>/<build ID>/eng.androi:user/release-keys`, all `release-keys`.
- **`system` fingerprint on the Pixels:**
  - Pixel 4, 4a and 5: `Android/generic_system/generic`;
  - Pixel 6–9: `google/generic_system_google/generic`.

  Like GrapheneOS and CalyxOS, iodé uses a generic `system` image.
- **Build IDs:**
  - `CP2A.260605.016` for the 8.0 builds on Android 17;
  - `BP4A.251205.006` for 7.11;
  - `BP1A.250505.005` for 6.21.
- **Pixel 6–9 bootloaders:** the same as CalyxOS 8.0.6.20 (e.g. `tegu-17.0-15819938`), older than the GrapheneOS ones.
- **Test certificate strings** in the `abl`/`xbl` of the SHIFT6mq and SHIFT8 and in the FP3 `aboot`/`lksecapp`: these are the Qualcomm signing tool defaults. They are not AVB keys.

## 3. Comparison with the other OSes

| Device | Fairphone OS / stock | /e/OS 4.5.1 | iodéOS | CalyxOS 8.0.6.20 | GrapheneOS |
|---|---|---|---|---|---|
| FP3 | not analysed | `testkey_rsa4096` green | **`testkey_rsa4096` green** (same `aboot`) | — | — |
| FP4 | `testkey_rsa4096` (forum, 2022) | `testkey_rsa4096` green | `833fa695…` yellow | `be58b051…` yellow | — |
| FP5 | not analysed | `9ba0f20d…` green | `4f41ac66…` yellow | `ac125959…` yellow | — |
| FP6 | `c8677eb0…` green | `9ba0f20d…` green | `e66cd00d…` yellow | `ffdbda58…` yellow | — |
| SHIFT8 | not analysed | `9ba0f20d…` green | `14f54fd2…` yellow | — | — |
| Pixel 9a | Google green | — | `33b29752…` yellow (shared with the 9 series) | `b2352725…` yellow | `0508de44…` yellow |
| Volla Phone Plinius | VollaOS `testkey_rsa2048` green | — | `testkey_rsa2048` green | — | — |

## 4. Conclusions

1. **iodéOS is yellow on 25 of the 27 devices**, with its own keys shipped as `avb_custom_key`. The keys are one per model, except on the Pixel 6–9, where they are one per generation.
2. **Two devices are green with a test key:**
   - FP3: `testkey_rsa4096` in the Fairphone `aboot`, with the hashtree disabled;
   - Volla Phone Plinius: `testkey_rsa2048` in the Volla `lk`.

   In both cases the test key comes from the manufacturer's bootloader, and the same pattern appears in /e/OS.
3. **In our checks:**
   - **io-wallet:**
     - the 25 yellow devices are rejected, because their keys are not in the verified m2m allowlist, which today contains GrapheneOS only;
     - FP3 and the Volla are rejected by the test key blocklist.

     With a list signed by iodé, the 16 keys would be candidates. For the Pixels the key would have to be tied to the generation, not to the individual model.
   - **ITW Att Auditor:** AOSP test key warning on the FP3 and Volla Phone Plinius.
4. **Firmware of the Pixels out of support:** on the Pixel 3, 4, 4a and 5 `vendor` is stuck in 2021-2023. An up-to-date `system` patch level does not cover firmware and drivers.
5. **To ask iodé**, together with the m2m list:
   - whether it plans to use its own key on the FP3 and Volla Phone Plinius too;
   - why the FP3 vbmeta has the hashtree disabled;
   - whether the per-generation Pixel key is intentional.

## 5. Limitations

- The states are inferred from the packages, not from real attestations.
- `system`, `vendor` and `product` were not extracted: the hashtrees were not recomputed, and the FP3 chain remains incomplete.

## 6. Reproduction

```bash
python3 -I /home/user/OS_firmware_references/avb_firmware_audit.py \
  /home/user/OS_firmware_references/iodeOS_devices_20261213.json --select all \
  --workdir iodeOS_avb_audit --out iodeOS_avb_audit/iodeOS_avb_audit_results.json
```

## 7. Update of 16 December 2026: Pixel 4a 5G and iodé's signed list

On 16/12 iodé published a minisign-signed list of the verified boot keys of its relockable devices (`attestation_list_20261216/`). Its 17 keys match ours for all the 25 yellow devices of this note. The list also names five devices that were not in the list of 14/12.

| Device | Codename | Package | Outcome |
|---|---|---|---|
| Google Pixel 4a 5G | `bramble` | `iode-8.0-20261204-bramble-fastboot.zip` (not on the official device page) | analysed, see below |
| Google Pixel 10, 10a, 10 Pro, 10 Pro XL | `frankel`, `stallion`, `blazer`, `mustang` | no build in `ota/release` on 16/12 | to be analysed once the builds are out |

**Pixel 4a 5G (`bramble`), iodéOS 8.0 (Android 17), build of 04/12/2026:**
- **yellow** state, key `b7ae0c44374f4e794edd18d4a18782eb5dac386ede71feb43cc1f721e650b870` (RSA-4096), in the package as `avb_custom_key-bramble.bin`. It is the same key as the Pixel 5 (`redfin`), as stated in iodé's signed list;
- chain identical to `redfin`: `vbmeta` and `boot` with `b7ae0c44…`, `vbmeta_system` with `1bb9f880…`. All signatures are valid;
- rollback index 1793491200 (2026-11-01);
- patch levels: system 2026-11-01, vendor and boot **2023-11-05**, as on `redfin` (vendor blobs frozen at Google's end of support);
- vbmeta digest (expected `verifiedBootHash`) `40d6ac0b44b82e28a014e454c05f641b26c6f803051541103e6878549bd6b6c3`;
- re-checked with `--analyze-dir` on the partitions: same values.

Results: `iodeOS_avb_audit_results_20261216_bramble.json` and, with the 27 of 14/12, `iodeOS_avb_audit_results_20261216_merged.json`. Updated device list: `OS_firmware_references/iodeOS_devices_20261216.json` (entry 28).
