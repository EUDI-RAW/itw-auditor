# CalyxOS AVB keys: verification on the factory packages of 30 devices

**Analysis date:** 13 December 2026 (20 devices), extended on 20 December 2026 to the 10 devices excluded before
**Subject:** AVB keys, vbmeta chain, rollback index and patch level of the CalyxOS 8.0.6.20 factory packages for all 30 supported devices: the 20 with an AVB fingerprint published as SHA-256 (Fairphone 4, 5 and 6 and 17 Pixels) and the 10 with a short fingerprint or none (6 Motorola, Pixel 4a 5G, 5 and 5a, SHIFTphone 8)
**Summary:**
- **the keys published by CalyxOS match the ones in the official packages**, for all 30 devices. Each device has its own RSA-4096 key, used for the whole chain;
- **29 devices are yellow** (`avb_custom_key.img` in the package). **The SHIFTphone 8 is green**: the CalyxOS key is compiled into SHIFT's bootloader;
- **the signed list CalyxOS is preparing** (31 keys, 19 December draft) contains the keys of all 30 devices, plus one key (`c9642881…`) that doesn't match any supported device.

---

## 1. Packages and method

- **Packages:** CalyxOS 8.0.6.20 factory packages (build `260800620`, released on 2026-12-08, Android 17), listed with URL and SHA-256 in `/home/user/OS_firmware_references/CalyxOS_firmware_download_EN.md`, `CalyxOS_devices_20261213.json` (20 devices) and `CalyxOS_devices_20261220_excluded.json` (10 devices).
- **Method:** `avb_firmware_audit.py` (`/home/user/OS_firmware_references/`), run by the user with `--select all`. For each package the script:
  - checks the zip SHA-256 against the one on the CalyxOS install page;
  - extracts the vbmeta, boot and bootloader images, including from the nested `image-*.zip` of the Pixels;
  - checks signatures, chain and hashes, and compares the key with the one published on the verification page.
- **Reference fingerprints for the 10 excluded devices:** for the Motorola devices and the Pixel 4a 5G, 5 and 5a, the CalyxOS verification page only publishes an 8 hex character identifier (with `0x` for the Motorola). **It is the start of the SHA-256 fingerprint:** each one matches the first 8 characters of a key in the CalyxOS draft list, which I used as the expected value. The SHIFTphone 8 has no published fingerprint ("No warning screen").
- **Results:** `CalyxOS_avb_audit_results_20261213.json` and `CalyxOS_avb_audit_results_20261220_excluded.json`, merged in `CalyxOS_avb_audit_results_merged_20261220.json`.

## 2. Results: the 20 devices with a full fingerprint (13 December)

**All 20 checks pass:**
- valid signatures on all vbmeta images (`SHA256_RSA4096`, `avbtool 1.4.0`);
- the chained keys match the ones pinned by the top-level vbmeta;
- the vbmeta key matches the one published by CalyxOS;
- the vbmeta digest (expected `verifiedBootHash`) can be computed for all of them, because every vbmeta in the chain is in the package.

| Device | Codename | AVB key (`verifiedBootKey`) | SHA-1 | Expected state | vbmeta digest (start) |
|---|---|---|---|---|---|
| The Fairphone (Gen. 6 and Gen. 6+) | `FP6` | `ffdbda58783ba938d6e921a98f99414c851b0b9b299103f846204e9421742744` | `05aaa5de…` | yellow | `ed3e7a12e9ab0d8a…` |
| Fairphone 5 | `FP5` | `ac125959f746cedccdd0c9737e6d57503c5648191237a2e395db3e3433f930b5` | `efbe8002…` | yellow | `5c46560fa2063de6…` |
| Fairphone 4 | `FP4` | `be58b05164dc19f6c2bc860f0334153d2a989949b4ea42cdb66792d2f626ab9e` | `60a11f18…` | yellow | `b61282e5c0a1e82c…` |
| Google Pixel 10a | `stallion` | `9402c6e3f5fcc0003896f9cc323eb9710cfe6fd525c2c040f3b9eb5e0b51b266` | `57401f66…` | yellow | `72afc03fcdaf64ae…` |
| Google Pixel 9a | `tegu` | `b23527253f7c37fc4f165a99f7b61bb54d917b11f50c3c7ebdf6a153df84f30b` | `3f992388…` | yellow | `15081bae246d823f…` |
| Google Pixel 9 Pro Fold | `comet` | `541b24ef3725a0d77a5f717e23dfd409794774db989f16c2051c4bb69f04665c` | `ae8561c1…` | yellow | `039101d5b56a7fba…` |
| Google Pixel 9 Pro XL | `komodo` | `a013de964c04255353bc923f800efd3fb1f1714c34fce7dcfec1d810c4c5b1a5` | `d65818f2…` | yellow | `449856150ff875e4…` |
| Google Pixel 9 Pro | `caiman` | `c43bbece2eb6dfa22e61add7affaf20b0be0960f1c20b32ec011beef2ccb74ca` | `8136f87b…` | yellow | `f512a1d366e5450c…` |
| Google Pixel 9 | `tokay` | `7a60257fe47a55baeeb832ce91dc84c022918c93d5c175a1377b4b6a37062e11` | `c9ec878d…` | yellow | `b2509f85c156e87c…` |
| Google Pixel 8a | `akita` | `542c5b17d34154c0f1c835b975c6e7cacc6d3386afa13c058313f6759efca582` | `f736f250…` | yellow | `acabc6cd38f69055…` |
| Google Pixel 8 Pro | `husky` | `ee913ad5475b005e001477565a50133f9bd88c36f102856163e91b0013f88ff0` | `f63a5887…` | yellow | `30ca54116dca0fa9…` |
| Google Pixel 8 | `shiba` | `932c98fe4cd91ced2d6fc78fbf2d9a14e1cd72fb29e5fe521a2a8cd39f0ac8d1` | `b492e45d…` | yellow | `febd59de5c548d53…` |
| Google Pixel Fold | `felix` | `bde8e292b89515ea5af4c19c9cad35e9c986031001482e6e8aa6174bc74b30d8` | `24af34d6…` | yellow | `bf7bf20ef693fbeb…` |
| Google Pixel Tablet | `tangorpro` | `331e91b2952e9bd424214da468f392777054ae6a10f8f93419c786c816af58a4` | `e6a5b2ce…` | yellow | `bb384c96a717f9e6…` |
| Google Pixel 7a | `lynx` | `2dd5b191462fd582da828182b66aafeba4368fef23a2d51d97dd99ecd2ec476c` | `cd092317…` | yellow | `bcba92ec9d4d9912…` |
| Google Pixel 7 Pro | `cheetah` | `167e73dd8b79544663f3a2b3e686b44a1ba6a8501c2c30978e3bad062802e418` | `94b18966…` | yellow | `4041a8295a639d03…` |
| Google Pixel 7 | `panther` | `ecfd81c0c20a73bb9c3ff3dd3e1e3214ff3022bc33ab81422bc9977af053ec0b` | `11acf5e4…` | yellow | `1122bd37f46fbccc…` |
| Google Pixel 6a | `bluejay` | `62eccb5c72df58d09ecd63caf1ef6bbf39ad394ea2df9bb6f7885fd3a5860416` | `57bd5ccf…` | yellow | `4322398305477ac6…` |
| Google Pixel 6 Pro | `raven` | `b8acaea1e8b8b992de333f63c622e4541a0ff4d753b9513d9e6cdcf7e734e9b8` | `f9656f23…` | yellow | `a9e9d0a94e9bc1a4…` |
| Google Pixel 6 | `oriole` | `1e855dfea9d3faf45275e9018800cef7efe48188999b046ca7b7c9d4dd1984bd` | `6a4e91a8…` | yellow | `3ab01e953b550349…` |

- **20 distinct keys**, one per device. None is shared with GrapheneOS, /e/OS, iodéOS or VollaOS, and none is a known AOSP test key.
- **One key for the whole chain:** `boot`, `init_boot`, `recovery`, `vbmeta_system` and `vbmeta_vendor` are signed with the same key as the top-level vbmeta. VollaOS, by contrast, uses three separate chained keys.
- The vbmeta digest changes with every build: it is not useful for an allowlist, only for checking an attestation of one specific build.

### 2.1 Verified boot state

- **Pixels:** the Google bootloader treats only Google keys as green. The CalyxOS key has to be loaded with `fastboot flash avb_custom_key`, so the state is yellow.
- **Fairphones:** the package also contains `avb_custom_key.img`, equal to the vbmeta key. The Fairphone bootloader accepts the user key with the yellow state.
- **Confirmation:** the CalyxOS verification page is meant for comparing the fingerprint shown on the boot warning screen. That screen only appears in the yellow state, so CalyxOS itself expects yellow on all 20.
- **Difference with /e/OS on the FP6:** the /e/OS key (`9ba0f20d…`) is compiled into the Fairphone bootloader, so /e/OS is green. That is not the case for CalyxOS.

### 2.2 vbmeta chain

| Group | Partitions chained from the top-level vbmeta |
|---|---|
| Pixel 7–10 (14 models) | `boot`, `init_boot`, `vbmeta_system`, `vbmeta_vendor` |
| Pixel 6, 6 Pro, 6a | `boot`, `vbmeta_system`, `vbmeta_vendor` (no `init_boot`: they launched with Android 12) |
| Fairphone 6 | `boot`, `init_boot`, `recovery`, `vbmeta_system` |
| Fairphone 4 and 5 | `vbmeta_system` only (`boot` and the others have their hash in the top-level vbmeta) |

### 2.3 Rollback index and security patch level

| Group | Rollback index | `system` patch | `vendor` and `boot` patch |
|---|---|---|---|
| 17 Pixels | **2026-12-01** on the whole chain, top-level vbmeta included | 2026-12-01 | 2026-10-05 |
| Fairphone 6 | top-level vbmeta **0**; `boot`, `init_boot`, `vbmeta_system` 2026-10-05; `recovery` 1 | 2026-10-05 | 2026-10-05 |
| Fairphone 5 | top-level vbmeta **0**; `vbmeta_system` 2026-11-05 | 2026-11-05 | 2026-11-05 |
| Fairphone 4 | top-level vbmeta **0**; `vbmeta_system` 2026-10-05 | 2026-10-05 | 2026-10-05 |

- **The rollback index is the patch level date** as a Unix timestamp (e.g. `1796083200` = 2026-12-01 00:00 UTC).
- **Pixels:** the `system` patch level is 2026-12-01, which confirms the likely value in the download note. `vendor` and `boot` stay at October, consistent with the CalyxOS news: proprietary files and firmware come from the October Android 17 QPR1 build.
- **Fairphones:** `system`, `vendor` and `boot` all carry the same value, equal to the Fairphone firmware (October for FP4 and FP6, November for FP5), even though the build is from 8 December. The package doesn't tell whether the December platform patches are included and the value is just aligned to the vendor one, or whether they are missing. Either way, an attestation will report an `osPatchLevel` of 2026-10 on FP4 and FP6.
- **Fairphones, top-level vbmeta at 0:** downgrade protection is there, but on the chained partitions rather than on the top-level vbmeta.

### 2.4 Build properties

- **Build ID:** `CP2A.260605.016` on all 20, i.e. the Android 17 base (June 2026 tag).
- **Fairphone fingerprint:** `Fairphone/calyx_FP<n>/FP<n>:17/CP2A.260605.016/260800620:user/release-keys`.
- **Pixel fingerprint:** `google/generic_system_google/generic:17/CP2A.260605.016/260800620:user/release-keys`, the same on all 17. It is the fingerprint declared in the `vbmeta_system` properties: CalyxOS seems to build a single generic `system` image for all Pixels.
- All are **`release-keys`** builds.

### 2.5 Bootloader

- **Pixels:** the package contains the Google bootloader `bootloader-<codename>-<platform>-17.0-<build>.img` (FBPK). For example `stallion-17.0-15819938`, `comet-ripcurrentpro-17.0-16118441`, `oriole-slider-17.0-15681480`.
- **Fairphones:** the package contains the Fairphone `abl`, `xbl` and `xbl_config`, in their two per-slot variants (`0_`, `1_`). The CalyxOS key is in `avb_custom_key.img`.

## 3. Results: the 10 excluded devices (20 December)

**All 10 checks pass:** valid signatures (`SHA256_RSA4096`, `avbtool 1.4.0`), chained keys equal to the main vbmeta key and, for the 9 devices with a published fingerprint, the key matches the expected one.

| Device | Codename | AVB key (`verifiedBootKey`) | SHA-1 | Expected state | vbmeta digest (start) |
|---|---|---|---|---|---|
| Motorola moto g 5G - 2024 | `fogo` | `9afeba34bb249b5cf12c83ce5004b99ad6b9704ffd1c74b0ad993cfb6a148829` | `5d66bb45…` | yellow | `215d8c70fc03f3fa…` |
| Motorola moto g84 5G | `bangkk` | `701182c71c53930d8b3b34924cb7a55cb13261e89717b8d440960d4bebc9b402` | `7d164bae…` | yellow | `1cfc24ad77243f09…` |
| Motorola moto g34 5G and g45 5G | `fogos` | `4cb8ba1694126a92e93ed601a8549c9d9aede27bd1836be09614c03eca60558b` | `d41aab67…` | yellow | `925fadb508ee3972…` |
| Motorola moto g52 | `rhode` | `0acbc2908c7f42dedc86ccf2ef484dde0c46980f65b680e666e4cb3ff48cd132` | `0f554cce…` | yellow | `c6bcdb41dfa6f2ed…` |
| Motorola moto g42 | `hawao` | `79d64bb84c24baccf300b84a365bcf3711e15e592151e704b8a3292f249acd1b` | `38a84d35…` | yellow | `6034307471f86d5d…` |
| Motorola moto g32 | `devon` | `ec55341005e4864e1b5435cec7a541d9b33a8ad7d7946584dc5cfd8a48b36566` | `f2a4be9f…` | yellow | `1d62290f746d0719…` |
| SHIFTphone 8 | `otter` | `6a0baa0465829fabb6e61b0404b69b447f0358818abb1e04be2b772dd6d70207` | `e55072a4…` | **green** | `80683919448206c7…` |
| Google Pixel 5a (5G) | `barbet` | `d4e69324610d0d3365e2e1968b673cced4a99cf247b2b05e408c2e1c2280e5dc` | `e6302f3c…` | yellow | `d41dacfd5913d8cc…` |
| Google Pixel 5 | `redfin` | `ed180e99a5955910f66882d75f1050b978fc79c5bbc7152118bc9d638e7d39ba` | `df194807…` | yellow | `abe291cfe73ad036…` |
| Google Pixel 4a (5G) | `bramble` | `3582dabba66b18067426ab2930974d6bed25b6689e37b66797aaebf06c1f55c6` | `c87f707e…` | yellow | `ece8005b613ae5a1…` |

### 3.1 Motorola

- **Yellow on all 6:** the package contains `avb_custom_key.img` and Motorola's Qualcomm bootloaders (`abl`, `xbl`, `xbl_config`, in the per-slot variants).
- **Chain:** only `vbmeta_system`, with the same key.
- **Rollback index:** a counter (24–36), not a date as on the Pixels.
- **Patch level:** 2026-10-01 for fogo and bangkk, 2026-11-01 for fogos; much older for the older, lower-end models: **2025-03-01** for the moto g52, **2025-06-01** for the g42, **2025-08-01** for the g32. For these three the manufacturer's firmware is no longer updated.
- **Attestation:** these are Qualcomm devices relocked with a custom key. According to Qualcomm's reference ABL code, the yellow state sets the TrustZone "tamper fuses" just like the unlocked state (note `/home/user/Qualcomm_ABL_analysis/ABL_custom_key_attestation_EN.md`), and iodé reports that attestation fails on relocked Qualcomm devices. To be checked with the ITW Att Auditor 0.1.1 exports requested from CalyxOS and iodé.

### 3.2 SHIFTphone 8: green with the key in the bootloader

- **Green state:** the package has no `avb_custom_key.img`. The CalyxOS key (`6a0baa04…`) is compiled into SHIFT's `abl`, next to the OEM keys. SHIFT did the same for /e/OS on this model.
- **It is one of the two keys of the draft list** that didn't match any device on the verification page: CalyxOS doesn't publish its fingerprint because, in green, the warning screen doesn't appear.
- **Consequences for attestation:** in green ABL doesn't set the tamper fuses, so attestation should work normally. In io-wallet the device goes through the stock device path (green state), and the key being in the signed list does no harm.
- **Bootloader signing:** `abl`, `xbl` and `xbl_config` contain the string "General Use Test Key (for testing 13 only)". This is the same pattern already seen with /e/OS on the SHIFTphone 8 (internal note `/home/user/eOS_AVB_analysis/bootloader_scan/eOS_bootloader_keys_scan_EN.md`): the test name of the Qualcomm SecTools template, but with a SHIFT key, not Qualcomm's public test key. The same caveat applies: before trusting the root of trust of this model, it should be checked on a real device, in EDL mode, that OEM_PK_HASH is programmed with that root and that secure boot is enabled.
- **Rollback index:** main vbmeta 0, `vbmeta_system` 2026-12-05. **Patch level:** 2026-12-05 on `system`, `vendor` and `boot`, the most recent of the 30 devices.

### 3.3 Pixel 4a 5G, 5 and 5a

- **Yellow**, with `avb_custom_key.img` and Google's final bootloader (`bootloader-<codename>-…-0.6-<build>.img`, the last version released by Google).
- **Chain:** `boot` and `vbmeta_system`. **Rollback index:** 2026-12-01, as on the other Pixels.
- **Declared patch level:** **2023-11-05** for the Pixel 5 and 4a 5G and **2024-08-05** for the Pixel 5a, on `system`, `vendor` and `boot`: Google's end-of-support dates, kept in the properties despite the December 2026 build.
- **Fingerprint:** `Android/generic_system/generic:17/…`, different from the other Pixels (`google/generic_system_google/…`).
- **Attestation:** they launched with Android 11, so they stay on Keymaster and **don't support app attest keys**. With the io-wallet and ITW Att Auditor policy (app attest key required for the yellow state) they can't register.

## 4. Comparison with other OSes on the same device

| Device | OS | AVB key | Expected state |
|---|---|---|---|
| Fairphone 6 | stock Fairphone OS | `c8677eb0…8177` | green |
| Fairphone 6 | /e/OS 4.5.1 | `9ba0f20d…5094` | green (key in the Fairphone bootloader) |
| Fairphone 6 | iodéOS 7.11 | `e66cd00d…3713` | yellow |
| Fairphone 6 | **CalyxOS 8.0.6.20** | `ffdbda58…2744` | yellow |
| Pixel 9a | GrapheneOS | `0508de44…445b` | yellow |
| Pixel 9a | iodéOS 8.0 | `33b29752…b53d` | yellow |
| Pixel 9a | **CalyxOS 8.0.6.20** | `b2352725…f30b` | yellow |
| SHIFTphone 8 | /e/OS | `9ba0f20d…5094` | green (key in SHIFT's `abl`) |
| SHIFTphone 8 | iodéOS 8.0 | `14f54fd2…e95b` | yellow |
| SHIFTphone 8 | **CalyxOS 8.0.6.20** | `6a0baa04…0207` | green (key in SHIFT's `abl`) |

## 5. Conclusions

1. **The keys published by CalyxOS are the ones in the official packages**, for all 30 supported devices. The short identifier of the Motorola devices and of the Pixel 4a 5G, 5 and 5a is the start of the SHA-256 fingerprint.
2. **Signed list in preparation** (CalyxOS issue #3760). The 19 December draft has the GrapheneOS and iodé format, 31 valid SHA-256 fingerprints and no known test keys. It contains the keys of all 30 devices, including the SHIFTphone 8, plus **`c9642881…`**, which doesn't match any supported device: to be checked in the final version. For automatic use it still needs a signature (minisign or SSHSIG), as already suggested to CalyxOS.
3. **In our checks:**
   - **io-wallet:** the yellow state is accepted only with the key in a signed and verified m2m list, today GrapheneOS and iodéOS, and with an app attest key. With the signed list, CalyxOS can be added like iodéOS. The SHIFTphone 8, being green, already goes through the stock device path today.
   - **ITW Att Auditor:** the keys can already be tested with the `EXTRA_TRUSTED_BOOT_KEYS` variable (device reported as `custom`). The ready-to-use value is in `CalyxOS_test_list_20261219_EXTRA_TRUSTED_BOOT_KEYS.txt`.
4. **Devices that won't be able to register, even with the signed list:**
   - Fairphone 4 and Pixel 4a 5G, 5 and 5a: launched with Android 11, without app attest keys;
   - probably the Qualcomm devices in the yellow state (Fairphone 5 and 6, Motorola), if it is confirmed that attestation fails after the tamper fuses: pending the 0.1.1 exports. For the moto g32, g42 and g52 the app attest key support also needs to be checked.
5. **Fairphone patch level to clarify with CalyxOS:** why `system` declares the vendor patch level (2026-10-05 on FP4 and FP6) in a December build.

## 6. Limitations

- Analysis run with `avb_firmware_audit.py` on the packages downloaded from `release.calyxos.org`; I don't have the extracted images. The package SHA-256 values were checked against the install pages. Each install page also contains a generic value, the same for all devices (`fca36766…`), which was left out.
- The expected state is inferred from the package contents and the CalyxOS verification page, not from a real attestation.
- `system`, `vendor` and `product` were not extracted. Their integrity is covered by the chained vbmeta images, but the hashtrees were not recomputed.
- No ML-DSA keys are used in these packages (all RSA-4096).

## 7. Reproduction

```bash
python3 -I /home/user/OS_firmware_references/avb_firmware_audit.py \
  /home/user/OS_firmware_references/CalyxOS_devices_20261213.json --select all \
  --workdir CalyxOS_avb_audit --out CalyxOS_avb_audit/CalyxOS_avb_audit_results.json

python3 -I /home/user/OS_firmware_references/avb_firmware_audit.py \
  /home/user/OS_firmware_references/CalyxOS_devices_20261220_excluded.json --select all \
  --workdir CalyxOS_excluded_avb_audit --out CalyxOS_excluded_avb_audit/CalyxOS_excluded_avb_audit_results.json
```
