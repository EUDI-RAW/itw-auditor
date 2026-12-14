# avb_firmware_audit.py

Downloads the factory packages listed in a device JSON, extracts the AVB and bootloader partitions, and analyses their AVB keys. For each package it reports:

- the expected `verifiedBootKey` (`avb`);
- the expected verified boot state (`green`, `yellow` or `unknown`);
- a list of notices: public test keys, chain anomalies, test certificates in the bootloader, rollback index, development keys, outdated vendor patch, and so on.

It is the automated version of the manual checks in the `FP6_eOS_AVB_verification`, `iodeOS_AVB_analysis`, `VollaOS_AVB_analysis`, `Volla_eOS_mimir_AVB` and `Murena_relockable_AVB` notes.

---

## Requirements

- **Python 3.8 or later.** Only the standard library is used: no packages to install, no environment variables to set.
- Works on **Windows, Linux and macOS**.
- **Disk space** for one package at a time, typically 2–3 GB. Each zip is deleted after extraction, unless `--keep-zip` is given.
- **Network access** to the download hosts in the JSON, for example `images.ecloud.global`, `releases.grapheneos.org`, `release.calyxos.org`, `gitlab.iode.tech` or `volla.tech`.

Running Python with `-I` (isolated mode) is recommended, so that nothing from the current folder or the environment is imported.

| OS | Command |
|---|---|
| Linux / macOS | `python3 -I avb_firmware_audit.py …` |
| Windows | `py -3 -I avb_firmware_audit.py …` (or `python -I …`) |

## Input JSON

A list of objects, one per device, as produced in `OS_firmware_references` (`eOS_devices_*.json`, `GrapheneOS_devices_*.json`, `CalyxOS_devices_*.json`, `iodeOS_devices_*.json`, `VollaOS_devices_*.json`).

| Field | Required | Use |
|---|:---:|---|
| `device` | yes | shown in the menu and copied to the results |
| `codename` | yes | name of the extraction folder `<codename>_<version>` |
| `version` | yes | name of the extraction folder |
| `android` | yes | shown in the menu and copied to the results |
| `url` | yes | download link of the factory package |
| `sha256` | no | the download is checked against it, and rejected if it differs |
| `filename` | no | name of the downloaded zip (otherwise taken from the URL) |
| `avb` | no | published AVB key: the result says whether the key found matches it |

Example:

```json
[
 {
  "device": "Volla Phone Plinius",
  "codename": "ansuz",
  "version": "15.0",
  "android": 15,
  "url": "https://volla.tech/filedump/vollaos/volla-15.0-20260324-stable-BOOTSTRAP-ansuz.zip",
  "sha256": "5e3a7a116b9ec4ea7bcbd0a8639148ad26bd84cfaff0d3ab3a218d435b3536ea"
 }
]
```

## Usage

### Interactive

```bash
python3 -I avb_firmware_audit.py VollaOS_devices_20261213.json
```

The script lists the devices:

```
[1] Volla Phone Plinius | ansuz | 15.0 | Android 15 | https://volla.tech/filedump/vollaos/volla-15.0-...-ansuz.zip
[2] Volla Phone Quintus | algiz | 14.0 | Android 14 | https://volla.tech/filedump/vollaos/volla-14.0-...-algiz.zip
...
```

and then asks which ones to process. The prompt is in Italian: "Scegli i numeri …", meaning "Choose the numbers". You can answer with:

| Answer | Meaning |
|---|---|
| `3` | one package |
| `1,3,5` | several packages, comma separated |
| `2-5` | a range (can be mixed: `1,4-6`) |
| `all` | every package in the list |

### Non-interactive

```bash
python3 -I avb_firmware_audit.py VollaOS_devices_20261213.json --select 1,3
python3 -I avb_firmware_audit.py eOS_devices_20261213.json --select all --workdir eos_audit
```

### Re-analysing without downloading

```bash
# folders <codename>_<version> already extracted in the workdir
python3 -I avb_firmware_audit.py VollaOS_devices_20261213.json --select all --skip-download

# any folder of images, e.g. from the previous manual analyses
python3 -I avb_firmware_audit.py --analyze-dir path/to/images --analyze-dir path/to/other
```

With `--analyze-dir` no JSON is needed. `codename` and `version` are taken from the folder name if it has the form `<codename>_<version>`.

## Options

| Option | Default | Description |
|---|---|---|
| `json` (positional) | — | input JSON; optional only with `--analyze-dir` |
| `--select TEXT` | ask interactively | packages to process: `3`, `1,3,5`, `2-5`, `all` |
| `--workdir DIR` | `avb_audit` | working folder for downloads, extracted images and results |
| `--out FILE` | `<workdir>/avb_audit_results.json` | results file |
| `--keep-zip` | off | keep the downloaded zips in `<workdir>/_downloads` |
| `--skip-download` | off | don't download: analyse the existing `<workdir>/<codename>_<version>` folders |
| `--analyze-dir DIR` | — | analyse a folder of images; can be repeated |
| `--cafile FILE` | system CAs | CA bundle for HTTPS, e.g. behind a corporate proxy |
| `--lang it\|en` | `it` | language of the notices and of the state basis in the results |

Console messages (download progress, extracted files) are always in Italian. `--lang` changes the text written in the results.

## What it does

For each selected package, one at a time:

1. **Download**, with progress shown. The SHA-256 is checked if the JSON has it, and the free disk space is checked against the size announced by the server.
2. **Extraction** into `<workdir>/<codename>_<version>`, by file name, including zips nested inside the package (such as the `image-*.zip` of Google-style factory images). The following files are extracted:
   - partitions: `boot`, `init_boot`, `recovery`, `tee`, `vbmeta`, `vbmeta_system`, `vbmeta_vendor`, `vendor_boot`. They are also recognised with a suffix, such as /e/OS `recovery-e-4.5.1-…-FP6.img`, and saved under the canonical name `recovery.img`;
   - bootloader images: `lk*`, `abl*`, `aboot*`, `emmc_appsboot*` (older Qualcomm LK bootloaders), `xbl*`, `bootloader*`, `preloader*`;
   - custom AVB keys: `avb_custom_key*`, `avb_pkmd*`.
3. **Deletion** of the zip, unless `--keep-zip` is given. The zip is also deleted when the package fails.
4. **Analysis** of the extracted images (see below).

An error on one package (download, checksum, extraction) is recorded in its result and the script goes on with the next one.

## Analysis

- **AVB key:** SHA-256 of the public key of the top-level `vbmeta`, i.e. the expected `verifiedBootKey`. The SHA-1 shown by `avbtool info_image` is also reported. If the package has no `vbmeta.img`, as on some older devices, the vbmeta in the AVB footer of `boot`, `recovery`, `vendor_boot` or `init_boot` is used instead: libavb treats it as the top-level vbmeta when there is no vbmeta partition.
- **Signatures and chain:**
  - signature of every vbmeta: RSA (`SHA256_RSA*`, `SHA512_RSA*`) and ML-DSA (`MLDSA65`, `MLDSA87`, AVB algorithm types 7 and 8). ML-DSA is checked as in libavb: pure ML-DSA (FIPS 204) with an empty context, over the vbmeta header and auxiliary block, with a verifier written in standard-library Python;
  - keys of the chained partitions against the keys pinned in the chain descriptors;
  - hashes of the images that have a hash descriptor;
  - vbmeta digest, i.e. the expected `verifiedBootHash`, when every chained vbmeta is present.
- **Expected verified boot state:**
  - `green`: the key is compiled into the bootloader. The script looks for it in the MediaTek `lk`, and in the Qualcomm `abl`/`xbl` and `aboot`/`emmc_appsboot`, including inside the LZMA-compressed LinuxLoader of the ABL. This rule comes first: the bootloader checks its built-in keys before the user-settable one;
  - `yellow`: the key is not in the bootloader, and the package contains an `avb_custom_key*`/`avb_pkmd*` file equal to the vbmeta key, or it contains a Google Pixel bootloader (only Google keys are green on Pixels). A package with no bootloader is recognised as a Pixel from the `device` name ("Google Pixel…"); if it also has no custom key file, a notice says that the bootloader cannot be relocked without loading the key by hand;
  - `unknown`: no bootloader in the package and no custom key file. A small table of states observed in real attestations is used when it applies (today only the /e/OS key seen green on a Fairphone 6).
- **Notices:**
  - public AOSP or manufacturer AVB test keys (the same 25 fingerprints as the io-wallet and ITW Att Auditor blocklists), on the top-level vbmeta or on chained partitions;
  - "green with a test key";
  - invalid or unchecked signatures, unsigned vbmeta, flags disabling verification;
  - chained key mismatches, image hash mismatches, missing chained partitions;
  - chained partitions that hold their own vbmeta but are not extracted because of their size (`system`, `vendor`, `product` and the like): their part of the chain and the vbmeta digest are not verified;
  - no `vbmeta.img` (key read from a footer), or no AVB metadata at all in the extracted images;
  - several keys in the chain;
  - rollback index 0 on every vbmeta;
  - `dev-keys`/`test-keys` fingerprints;
  - vendor patch more than 6 months older than the system patch;
  - test certificate strings in the bootloader images, such as "General Use Test Key (for testing only)";
  - match or mismatch with the `avb` key published in the input JSON.

## Output

### Console

For each package: download progress, extracted files, `avb`, `verifiedbootstate` and the notices.

### Results JSON

`<workdir>/avb_audit_results.json` (or `--out`): a list with one object per package.

| Field | Content |
|---|---|
| `device`, `codename`, `version`, `android` | from the input JSON |
| `avb` | SHA-256 of the top-level vbmeta key (expected `verifiedBootKey`) |
| `verifiedbootstate` | `green`, `yellow` or `unknown` |
| `notice` | list of notices |
| `avb_sha1`, `avb_bits` | SHA-1 of the key and RSA key size (`null` for ML-DSA keys) |
| `avb_key_type` | key type, e.g. `RSA-4096` or `ML-DSA-65` |
| `verifiedbootstate_basis` | why that state was chosen |
| `platform` | `MediaTek`, `Qualcomm`, `Google Pixel` or `null` |
| `verified_boot_hash` | vbmeta digest (expected `verifiedBootHash`), `null` if the chain is incomplete |
| `security_patch` | `system`, `vendor` and `boot` patch levels, when present |
| `fingerprint` | build fingerprint |
| `chain` | per vbmeta: partition, algorithm, key, rollback index, signature result |
| `files`, `folder` | extracted files and their folder |

Example (abridged):

```json
{
 "device": "SHIFTphone 8",
 "codename": "otter",
 "version": "4.5.1",
 "android": 14,
 "avb": "9ba0f20d964e0c638028acdac09a7f4675f12f295861512ef88d9b11a3f45094",
 "verifiedbootstate": "green",
 "notice": [
  "The file abl.img contains test certificate strings: General Use Test Key (for testing 13 only). Often just the default value of the signing tools (e.g. Qualcomm), to be checked."
 ],
 "verifiedbootstate_basis": "key compiled into the bootloader (abl.img)",
 "platform": "Qualcomm",
 "verified_boot_hash": "8089a6a7938eba0c818b836ca6e453ea2b1dbc9b120ae75c7a0ef3574a0b7541",
 "security_patch": {"system": "2026-11-01", "vendor": "2026-08-05", "boot": "2026-08-05"},
 "fingerprint": "SHIFT/otter/otter:14/SOS.6.7.20260712/20260712:user/release-keys"
}
```

### Files left on disk

```
<workdir>/
├── avb_audit_results.json
├── _downloads/              (empty, unless --keep-zip)
└── <codename>_<version>/    (extracted images, reusable with --skip-download)
```

## Troubleshooting

- **SSL certificate errors on macOS** (Python from python.org): run "Install Certificates.command" in the Python folder once, or pass a CA bundle with `--cafile`.
- **Behind a corporate proxy:** the `HTTPS_PROXY` environment variable is honoured; use `--cafile` if the proxy uses its own CA.
- **Nothing extracted, or no AVB metadata found:** the package may use a layout or file names the script doesn't know, or keep its vbmeta only in `system`/`vendor` (not extracted). Run it again with `--keep-zip` and look at the zip contents.
- **`lzma` module missing** (some minimal Linux builds): only the search for the key inside the compressed Qualcomm ABL is affected.

## Limitations

- **The verified boot state is inferred from the package.** Only a real attestation from a locked device confirms it.
- **ML-DSA verifier tested on generated vectors.** It agrees with the Python `cryptography` library on ML-DSA-65 and ML-DSA-87 keys and signatures, and on vbmeta images built with the AOSP `testkey_mldsa65`. It is written for checking, not speed or side-channel resistance: use it only on public data.
- **Bootloader checks are limited.** The script checks that the key is present in the bootloader image, not the code that uses it, nor that the bootloader is accepted by the device's secure boot chain.
- **Hashtree partitions are not recomputed.** `system`, `vendor` and the like are not extracted. Their root hashes are still covered by the vbmeta signatures.
