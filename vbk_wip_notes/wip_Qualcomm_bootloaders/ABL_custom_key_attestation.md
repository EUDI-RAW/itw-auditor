# Qualcomm ABL: custom AVB key and hardware attestation

Working note, December 20, 2026.

## Source

Qualcomm's reference Android bootloader (ABL, LinuxLoader on edk2), public on CodeLinaro: `https://git.codelinaro.org/clo/la/abl/tianocore/edk2`.

Releases examined:
- `LA.VENDOR.1.0.r1-29900-WAIPIO.QSSI16.0` (Snapdragon 8 Gen 1, Android 16 base);
- `LA.UM.9.12.r1-18500-SMxx50.QSSI14.0` (Snapdragon 865/870, Android 14 base).

The logic examined is identical in both. It is the **reference** code: manufacturers (Fairphone, Motorola, SHIFT…) can change it in their own ABL, whose sources are usually not public.

## What ABL does with the custom key

1. **Key storage.** `fastboot flash avb_custom_key` stores the public key in the `DevInfo` structure (`user_public_key`, `BootLib/DeviceInfo.c`). Reads and writes go through `QCOM_VERIFIEDBOOT_PROTOCOL` (`VBRwDeviceState`), implemented in Qualcomm's closed firmware. Where it is physically stored (`devinfo` partition, RPMB or elsewhere) can't be seen from ABL.
2. **`vbmeta` verification** (`libavb/avb_ops.c`, `ValidateVbmetaPublicKey`). If the `vbmeta` key matches the custom key, it is trusted and `IsUserKey = TRUE`. If it matches `OEMPublicKey`, it is trusted as the OEM key.
3. **Boot state** (`VerifiedBoot.c`, `LoadImageAndAuthVB2`):
   - `ORANGE` when the bootloader is unlocked;
   - otherwise `YELLOW` with the custom key, `GREEN` with the OEM key.
4. **Root of trust sent to KeyMint** (`KeymasterClient.c`, `KeyMasterSetRotAndBootState`), through QSEECom commands to the KeyMaster/KeyMint app in TrustZone:
   - `KEYMASTER_SET_ROT`: SHA-256 digest of (public key + `IsUnlocked`) for GREEN and YELLOW; of `IsUnlocked` only for ORANGE;
   - `KEYMASTER_SET_BOOT_STATE`: color, `IsUnlocked`, patch level, OS version and the **SHA-256 of the public key**. This becomes the `verifiedBootKey` of the attestation, the same format as the iodé and CalyxOS lists;
   - `KEYMASTER_SET_VBH` (`SetVerifiedBootHash`): the `vbmeta` digest.

**Up to this point the `YELLOW` state is handled correctly.** ABL gives KeyMint everything needed for an attestation with the yellow state and the custom key fingerprint. The problem is not an "inconsistent" root of trust.

## The key point: TrustZone "tamper fuses"

Right after that, in `KeyMasterSetRotAndBootState`:

```c
/* Provide boot tamper state to TZ */
if (((Status = IsSecureDevice (&secure_device)) == EFI_SUCCESS) &&
    secure_device && (BootState->Color != GREEN)) {
  if (AllowSetFuse ()) {
    Status = SetFuse (TZ_HLOS_IMG_TAMPER_FUSE);
    ...
    Status = SetFuse (TZ_HLOS_TAMPER_NOTIFY_FUSE);
```

- `IsSecureDevice`: true on production devices (secure boot and hardware keys enabled, debug disabled).
- `AllowSetFuse`: true with QSEE newer than 4.0.
- `SetFuse`: SCM call `TZ_BLOW_SW_FUSE_ID`, i.e. a TrustZone **software fuse** (not a physical e-fuse).

**On a production device, ABL tells TrustZone "HLOS image tampered" for every state other than GREEN: both ORANGE (unlocked) and YELLOW (relocked with a custom key).** To TrustZone, a device relocked with a key other than the OEM's is as tampered as an unlocked one.

## What the public code doesn't show

The effect of the tamper fuse on the TrustZone apps is not in the public code: Qualcomm's KeyMaster/KeyMint app and the QSEE firmware are closed. The hypothesis most consistent with the symptoms reported by iodé is this: with the tamper fuse set, the KeyMint app **no longer uses the factory attestation key**, or refuses to attest, so hardware attestation fails even though the yellow state was passed correctly.

This is still a hypothesis to confirm. Each manufacturer can also change both ABL and the configuration of the TEE app.

## Tests to confirm it, on the same Qualcomm device

| State | Expected if the hypothesis is right |
| --- | --- |
| Stock, locked (GREEN) | attestation OK |
| **Unlocked (ORANGE)** | attestation KO, **like** the relocked one: both set the tamper fuse |
| Relocked with a custom key (YELLOW) | attestation KO |

If instead the unlocked state attests and the relocked one doesn't, the cause is elsewhere in the YELLOW path, most likely in the manufacturer's code.

Either way, the **exact error** is needed: exception, `KeyStoreException` code, and the logcat of `keystore2` and of Qualcomm's KeyMint HAL.

## Comparison with Pixels

Pixels (Tensor and Titan M2) don't use Qualcomm's ABL. On them the yellow state with a custom key attests normally: GrapheneOS, iodéOS and CalyxOS show it. They are also the only devices on which GrapheneOS supports attestation.
