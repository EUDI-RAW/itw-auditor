# GrapheneOS AVB keys: verification on the Install packages of 25 devices

**Analysis date:** 13 December 2026
**Subject:** AVB keys, signatures (RSA and ML-DSA), rollback index and patch level of the GrapheneOS Install packages for the 25 supported Pixels
**Summary:** **the 25 keys match the GrapheneOS allowlist** and every signature is valid. **The four Pixel 11 models sign their vbmeta with ML-DSA-65**, AVB's first post-quantum algorithm, and the signature was verified. The expected state is **yellow** on all 25.

---

## 1. Packages and method

- **Packages:** GrapheneOS Install packages, listed with URLs in `/home/user/OS_firmware_references/GrapheneOS_firmware_download_EN.md` and `GrapheneOS_devices_20261213.json`:
  - 23 devices on release `2026121000`, on Android 17 QPR2;
  - Pixel 6 and 6 Pro (`oriole`, `raven`) on release `2026113000`, in legacy extended support.
- **Method:** `avb_firmware_audit.py` (`/home/user/OS_firmware_references/`), run with `--select all`. The script checks the vbmeta signatures and hashes and compares the key with the `avb` field of the JSON, i.e. with the allowlist.
- **ML-DSA:** on the first run the script did not check ML-DSA signatures. I added ML-DSA-65 and ML-DSA-87 verification (FIPS 204), written in standard-library Python following the AOSP libavb source (`external/avb`, commit `8b471bd` of 9 December 2026). Then I've run again the analysis on the four Pixel 11 models (`--skip-download`).
- **Package SHA-256:** not checked. GrapheneOS publishes package signatures rather than checksums, and the script does not check package signatures.
- **Results:**
  - `GrapheneOS_avb_audit_results_20261213.json`: first run;
  - `GrapheneOS_Pixel11_mldsa_results_20261213.json`: second run on the Pixel 11 models;
  - `GrapheneOS_avb_audit_results_merged_20261213.json`: the two merged.

## 2. Results

| Device | Codename | Release | AVB key (`verifiedBootKey`) | SHA-1 | Type | Signature | Rollback index | Build ID | vbmeta digest (start) |
|---|---|---|---|---|---|:---:|---|---|---|
| Google Pixel 11 Pro Fold | `yogi` | 2026121000 | `a9c30aad5ed07dbc8b0b0d2acba0285c511bdc86830ab78d49334fcfd15ad43a` | `8d831992…` | **ML-DSA-65** | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `8877cfb17da399ee…` |
| Google Pixel 11 Pro XL | `kodiak` | 2026121000 | `304c28314919ed32bf0aaccbe20b1c4ab88f5a46b3585ee09825946c8e74ef24` | `be156027…` | **ML-DSA-65** | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `e180eab0c157578d…` |
| Google Pixel 11 Pro | `grizzly` | 2026121000 | `56593d128a1b547b22f325ac8c032cfc14defaaf60d27d5fcf002496a8e80d14` | `b651ccea…` | **ML-DSA-65** | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `c3a5d41fc0a41317…` |
| Google Pixel 11 | `cubs` | 2026121000 | `3d107a0d540a4bc50c2f20835138d00b7e9738ad29b09c95d9a26f18e8a8aeb1` | `22729bab…` | **ML-DSA-65** | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `738f6f5d143a34cd…` |
| Google Pixel 10a | `stallion` | 2026121000 | `d8f879d10419eddc9fcda6280718be763f6bf12299e1f72df3ea8ad8a8eb7f80` | `a9190b1a…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B4 | `a6a41630b88f7591…` |
| Google Pixel 10 Pro Fold | `rango` | 2026121000 | `55a2d44103e56d5ec65496399c417987ba77730e6488fc60ba058d09fc3caee3` | `46095086…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B3 | `f2762fc06a57375a…` |
| Google Pixel 10 Pro XL | `mustang` | 2026121000 | `141d7fc32af7958a416f2661b37cf6f27bfb376fb5ce616aeaa27a82c7a04f74` | `4aac3b9d…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B3 | `af3272f69f7ecc40…` |
| Google Pixel 10 Pro | `blazer` | 2026121000 | `4e8ee8f717754052198ca6d2d3aaa232e2461b4293c0d6f297e519cc778de093` | `67ea719f…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B3 | `2a931fb3876b6b8f…` |
| Google Pixel 10 | `frankel` | 2026121000 | `3f7415ea26f5df5b14ea6d153256071a7a1af9ce7b0970b7311cc463c7ea02c7` | `b89849e0…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B3 | `224d188d54203254…` |
| Google Pixel 9a | `tegu` | 2026121000 | `0508de44ee00bfb49ece32c418af1896391abde0f05b64f41bc9a2dfb589445b` | `8c627a2b…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `c527b3e4c5b474d9…` |
| Google Pixel 9 Pro Fold | `comet` | 2026121000 | `af4d2c6e62be0fec54f0271b9776ff061dd8392d9f51cf6ab1551d346679e24c` | `da986cf1…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `c055f27d7a826a8b…` |
| Google Pixel 9 Pro XL | `komodo` | 2026121000 | `55d3c2323db91bb91f20d38d015e85112d038f6b6b5738fe352c1a80dba57023` | `48738d41…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `865baf28afa43353…` |
| Google Pixel 9 Pro | `caiman` | 2026121000 | `f729cab861da1b83fdfab402fc9480758f2ae78ee0b61c1f2137dd1ab7076e86` | `6b887ed7…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `4a8e83cabc406b7c…` |
| Google Pixel 9 | `tokay` | 2026121000 | `9e6a8f3e0d761a780179f93acd5721ba1ab7c8c537c7761073c0a754b0e932de` | `52c64c84…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `21525b3fe6a1973a…` |
| Google Pixel 8a | `akita` | 2026121000 | `096b8bd6d44527a24ac1564b308839f67e78202185cbff9cfdcb10e63250bc5e` | `7d998706…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `61d253bc2c7cdecc…` |
| Google Pixel 8 Pro | `husky` | 2026121000 | `896db2d09d84e1d6bb747002b8a114950b946e5825772a9d48ba7eb01d118c1c` | `9717701e…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `7063d6754c518a90…` |
| Google Pixel 8 | `shiba` | 2026121000 | `cd7479653aa88208f9f03034810ef9b7b0af8a9d41e2000e458ac403a2acb233` | `c1029919…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `653841bc82ae6cc4…` |
| Google Pixel Fold | `felix` | 2026121000 | `ee0c9dfef6f55a878538b0dbf7e78e3bc3f1a13c8c44839b095fe26dd5fe2842` | `d39c00c5…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `90042605a8ef9f35…` |
| Google Pixel Tablet | `tangorpro` | 2026121000 | `94df136e6c6aa08dc26580af46f36419b5f9baf46039db076f5295b91aaff230` | `27f5e5d3…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `5ac55689481dc64e…` |
| Google Pixel 7a | `lynx` | 2026121000 | `508d75dea10c5cbc3e7632260fc0b59f6055a8a49dd84e693b6d8899edbb01e4` | `50543fa2…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `a252f4b67881edd2…` |
| Google Pixel 7 Pro | `cheetah` | 2026121000 | `bc1c0dd95664604382bb888412026422742eb333071ea0b2d19036217d49182f` | `ab8e8f6d…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `84652deb86e1d3fe…` |
| Google Pixel 7 | `panther` | 2026121000 | `3efe5392be3ac38afb894d13de639e521675e62571a8a9b3ef9fc8c44fd17fa1` | `51a9adc5…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `a22942504ffd08d6…` |
| Google Pixel 6a | `bluejay` | 2026121000 | `08c860350a9600692d10c8512f7b8e80707757468e8fbfeea2a870c0a83d6031` | `4af7d6bd…` | RSA-4096 | ✅ | 2026-12-05 | CP4A.261205.008.B2 | `315ae8abc24c6ad3…` |
| Google Pixel 6 Pro | `raven` | 2026113000 | `439b76524d94c40652ce1bf0d8243773c634d2f99ba3160d8d02aa5e29ff925c` | `6be33603…` | RSA-4096 | ✅ | **2026-11-01** | CP3A.261005.002.A1 | `faacd626354b7652…` |
| Google Pixel 6 | `oriole` | 2026113000 | `f0a890375d1405e62ebfd87e8d3f475f948ef031bbf9ddd516d5f600a23677e8` | `86d76439…` | RSA-4096 | ✅ | **2026-11-01** | CP3A.261005.002.A1 | `6ea076b62e752649…` |

- **25 distinct keys**, one per device. All of them match the GrapheneOS allowlist. None is an AOSP test key (RSA or ML-DSA), and none is shared with CalyxOS, /e/OS, iodéOS or VollaOS.
- **Every signature is valid:** 21 RSA-4096 (`SHA256_RSA4096`) and 4 ML-DSA-65 (`MLDSA65`), all produced with `avbtool 1.4.0`.

### 2.1 Pixel 11 and ML-DSA-65

- **Algorithm:** AVB type 7, `AVB_ALGORITHM_TYPE_MLDSA65`, added to libavb together with type 8 (`MLDSA87`). vbmeta images using it require libavb 1.4.
- **Key:** the AVB blob is `uint32 length` ‖ raw 1952-byte ML-DSA-65 public key. The `verifiedBootKey` is the SHA-256 of this blob, as for RSA, and the four values match the GrapheneOS allowlist.
- **Signature:** 3309 bytes. It is "pure" ML-DSA (FIPS 204) with an empty context, over the vbmeta header (256 bytes) followed by the auxiliary block. There is no separate hash: the vbmeta hash field is empty.
- **Verification:** the script now does it in standard-library Python. I checked it on keys and signatures generated with the `cryptography` library (ML-DSA-65 and 87), on tampered signatures, and on vbmeta images built with the AOSP `testkey_mldsa65`. On the four Pixel 11 models it returns `ok`.
- **Bootloader:** `spacecraft-17.4-16778810`, the same on all four models.

### 2.2 Verified boot state

- **Yellow on all 25:** the package contains `avb_pkmd.bin`, the key to be loaded with `fastboot flash avb_custom_key`. The Google bootloader only treats Google keys as green.
- This is the state GrapheneOS expects: the Auditor app and hardware attestation identify the OS by its key, not by the colour.

### 2.3 vbmeta structure

- **A single vbmeta, with no chained partitions:** the top-level vbmeta holds the hashes of `boot`, `init_boot` (absent on the Pixel 6, 6 Pro and 6a) and `vendor_boot` directly.
- **The vbmeta digest can be computed for all of them.** It changes with every build, so it is only useful for checking an attestation of one specific build, not for an allowlist.
- **Difference with CalyxOS:** CalyxOS uses a chain with `boot`, `init_boot`, `vbmeta_system` and `vbmeta_vendor` chained, all signed with the same key.

### 2.4 Rollback index and security patch level

- **23 devices on 2026121000:**
  - patch level **2026-12-05** on `system`, `vendor` and `boot`, as in the release notes;
  - rollback index `1796428800`, i.e. 2026-12-05 00:00 UTC.
- **Pixel 6 and 6 Pro on 2026113000:**
  - patch level **2026-11-01** on all three partitions, not the 2026-11-05 of the release notes;
  - rollback index `1793491200`, i.e. 2026-11-01;
  - build ID `CP3A.261005.002.A1`, an October 2026 tag.

  Without updated firmware and drivers from Google, these models plausibly only have the `-01` level patches. Either way, the attested patch level will be 2026-11-01. I corrected the download note and the input JSON.
- **Build IDs of the 23 devices on 2026121000:**
  - `CP4A.261205.008.B2` for most of them, Pixel 11 included;
  - `.B3` for the Pixel 10 series;
  - `.B4` for the Pixel 10a.
- **`system` fingerprint:** `Android/generic_system/generic:17/<build ID>/<release>:user/release-keys`, a single generic `system` image for all devices.

### 2.5 Bootloader

| Group | GrapheneOS bootloader | CalyxOS 8.0.6.20 bootloader |
|---|---|---|
| Pixel 11 (4) | `spacecraft-17.4-16778810` | — (not supported) |
| Pixel 10, 10 Pro, 10 Pro XL, 10 Pro Fold | `deepspace-17.4-16433848` | — (not supported) |
| Pixel 10a, 9a, Pixel 9 series | `…-17.0-16433847` | `…-17.0-15819938` (Pixel 9 Pro Fold `16118441`) |
| Pixel 8a, 8, 8 Pro | `…-17.0-16433839` | `…-17.0-15681527` |
| Pixel Fold, Tablet, 7a, 7, 7 Pro | `…-17.0-16466937` | `…-17.0-15902555` |
| Pixel 6a | `bluejay-17.0-16466738` | `bluejay-17.0-15681480` |
| Pixel 6, 6 Pro | `slider-17.0-15681480` | `slider-17.0-15681480` (same) |

GrapheneOS ships newer bootloaders than CalyxOS on every model Google still supports. On the Pixel 6 and 6 Pro both use the same, last available bootloader.

## 3. Comparison with CalyxOS

| | GrapheneOS | CalyxOS 8.0.6.20 |
|---|---|---|
| Keys | 25, one per device, matching the allowlist | 20, one per device, matching the verification page |
| Algorithm | RSA-4096; **ML-DSA-65 on the Pixel 11** | RSA-4096 |
| Structure | single vbmeta | vbmeta with chained partitions, same key |
| `vendor` patch level | aligned with `system` (2026-12-05) | 2026-10-05 on the Pixels |
| Rollback index | patch level date | patch level date (0 on the Fairphone top-level vbmeta) |
| Key publication channel | attestation documentation and Auditor app | static HTML page |

## 4. Conclusions

1. **The GrapheneOS allowlist keys match the ones in the official packages**, for all 25 devices, Pixel 11 included.
2. **The Pixel 11 models are the first devices with an ML-DSA-signed vbmeta.** The signature is valid and the `verifiedBootKey` is computed as for RSA (SHA-256 of the AVB blob), so the allowlist works unchanged.
3. **In our checks:**
   - **io-wallet:** the yellow state is only accepted with a key in the verified m2m allowlist, and GrapheneOS is the only OS in it today. The 25 keys are confirmed. The check only compares the SHA-256, so the signature algorithm makes no difference. The test key blocklist already contains `testkey_mldsa65` and `testkey_mldsa87`.
   - **Pixel 6 and 6 Pro patch level:** the attestation will report 2026-11-01. If a check requires a recent patch level, these two models will lag by more than a month.
4. **To be confirmed with a real attestation from a Pixel 11:** that the attested `verifiedBootKey` is the SHA-256 of the ML-DSA blob, as libavb and the GrapheneOS allowlist indicate.

## 5. Limitations

- Package SHA-256 and signatures not checked (section 1).
- The yellow state is inferred from the package contents, not from a real attestation.
- The script's ML-DSA verifier was tested on generated vectors, not on the official NIST vectors (ACVP). The result on the Pixel 11 indirectly confirms it: a faulty verifier would not return `ok` on signatures produced by someone else.
- `system` and `vendor` were not extracted: their hashtrees were not recomputed.

## 6. Reproduction

```bash
python3 -I /home/user/OS_firmware_references/avb_firmware_audit.py \
  /home/user/OS_firmware_references/GrapheneOS_devices_20261213.json --select all \
  --workdir GrapheneOS_avb_audit --out GrapheneOS_avb_audit/GrapheneOS_avb_audit_results.json
```

Pixel 11 only, on already extracted folders:

```bash
python3 -I /home/user/OS_firmware_references/avb_firmware_audit.py \
  /home/user/OS_firmware_references/GrapheneOS_devices_20261213.json --select 1-4 --skip-download \
  --workdir GrapheneOS_avb_audit --out GrapheneOS_avb_audit/GrapheneOS_Pixel11_mldsa_results.json
```
