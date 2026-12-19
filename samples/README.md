## Devices with OK registration+assertion

This folder contains ZIP exports from **ITW Att Auditor** - collected from devices that have successfully completed the `Hardware Attestation + attest key` registration and assertion checks.

Users may share their exports — _also including local chain attestations in case of registration or assertion failures_ — by using the **[latest release of ITW Att Auditor](https://github.com/EUDI-RAW/itw-auditor/releases)** and posting a message in the **[dedicated issue tracker](https://github.com/EUDI-RAW/itw-auditor/issues/1)**.

Device information (_manufacturer, model, Android version / OS build fingerprint_) can be found inside the `device.json` file within the ZIP export. Of course, users may provide device/OS details (_along with any other useful information_) directly within the text of their messages.

.
-------------------

### Android OS without GMS/MADA certification

_Status as of December 19, 2026_

------------

### **`CalyxOS`** : `work in progress` 

An automated (machine-to-machine) mechanism for verifying the integrity of [lockable-bootloader devices supported by CalyxOS](https://calyxos.org/install/verify/#boot-verification) isn't available (yet).

All listed devices can't fully pass the registration and attestation process while running CalyxOS with locked bootloader = only partial exports can be saved/shared from ITW ATT Auditor.

-----------

### **`/e/OS`** : `work in progress` 

An automated (machine-to-machine) mechanism for verifying the integrity of [lockable-bootloader devices supported by /e/OS](https://doc.e.foundation/devices/?channel=official&verified-boot=yes) isn't available (yet). 

Some devices can't fully pass the registration + assertion process while running /e/OS even with locked bootloader = only partial exports can be saved/shared from ITW ATT Auditor.

> The following devices running /e/OS with locked bootloader are **expected to pass both registration and assertion by now** :
> 
> - Fairphone 5 (FP5)
> - Fairphone Gen.6/6+ (FP6)
> 
> - Gigaset GS6/GS6 Pro (GS6_Venus)
> 
> - SHIFTphone 8 (otter)
> 
> - Teracube 2s (sapphire)

---------------

### **`GrapheneOS`** : `fully operational`

All devices listed in the official [Attestation Compatibility Guide](https://grapheneos.org/articles/attestation-compatibility-guide) fully pass the registration + assertion process while running GrapheneOS with locked bootloader.

----------------

### **`iodéOS`** : `just launched`

On December 16th 2026 iodé Technologies has published the official page for [Device Integrity Attestation](https://gitlab.iode.tech/ota/ota/-/tree/master/signing) of its supported devices with locked bootloader.

The ITW ATT Auditor backend has already been set up in accordance with iodé's official instructions. Therefore, most locked-bootloader devices supported by iodéOS and listed on that page are expected to pass both registration and assertion.

> The following devices are **NOT expected to fully pass both steps** :
> 
> - Google Pixel 3, 4, 4a, 4a (5G) and 5
> - Fairphone 4
> - SHIFT6mq

----------------

### **`Volla OS`** : `work in progress`

An automated (machine-to-machine) mechanism for verifying the integrity of Volla devices isn't available (yet).

Volla devices can't fully pass the registration and attestation process while running Volla OS with locked bootloader = only partial exports can be saved/shared from ITW ATT Auditor.