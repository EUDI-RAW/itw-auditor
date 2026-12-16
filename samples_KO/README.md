# Devices with KO registration or assertion

This folder contains ZIP exports from **ITW Att Auditor** - collected from devices that have failed the `Hardware Attestation + attest key` registration or assertion checks.

Users may share their exports — _also including local chain attestations in case of registration or assertion failures_ — by using the **[latest release of ITW Att Auditor](https://github.com/EUDI-RAW/itw-auditor/releases)** and posting a message in the **[dedicated issue tracker](https://github.com/EUDI-RAW/itw-auditor/issues/1)**.

Device information (_manufacturer, model, Android version / OS build fingerprint_) can be found inside the `device.json` file within the ZIP export. Of course, users may provide device/OS details (_along with any other useful information_) directly within the text of their messages.

---------

| Brand       | Model                  | Device   | API Level       | Release              | VerifiedBootState  | Failure reason           |
|-------------|------------------------|----------|-----------------|----------------------|--------------------|--------------------------|
| Samsung     | SM-T515 (Galaxy Tab A) | gta3xl   | Android 11 (30) | One UI 3.1           | Verified (green)   | [Expired ROOT certificate](https://github.com/EUDI-RAW/itw-auditor/issues/1#issuecomment-7410340043) |
| Xiaomi      | Mi 9T Pro              | raphael  | Android 17 (37) |Evolution X 12.5 (ROM)|_"Verified (green)"_| [Attest keys not supported](https://github.com/EUDI-RAW/itw-auditor/issues/1#issuecomment-7764826521) |