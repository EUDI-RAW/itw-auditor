# Motorola Signature 27 (`wukong`): AVB keys in the bootloader and "custom OS" unlocking

**Date:** 22 December 2026
**Firmware analysed:** `wukong_g-user 17 A172CW.36-19-4` (built 28 October 2026, patch 2026-10/11, SM8975 SoC), partitions extracted from the Motorola factory package.

## 1. Summary

- **The GrapheneOS AVB key is not in this firmware.** The ABL contains 4 AVB keys, all attributable to Motorola. None matches the 25 keys in GrapheneOS's signed list (`attestation.json`, SSH signature verified: still 25 keys, none for `wukong`).
- **The "green relock" for custom OSes already exists in the ABL** (`custom_os_relock`), but it only accepts a vbmeta verified with **Motorola's HAB (High Assurance Boot) keys**. A green state for GrapheneOS therefore needs Motorola to add the GrapheneOS key to the bootloader (firmware update) or to sign GrapheneOS's vbmeta itself.
- **To check when the GrapheneOS packages come out:** the key of their `vbmeta` and the Motorola firmware version they require (probably newer than `A172CW.36-19-4`).

## 2. Layout of `bootloader.img`

- Motorola `SINGLE_N_LONELY` container (ending with `LONELY_N_SINGLE`) with 43 images: `abl.elf`, `xbl_sc.elf`, `uefi.elf`, `tz.mbn`, `keymaster.mbn`, `secretkeeper.mbn`, `hyp.mbn`, etc.
- `abl.elf`: UEFI firmware volume with an LZMA section at `0x1078`, decompressed (1,638,600 bytes) into `abl_A172CW.36-19-4_decompressed.bin`.
- The other images contain no AVB-format keys.

## 3. AVB keys found in the ABL

| Offset (decompressed ABL) | Type | `verifiedBootKey` (SHA-256 of the AVB blob) | Interpretation |
|---|---|---|---|
| `0x15609a` | RSA-4096 | `150cdebf44bc8f4ea0f2d07c89a5861d6e8796c18a9c03cb49baf2bb2498c696` | Motorola production key: signs the stock `vbmeta` and `vbmeta_system` (SHA-1 `27bcbab0…`) |
| `0x1564a2` | RSA-2048 | `3206806aad8ad6b124484ca898e79779deeb9935c0b82099d7013938194d89c3` | right after the previous one, same table: likely the "Moto AVB key2" named in the logs (`%a: Using Moto AVB key2.`) |
| `0x158b2e` | RSA-2048 | `ea35aa416ed5d9ab0ca4fbd43f4accc54f1e114d95c94b3d3093b315d2105b1e` | adjacent pair near X.509 OID tables and the `SECURE_DEV_MODE` / `SECURE_PROD_MODE` strings: probably HAB development/production keys |
| `0x158d36` | RSA-2048 | `7e1f6643ea3130274d99e5ab6de15f9a264effcecd45371fccdc77c1c943cf1e` | as above |

- None is an AOSP test key or in the io-wallet blocklist (31 keys).
- GrapheneOS uses RSA-4096 (or ML-DSA-65 on the Pixel 11), with a different key per device: the only RSA-4096 key here is the Motorola production one.
- The DER keys in the ABL are Motorola PKI certificates ("PKIS Root", "Motorola Security Engineering Root CA", "Factory Server Root"), not AVB keys.
- The extracted AVB blobs are in `abl_keys/`.

## 4. "Custom OS" unlocking and relocking (from the ABL strings)

The strings confirm the commands in the GrapheneOS notes:

- `fastboot oem custom_os_unlock`: the first time it shows the notice (Motorola takes no liability, contract on support.motorola.com) and asks for `custom_os_lock_agree_to_limited_liability_clause`. The ABL also has the timed confirmation "TO CONFIRM AND PROCEED, RUN THE SAME COMMAND AGAIN WITHIN %d SECONDS", probably used by this command.
- The classic code-based unlock is still there (`usage: fastboot oem unlock < unlock code >`). On eligible products the ABL points to `custom_os_unlock` ("This product is eligible for custom_os_unlock").
- **`fastboot oem custom_os_relock`**: reads `vbmeta` and `vbmeta_system`, verifies them "against trusted HAB keys" ("SSM android hab check" on the `HAB_META` property, `wukong_50` in the stock firmware) and only then relocks ("Device successfully relocked. Full system verification will occur on next boot."). It refuses with "Custom OS Relocking not allowed: warranty void fuse is set." if the warranty fuse is blown (likely after the classic unlock) and with "Custom OS Relocking not allowed for this product." on non-eligible products.
- **`fastboot oem lock`**: relock with `avb_custom_key` ("flashing avb_custom_key" strings), so **yellow** state.
- Like the Qualcomm reference ABL, it has `KeyMasterSetRotAndBootState` with `SetFuse (TZ_HLOS_TAMPER_NOTIFY_FUSE / TZ_HLOS_IMG_TAMPER_FUSE)`: the yellow path may therefore hit the same attestation problem seen on other Qualcomm devices (`Qualcomm_ABL_analysis` note). The green `custom_os_relock` path is meant precisely to avoid it.


### 4.1 Full text of the `custom_os_unlock` notice

ABL string (identical in `A172CW.36-19-4` and `A172CW.36-35-1`):

> NOTICE: Motorola holds no legal or support liability for custom OS software flashed to this device or data which may be lost as a result of performing this operation. Devices *must* be returned to a green booting state via our Rescue and Smart Assistant tool prior to submitting them for service. Continuing this operation, or returning to a green boot state will result in a factory reset of the device (erasure of userdata and other data to ensure security in case of device theft). By proceeding with this process, you agree to the contract of https://en-us.support.motorola.com/ci/fattach/get/741421/1385047216/redirect/1/filename/Boot_revised.pdf under the provision of a "Developer Edition" device. Items in this contract not applied to Developer Edition devices do not apply to your acknowledgement of this agreement. To proceed, please agree to this contract by running `fastboot oem custom_os_lock_agree_to_limited_liability_clause` You may then re-run `fastboot oem custom_os_unlock` to continue with custom OS support.
> For assistance with returning to a green boot state for service, please consult our Rescue and Smart Assistant and online guides at support.motorola.com.

After `custom_os_lock_agree_to_limited_liability_clause` the ABL replies: "Liability clause agreed. You can now run 'fastboot oem custom_os_unlock'.". On non-eligible products: "Custom OS Flashing not allowed for this product.".

The `Boot_revised.pdf` contract is Motorola's long-standing unlock-code agreement. Point 5 of the overview and clause (5) of the agreement (waiver of all warranties) apply to all devices **except Developer Edition devices**. With `custom_os_unlock` the device is treated as a Developer Edition, so unlocking does not void the warranty. The other clauses still apply, e.g. personal use only and no obligation to update or support. Consistent with the ABL: `custom_os_relock` is refused only when the "warranty void" fuse is set, which happens with the classic code-based unlock.

## 5. What to expect for GrapheneOS

- **Hypothesis A: GrapheneOS key added to the ABL** in a newer Motorola firmware. `verifiedBootKey` = GrapheneOS key (new, to be added to the allowlist), **green** state, `custom_os_relock`.
- **Hypothesis B: GrapheneOS vbmeta signed or countersigned by Motorola (HAB).** If the AVB signature used the Motorola key, `verifiedBootKey` would equal the stock one (`150cdebf…`) and attestation could not tell GrapheneOS from stock Motorola. To be checked on the real packages.
- **Either way** io-wallet would accept the green state with a key not in the blocklist. Telling the OS apart needs the `osVersion`/`patchLevel` fields or the dedicated GrapheneOS key.

## 6. Next steps

1. When GrapheneOS publishes `wukong` (stable or beta): extract the key from their `vbmeta` and compare it with this table and with `attestation.json`.
2. Compare the ABL of the Motorola firmware required by GrapheneOS with this one (`A172CW.36-19-4`) to see whether the GrapheneOS key was added.
3. When possible, an ITW Att Auditor export after `custom_os_relock` to confirm the green state and the attested key.

## 7. Comparison with build `A172CW.36-35-1` (7 November 2026)

- **ABL AVB keys: identical.** Same 4 keys at the same offsets (`150cdebf…` RSA-4096, `3206806a…`, `ea35aa41…`, `7e1f6643…` RSA-2048). No new key, so still no GrapheneOS candidate.
- **ABL: rebuild only.** The decompressed ABL has the same size; apart from build paths, only the date and the MBM version change (`MBM-3.0-wukong_g-…-261107-A170CWV.36-35-ST3.3-d44691`). The `custom_os_*` commands and messages are unchanged.
- **Stock signature unchanged:** `vbmeta` and `vbmeta_system` are still signed with the Motorola RSA-4096 key (SHA-1 `27bcbab0…`).
- **Anti-rollback raised:**
  - AVB rollback index 0 → 1 in `vbmeta` and `vbmeta_system`;
  - `HAB_SECURITY_VERSION` 0 → 1 in `signing-info.txt`.

  After the update, going back to `A172CW.36-19-4` is no longer possible.
- **Changed:** almost all other bootloader images (TZ, keymaster, secretkeeper, hyp, xbl, …) and the boot/vendor security patch (2026-11-01); none contains AVB-format keys.
