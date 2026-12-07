# AOSP AVB test keys

Working note, updated on December 7, 2026.

## Why they matter

With a locked bootloader the boot state is:
- **green (Verified)** if the OS is signed with a key the bootloader treats as the manufacturer's own;
- **yellow (SelfSigned)** if it is signed with a key set by the user.

For yellow we only accept the allowlisted keys (_only those of GrapheneOS until now_). For green, instead, the key is not checked at all. If a manufacturer signs its builds, or configures its bootloader, with test keys whose private key is public, anyone can sign a modified OS that boots green: verified boot no longer guarantees anything.

The `verifiedBootKey` field of the key attestation holds the SHA-256 of the AVB public key which verified `vbmeta`. Computing the same value for the test keys gives a denylist to check the attestations against. `avbtool info_image` instead shows the SHA-1 of the same blob ("Public key (sha1)"): it is listed too, to compare firmware images.

## Sources

| Source | Version | Content used |
| --- | --- | --- |
| https://android.googlesource.com/platform/external/avb | commit `eaa07ae42689ca27f46bc7b75b298704c231189a` (December 3, 2026) | `test/data/testkey_*.pem` |
| https://android.googlesource.com/platform/build, folders `target/product/security/` and `target/product/gsi/` | `main` and `master`, identical for these folders (last commit `045a3d6`, March 26, 2025) | build test keys (`*.pk8` / `*.x509.pem`) and `gsi/testkey_rsa2048.pem` |
| https://android.googlesource.com/platform/build, tag `android-9.0.0_r1` | `target/product/security/verity.x509.pem` and `verity_key` | legacy verified boot 1.0 key |
| https://github.com/nccgroup/test_avb_key | commit `5dd0742` (September 12, 2024) | keys collected in `sample/aosp/external/avb/test/data/` |
| https://github.com/alltechdev/haha-you-used-testkeys | commit `1d6a3ee` (June 21, 2026) | SHA-1 fingerprint used by its check, keys in `keys/`, device list |

## How they were derived

1. **Clone of the sources**, e.g.:
   ```sh
   git clone --depth 1 https://android.googlesource.com/platform/external/avb
   ```
2. **AVB public key format**, taken from the `avbtool.py` source (`RSAPublicKey.encode()` and `MLDSAPublicKey.encode()`):
   - **RSA:** `uint32 key_num_bits` ‖ `uint32 n0inv` ‖ `n` ‖ `rr`, all big endian, where:
     - `n0inv` = 2³² − n⁻¹ mod 2³²;
     - `rr` = (2^bits)² mod n;
     - `n` and `rr` are `key_num_bits / 8` bytes long.
   - **ML-DSA:** `uint32 length` ‖ raw public key.

   The fingerprint is the SHA-256 of this blob: it is what `avbtool extract_public_key_digest` prints and what the bootloader passes as `androidboot.vbmeta.public_key_digest`. The SHA-1 of the same blob is the one shown by `avbtool info_image`.
3. **Computation, without running downloaded code:**
   - **RSA:** `avbdigest_any.py` reads the modulus with OpenSSL from private or public keys, PEM or DER certificates, PKCS#8 keys and `.avbpubkey` blobs, then rebuilds the AVB blob:
     ```sh
     python3 avbdigest_any.py test/data/testkey_rsa2048.pem
     ```
   - **ML-DSA:** `mldsadigest.py`, with the Python `cryptography` library ≥ 46. It takes the seed from the PKCS#8 private key, derives the public key with `from_seed_bytes` and computes the fingerprints.
4. **Checks:**
   - the official AOSP test `test/avb_slot_verify_unittest.cc` (`Rsa2048TestKey`) expects exactly `22de3994…77c8c` for `testkey_rsa2048.pem`, matching our computation;
   - the SHA-1 used by the `haha-you-used-testkeys` repository to detect the "AOSP testkey" (`cdbb77177f731920bbe0a0f94f84d9038ae0617d`) matches our SHA-1 of `testkey_rsa2048`;
   - the modulus of `testkey_rsa4096` starts with `d804afe3d3846c7e…`, the same quoted in the Fairphone forum thread.

## 1. AVB test keys (`external/avb/test/data/`)

| Key | Algorithm | SHA-256 (`verifiedBootKey`) | SHA-1 (`avbtool info_image`) |
| --- | --- | --- | --- |
| `testkey_rsa2048.pem` | RSA 2048 | `22de3994532196f61c039e90260d78a93a4c57362c7e789be928036e80b77c8c` | `cdbb77177f731920bbe0a0f94f84d9038ae0617d` |
| `testkey_rsa2048_2.pem` | RSA 2048 | `2bed47451bc698e9e82d92a6668bd03ab6cf8dd1a144341cb7f426f20b2879cf` | `6474a3f23259eaee2a5d885fa0869b0baba63712` |
| `testkey_rsa4096.pem` (also `testkey_rsa4096_pub.pem`) | RSA 4096 | `7728e30f50bfa5cea165f473175a08803f6a8346642b5aa10913e9d9e6defef6` | `2597c218aae470a130f61162feaae70afd97f011` |
| `testkey_rsa8192.pem` | RSA 8192 | `e15e2365469ce672a91d02cc8d9c2f29b787481e574d3b56ac774153d7ced614` | `5227b569de003adc7f8ec3fc03e05dfbd969abad` |
| `testkey_mldsa65.pem` | ML-DSA-65 | `0e84a0f0725841b15919a9db89705791c13d39be002516d2481dec3ed3f2b6ce` | `8c9fdad9320bcf548d6367c20fdc71c14dd5b227` |
| `testkey_mldsa87.pem` | ML-DSA-87 | `2ec52b1617dfd35327a766571a410c46a5d3299d2d0f858300a49bd614a8df21` | `a30172810d75ae08679102fcd36905003db8d5e8` |
| `testkey_cert_pik.pem` (formerly `testkey_atx_pik.pem`) | RSA 4096 | `ce464c0fefc023760adc3fe0207c282d337e1b91e3df7ab4fee43fcd620db46d` | `45ed5cba8dd4e2edbdd641f8690d3aabf5a10179` |
| `testkey_cert_psk.pem` (formerly `testkey_atx_psk.pem`) | RSA 4096 | `7ec02ee1be696366f3fa91240a8ec68125c4145d698f597aa2b3464b59ca7fc3` | `8adad1c1270df79cd3a7de181a921bcab313df20` |
| `testkey_cert_puk.pem` (formerly `testkey_atx_puk.pem`) | RSA 4096 | `c608ffa5e7ee92984f4486e03088440c360cf315ec6a5f52aef790cb30efcec9` | `dbab921742b2da3929bfac7f93d6557c9cc4fdd1` |
| `testkey_cert_prk.pem` (formerly `testkey_atx_prk.pem`) | RSA 4096 | `86b04a9d62807fda80cbf445118e8a4a73aa5937283b49e018e432dd8e3a76a1` | `36ef96c071f6a65e229eb7c6d7f5d51ca88064d9` |

Notes:
- **The most relevant** are `testkey_rsa4096` and `testkey_rsa2048`. In the AOSP build system:
  - `testkey_rsa4096` is the default `vbmeta` key when `BOARD_AVB_KEY_PATH` is not set (`core/Makefile`: "If key path isn't specified, use the 4096-bit test key");
  - `testkey_rsa2048` is the key of the debug boot images (`BOARD_AVB_BOOT_TEST_KEY_PATH`, `BOARD_AVB_VENDOR_BOOT_TEST_KEY_PATH`);
  - the GSI configuration (`target/board/BoardConfigGsiCommon.mk`) signs `boot` with `testkey_rsa4096` and the chained `system` partition with `testkey_rsa2048`.
- **The `testkey_cert_*` keys** are the `libavb_cert` test keys: product, intermediate, unlock and root. They used to be named `testkey_atx_*`: the copies with the old names collected by NCC are identical. They don't sign `vbmeta` directly.
- **The ML-DSA fingerprints** are computed but not compared with an AOSP reference value: the AVB tests don't contain one.

## 2. Other AOSP test keys (`platform/build`)

### `target/product/gsi/testkey_rsa2048.pem`

| Key | Algorithm | SHA-256 (`verifiedBootKey`) | SHA-1 (`avbtool info_image`) |
| --- | --- | --- | --- |
| `target/product/gsi/testkey_rsa2048.pem` | RSA 2048 | `002fe7ff2d694978ae72584a516912132e7c257202119c791d83e350c5c2f87d` | `0067a13568ab352512498699718edcb7739547d4` |

- **It was missing from the previous version.** It is an RSA private key published in AOSP, different from the AVB `testkey_rsa2048`.
- It is the same key NCC calls `testkey_rsa2048_gsi.pem`: the files are byte for byte identical.
- I couldn't find where the build system uses it: it doesn't appear in `core/Makefile`, `core/config.mk`, the GSI configuration or the `Android.bp` of its folder. It must be considered compromised anyway.

### `target/product/security/`: build test keys

These are the keys AOSP uses to sign the system apps and the updates of development builds, the ones for which the build fingerprint reports `test-keys`. Both the private key (`.pk8`) and the certificate (`.x509.pem`) are published. They are not meant for AVB: the AVB-format fingerprints only matter in case a manufacturer reused them as boot keys.

| Key | Algorithm | SHA-256 (AVB format) | SHA-1 (AVB format) |
| --- | --- | --- | --- |
| `testkey` | RSA 2048 | `77d6f842ad7a91bf6818ac72dd0f9d6a81e298f7677fe4ff12c05c73575ec2fa` | `de54aa1af52911063fc680e6cc1edaf3aa4d7b1d` |
| `platform` | RSA 2048 | `ec89a334185d0e5ecd7cd89fbae289449d3181329dcca7378eaaacff02339b7c` | `ca0241911b82554f02186b34cbacd288c291b6b9` |
| `shared` | RSA 2048 | `b73b0be0cb60879844ab32d2c63319ee62a639ebd46035d74efb0d58957aa2e9` | `9f3ef96c0341b256736d98994957dc65f29607a2` |
| `media` | RSA 2048 | `05b41893c4c223aac8efc3fea622e3613f5ad0b11d375d4651c63a2f99f6cb38` | `1375135495c3b04e5c8875d1bd88c90459f5d519` |
| `networkstack` | RSA 4096 | `044bf2c0da30ee94f16845c818a619f61c0b836a2b71697ccc5d67c2da387df2` | `561c2aac57a3e097260a000a029f9d51f9510d87` |
| `nfc` | RSA 4096 | `5875ecfe5a5f8d8c88662eb6efa7fc48a08dfa8f94fb9ce2652ddbf474d9ffbe` | `5317de5f48ac291b608f0db479286a3cdbdcc0b5` |
| `bluetooth` | RSA 4096 | `16cf038c37c6663fbc74c540410f92de48ce9b6a0177831d6c73a949bc717397` | `a77607b0b833c399eeb20903ee3c6a7f794cae64` |
| `sdk_sandbox` | RSA 2048 | `1bbf8e310f1fb2f46cbb78a02dae49a072defca60ed34c7b94297ff47b1ab352` | `1162af79cbe64f1f4f1301a3457587aa2c183c4e` |
| `cts_uicc_2021` | RSA 2048 | `e4d54d1a30ddcba2007b3a36e3d53cb08d7dd9b5c9fd3a0af537e87bfebf903f` | `5fd614b5e2e777db218de7100826ec77f0e03dfd` |

`fsverity-release.x509.der` is in the same folder, but only its certificate is published, not the private key: it is not a compromised key and I left it out.

### Legacy `verity` key (verified boot 1.0)

| Key | Algorithm | SHA-256 (AVB format) | SHA-1 (AVB format) |
| --- | --- | --- | --- |
| `verity` (`target/product/security/verity.x509.pem`, tag `android-9.0.0_r1`) | RSA 2048 | `f1b00f9e0c4d74798f64b401becb120ad1acf06ecc4e040ef3715fac34a79bac` | `a2f6b39736e8b9feb23d331d44e017dd69e212be` |

- It is the test key of the first version of verified boot, used before AVB (up to about Android 9) and later removed from AOSP. Its private key (`verity.pk8`) and its public key in verity format (`verity_key`) were published.
- On devices with verified boot 1.0 I'm not sure in which format the bootloader reports `verifiedBootKey`: the AVB-format fingerprint may not match. It should be taken as a reference, not as a verified value.
- In any case it only concerns devices running Android 9 or earlier, already excluded from our fallback, which requires an app attest key.

## 3. Manufacturers' test keys collected by NCC Group

NCC found them on GitHub and ships them with its tool. They are not from AOSP but from phone or chip manufacturers, and their private keys are public.

| Key (NCC file name) | Algorithm | SHA-256 (`verifiedBootKey`) | SHA-1 (`avbtool info_image`) |
| --- | --- | --- | --- |
| `testkey_rsa2048_oneplus.pem` | RSA 2048 | `dbf708886f651c2f87872822862da5557a7b04b2be6e72d4534780279a2f8116` | `f7102c34258d8fb9d4bcd6ee79f9d68280e22261` |
| `testkey_rsa4096_oneplus.pem` | RSA 4096 | `cf2f0bc143c118fe0075574ae952bac295b99045c2b2557566f176f48644da5f` | `60daed9eaef7456fd487433866a56d597f25b326` |
| `testkey_rsa4096_realtek.pem` | RSA 4096 | `ec2647574df2ea01127ee210f838965daa884e61888c49bbf6a9c59457f46b89` | `9e029aa584ff4c621328e6a5e7d5678ca647dfe6` |
| `sign_key.pem` (origin not stated) | RSA 4096 | `f2cfc4f17ccc67ac11e6223ca6a2594decf865603aed8895adb68c868e77ee47` | `084dc7bce10b43a5e26e380360aa38c664aa0cdc` |

The `haha-you-used-testkeys` repository also contains the private keys generated by the tool for `boot`, `vbmeta_system` and `vbmeta_vendor`. I left them out: they sign chained partitions, not `vbmeta`, so they never appear as `verifiedBootKey`.

## Matches found

All the fingerprints were compared with 57 distinct AVB keys:
- ITW ATT Auditor samples;
- Volla registry;
- CalyxOS list;
- GrapheneOS list.

| Test key | Where it appears | Boot state |
| --- | --- | --- |
| `testkey_rsa2048` (`22de3994…`) | **All the VollaOS builds** in the Volla registry (algiz, ansuz, mimameid, mimir, vidofnir): 44 builds out of 45 | green |

None of the other keys found appears among the known ones.

- **Volla:** the "same AVB key for all devices" we noticed is the public AOSP test key, and those builds are green. The bootloader of the Volla devices therefore treats the test key as the manufacturer's key. The only build with a different key, ansuz 117 with `952a0d4b…`, was the anomaly we flagged: it is probably the only one signed with a non-test key.
- **Other devices with `testkey_rsa2048`**, according to the `haha-you-used-testkeys` repository:
  - tested: Tiq Mini M5 and Qin F21 Pro (MediaTek MT6761);
  - listed as confirmed but not tested: Zinwa Q25 and Doov R77.
  
  The repository exists precisely to exploit this weakness: it re-signs `boot`, `system` and `vendor` of these devices, e.g. with Magisk, while keeping the bootloader locked and the boot state green.
- **Fairphone:** in the forum thread (https://forum.fairphone.com/t/bootloader-avb-keys-used-in-roms-for-fairphone-3-4/83448), April to September 2022, `vbmeta` is reported as signed with `testkey_rsa4096` (modulus `d804afe3…`) in:
  - iodéOS for FP3 (`iode-2.4-20220401-FP3`);
  - iodéOS for FP4 (`iode-2.4-20220401-FP4`), which switched to its own key from build `iode-2.4-20220405-FP4`;
  - **stock Fairphone OS for FP4** (`FP4.FP3R.A.099.20220112`), still confirmed in September 2022.
  
  For /e/OS the thread only reports that no yellow warning is shown on FP4, which by itself doesn't prove the use of the test key. Our samples contain no Fairphone 3 or 4 running the stock OS, so we don't know whether this is still the case. The Fairphone 6 running /e/OS and the CalyxOS keys for FP4, FP5 and FP6 are not test keys.

## Limits

- **A denylist would exclude devices on sale:** today all the Volla devices running VollaOS, the MediaTek devices listed by the `haha` repository and probably the Fairphone 3 and 4, if the stock OS still uses the test keys. It is a policy decision.
- **Not every bootloader reports the SHA-256 of the AVB key in `verifiedBootKey`.** Pixel and GrapheneOS do, and the Volla registry confirms it for Volla, but some manufacturers report other values, e.g. certificate fingerprints or zeros. A sample would be needed to confirm it for the Fairphone 3 and 4.
- **The manufacturers' list is not complete:** the test keys of chip and phone manufacturers circulate in the sources given to the manufacturers and appear on GitHub only when someone publishes them. Here there are only those collected by NCC.
