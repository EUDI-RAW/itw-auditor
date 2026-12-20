# CalyxOS: AVB keys and hardware attestation verification

Working note of December 3, 2026, updated on December 20, 2026 with the verification on the factory packages of all 30 devices and with the JSON list CalyxOS is preparing.

Source: [calyxos.org/install/verify/#boot-verification](https://calyxos.org/install/verify/#boot-verification), downloaded on December 3, 2026 (`Last-Modified: Thu, 03 Dec 2026 00:07:19 GMT`).

## AVB keys by device

Only the devices with the full 64-character hex fingerprint are listed, i.e. the SHA-256 of the AVB public key. This is the same format as the `verifiedBootKey` field of the hardware key attestation.

The values are shown in lowercase. On the website the Fairphone values are in uppercase: the comparison is case-insensitive.

| Device | Codename | AVB key (SHA-256, `verifiedBootKey`) |
|---|---|---|
| The Fairphone (Gen. 6) | `FP6` | `ffdbda58783ba938d6e921a98f99414c851b0b9b299103f846204e9421742744` |
| Fairphone 5 | `FP5` | `ac125959f746cedccdd0c9737e6d57503c5648191237a2e395db3e3433f930b5` |
| Fairphone 4 | `FP4` | `be58b05164dc19f6c2bc860f0334153d2a989949b4ea42cdb66792d2f626ab9e` |
| Pixel 10a | `stallion` | `9402c6e3f5fcc0003896f9cc323eb9710cfe6fd525c2c040f3b9eb5e0b51b266` |
| Pixel 9a | `tegu` | `b23527253f7c37fc4f165a99f7b61bb54d917b11f50c3c7ebdf6a153df84f30b` |
| Pixel 9 Pro Fold | `comet` | `541b24ef3725a0d77a5f717e23dfd409794774db989f16c2051c4bb69f04665c` |
| Pixel 9 Pro XL | `komodo` | `a013de964c04255353bc923f800efd3fb1f1714c34fce7dcfec1d810c4c5b1a5` |
| Pixel 9 Pro | `caiman` | `c43bbece2eb6dfa22e61add7affaf20b0be0960f1c20b32ec011beef2ccb74ca` |
| Pixel 9 | `tokay` | `7a60257fe47a55baeeb832ce91dc84c022918c93d5c175a1377b4b6a37062e11` |
| Pixel 8a | `akita` | `542c5b17d34154c0f1c835b975c6e7cacc6d3386afa13c058313f6759efca582` |
| Pixel 8 Pro | `husky` | `ee913ad5475b005e001477565a50133f9bd88c36f102856163e91b0013f88ff0` |
| Pixel 8 | `shiba` | `932c98fe4cd91ced2d6fc78fbf2d9a14e1cd72fb29e5fe521a2a8cd39f0ac8d1` |
| Pixel Fold | `felix` | `bde8e292b89515ea5af4c19c9cad35e9c986031001482e6e8aa6174bc74b30d8` |
| Pixel Tablet | `tangorpro` | `331e91b2952e9bd424214da468f392777054ae6a10f8f93419c786c816af58a4` |
| Pixel 7a | `lynx` | `2dd5b191462fd582da828182b66aafeba4368fef23a2d51d97dd99ecd2ec476c` |
| Pixel 7 Pro | `cheetah` | `167e73dd8b79544663f3a2b3e686b44a1ba6a8501c2c30978e3bad062802e418` |
| Pixel 7 | `panther` | `ecfd81c0c20a73bb9c3ff3dd3e1e3214ff3022bc33ab81422bc9977af053ec0b` |
| Pixel 6a | `bluejay` | `62eccb5c72df58d09ecd63caf1ef6bbf39ad394ea2df9bb6f7885fd3a5860416` |
| Pixel 6 Pro | `raven` | `b8acaea1e8b8b992de333f63c622e4541a0ff4d753b9513d9e6cdcf7e734e9b8` |
| Pixel 6 | `oriole` | `1e855dfea9d3faf45275e9018800cef7efe48188999b046ca7b7c9d4dd1984bd` |

### Excluded devices

| Devices | Published value | Reason |
|---|---|---|
| moto g 5G - 2024 (`fogo`), moto g84 5G (`bangkk`), moto g34 5G and g45 5G (`fogos`), moto g52 (`rhode`), moto g42 (`hawao`), moto g32 (`devon`) | 8 characters with a `0x` prefix (e.g. `0x9AFEBA34`) | Short identifier shown by the bootloader, not the full SHA-256 fingerprint. **Update of 20 December 2026:** it is the first 4 bytes of the SHA-256 fingerprint, verified on the factory packages (`CalyxOS_AVB_keys_EN.md`, section 3). |
| Pixel 5a (5G) (`barbet`), Pixel 4a (5G) (`bramble`), Pixel 5 (`redfin`) | 8 characters (e.g. `D4E69324`) | Short identifier shown by the bootloader, not the full fingerprint. Here too it is the first 4 bytes of the SHA-256 fingerprint (verified on 20 December 2026). |
| SHIFTphone 8 (`otter`) | "No warning screen" | No value published: green state, with the CalyxOS key (`6a0baa04…`) compiled into SHIFT's bootloader (verified on 20 December 2026). |

### Keys of the excluded devices, verified on the factory packages (20 December 2026)

For the 10 devices without a full fingerprint, the key was taken from the vbmeta of the CalyxOS 8.0.6.20 factory packages (`CalyxOS_AVB_keys_EN.md`, section 3). For the 9 with a short identifier, the first 8 characters match the published one.

| Device | Codename | AVB key (SHA-256, `verifiedBootKey`) | State |
|---|---|---|---|
| moto g 5G - 2024 | `fogo` | `9afeba34bb249b5cf12c83ce5004b99ad6b9704ffd1c74b0ad993cfb6a148829` | yellow |
| moto g84 5G | `bangkk` | `701182c71c53930d8b3b34924cb7a55cb13261e89717b8d440960d4bebc9b402` | yellow |
| moto g34 5G and g45 5G | `fogos` | `4cb8ba1694126a92e93ed601a8549c9d9aede27bd1836be09614c03eca60558b` | yellow |
| moto g52 | `rhode` | `0acbc2908c7f42dedc86ccf2ef484dde0c46980f65b680e666e4cb3ff48cd132` | yellow |
| moto g42 | `hawao` | `79d64bb84c24baccf300b84a365bcf3711e15e592151e704b8a3292f249acd1b` | yellow |
| moto g32 | `devon` | `ec55341005e4864e1b5435cec7a541d9b33a8ad7d7946584dc5cfd8a48b36566` | yellow |
| Pixel 5a (5G) | `barbet` | `d4e69324610d0d3365e2e1968b673cced4a99cf247b2b05e408c2e1c2280e5dc` | yellow |
| Pixel 4a (5G) | `bramble` | `3582dabba66b18067426ab2930974d6bed25b6689e37b66797aaebf06c1f55c6` | yellow |
| Pixel 5 | `redfin` | `ed180e99a5955910f66882d75f1050b978fc79c5bbc7152118bc9d638e7d39ba` | yellow |
| SHIFTphone 8 | `otter` | `6a0baa0465829fabb6e61b0404b69b447f0358818abb1e04be2b772dd6d70207` | green (key in SHIFT's bootloader) |

## No machine-verifiable mechanism

- **The page is static.** Its only script (`/assets/js/main.js`) just handles the menus: it calls no API and loads no data. The table is written directly in the HTML.
- **No signed JSON, no API, no signature on the table.** The only guarantee on the values is the HTTPS connection to the website.
- **In preparation (since 19 December 2026):** CalyxOS is preparing a JSON list of AVB keys for attestation (issue #3760), in the same format as GrapheneOS and iodé (`{"verifiedBootKeys":[...],"timestamp":N}`). The draft has 31 SHA-256 fingerprints: the keys of all 30 devices plus `c9642881…`, which doesn't match any supported device. The signature is under discussion: we suggested minisign or SSHSIG with an offline key on a hardware token, the production HSM is not needed.
- **The published signatures only cover the downloaded files:**
  - images up to July 2025: minisign, with the minisign key GPG-signed by Nicholas Merrill;
  - from version 7.0.0.0: SHA-256 checksums only;
  - the [CalyxOS/releases](https://gitlab.com/CalyxOS/releases) repository, mirrored on GitHub, only contains signatures and checksums of the files, not the AVB keys.
- **The stated purpose is a visual check**: comparing the fingerprint shown on the warning screen at each boot with the one in the table. The page doesn't mention hardware attestation and there is no verification service.
- **Difference with GrapheneOS and iodé**: GrapheneOS publishes its keys in a signed list (`attestation.json`), in its attestation compatibility guide and in the Auditor app, with a dedicated attestation service. iodé publishes a signed list in the same format. Nothing equivalent exists for CalyxOS yet = [the signed list WIP in CalyxOS issue 3760](https://gitlab.com/CalyxOS/calyxos/-/work_items/3760) would fill the gap.
- **Verified on the packages (13 and 20 December 2026)**: the keys of all 30 devices match the vbmeta key of the official CalyxOS 8.0.6.20 factory packages (`CalyxOS_AVB_keys_EN.md`): the 20 64-character values, the 9 short identifiers (first 4 bytes of the fingerprint) and the SHIFTphone 8 key. A real attestation from a device running official CalyxOS is still needed to confirm it, requested from CalyxOS with ITW Att Auditor 0.1.1.

## Contacts

- The Calyx contact page ([calyx.org/about/contact-us](https://calyx.org/about/contact-us)) has no contact for business inquiries or technical partnerships.
- It only lists:
  - **help**: member helpdesk
  - **abuse**: abuse reports
  - **hostmaster**
- Successfully established contact via official Matrix rooms and GitLab issue tracker


