# AVB comparison: /e/OS 4.5.1 vs stock Fairphone OS FP6.QREL.16.115.0 (Fairphone 6)

**Analysis date:** 10 December 2026
**Subject:** AVB keys and vbmeta of the official /e/OS 4.5.1 build for Fairphone 6 compared with those of the stock Fairphone build with the same build number
**Outcome:** ❌ **Different keys.** The two builds are signed with distinct AVB keys. The `verifiedBootKey` of the Fairphone 6 running /e/OS (`9ba0f20d…5094`) is the /e/OS key, not the Fairphone key.

This note extends the /e/OS build verification (`avb-verification-eos-4.5.1-FP6_EN.md`, 30 November 2026). The /e/OS values are taken from that note.

---

## 1. Image sources

| Build | Factory package | Source |
|---|---|---|
| /e/OS 4.5.1 (Android 16) | official /e/OS package for FP6 | `https://images.ecloud.global/official/FP6/` |
| Fairphone OS FP6.QREL.16.115.0 (Android 16) | official Fairphone package | Fairphone support page *How to manually install Android on your Fairphone* (`https://support.fairphone.com/hc/en-us/articles/18896094650513`) |

In both cases the user downloaded the package and supplied me with its five partitions, already extracted. I did not download the packages myself.

### 1.1 Analysed stock files

| File | Size (bytes) | File SHA-256 |
|---|---:|---|
| `vbmeta.img` | 12,288 | `9c809d3333dc543fd2e072626eec73f5fb4ca77ba704627df171723ddb23a2ac` |
| `boot.img` | 100,663,296 | `3ddff8e5cc1ef03f077dfd9660b9d638683bcacdfea17f0ec8f5fe07fb563a3a` |
| `init_boot.img` | 8,388,608 | `c343ff11d45c9fb5b8cf7023673474b917ed0ab0056c6f224ba49ff74eb28c45` |
| `recovery.img` | 104,857,600 | `d6181447f050d2ca3f5f0c103d787d4cda3be42c2791237547bc20b782adcbb4` |
| `vbmeta_system.img` | 4,096 | `cf2b9f77c6b6b5d0bec0d40dd99612cdc00c6d43dd1b9f6eb24c6acb5b30899e` |

The /e/OS files are listed in section 2 of the 30 November note.

## 2. Method

Same procedure as the /e/OS note, with the same scripts (Python standard library only):

- `verifica_avb.py` checks the signatures of every vbmeta, the chain partition keys and the hashes of `boot`, `init_boot` and `recovery`, and computes the vbmeta digest.
- `avb_info.py` lists the descriptors (properties, hash, hashtree, chain) and the key fingerprints, for the comparison tables.

## 3. Results for the stock build

`verifica_avb.py` on the stock build gives **RISULTATO: tutto coerente** (all consistent). All signatures are valid, the chained keys match the keys pinned in the descriptors, and the hashes of the three images with a footer match.

| Check | Stock value |
|---|---|
| vbmeta algorithm | `SHA256_RSA4096` (1,032-byte key blob), flags `0` |
| SHA-256(public key of `vbmeta.img`) = expected `verifiedBootKey` | `c8677eb0a60727bccb4ab2bb9b7b156a94a7b729e4720fa21194122e39248177` |
| SHA-1(public key), as shown by `avbtool info_image` | `144c2996abf085470d5040b3b85d349191134d19` |
| vbmeta digest = expected `verifiedBootHash` | `854196594b383a3852f94d4c06696ad0ea676dac56e2a8f6076bf09bbadc68f5` |

Run with the values of the device running /e/OS (`9ba0f20d…` / `8a8eaa34…`), the script reports **NON corrisponde** (no match) for both, as expected.

## 4. Comparison

### 4.1 Keys

| | /e/OS 4.5.1 | Stock Fairphone OS |
|---|---|---|
| `vbmeta` key (SHA-256) | `9ba0f20d964e0c638028acdac09a7f4675f12f295861512ef88d9b11a3f45094` | `c8677eb0a60727bccb4ab2bb9b7b156a94a7b729e4720fa21194122e39248177` |
| `vbmeta` key (SHA-1) | `218ab5fb495613e6b62498bf2eb86078bc3cf6b9` | `144c2996abf085470d5040b3b85d349191134d19` |
| `boot`, `init_boot`, `recovery` key | same as `vbmeta` | same as `vbmeta` |
| `vbmeta_system` key (SHA-256) | same as `vbmeta` | **different:** `82f82aa87ef34e00aedbd11df7c47512d743a3a54eb3787ddf2f23a421cdc804` (SHA-1 `067a1b76fba0546326ff5e447287504591f5127c`) |
| Public AOSP or manufacturer test key? | no | no |

Notes:
- Fairphone uses **two keys**: one for the top-level `vbmeta` (and for `boot`, `init_boot`, `recovery`) and one for `vbmeta_system`. /e/OS uses **a single key** for everything.
- Only the top-level `vbmeta` key ends up in `verifiedBootKey`. The second Fairphone key does not appear in the attestation.
- None of the three keys is among the 25 fingerprints in the test key blocklists (io-wallet and ITW Att Auditor), and none matches the CalyxOS key for FP6 (`ffdbda58…2744`). Unlike what was reported in 2022 for Fairphone OS on FP3 and FP4 (`testkey_rsa4096`), the stock FP6 build is signed with Fairphone's own keys.

### 4.2 Top-level vbmeta and chain

| | /e/OS 4.5.1 | Stock Fairphone OS |
|---|---|---|
| `vbmeta` blob size | 9,088 bytes | 8,960 bytes |
| Chain partitions (rollback index location) | `boot` (3), `init_boot` (4), `recovery` (1), `vbmeta_system` (2) | identical |
| Rollback index of `boot`, `init_boot`, `vbmeta_system` | 1793836800 (2026-11-05 00:00 UTC) | 1791158400 (2026-10-05 00:00 UTC) |
| Rollback index of `recovery` | 1 | 1 |
| vbmeta digest | `8a8eaa34…ce9683` | `85419659…dc68f5` |

### 4.3 SHA-256 of the individual vbmeta blobs

| Blob | /e/OS 4.5.1 | Stock Fairphone OS |
|---|---|---|
| `vbmeta` | `982b1bea…e0bd8c` (9,088 B) | `9b32ea012681082f6170cb3c5d08214a16aeb9422c65ab09f7725b03ebdf00f5` (8,960 B) |
| `boot` | `f29131bb…41e7d6` (2,304 B) | `ada2c7b6635b9881972154ddb91972099f3efa75241794351cf6dd31848ee246` (2,496 B) |
| `init_boot` | `df865784…b8a033` (2,304 B) | `1b501f27973b89e8d739fa6c3d6aef21a72b29ce32bcd970798c60f0acced161` (2,432 B) |
| `recovery` | `2e3929e9…0b5b96` (2,240 B) | `e5d457ba9d40c193a7e05c96b2177d25eb7a2370178594bc58cd864c099aec01` (2,240 B) |
| `vbmeta_system` | `6b9fc8fd…1d0568` (3,904 B) | `43b114cf86e6e1c45c0359c575ed9f6d9cc0da58f69476ddb62b7463648ac7ca` (3,904 B) |

### 4.4 Protected partitions

| Partition | Type | /e/OS 4.5.1 | Stock Fairphone OS | Same? |
|---|---|---|---|:---:|
| `boot` | hash | 35,778,560 B, `0cf52d9d…7df99f` | 35,794,944 B, `d72b3c60b361ea50abb091a05c951883335e13411cbd92e5e9260eb30e939e26` | no |
| `init_boot` | hash | 2,879,488 B, `5e013d77…be0ba5` | 2,105,344 B, `934b80f1077e544465315b1fe1ee873ef1efacfd5b481768cab42a020bd7e4c5` | no |
| `recovery` | hash | 18,472,960 B, `58419207…e2ad4` | 19,271,680 B, `fa04ba9105a11955710a4530b0dddcaf0fb4eaa0acf98b578b73f12a957edb7a` | no |
| `dtbo` | hash | 21,194,086 B, `a3c28e9b…d17e00` | 21,194,086 B, `a3c28e9b034ccf67bc20d17d42b658acd04bf5ba9b495557ce32a17a28d17e00` | **yes** |
| `vendor_boot` | hash | 15,339,520 B, `13011a2d…e8aa4` | 15,339,520 B, `20dbc5f8233b2f5dd86a26b1999b20e3e06df003d5fb4e8f762caf05f3e435d8` | no |
| `odm` | hashtree | 548,864 B, `f3d462db…164caf` | 1,478,656 B, `f4c9f4f337940838ba5a086596c747498188b69561bbad2a8e1a1dad0341e11f` | no |
| `system_dlkm` | hashtree | 6,975,488 B, `f4bdb547…229710` | 12,034,048 B, `a2198cbdad552a6f7a8a5c8cbaae5b6081f769291039582b461cc876889833fd` | no |
| `vendor` | hashtree | 807,424,000 B, `42a8ea77…1a46ad` | 1,603,502,080 B, `78af113e358f47e70af5e36cd07d8dfdbd0c5e508911b378d4ed94bddb1e5efc` | no |
| `vendor_dlkm` | hashtree | 31,703,040 B, `5399e84f…8509c6` | 98,562,048 B, `40ad60263d5e8ac37f6c989928c78c387208c8c82d49fdcb4416ec0270c738ad` | no |
| `pvmfw` | hash | 761,856 B, `80711c97…830410` | 778,240 B, `2bdc7efeb2c2fe25f9c81229a21350556453335ab16037dbf600de75e6c761ee` | no |
| `product` | hashtree | 465,985,536 B, `8d8b6a80…56fc29` | 3,132,207,104 B, `fb36bd10cb4d9c58998a4fae37283fe1f02f67b5abacc0e60e680fc91aae475a` | no |
| `system` | hashtree | 1,041,690,624 B, `03ffa615…8db95b` | 1,470,533,632 B, `021ca29fc91727988742baefeb274d853d4575b54aa4aa8dc2d86ebfed180891` | no |
| `system_ext` | hashtree | 302,837,760 B, `3f3380d2…c7e70` | 629,997,568 B, `2d6b24b60429fdd02503c74c39bd8008d77c915acd3519c2fe409e708d7642f3` | no |

The only identical partition is `dtbo`: /e/OS reuses Fairphone's `dtbo`. Every other partition, `vendor` included, is rebuilt by /e/OS.

### 4.5 Build properties

| Property | /e/OS 4.5.1 | Stock Fairphone OS |
|---|---|---|
| Fingerprint (all partitions) | `Fairphone/FP6/FP6:16/FP6.QREL.16.115.0/WS1R:user/release-keys` | identical |
| Security patch `system`, `system_ext`, `product` | 2026-11-01 | 2026-10-05 |
| Security patch `vendor` | 2026-10-05 | 2026-10-05 |
| Security patch `boot`, `init_boot` | — (not reported in the /e/OS note) | 2026-10-05 |
| OS version `vendor`, `odm`, `boot` | — | 14 |
| avbtool release string | `avbtool 1.3.0` | `avbtool 1.3.0`; `init_boot` signed with `avbtool 1.2.0` |

## 5. Conclusions

1. **The two builds use different AVB keys.** Stock: `c8677eb0…8177`. /e/OS: `9ba0f20d…5094`. The value attested by the Fairphone 6 running /e/OS (`9ba0f20d…`) therefore identifies the /e/OS build, not the Fairphone one.
2. **The green state of the device running /e/OS does not come from the Fairphone key.** The bootloader accepts the /e/OS key as a root of trust, consistent with the agreement between Murena and Fairphone.
3. **The fingerprint string does not tell the builds apart.** /e/OS declares the same fingerprint as the stock build (`…FP6.QREL.16.115.0/WS1R:user/release-keys`), while security patch, rollback index, keys and partition contents differ. What identifies the OS is the `verifiedBootKey`.
4. **A Fairphone 6 running the stock OS should attest `verifiedBootKey = c8677eb0…8177`.** On the same bootloader running /e/OS, the attested value equals the SHA-256 of the AVB key, so the standard convention applies. A real stock FP6 sample is still needed to confirm it.
5. **No test keys.** Neither the stock key nor the /e/OS key is in the AOSP or manufacturer blocklists. A stock or /e/OS FP6 in green state would therefore not be blocked by the test key check in the io-wallet fallback, nor flagged by ITW Att Auditor.

## 6. Limitations and caveats

- **Package origin.** The user supplied the images as extracted from the official packages listed in section 1. I did not verify the packages at their source (published checksums or package signature).
- **Key ownership.** Neither fingerprint is compared against a value officially published by Fairphone or Murena. The match only shows which keys sign the analysed packages.
- **Hashtree partitions not recomputed.** As for /e/OS, the hashtrees of `system`, `vendor` and similar partitions are not recomputed, because those images were not available. Their root hashes are still covered by the vbmeta signatures.
- **Rollback index.** The /e/OS indexes (2026-11-05) are higher than the stock ones (2026-10-05). In AVB, with a locked bootloader, a vbmeta whose index is lower than the stored one is rejected. Going back from /e/OS to this stock build should therefore be done with the bootloader unlocked, or with a newer stock build. The exact behaviour of the Fairphone bootloader is not verified.

## 7. Reproduction

Stock images are in the `stock_FP6.QREL.16.115.0_images/` folder. Scripts are in the main folder:
- `verifica_avb.py`, SHA-256 `2b17972848df57fab8c214130d11a774bd32a53985a57bd63b3151ef8d900bf2`;
- `avb_info.py`, SHA-256 `bc6be4aaffca9ff8cb8cb3c6ee139700e657942d05ee2da310f14094aed5f17b`.

Both scripts print their messages in Italian.

```bash
python3 -I verifica_avb.py ./stock_FP6.QREL.16.115.0_images \
  c8677eb0a60727bccb4ab2bb9b7b156a94a7b729e4720fa21194122e39248177 \
  854196594b383a3852f94d4c06696ad0ea676dac56e2a8f6076bf09bbadc68f5

python3 -I avb_info.py ./stock_FP6.QREL.16.115.0_images/*.img
```

`verifica_avb.py` output obtained:

```
vbmeta.img  firma: OK  flags=0
  sha256(chiave pubblica) = c8677eb0a60727bccb4ab2bb9b7b156a94a7b729e4720fa21194122e39248177
  confronto con verifiedBootKey: CORRISPONDE
boot.img  firma: OK  chiave = quella fissata nel chain descriptor: sì  rollback_index=1791158400
  hash dell'immagine (35794944 byte): OK
init_boot.img  firma: OK  chiave = quella fissata nel chain descriptor: sì  rollback_index=1791158400
  hash dell'immagine (2105344 byte): OK
recovery.img  firma: OK  chiave = quella fissata nel chain descriptor: sì  rollback_index=1
  hash dell'immagine (19271680 byte): OK
vbmeta_system.img  firma: OK  chiave = quella fissata nel chain descriptor: sì  rollback_index=1791158400

vbmeta digest (VerifiedBootHash) = 854196594b383a3852f94d4c06696ad0ea676dac56e2a8f6076bf09bbadc68f5
  confronto con verifiedBootHash: CORRISPONDE

RISULTATO: tutto coerente
```

With the values of the device running /e/OS (`9ba0f20d…5094`, `8a8eaa34…ce9683`), the same command reports `NON corrisponde` (no match) for both key and digest, and `RISULTATO: ATTENZIONE: qualcosa non torna` (something does not add up).

Cross-check with `avbtool` (AOSP `platform/external/avb`):

```bash
avbtool info_image --image vbmeta.img
avbtool verify_image --image vbmeta.img --follow_chain_partitions
avbtool calculate_vbmeta_digest --image vbmeta.img --hash_algorithm sha256
```
