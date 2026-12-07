# AOSP AVB test keys

Working note, updated on December 7, 2026.

## Why they matter

With a locked bootloader the boot state is:
- **green (Verified)** if the OS is signed with a key the bootloader treats as the manufacturer's own;
- **yellow (SelfSigned)** if it is signed with a key set by the user.

For yellow we only accept the allowlisted keys (GrapheneOS until now). For green, instead, the key is not checked at all. If a manufacturer signs its builds, or configures its bootloader, with the **public AOSP test keys**, anyone can sign a modified OS that boots green: verified boot no longer guarantees anything.

The `verifiedBootKey` field of the key attestation holds the SHA-256 of the AVB public key which verified `vbmeta`. Computing the same value for the AOSP test keys gives a denylist to check the attestations against.

## Source

- Repository: https://android.googlesource.com/platform/external/avb
- Commit: `eaa07ae42689ca27f46bc7b75b298704c231189a` (December 3, 2026)
- Folder: `test/data/`, files `testkey_*.pem`

## How they were derived

1. **Clone of the AVB sources:**
   ```sh
   git clone --depth 1 https://android.googlesource.com/platform/external/avb
   ```
2. **AVB public key format**, taken from the `avbtool.py` source (`RSAPublicKey.encode()` and `MLDSAPublicKey.encode()`):
   - **RSA:** `uint32 key_num_bits` ‖ `uint32 n0inv` ‖ `n` ‖ `rr`, all big endian, where:
     - `n0inv` = 2³² − n⁻¹ mod 2³²;
     - `rr` = (2^bits)² mod n;
     - `n` and `rr` are `key_num_bits / 8` bytes long.
   - **ML-DSA:** `uint32 length` ‖ raw public key.

   The fingerprint is the SHA-256 of this blob: it is what `avbtool extract_public_key_digest` prints and what the bootloader passes as `androidboot.vbmeta.public_key_digest`.
3. **Computation, without running `avbtool.py`:**
   - **RSA:** public key extracted with OpenSSL, then `avbdigest.py`, which rebuilds the blob from the modulus:
     ```sh
     openssl pkey -in test/data/testkey_rsa2048.pem -pubout -out testkey_rsa2048.pub.pem
     python3 avbdigest.py testkey_rsa2048.pub.pem
     ```
   - **ML-DSA:** `mldsadigest.py`, with the Python `cryptography` library ≥ 46. It takes the seed from the PKCS#8 private key, derives the public key with `from_seed_bytes` and computes the fingerprint.
4. **Check:** the official AOSP test `test/avb_slot_verify_unittest.cc` (`Rsa2048TestKey`) expects exactly `22de3994…77c8c` for `testkey_rsa2048.pem`, matching our computation. The modulus of `testkey_rsa4096` starts with `d804afe3d3846c7e…`, the same quoted in the Fairphone forum thread.

## List

| Key (`test/data/`) | Algorithm | AVB fingerprint (`verifiedBootKey`) |
| --- | --- | --- |
| `testkey_rsa2048.pem` | RSA 2048 | `22de3994532196f61c039e90260d78a93a4c57362c7e789be928036e80b77c8c` |
| `testkey_rsa2048_2.pem` | RSA 2048 | `2bed47451bc698e9e82d92a6668bd03ab6cf8dd1a144341cb7f426f20b2879cf` |
| `testkey_rsa4096.pem` (also `testkey_rsa4096_pub.pem`) | RSA 4096 | `7728e30f50bfa5cea165f473175a08803f6a8346642b5aa10913e9d9e6defef6` |
| `testkey_rsa8192.pem` | RSA 8192 | `e15e2365469ce672a91d02cc8d9c2f29b787481e574d3b56ac774153d7ced614` |
| `testkey_mldsa65.pem` | ML-DSA-65 | `0e84a0f0725841b15919a9db89705791c13d39be002516d2481dec3ed3f2b6ce` |
| `testkey_mldsa87.pem` | ML-DSA-87 | `2ec52b1617dfd35327a766571a410c46a5d3299d2d0f858300a49bd614a8df21` |
| `testkey_cert_pik.pem` | RSA 4096 | `ce464c0fefc023760adc3fe0207c282d337e1b91e3df7ab4fee43fcd620db46d` |
| `testkey_cert_psk.pem` | RSA 4096 | `7ec02ee1be696366f3fa91240a8ec68125c4145d698f597aa2b3464b59ca7fc3` |
| `testkey_cert_puk.pem` | RSA 4096 | `c608ffa5e7ee92984f4486e03088440c360cf315ec6a5f52aef790cb30efcec9` |
| `testkey_cert_prk.pem` | RSA 4096 | `86b04a9d62807fda80cbf445118e8a4a73aa5937283b49e018e432dd8e3a76a1` |

Notes on the list:
- **The most relevant** are `testkey_rsa4096` and `testkey_rsa2048`. In the AOSP build system (`build/make/core/Makefile`, `main` branch):
  - `testkey_rsa4096` is the default `vbmeta` key when `BOARD_AVB_KEY_PATH` is not set ("If key path isn't specified, use the 4096-bit test key");
  - `testkey_rsa2048` is the key used for the debug boot images (`BOARD_AVB_BOOT_TEST_KEY_PATH` and `BOARD_AVB_VENDOR_BOOT_TEST_KEY_PATH`).
- **The `testkey_cert_*` keys** are the `libavb_cert` test keys (formerly "ATX"): product, intermediate, unlock and root. They don't sign `vbmeta` directly, but including them costs nothing.
- **The ML-DSA fingerprints** are computed but not compared with an AOSP reference value: the AVB tests don't contain one.

## Matches found

The fingerprints were compared with 57 distinct AVB keys:
- ITW ATT Auditor samples;
- Volla registry;
- CalyxOS list;
- GrapheneOS list.

| Test key | Where it appears | Boot state |
| --- | --- | --- |
| `testkey_rsa2048` (`22de3994…`) | **All the VollaOS builds** in the Volla registry (algiz, ansuz, mimameid, mimir, vidofnir): 44 builds out of 45 | green |

- **Volla:** the "same AVB key for all devices" we noticed is the public AOSP test key, and those builds are green. The bootloader of the Volla devices therefore treats the test key as the manufacturer's key. The only build with a different key, ansuz 117 with `952a0d4b…`, was the anomaly we flagged: it is probably the only one signed with a non-test key.
- **Fairphone:** in the forum thread (https://forum.fairphone.com/t/bootloader-avb-keys-used-in-roms-for-fairphone-3-4/83448), April to September 2022, `vbmeta` is reported as signed with `testkey_rsa4096` (modulus `d804afe3…`) in:
  - iodéOS for FP3 (`iode-2.4-20220401-FP3`);
  - iodéOS for FP4 (`iode-2.4-20220401-FP4`), which switched to its own key from build `iode-2.4-20220405-FP4`;
  - **stock Fairphone OS for FP4** (`FP4.FP3R.A.099.20220112`), still confirmed in September 2022.
  
  For /e/OS the thread only reports that no yellow warning is shown on FP4, which by itself doesn't prove the use of the test key. Our samples contain no Fairphone 3 or 4 running the stock OS, so we don't know whether this is still the case. The Fairphone 6 running /e/OS and the CalyxOS keys for FP4, FP5 and FP6 are not test keys.

## Limits

- **A denylist would exclude devices on sale:** today all the Volla devices running VollaOS, and probably the Fairphone 3 and 4, if the stock OS still uses the test keys. It is a policy decision.
- **Not every bootloader reports the SHA-256 of the AVB key in `verifiedBootKey`.** Pixel and GrapheneOS do, and the Volla registry confirms it for Volla, but some manufacturers report other values, e.g. certificate fingerprints or zeros. A sample would be needed to confirm it for the Fairphone 3 and 4.
- **The chip vendors' test keys are not covered** (e.g. Qualcomm or MediaTek): they are in the sources given to the phone manufacturers, not in AOSP, so they don't appear here.
