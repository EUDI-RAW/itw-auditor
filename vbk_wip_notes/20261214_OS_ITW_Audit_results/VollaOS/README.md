# VollaOS AVB keys: seven Volla devices

**Analysis date:** 12 December 2026 (Volla Phone and Volla Phone X added on 13 December 2026; OTA packages added on 25 December 2026, section 2.6)
**Subject:** AVB keys and bootloaders of the latest VollaOS factory images distributed through UBports Installer, to check what emerged on the Volla Phone Plinius (iodéOS) and the Volla Tablet (/e/OS)
**Outcome in short:** **confirmed across the whole line.** All seven VollaOS builds sign the top-level `vbmeta` with the **public AOSP test key `testkey_rsa2048`**, and all seven `lk` bootloaders contain its RSA modulus as a trusted key. On the Volla Phone X the top-level `vbmeta` is not a partition of its own, but sits in the AVB footer of `boot.img` (section 2.4). Volla devices therefore report **green with a test key**, whatever the OS: VollaOS, /e/OS or iodéOS. **The latest OTA builds (25 December 2026) do not change this:** every public stable and beta build, Android 16 and the first Android 17 beta included, still signs with `testkey_rsa2048`, and every `lk` still trusts it (section 2.6).

---

## 1. Packages

Volla does not publish the package links directly, but uses them with UBports Installer for installs and restores. The URLs come from the UBports Installer device configs (`https://github.com/ubports/installer-configs/tree/master/v2/devices`). The user downloaded the factory images and supplied me with the extracted partitions.

| Model | Codename | Original package | VollaOS | SHA-256 of the supplied zip |
|---|---|---|---|---|
| Volla Phone 22 | `mimameid` | `volla-12.1-20240228-stable-BOOTSTRAP-mimameid.zip` | 12.1 (Android 12) | `2e3e74a01749b81dc64105464815d7979c020d0f88f43954ce5fcebff626278d` |
| Volla Phone Quintus | `algiz` | `volla-14.0-20241124-stable-BOOTSTRAP-algiz.zip` | 14.0 (Android 14) | `db80448b5b11ebac09a38c11667efe4f716b51ce661547bf1903880cfb5d125c` |
| Volla Phone X23 | `vidofnir` | `volla-14.0-20250128-stable-BOOTSTRAP-vidofnir.zip` | 14.0 (Android 14) | `b856461f50dbb34e4c62e8d4303b3bb815ec5f5d0ca86039d300c7a312bd5a00` |
| Volla Tablet | `mimir` | `volla-14.0-20250130-stable-BOOTSTRAP-mimir.zip` | 14.0 (Android 14) | `ccff104d1b3d5698bc941308550decefd918db6318e0cf65f596d7c3ce2a94dc` |
| Volla Phone Plinius | `ansuz` | `volla-15.0-20260324-stable-BOOTSTRAP-ansuz.zip` | 15.0 (Android 15) | `eb34e0ab7bc47d5e4283d0f779c0c3e4f0b5c9fa9170e1935d6ede829b84a9dd` |
| Volla Phone | `yggdrasil` | `volla-12.1-20240228-stable-BOOTSTRAP-yggdrasil.zip` | 12.1 (Android 12) | `3b337e12ef2d9dc95b1decfeaf0f1531da46a8ae6a765dd47c4c05aa73dd73c6` (original package) |
| Volla Phone X | `yggdrasilx` | `volla-12.1-20240229-stable-BOOTSTRAP-yggdrasilx.zip` | 12.1 (Android 12) | `c748aecb99ad3564cbc8d08dc040a32d8c27c0b93e22f9ea520a26b026b79cf9` (original package) |

The sixth device in the Volla registry has no package available through UBports Installer.

Volla Phone and Volla Phone X, the two first-generation models, were analysed with `avb_firmware_audit.py` (`/home/user/OS_firmware_references/`), run on the original packages. The script checked the SHA-256 of the downloaded zip against the one in the UBports configs, shown in the table.

**Method:** the same scripts as in the previous analyses:
- `verifica_avb.py` and `avb_info.py` in `/home/user/FP6_eOS_AVB_verification/`;
- `cerca_chiave_bootloader.py` in `/home/user/Murena_relockable_AVB/`;
- `avb_firmware_audit.py` in `/home/user/OS_firmware_references/` for the two first-generation models, with results identical to the other scripts on the other five.

The scripts print their messages in Italian.

## 2. Results

`verifica_avb.py` reports **RISULTATO: tutto coerente** (all consistent) for the five most recent packages: signatures are valid, chained keys match, and hashes match for every supplied image (`dtbo`, `vendor_boot` and `init_boot` where present).

| Codename | `vbmeta` key | Modulus in `lk` | Expected state | Rollback index (`boot` / system and vendor) | vbmeta digest (expected `verifiedBootHash`) |
|---|---|:---:|---|---|---|
| `mimameid` | `testkey_rsa2048` | ✅ | green | 0 / 2024-02-05 | `d8b7ef0314c6f46faf7bcf1b895c72654eb21085ff8379ad5134ca496cb60662` |
| `algiz` | `testkey_rsa2048` | ✅ | green | 0 / 2024-11-01 | `868aa90e3334b6776b53457ce2d5d08a76b08051ec000c07635c0a98e852ec22` |
| `vidofnir` | `testkey_rsa2048` | ✅ | green | 0 / 2025-01-01 | `aae3b0a01a11d80bc5c3884b1f74bab035122f0d8847607714a9073b52ea4f56` |
| `mimir` | `testkey_rsa2048` | ✅ | green | 0 / 2024-12-01 | `829215ef2636a5c275f147ff3bb7e4f87f2b0d89ccc174980ce6c8496fc190dd` |
| `ansuz` | `testkey_rsa2048` | ✅ | green | 0 / 2026-02-01 | `2fea70e01b5d3a324c502da8313c74892a47d94906c521b24cc49fe7ef7083ba` |
| `yggdrasil` | `testkey_rsa2048` | ✅ | green | **0 everywhere** | can't be computed (chain in `system` and `vendor`) |
| `yggdrasilx` | `testkey_rsa2048`, in the `boot.img` footer | ✅ | green | **0 everywhere** | can't be computed (chain in `system` and `vendor`) |

`testkey_rsa2048` = `22de3994532196f61c039e90260d78a93a4c57362c7e789be928036e80b77c8c` (SHA-1 `cdbb77177f731920bbe0a0f94f84d9038ae0617d`), i.e. AOSP's `external/avb/test/data/testkey_rsa2048.pem`. Its private key is public.

**The Volla device registry (test backend) confirms this with real data:** 44 VollaOS builds out of 45 report green with `verifiedBootKey` = `22de3994…`.

### 2.1 Chain keys

The five most recent builds use the **same three keys** (RSA-2048) for the chained partitions. For the two first-generation models the chained keys are in `system` and `vendor`, which the script doesn't extract:

| Partition | SHA-256 of the key |
|---|---|
| `boot` | `75521791cbf8e91b4ab790ea29c551776092e9ed76d9b5722d590fb493d3db1d` |
| `vbmeta_system` | `8ed2308034351c3d1f527e5d099f3f779cbb96d930d379a795aacb5a694347a2` |
| `vbmeta_vendor` | `2e3ed2168550331b634a7546c4a8b2bfff8c5902bbf72864553fb46fd617c0af` |

- **They are the same keys as /e/OS 4.5.1 on the Volla Tablet.** iodéOS on the Plinius uses its own keys instead (`0f6bdad7…` for `boot`, `59209ef4…` for `vbmeta_system` and `vbmeta_vendor`).
- They are neither test keys nor known keys. The packages don't tell whether Volla shared them with Murena or whether they come from a common base, for instance the manufacturer's configuration.
- They matter little for security: with a test key as the main key, anyone can sign a new `vbmeta` pinning any chained keys.

### 2.2 Build properties

| Codename | Fingerprint | `system` patch | `vendor` patch |
|---|---|---|---|
| `mimameid` | `volla/lineage_mimameid/mimameid:12/SQ3A.220705.004/92:user/**dev-keys**` | 2024-02-05 | 2023-05-05 |
| `algiz` | `volla/algiz/algiz:14/AP2A.240905.003/19:user/release-keys` | 2024-11-01 | 2024-03-05 |
| `vidofnir` | `volla/vidofnir/vidofnir:14/AP2A.240905.003/43:user/release-keys` | 2025-01-01 | 2024-01-05 |
| `mimir` | `volla/mimir/mimir:14/AP2A.240905.003/37:user/release-keys` | 2024-12-01 | 2024-02-05 |
| `ansuz` | `volla/ansuz/ansuz:15/BP1A.250505.005/58-volla-15.0:user/release-keys` | 2026-02-01 | 2025-05-05 |
| `yggdrasil` | `volla/lineage_yggdrasil/yggdrasil:12/SQ3A.220705.004/45:user/**dev-keys**` | — | — |
| `yggdrasilx` | `volla/lineage_yggdrasilx/yggdrasilx:12/SQ3A.220705.004/90:user/**dev-keys**` | — | — |

- **Volla Phone and Volla Phone X don't report a patch level:** their vbmeta images, made with `avbtool 1.2.0`, have no `security_patch` properties. According to Volla's release notes, the 28-29 February 2024 build includes the February 2024 patches.
- **Volla Phone and Volla Phone X are `dev-keys` builds too.**
- **`mimameid` is a `dev-keys` build:** the Android platform signing keys are the development ones too. It is the latest build available for that model (February 2024).
- The factory images available through UBports Installer are dated: the most recent is from March 2026 (`ansuz`).

### 2.3 `lk` bootloaders

| Package | Size | SHA-256 (start) | `testkey_rsa2048` modulus |
|---|---:|---|:---:|
| VollaOS `mimameid` | 1,732,160 | `a478783142c6414e…` | ✅ |
| VollaOS `algiz` | 1,472,224 | `89144929eeac781c…` | ✅ |
| VollaOS `vidofnir` | 3,009,840 | `c4e983d3c6863eee…` | ✅ |
| VollaOS `mimir` | 2,191,904 | `a2d40ee8653dcea6…` | ✅ |
| VollaOS `ansuz` | 2,862,192 | `d01c8a1691d7f772…` | ✅ |
| VollaOS `yggdrasil` | — | — (user's analysis with the script) | ✅ |
| VollaOS `yggdrasilx` | — | — (user's analysis with the script) | ✅ |
| /e/OS 4.5.1 `mimir` | 3,012,288 | `0676010c2271b1b6…` | ✅ |
| iodéOS 7.11 `ansuz` | 3,268,608 | `6c50ef0c6d0009e8…` | ✅ |

- **/e/OS and iodéOS ship `lk` images that differ from those of the VollaOS packages above** for the same model, but with the same trusted key: `testkey_rsa2048`. They are in fact the newer Volla bootloaders: the /e/OS `mimir` `lk` is the one of VollaOS 16.0, and the iodéOS `ansuz` `lk` the one of VollaOS 16.0 and 17.0 beta (section 2.6).
- The strings of two `lk` images (VollaOS `vidofnir` and /e/OS `mimir`) mention Gigaset, probably as the hardware manufacturer.

### 2.4 First generation: vbmeta in the `boot.img` footer and chain in `system`/`vendor`

The two first-generation models use an older AVB layout than the other five.

- **Volla Phone (`yggdrasil`):** `vbmeta.img` exists and is signed with `testkey_rsa2048`, but it doesn't delegate to `vbmeta_system` and `vbmeta_vendor`. It delegates directly to **`system` and `vendor`**, which hold their own vbmeta in their AVB footer.
- **Volla Phone X (`yggdrasilx`):** **the package has no `vbmeta.img`.** The package contains `boot`, `dtbo`, `lk`, `logo`, `md1dsp`, `md1img`, `preloader`, `recovery`, `spmfw`, `sspm`, `system`, `tee` and `vendor`. The top-level vbmeta is the one in the **AVB footer of `boot.img`**: signed with `testkey_rsa2048`, it in turn delegates to `system` and `vendor`. This is the layout libavb expects when a device has no vbmeta partition: the vbmeta in the `boot` footer acts as the top-level vbmeta.
- **In both cases:**
  - the `lk` bootloader contains the `testkey_rsa2048` modulus, so the expected state is green with a test key;
  - **the rollback index is 0 on every vbmeta read**, so there is no protection against older builds;
  - the vbmeta digest can't be computed and the chained keys are unknown, because `system` and `vendor` were not extracted (on the Volla Phone X they weigh about 3 GB and 420 MB).

### 2.5 Other keys in the `lk` and `ansuz` build 117

Analysis of 14 December 2026 on the 7 available `lk` images (5 VollaOS, /e/OS `mimir`, iodéOS `ansuz`), compared with the MediaTek `lk` of the Gigaset GS6 and Teracube 2s.

- **`testkey_rsa2048`** is the only known AVB key present: a single occurrence in every Volla `lk`.
- **Key K0 (RSA-2048), stored right before `testkey_rsa2048`.** As an AVB blob its SHA-256 would be `30ff3647a550f8cb83ddaa715e24acbd5e5014090daea0792147b8123b25b2a8`. It is also in the GS6 and Teracube 2s `lk`: most likely a MediaTek default key.
- **Two keys in MediaTek sample certificates** (`O=Mediatek, ST=Some-State, C=AU`, valid 2015–2035), also present in the GS6 and Teracube 2s `lk`:
  - modulus with SHA-256 `9af8a28bf1096b58751ab5ef5f696c5df3050124bb9fec51bd9bf190d04c618f`;
  - modulus with SHA-256 **`952a0d4b2ce11a057b3da1ba63105da1e4b5e52efab0cb16557ed267370e9506`**.
- **The `ansuz` build 117 is recorded in the Volla device registry (test backend) with `verifiedBootKey` = `952a0d4b2ce11a057b3da1ba63105da1e4b5e52efab0cb16557ed267370e9506`**, i.e. exactly the SHA-256 of the modulus of the second MediaTek sample key. It is not the format used for the other builds, where the value is the SHA-256 of the AVB blob (`22de3994…`). For that build the bootloader therefore attested the MediaTek sample key as root of trust key, through a path other than the standard AVB verification: which one is not known.
- **Consequence for io-wallet:** `952a0d4b…` is not in the blocklist. A device attesting it in the green state would pass the fallback. It is a MediaTek SDK sample key, also present on devices of other manufacturers: adding it to the manufacturer blocklist should be considered, together with `9af8a28b…` and K0 as a precaution.
- **Teracube 2s:** its `lk` holds K0, `testkey_rsa2048` and the /e/OS key `bf7cb6d5…` in three consecutive blocks. If this is a list of keys trusted for AVB, the Teracube 2s would also accept as green an OS signed with the test key. To be verified.
- **Limitation:** the bytes alone do not show which of these keys the bootloader uses for AVB. Establishing it requires disassembling the verification function (`avb_hal_verify_public_key`).

### 2.6 Latest OTA packages (25 December 2026)

**Source:** `https://ota.volla.tech/`, the server used by the VollaOS system updater, with the full OTA packages of every build. For each device I took the latest stable and beta package, plus the two packages dated like the audited factory images (`mimameid` 12.1 of 28 February 2024, `algiz` 14.0 of 24 November 2024): 17 packages in all. The partitions were extracted from the A/B `payload.bin` (on the first generation, from the ZIP) and checked against the SHA-256 recorded in the payload manifest. Script and results: `/Volla_OTA_firmware/` of the notes repository.

| Codename | Package | Build | `vbmeta` key | `testkey_rsa2048` in `lk` | `lk` (SHA-256, start) | `lk` compared with the audit |
|---|---|---|---|:---:|---|---|
| `mimameid` | 12.1 stable 2024-02-28 | — | `testkey_rsa2048` | ✅ | `857ab6ad8e418437` | **identical** (once the 4 KiB padding is removed) |
| `mimameid` | 16.0 beta 2026-06-18 | #28 | `testkey_rsa2048` | ✅ | `a5f97f449b1e95b8` | changed |
| `mimameid` | 16.0 stable 2026-11-23 | #52 | `testkey_rsa2048` | ✅ | `a5f97f449b1e95b8` | changed (same as the beta) |
| `algiz` | 14.0 stable 2024-11-24 | — | `testkey_rsa2048` | ✅ | `0292398f372c7fa4` | **identical** (once the padding is removed) |
| `algiz` | 16.0 beta 2026-06-18 | #22 | `testkey_rsa2048` | ✅ | `cc74c19e9f7c6426` | changed |
| `algiz` | 16.0 stable 2026-10-15 | #38 | `testkey_rsa2048` | ✅ | `cc74c19e9f7c6426` | changed (same as the beta) |
| `vidofnir` | 16.0 beta 2026-06-18 / stable 2026-11-24 | #52 / #77 | `testkey_rsa2048` | ✅ | `3c54e2a11d08e669` | **unchanged** since 14.0 |
| `mimir` | 16.0 beta 2026-06-18 / stable 2026-11-25 | #20 / #45 | `testkey_rsa2048` | ✅ | `047f5f69f90350ed` | changed; **identical to the /e/OS 4.5.1 `lk`** |
| `ansuz` | 16.0 stable 2026-11-24 | #126 | `testkey_rsa2048` | ✅ | `6c50ef0c6d0009e8` | changed; **identical to the iodéOS 7.11 `lk`** |
| `ansuz` | **17.0 beta 2026-12-23** | #27 | `testkey_rsa2048` | ✅ | `6c50ef0c6d0009e8` | same as 16.0 |
| `yggdrasil` | 12.1 beta 2025-06-17 / stable 2026-09-08 | — | `testkey_rsa2048` (`boot.img` footer) | ✅ | `ab3fee31b76916dd` | the same `lk` as the 11.1 build of 2022 (`k63v2_64_bsp`) |
| `yggdrasilx` | 12.1 beta 2025-06-17 / stable 2026-09-08 | — | `testkey_rsa2048` (`boot.img` footer) | ✅ | `8c6a76cb54cdf065` | same in beta and stable |

- **No public build has moved to a production key.** `vbmeta` (or the `boot.img` footer on the first generation) is signed with `testkey_rsa2048` on every build, and every `lk` contains its modulus.
- **The bootloaders were updated, the trusted key was not.** `lk` changed between the audited builds and Android 16 on `mimameid`, `algiz`, `mimir` and `ansuz`; on `vidofnir` it is unchanged. Within each Android version, beta and stable share the same `lk`.
- **The OTA packages match the audited factory images:** for `mimameid` 12.1 and `algiz` 14.0 the OTA `lk` is the audited one, with zero padding to a 4 KiB multiple.
- **Chained keys:** `vbmeta_system` and `vbmeta_vendor` are still signed with `8ed23080…` and `2e3ed216…` on every A/B device. Their rollback index follows the security patch level (for example 2026-11-01 on the November stable builds, 2026-12-01 on the 17.0 beta); the top-level `vbmeta` keeps rollback index 0.
- `build_details_cache.json` on the server has wrong sizes and SHA-256 values for 13 packages out of 15, so it can't be used to check the downloads; the payload manifest hashes were used instead.

## 3. Comparison between OSes on Volla devices

| | VollaOS (7 models) | /e/OS 4.5.1 (`mimir`) | iodéOS 7.11 (`ansuz`) |
|---|---|---|---|
| `vbmeta` key | `testkey_rsa2048` | `testkey_rsa2048` | `testkey_rsa2048` |
| Trusted key in `lk` | `testkey_rsa2048` | `testkey_rsa2048` | `testkey_rsa2048` |
| Chained keys | `75521791…`, `8ed23080…`, `2e3ed216…` (first generation: in `system`/`vendor`, not extracted) | the same as VollaOS | own keys (`0f6bdad7…`, `59209ef4…`) |
| Rollback index | `boot` 0, system and vendor dated; **0 everywhere** on the first generation | **0 everywhere** | `boot` 0, system and vendor 2026-11-01 |
| Expected state | green with a test key | green with a test key | green with a test key |

## 4. Conclusions

1. **Confirmed on all seven models, up to the latest OTA builds (section 2.6):** on every Volla device examined, the `lk` bootloader trusts the public test key `testkey_rsa2048`, and every OS (VollaOS, /e/OS, iodéOS) signs the top-level `vbmeta` with it. The real data in the Volla registry (44 builds out of 45) agree.
2. **The problem lies in the Volla bootloader, not in the OSes.** As long as `lk` only accepts `testkey_rsa2048`, no OS can be green with its own key. Anyone, even with a locked bootloader, can sign with that key an OS that the device boots and attests as green.
3. **In our checks:**
   - **io-wallet:** the hardware key attestation fallback rejects every Volla device, because the AOSP blocklist applies to the green state too. In the standard flow Play Integrity shouldn't pass, because these OSes don't have certified Google services. So Volla devices are not supported today.
   - **ITW Att Auditor:** AOSP test key warning on all of them.
4. **To ask Volla:**
   - whether it plans to ship an `lk` with its own key, i.e. a production AVB key instead of `testkey_rsa2048`;
   - why `ansuz` build 117 attests `952a0d4b…` as its key, i.e. the SHA-256 of the modulus of a MediaTek sample key present in the `lk` (section 2.5);
   - why the chained keys are also the same on every model and on /e/OS.

## 5. Limitations

- I verified that the key's modulus is present in `lk`, not the code that uses it, nor that `lk` is accepted by the preloader through the MediaTek secure boot chain.
- The green state is confirmed by the Volla registry data, not by an attestation export analysed directly.
- Section 2.6 covers the public OTA packages only. Internal or pre-release builds may be signed differently.
- For Volla Phone and Volla Phone X: analysis run by the user with `avb_firmware_audit.py`; I don't have the extracted images. `system` and `vendor` were not analysed, so the part of the chain they hold is not verified.

## 6. Reproduction

```bash
S=/home/user/FP6_eOS_AVB_verification
for d in /home/user/VollaOS_AVB_analysis/images/volla-*; do
  python3 -I $S/verifica_avb.py "$d"
  python3 -I $S/avb_info.py "$d"/vbmeta*.img
  python3 -I /home/user/Murena_relockable_AVB/cerca_chiave_bootloader.py "$d"
done
```

For all seven models, downloading the original packages:

```bash
python3 -I /home/user/OS_firmware_references/avb_firmware_audit.py \
  /home/user/OS_firmware_references/VollaOS_devices_20261213.json --select all --workdir VollaOS_avb_audit
```
