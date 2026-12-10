# AVB verification of the /e/OS 4.5.1 (Android 16) build for Fairphone 6

**Analysis date:** 30 November 2026
**Subject:** whether the `verifiedBootKey` / `verifiedBootHash` (Root of Trust of a Fairphone 6 device) match the images in the /e/OS 4.5.1 factory package for FP6
**Outcome:** ✅ **Full match.** Both the key and the vbmeta digest match the analysed images.

---

## 1. Input values

| Field | Value |
|---|---|
| `verifiedBootKey` | `9ba0f20d964e0c638028acdac09a7f4675f12f295861512ef88d9b11a3f45094` |
| `verifiedBootHash` | `8a8eaa3480942a75aa863d566bd25993e882741aebc58b0dcfaf2587face9683` |
| Expected build | /e/OS 4.5.1 (Android 16), Fairphone 6 (FP6) |
| Image source | Official /e/OS 4.5.1 factory package for FP6 (`https://images.ecloud.global/official/FP6/`), extracted and supplied by the user |

> Note: the images were supplied already extracted. I did not download them from the /e/OS server myself, because the domain was not reachable from the analysis environment.

## 2. Analysed files

| File | Size (bytes) | File SHA-256 |
|---|---:|---|
| `vbmeta.img` | 12,288 | `bab04d60551e93f84032aab14a086d4f8d9da59cb6cac61c3d5bf832ea534721` |
| `boot.img` | 100,663,296 | `8fe0abd5d51b1ea86bddf43328e8de7adab701363fc2e87d470bb7568ab849c8` |
| `init_boot.img` | 8,388,608 | `3c4a47a41b7135fc0ec1276fbe74c6719030853c72a993a9f8e3b558f08dc4ad` |
| `recovery.img` | 104,857,600 | `900b4c85863a5b7b4c932f73ddbe6d67a0db9bb798c768cce21aa11c14d25795` |
| `vbmeta_system.img` | 4,096 | `fe7497f0aa66e017221b07deeda10a2d7878801a83e8adc7714399245f15fd25` |

## 3. Method

For the checks I reimplemented AVB 2.0 parsing in Python, using only the standard library. The logic is the same as `avbtool` / `libavb`.

1. **Reading the vbmeta structures.**
   - `vbmeta.img` and `vbmeta_system.img` start directly with the `AVB0` header.
   - `boot`, `init_boot` and `recovery` carry an `AVBf` footer in their last 64 bytes. The footer gives the original image size and the location of the vbmeta.
2. **Public key extraction.** The key sits in the auxiliary block, at offset `256 + authentication_data_block_size + public_key_offset`. It is an AVB-format blob: `num_bits`, `n0inv`, modulus, `rr`.
3. **verifiedBootKey.** Computed as the SHA-256 of the top-level vbmeta public-key blob. This is the same value as `sha256sum avb_pkmd.bin`.
4. **Signature of each vbmeta.**
   - I recompute SHA-256(header ‖ auxiliary block) and compare it with the stored hash.
   - I verify the RSA-4096 PKCS#1 v1.5 signature (exponent 65537) with the embedded key.
5. **Chain partitions.** For each chain descriptor in `vbmeta.img` I check that the chained partition's key matches, byte for byte, the key pinned in the descriptor.
6. **Image hashes.** For *hash* descriptors I compute SHA-256(salt ‖ first `image_size` bytes) and compare it with the stored digest.
7. **verifiedBootHash (vbmeta digest).** The SHA-256 of the concatenated vbmeta blobs (header + auth block + aux block), in chain-descriptor order. This is the same calculation as `avbtool calculate_vbmeta_digest` and `libavb`, and it is the value exposed as `ro.boot.vbmeta.digest`:

   ```
   SHA-256( vbmeta ‖ boot ‖ init_boot ‖ recovery ‖ vbmeta_system )
   ```

## 4. Results

### 4.1 Verified boot key

| Check | Result |
|---|---|
| vbmeta algorithm | `SHA256_RSA4096` (1,032-byte key blob) |
| SHA-256(public key of `vbmeta.img`) | `9ba0f20d964e0c638028acdac09a7f4675f12f295861512ef88d9b11a3f45094` |
| SHA-1(public key), as shown by `avbtool info_image` | `218ab5fb495613e6b62498bf2eb86078bc3cf6b9` |
| Comparison with `verifiedBootKey` | ✅ **MATCH** |
| `vbmeta.img` flags | `0` (verification and hashtree enabled) |

### 4.2 Chain of trust

`vbmeta.img` delegates four partitions through chain descriptors, all with the **same key** `9ba0f2…5094`:

| Chained partition | Rollback index location | vbmeta signature | Key = pinned key | Rollback index | Image hash |
|---|:---:|:---:|:---:|---|:---:|
| `boot` | 3 | ✅ | ✅ | 1793836800 (2026-11-05 00:00 UTC) | ✅ |
| `init_boot` | 4 | ✅ | ✅ | 1793836800 (2026-11-05 00:00 UTC) | ✅ |
| `recovery` | 1 | ✅ | ✅ | 1 | ✅ |
| `vbmeta_system` | 2 | ✅ | ✅ | 1793836800 (2026-11-05 00:00 UTC) | n/a (descriptors only) |

The top-level `vbmeta.img` signature is ✅ valid.

### 4.3 Hashes of images with an AVB footer

| Image | Original size (bytes) | Salted SHA-256 digest | Result |
|---|---:|---|:---:|
| `boot` | 35,778,560 | `0cf52d9d84f0f00b53dd508315447cab94dab5b6abeb2294653b2ee9e07df99f` | ✅ |
| `init_boot` | 2,879,488 | `5e013d779776e252fb6438a7a691cc395ef95f031fc66fa34fd0841a21be0ba5` | ✅ |
| `recovery` | 18,472,960 | `58419207efc135f10cace96fc68cb670e7c2333968c285dd4696c584582e2ad4` | ✅ |

### 4.4 vbmeta digest (verifiedBootHash)

| vbmeta blob | Size (bytes) | SHA-256 of the individual blob |
|---|---:|---|
| `vbmeta` | 9,088 | `982b1bea58f62e506acb90c9d03ec71dbc14e1dfd36b77a46f50ddb413e0bd8c` |
| `boot` | 2,304 | `f29131bb3f55a4fd5b26d2f6d003c0584058df7db562ceae11a182909641e7d6` |
| `init_boot` | 2,304 | `df865784021a1b2d6a4ea84a53582c5f86d5f2037493a8de0ef8db4896b8a033` |
| `recovery` | 2,240 | `2e3929e9d6f3d3b163d749040fa37a744332b229fa57b3ef75ce6af3810b5b96` |
| `vbmeta_system` | 3,904 | `6b9fc8fd9f96b12aba1488925bd4acf74db53be015bf563ff21912cb041d0568` |

| Check | Value |
|---|---|
| Computed digest | `8a8eaa3480942a75aa863d566bd25993e882741aebc58b0dcfaf2587face9683` |
| Supplied `verifiedBootHash` | `8a8eaa3480942a75aa863d566bd25993e882741aebc58b0dcfaf2587face9683` |
| Result | ✅ **MATCH** |

## 5. vbmeta contents (reference)

### 5.1 Partitions protected directly by `vbmeta.img`

| Partition | Type | Size (bytes) | Digest / root hash (SHA-256) |
|---|---|---:|---|
| `dtbo` | hash | 21,194,086 | `a3c28e9b034ccf67bc20d17d42b658acd04bf5ba9b495557ce32a17a28d17e00` |
| `vendor_boot` | hash | 15,339,520 | `13011a2db5071d4a2240256bf73730002c7fc7428c9214bbeec435e05e7e8aa4` |
| `odm` | hashtree | 548,864 | `f3d462db10b7ba457a67863cb638eba1e49b282cc303fb8860093f3811164caf` |
| `system_dlkm` | hashtree | 6,975,488 | `f4bdb547d5f6485b013c626b7231569b951e35d95816dc1e9f30bb83c6229710` |
| `vendor` | hashtree | 807,424,000 | `42a8ea776aba03004f14113616f7288e61ac7fa60b8ffb692164351dee1a46ad` |
| `vendor_dlkm` | hashtree | 31,703,040 | `5399e84f14d87400e216c4c05df6d9fe51ba9a57f122a67bb90b536edc8509c6` |

### 5.2 Partitions protected by `vbmeta_system.img`

| Partition | Type | Size (bytes) | Digest / root hash (SHA-256) |
|---|---|---:|---|
| `pvmfw` | hash | 761,856 | `80711c9783f6179f19388173c3f7938142246c6436fe87eebc6e7c5235830410` |
| `product` | hashtree | 465,985,536 | `8d8b6a8000064401203c3d58fd9daa4ecf5aedcc1e41cd2392deca377656fc29` |
| `system` | hashtree | 1,041,690,624 | `03ffa6159e8ec70c8abcb835f17cc66dfe8eaa7f4b305d6ffd3c5100ec8db95b` |
| `system_ext` | hashtree | 302,837,760 | `3f3380d2f475e0f596b9ee55bff26c3243a04146a10a34f8db3a52297d8c7e70` |

### 5.3 Build properties

| Property | Value |
|---|---|
| Fingerprint (all partitions) | `Fairphone/FP6/FP6:16/FP6.QREL.16.115.0/WS1R:user/release-keys` |
| OS version | 16 |
| Security patch `system`, `system_ext`, `product` | 2026-11-01 |
| Security patch `vendor` | 2026-10-05 |
| Signing tool (release string) | `avbtool 1.3.0` |

## 6. Conclusions

1. **The `verifiedBootKey` matches** the public key that signs this build's `vbmeta.img`. The device bootloader therefore uses as its root of trust the key /e/OS uses to sign its FP6 builds.
2. **The `verifiedBootHash` matches** the vbmeta digest of this build. The device therefore booted *exactly* the /e/OS 4.5.1 FP6 vbmeta set, not some other build signed with the same key.
3. **The entire AVB chain of the supplied images is intact.** Signatures are valid, chained keys match the pinned keys, and the hashes of `boot`, `init_boot` and `recovery` match.

## 7. Limitations and caveats

- **Hashtree partitions not recomputed.** I did not recompute offline the hashtrees of `system`, `system_ext`, `product`, `vendor`, `odm` and `*_dlkm`, or the hashes of `dtbo`, `vendor_boot` and `pvmfw`, because those images were not available. The digest still covers their root hashes, and on the device dm-verity rejects mismatching blocks at runtime.
- **Trustworthiness of the input values.** The conclusion is only as good as the source of `verifiedBootKey` and `verifiedBootHash`. To be reliable they must come from **hardware key attestation** (TEE or StrongBox) with:
  - a certificate chain verified up to the Google root;
  - `deviceLocked = true` and `verifiedBootState = VERIFIED`.

  A value read from `ro.boot.vbmeta.digest` is only self-reported by the OS.
- **Key ownership.** I did not independently compare the key `9ba0f2…5094` against a fingerprint officially published by /e/OS (Murena). The match proves that this key is the one signing the analysed factory package. The package, in turn, was supplied as coming from the official server.
- **Independent implementation.** I ran the checks with a Python reimplementation of the AVB format, not with `avbtool`. For a cross-check, use the `avbtool` commands in section 8.

## 8. Reproduction

Put the five images in the same folder, named `vbmeta.img`, `boot.img`, `init_boot.img`, `recovery.img` and `vbmeta_system.img`.

**Attached script** (`verifica_avb.py`, Python standard library only; script SHA-256: `2b17972848df57fab8c214130d11a774bd32a53985a57bd63b3151ef8d900bf2`; its output messages are in Italian):

```bash
python3 -I verifica_avb.py ./images \
  9ba0f20d964e0c638028acdac09a7f4675f12f295861512ef88d9b11a3f45094 \
  8a8eaa3480942a75aa863d566bd25993e882741aebc58b0dcfaf2587face9683
```

Output obtained:

```
vbmeta.img  firma: OK  flags=0
  sha256(chiave pubblica) = 9ba0f20d964e0c638028acdac09a7f4675f12f295861512ef88d9b11a3f45094
  confronto con verifiedBootKey: CORRISPONDE
boot.img  firma: OK  chiave = quella fissata nel chain descriptor: sì  rollback_index=1793836800
  hash dell'immagine (35778560 byte): OK
init_boot.img  firma: OK  chiave = quella fissata nel chain descriptor: sì  rollback_index=1793836800
  hash dell'immagine (2879488 byte): OK
recovery.img  firma: OK  chiave = quella fissata nel chain descriptor: sì  rollback_index=1
  hash dell'immagine (18472960 byte): OK
vbmeta_system.img  firma: OK  chiave = quella fissata nel chain descriptor: sì  rollback_index=1793836800

vbmeta digest (VerifiedBootHash) = 8a8eaa3480942a75aa863d566bd25993e882741aebc58b0dcfaf2587face9683
  confronto con verifiedBootHash: CORRISPONDE

RISULTATO: tutto coerente
```

**Cross-check with `avbtool`** (from AOSP `platform/external/avb`):

```bash
avbtool info_image --image vbmeta.img
avbtool verify_image --image vbmeta.img --follow_chain_partitions
avbtool calculate_vbmeta_digest --image vbmeta.img --hash_algorithm sha256
```

**On the device**, if reachable via adb:

```bash
adb shell getprop ro.boot.vbmeta.digest        # expected: 8a8eaa34…ce9683
adb shell getprop ro.boot.verifiedbootstate    # expected: green
adb shell getprop ro.boot.vbmeta.device_state  # expected: locked
```
