#!/usr/bin/env python3
"""Scarica i factory package elencati in un JSON, ne estrae le partizioni AVB e del bootloader
e ne analizza le chiavi AVB.

Uso tipico:
  python3 -I avb_firmware_audit.py <dispositivi.json>                 # menu interattivo
  python3 -I avb_firmware_audit.py <dispositivi.json> --select 1,3   # senza menu ("all" = tutti)
  python3 -I avb_firmware_audit.py <dispositivi.json> --skip-download # analizza cartelle già estratte
  python3 -I avb_firmware_audit.py --analyze-dir <cartella> [...]     # analizza cartelle di immagini

Il JSON di ingresso è una lista di oggetti con almeno: device, codename, version, android, url.
Campi facoltativi usati se presenti: sha256 (verifica del download), avb (chiave pubblicata, da
confrontare con quella trovata).

Per ogni pacchetto scelto lo script:
 1. lo scarica (verificando lo SHA-256 se noto);
 2. estrae in <workdir>/<codename>_<version> solo boot, init_boot, recovery, tee, vbmeta,
    vbmeta_system, vbmeta_vendor, vendor_boot (anche con suffisso, es. recovery-e-...img, salvati
    col nome canonico), le immagini del bootloader (lk, abl, aboot, emmc_appsboot, xbl, bootloader*,
    preloader*) e le chiavi AVB personalizzate (avb_custom_key*, avb_pkmd*), anche da zip annidati
    (es. image-*.zip dei factory image Google/CalyxOS);
 3. cancella lo zip (salvo --keep-zip);
 4. analizza: chiave AVB (verifiedBootKey attesa), firme e catena delle vbmeta, hash delle
    immagini, vbmeta digest, stato di verified boot atteso, chiavi di test, certificati di prova
    nel bootloader, rollback index, fingerprint e patch level;
 5. scrive il risultato in un JSON (--out).

Solo libreria standard Python 3.8+, nessuna dipendenza.
"""
import argparse
import hashlib
import json
import lzma
import os
import re
import shutil
import ssl
import struct
import sys
import tempfile
import time
import urllib.request
import zipfile

# --------------------------------------------------------------------------------------------
# Chiavi note
# --------------------------------------------------------------------------------------------

# SHA-256 dei blob AVB delle chiavi di test pubbliche (stesse blocklist di io-wallet e
# ITW Att Auditor): AOSP (21) e produttori (4).
AOSP_TEST_KEYS = {
    "0e84a0f0725841b15919a9db89705791c13d39be002516d2481dec3ed3f2b6ce": "external/avb/test/data/testkey_mldsa65.pem",
    "1bbf8e310f1fb2f46cbb78a02dae49a072defca60ed34c7b94297ff47b1ab352": "build/target/product/security/sdk_sandbox",
    "002fe7ff2d694978ae72584a516912132e7c257202119c791d83e350c5c2f87d": "build/target/product/gsi/testkey_rsa2048.pem",
    "2bed47451bc698e9e82d92a6668bd03ab6cf8dd1a144341cb7f426f20b2879cf": "external/avb/test/data/testkey_rsa2048_2.pem",
    "2ec52b1617dfd35327a766571a410c46a5d3299d2d0f858300a49bd614a8df21": "external/avb/test/data/testkey_mldsa87.pem",
    "05b41893c4c223aac8efc3fea622e3613f5ad0b11d375d4651c63a2f99f6cb38": "build/target/product/security/media",
    "7ec02ee1be696366f3fa91240a8ec68125c4145d698f597aa2b3464b59ca7fc3": "external/avb/test/data/testkey_cert_psk.pem",
    "16cf038c37c6663fbc74c540410f92de48ce9b6a0177831d6c73a949bc717397": "build/target/product/security/bluetooth",
    "22de3994532196f61c039e90260d78a93a4c57362c7e789be928036e80b77c8c": "external/avb/test/data/testkey_rsa2048.pem",
    "044bf2c0da30ee94f16845c818a619f61c0b836a2b71697ccc5d67c2da387df2": "build/target/product/security/networkstack",
    "77d6f842ad7a91bf6818ac72dd0f9d6a81e298f7677fe4ff12c05c73575ec2fa": "build/target/product/security/testkey",
    "86b04a9d62807fda80cbf445118e8a4a73aa5937283b49e018e432dd8e3a76a1": "external/avb/test/data/testkey_cert_prk.pem",
    "5875ecfe5a5f8d8c88662eb6efa7fc48a08dfa8f94fb9ce2652ddbf474d9ffbe": "build/target/product/security/nfc",
    "7728e30f50bfa5cea165f473175a08803f6a8346642b5aa10913e9d9e6defef6": "external/avb/test/data/testkey_rsa4096.pem",
    "b73b0be0cb60879844ab32d2c63319ee62a639ebd46035d74efb0d58957aa2e9": "build/target/product/security/shared",
    "c608ffa5e7ee92984f4486e03088440c360cf315ec6a5f52aef790cb30efcec9": "external/avb/test/data/testkey_cert_puk.pem",
    "ce464c0fefc023760adc3fe0207c282d337e1b91e3df7ab4fee43fcd620db46d": "external/avb/test/data/testkey_cert_pik.pem",
    "e4d54d1a30ddcba2007b3a36e3d53cb08d7dd9b5c9fd3a0af537e87bfebf903f": "build/target/product/security/cts_uicc_2021",
    "e15e2365469ce672a91d02cc8d9c2f29b787481e574d3b56ac774153d7ced614": "external/avb/test/data/testkey_rsa8192.pem",
    "ec89a334185d0e5ecd7cd89fbae289449d3181329dcca7378eaaacff02339b7c": "build/target/product/security/platform",
    "f1b00f9e0c4d74798f64b401becb120ad1acf06ecc4e040ef3715fac34a79bac": "build/target/product/security/verity (android-9.0.0_r1)",
}
MANUFACTURER_TEST_KEYS = {
    "cf2f0bc143c118fe0075574ae952bac295b99045c2b2557566f176f48644da5f": "OnePlus testkey_rsa4096_oneplus.pem",
    "dbf708886f651c2f87872822862da5557a7b04b2be6e72d4534780279a2f8116": "OnePlus testkey_rsa2048_oneplus.pem",
    "ec2647574df2ea01127ee210f838965daa884e61888c49bbf6a9c59457f46b89": "Realtek testkey_rsa4096_realtek.pem",
    "f2cfc4f17ccc67ac11e6223ca6a2594decf865603aed8895adb68c868e77ee47": "NCC Group sign_key.pem",
}

# Stati osservati in attestazioni reali, usati quando il pacchetto non contiene il bootloader.
# Chiavi da caricare come avb_custom_key pubblicate fuori dal pacchetto (SHA-256 del blob AVB -> URL)
EXTERNAL_CUSTOM_KEYS = {
    "bf7cb6d5ea5327cba4ad35a5ae709131cfad52b318319c90e07a6e3be4dcb175":
        "https://images.ecloud.global/stable/pkmd_pixel.bin",  # /e/OS, Pixel (verificato 2026-12-14)
}

OBSERVED_STATES = {
    "9ba0f20d964e0c638028acdac09a7f4675f12f295861512ef88d9b11a3f45094":
        ("green", "/e/OS: green observed in a real attestation of a Fairphone 6"),
}

# Partizioni e file da estrarre (nome senza estensione, minuscolo).
WANTED_EXACT = {"boot", "init_boot", "recovery", "tee", "vbmeta", "vbmeta_system",
                "vbmeta_vendor", "vendor_boot"}
WANTED_PREFIX = ("lk", "abl", "aboot", "emmc_appsboot", "xbl", "bootloader", "preloader",
                 "avb_custom_key", "avb_pkmd")
# aboot / emmc_appsboot: bootloader LK dei SoC Qualcomm più vecchi (es. Fairphone 3, msm8953)
BOOTLOADER_PREFIX = ("lk", "abl", "aboot", "emmc_appsboot", "xbl", "bootloader")
# Partizioni grandi non estratte: se sono chained, la loro vbmeta non è disponibile.
NOT_EXTRACTED = {"system", "vendor", "product", "system_ext", "odm", "vendor_dlkm",
                 "system_dlkm", "odm_dlkm", "super"}
# Immagini in cui cercare la vbmeta principale quando manca vbmeta.img.
FOOTER_FALLBACK = ("boot", "recovery", "vendor_boot", "init_boot")
CUSTOM_KEY_PREFIX = ("avb_custom_key", "avb_pkmd")
EXTENSIONS = r"\.(img|bin|elf|melf|mbn)$"

# Stringhe dei certificati di firma che indicano chiavi o certificati di prova.
TEST_CERT_PATTERN = re.compile(
    rb"(General Use Test Key[ -~]{0,40}|[ -~]{0,30}for testing only[ -~]{0,10}|"
    rb"[ -~]{0,20}(?:Test|TEST) (?:Root|CA|Key|Signing)[ -~]{0,30}|testkey_[a-z0-9_]+)")

# --------------------------------------------------------------------------------------------
# Messaggi
# --------------------------------------------------------------------------------------------

MSG = {
    "it": {
        "aosp_test_key": "La vbmeta principale è firmata con la chiave di test pubblica di AOSP {name}: la sua chiave privata è pubblica.",
        "mfr_test_key": "La vbmeta principale è firmata con una chiave di test pubblica di produttore ({name}).",
        "chain_test_key": "La partizione chained {part} è firmata con una chiave di test pubblica ({name}).",
        "green_test_key": "Stato verde con una chiave di test: la garanzia di verified boot è nulla (chiunque può firmare un sistema accettato come verde).",
        "flags": "Flags della vbmeta = {flags}: verifica o hashtree disabilitati.",
        "unsigned": "La vbmeta {file} non è firmata (algoritmo NONE).",
        "sig_fail": "Firma NON valida per {file}.",
        "sig_unchecked": "Firma di {file} non verificata (algoritmo {algo} non supportato dallo script).",
        "chain_key_mismatch": "La chiave di {file} non coincide con quella fissata nel chain descriptor.",
        "chain_missing": "Partizione chained {part} assente dal pacchetto: catena e vbmeta digest incompleti.",
        "hash_fail": "Hash di {part} NON corrispondente al descriptor.",
        "rollback_zero": "Rollback index 0 su tutte le vbmeta: nessuna protezione dal ritorno a build più vecchie.",
        "dev_keys": "Fingerprint con {tag}: la piattaforma è firmata con chiavi di sviluppo/test.",
        "vendor_old": "Patch vendor ({vendor}) più vecchia di {months} mesi rispetto a quella di sistema ({system}).",
        "published_match": "La chiave coincide con quella pubblicata nel JSON di ingresso.",
        "published_mismatch": "La chiave NON coincide con quella pubblicata nel JSON di ingresso ({pub}).",
        "test_cert": "Nel file {file} compaiono stringhe da certificato di prova: {strings}. Spesso è solo il valore predefinito degli strumenti di firma (es. Qualcomm), da verificare.",
        "custom_key_mismatch": "Il file {file} contiene una chiave diversa da quella della vbmeta ({sha}).",
        "multi_keys": "Catena firmata con {n} chiavi diverse; solo quella della vbmeta principale è attestata.",
        "no_vbmeta": "vbmeta.img assente: impossibile analizzare le chiavi AVB.",
        "vbmeta_from_footer": "Nessuna vbmeta.img nel pacchetto: chiave e catena lette dalla vbmeta nel footer AVB di {file}, che libavb usa come vbmeta principale quando la partizione vbmeta non esiste.",
        "no_avb": "Nessuna vbmeta.img e nessun footer AVB in {files}: la vbmeta potrebbe stare solo in system/vendor (non estratte) o il dispositivo potrebbe usare un verified boot precedente ad AVB 2.0.",
        "chain_not_extracted": "La partizione chained {part} contiene la propria vbmeta, ma lo script non la estrae (dimensioni): catena e vbmeta digest non verificati per {part}.",
        "state_unknown": "Il pacchetto non contiene il bootloader e la chiave non è in un avb_custom_key: lo stato va confermato con un'attestazione reale.",
        "basis_custom": "chiave AVB personalizzata nel pacchetto ({file}) da caricare con fastboot flash avb_custom_key",
        "basis_embedded": "chiave compilata nel bootloader ({file})",
        "basis_pixel": "bootloader Google: accetta come verde solo le chiavi Google, le altre vanno caricate come avb_custom_key",
        "external_custom_key": "La chiave da caricare come avb_custom_key non è nel pacchetto ma è pubblicata a parte: {url} (coincide con la chiave della vbmeta).",
        "pixel_no_custom_key": "Pixel senza avb_custom_key nel pacchetto: per ribloccare il bootloader la chiave va estratta dalla vbmeta e caricata a mano (fastboot flash avb_custom_key); altrimenti il bootloader resta sbloccato (stato orange).",
        "basis_observed": "stato osservato: {note}",
        "basis_unknown": "non determinabile dal pacchetto",
        "error": "ERRORE: {err}",
    },
    "en": {
        "aosp_test_key": "The top-level vbmeta is signed with the public AOSP test key {name}: its private key is public.",
        "mfr_test_key": "The top-level vbmeta is signed with a public manufacturer test key ({name}).",
        "chain_test_key": "The chained partition {part} is signed with a public test key ({name}).",
        "green_test_key": "Green state with a test key: the verified boot guarantee is void (anyone can sign an OS accepted as green).",
        "flags": "vbmeta flags = {flags}: verification or hashtree disabled.",
        "unsigned": "The vbmeta {file} is not signed (algorithm NONE).",
        "sig_fail": "INVALID signature for {file}.",
        "sig_unchecked": "Signature of {file} not checked (algorithm {algo} not supported by the script).",
        "chain_key_mismatch": "The key of {file} does not match the one pinned in the chain descriptor.",
        "chain_missing": "Chained partition {part} missing from the package: chain and vbmeta digest incomplete.",
        "hash_fail": "Hash of {part} does NOT match its descriptor.",
        "rollback_zero": "Rollback index 0 on every vbmeta: no protection against older builds.",
        "dev_keys": "Fingerprint with {tag}: the platform is signed with development/test keys.",
        "vendor_old": "Vendor patch ({vendor}) more than {months} months older than the system one ({system}).",
        "published_match": "The key matches the one published in the input JSON.",
        "published_mismatch": "The key does NOT match the one published in the input JSON ({pub}).",
        "test_cert": "The file {file} contains test certificate strings: {strings}. Often just the default value of the signing tools (e.g. Qualcomm), to be checked.",
        "custom_key_mismatch": "The file {file} holds a key different from the vbmeta one ({sha}).",
        "multi_keys": "Chain signed with {n} different keys; only the top-level vbmeta key is attested.",
        "no_vbmeta": "vbmeta.img missing: the AVB keys can't be analysed.",
        "vbmeta_from_footer": "No vbmeta.img in the package: key and chain read from the vbmeta in the AVB footer of {file}, which libavb uses as top-level vbmeta when the vbmeta partition doesn't exist.",
        "no_avb": "No vbmeta.img and no AVB footer in {files}: the vbmeta may only be in system/vendor (not extracted), or the device may use a verified boot older than AVB 2.0.",
        "chain_not_extracted": "The chained partition {part} holds its own vbmeta, but the script doesn't extract it (size): chain and vbmeta digest not verified for {part}.",
        "state_unknown": "The package contains no bootloader and the key is not in an avb_custom_key: the state must be confirmed with a real attestation.",
        "basis_custom": "custom AVB key in the package ({file}) to be loaded with fastboot flash avb_custom_key",
        "basis_embedded": "key compiled into the bootloader ({file})",
        "basis_pixel": "Google bootloader: only Google keys are green, others must be loaded as avb_custom_key",
        "external_custom_key": "The key to be loaded as avb_custom_key is not in the package but is published separately: {url} (it matches the vbmeta key).",
        "pixel_no_custom_key": "Pixel with no avb_custom_key in the package: relocking the bootloader requires extracting the key from the vbmeta and loading it by hand (fastboot flash avb_custom_key); otherwise the bootloader stays unlocked (orange state).",
        "basis_observed": "observed state: {note}",
        "basis_unknown": "can't be derived from the package",
        "error": "ERROR: {err}",
    },
}
LANG = "it"


def msg(key, **kw):
    return MSG[LANG][key].format(**kw)


# --------------------------------------------------------------------------------------------
# Lettura delle strutture AVB
# --------------------------------------------------------------------------------------------

DI_SHA256 = bytes.fromhex("3031300d060960864801650304020105000420")
DI_SHA512 = bytes.fromhex("3051300d060960864801650304020305000440")
RSA_ALGOS = {1: ("sha256", DI_SHA256), 2: ("sha256", DI_SHA256), 3: ("sha256", DI_SHA256),
             4: ("sha512", DI_SHA512), 5: ("sha512", DI_SHA512), 6: ("sha512", DI_SHA512)}
ALGO_NAMES = {0: "NONE", 1: "SHA256_RSA2048", 2: "SHA256_RSA4096", 3: "SHA256_RSA8192",
              4: "SHA512_RSA2048", 5: "SHA512_RSA4096", 6: "SHA512_RSA8192",
              7: "MLDSA65", 8: "MLDSA87"}
MLDSA_KEY_TYPES = {7: "ML-DSA-65", 8: "ML-DSA-87"}

# --------------------------------------------------------------------------------------------
# Verifica ML-DSA (FIPS 204), solo libreria standard
# --------------------------------------------------------------------------------------------

MLDSA_Q = 8380417
MLDSA_D = 13
# k, l, tau, beta, gamma1, gamma2, omega, lunghezza di c~ (lambda/4)
MLDSA_PARAMS = {
    7: (6, 5, 49, 196, 1 << 19, (MLDSA_Q - 1) // 32, 55, 48),  # AVB_ALGORITHM_TYPE_MLDSA65
    8: (8, 7, 60, 120, 1 << 19, (MLDSA_Q - 1) // 32, 75, 64),  # AVB_ALGORITHM_TYPE_MLDSA87
}


def _brv8(x):
    return int("{:08b}".format(x)[::-1], 2)


MLDSA_ZETAS = [pow(1753, _brv8(i), MLDSA_Q) for i in range(256)]


def _ntt(a):
    w = list(a)
    m, ln = 0, 128
    while ln >= 1:
        start = 0
        while start < 256:
            m += 1
            z = MLDSA_ZETAS[m]
            for j in range(start, start + ln):
                t = z * w[j + ln] % MLDSA_Q
                w[j + ln] = (w[j] - t) % MLDSA_Q
                w[j] = (w[j] + t) % MLDSA_Q
            start += 2 * ln
        ln //= 2
    return w


def _intt(w):
    a = list(w)
    m, ln = 256, 1
    while ln < 256:
        start = 0
        while start < 256:
            m -= 1
            z = MLDSA_Q - MLDSA_ZETAS[m]
            for j in range(start, start + ln):
                t = a[j]
                a[j] = (t + a[j + ln]) % MLDSA_Q
                a[j + ln] = z * (t - a[j + ln]) % MLDSA_Q
            start += 2 * ln
        ln *= 2
    return [x * 8347681 % MLDSA_Q for x in a]


def _unpack(data, bits, count):
    v = int.from_bytes(data, "little")
    mask = (1 << bits) - 1
    return [(v >> (bits * i)) & mask for i in range(count)]


def _pack(coeffs, bits):
    v = 0
    for i, c in enumerate(coeffs):
        v |= c << (bits * i)
    return v.to_bytes(bits * len(coeffs) // 8, "little")


def _rej_ntt_poly(seed):
    n = 840
    while True:
        buf = hashlib.shake_128(seed).digest(n)
        out = []
        for i in range(0, n - 2, 3):
            z = buf[i] | (buf[i + 1] << 8) | ((buf[i + 2] & 0x7f) << 16)
            if z < MLDSA_Q:
                out.append(z)
                if len(out) == 256:
                    return out
        n *= 2


def _sample_in_ball(ctilde, tau):
    n = 256
    while True:
        buf = hashlib.shake_256(ctilde).digest(n)
        signs = int.from_bytes(buf[:8], "little")
        c = [0] * 256
        k = 8
        ok = True
        for i in range(256 - tau, 256):
            while True:
                if k >= n:
                    ok = False
                    break
                j = buf[k]
                k += 1
                if j <= i:
                    break
            if not ok:
                break
            c[i] = c[j]
            c[j] = MLDSA_Q - 1 if (signs >> (i + tau - 256)) & 1 else 1
        if ok:
            return c
        n *= 2


def _use_hint(h, r, gamma2):
    m = (MLDSA_Q - 1) // (2 * gamma2)
    rp = r % MLDSA_Q
    r0 = rp % (2 * gamma2)
    if r0 > gamma2:
        r0 -= 2 * gamma2
    if rp - r0 == MLDSA_Q - 1:
        r1, r0 = 0, r0 - 1
    else:
        r1 = (rp - r0) // (2 * gamma2)
    if h:
        return (r1 + 1) % m if r0 > 0 else (r1 - 1) % m
    return r1


def mldsa_verify(algo, pk, message, sig, ctx=b""):
    """ML-DSA.Verify di FIPS 204 (firma "pura", contesto vuoto come in libavb).
    pk è la chiave grezza (senza l'intestazione AVB di 4 byte)."""
    k, l, tau, beta, gamma1, gamma2, omega, clen = MLDSA_PARAMS[algo]
    zbits = (gamma1 - 1).bit_length() + 1
    if len(pk) != 32 + 320 * k or len(sig) != clen + 32 * zbits * l + omega + k:
        return False
    rho = pk[:32]
    t1 = [_unpack(pk[32 + 320 * i:32 + 320 * (i + 1)], 10, 256) for i in range(k)]
    ctilde = sig[:clen]
    p = clen
    z = []
    for _ in range(l):
        z.append([gamma1 - x for x in _unpack(sig[p:p + 32 * zbits], zbits, 256)])
        p += 32 * zbits
    y = sig[p:]
    h = [[0] * 256 for _ in range(k)]
    idx = 0
    for i in range(k):
        if y[omega + i] < idx or y[omega + i] > omega:
            return False
        first = idx
        while idx < y[omega + i]:
            if idx > first and y[idx - 1] >= y[idx]:
                return False
            h[i][y[idx]] = 1
            idx += 1
    if any(y[idx:omega]):
        return False
    if max(abs(x) for zi in z for x in zi) >= gamma1 - beta:
        return False
    tr = hashlib.shake_256(pk).digest(64)
    mu = hashlib.shake_256(tr + bytes([0, len(ctx)]) + ctx + message).digest(64)
    c_hat = _ntt(_sample_in_ball(ctilde, tau))
    z_hat = [_ntt([x % MLDSA_Q for x in zi]) for zi in z]
    w1bits = ((MLDSA_Q - 1) // (2 * gamma2) - 1).bit_length()
    w1enc = b""
    for i in range(k):
        acc = [0] * 256
        for j in range(l):
            a = _rej_ntt_poly(rho + bytes([j, i]))
            zj = z_hat[j]
            for n in range(256):
                acc[n] += a[n] * zj[n]
        t1_hat = _ntt([x << MLDSA_D for x in t1[i]])
        w = _intt([(acc[n] - c_hat[n] * t1_hat[n]) % MLDSA_Q for n in range(256)])
        w1enc += _pack([_use_hint(h[i][n], w[n], gamma2) for n in range(256)], w1bits)
    return hashlib.shake_256(mu + w1enc).digest(clen) == ctilde



def read_vbmeta(path):
    """Ritorna (dati del file, blob vbmeta) per una vbmeta o un'immagine con footer AVBf."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:4] == b"AVB0":
        blob = data
    else:
        footer = data[-64:]
        if footer[:4] != b"AVBf":
            return data, None
        _orig, off, size = struct.unpack(">QQQ", footer[12:36])
        blob = data[off:off + size]
        if blob[:4] != b"AVB0":
            return data, None
    auth, aux = struct.unpack(">QQ", blob[12:28])
    return data, blob[:256 + auth + aux]


def parse_vbmeta(blob):
    auth_size, aux_size = struct.unpack(">QQ", blob[12:28])
    algo, = struct.unpack(">I", blob[28:32])
    (h_off, h_sz, s_off, s_sz, pk_off, pk_sz, _pm_off, _pm_sz,
     d_off, d_sz, rollback) = struct.unpack(">11Q", blob[32:120])
    flags, = struct.unpack(">I", blob[120:124])
    release = blob[128:176].split(b"\0")[0].decode(errors="replace")
    auth = blob[256:256 + auth_size]
    aux = blob[256 + auth_size:256 + auth_size + aux_size]
    pk = aux[pk_off:pk_off + pk_sz]
    res = {"algo": algo, "algo_name": ALGO_NAMES.get(algo, f"type {algo}"), "flags": flags,
           "rollback": rollback, "release": release, "pk": pk, "props": [], "hash": [],
           "hashtree": [], "chain": [], "sig": None}
    if algo == 0:
        res["sig"] = "unsigned"
    elif algo in RSA_ALGOS and len(pk) >= 8:
        hname, di = RSA_ALGOS[algo]
        digest = hashlib.new(hname, blob[:256] + aux).digest()
        bits, = struct.unpack(">I", pk[:4])
        n = int.from_bytes(pk[8:8 + bits // 8], "big")
        sig = int.from_bytes(auth[s_off:s_off + s_sz], "big")
        em = pow(sig, 65537, n).to_bytes(bits // 8, "big")
        expected = b"\x00\x01" + b"\xff" * (bits // 8 - 3 - len(di) - len(digest)) + b"\x00" + di + digest
        res["sig"] = "ok" if digest == auth[h_off:h_off + h_sz] and em == expected else "fail"
    elif algo in MLDSA_PARAMS and len(pk) >= 4:
        # libavb: ML-DSA pura, contesto vuoto, messaggio = header (256 byte) || blocco aux;
        # la chiave AVB è uint32 lunghezza || chiave grezza
        klen, = struct.unpack(">I", pk[:4])
        res["sig"] = "ok" if klen == len(pk) - 4 and mldsa_verify(
            algo, pk[4:], blob[:256] + aux, auth[s_off:s_off + s_sz]) else "fail"
    else:
        res["sig"] = "unchecked"
    p = d_off
    while p < d_off + d_sz:
        tag, nf = struct.unpack(">QQ", aux[p:p + 16])
        body = aux[p + 16:p + 16 + nf]
        if tag == 0:
            kl, vl = struct.unpack(">QQ", body[:16])
            res["props"].append((body[16:16 + kl].decode(errors="replace"),
                                 body[17 + kl:17 + kl + vl].decode(errors="replace")))
        elif tag == 1:
            nl, sl, rl = struct.unpack(">III", body[88:100])
            res["hashtree"].append(body[164:164 + nl].decode(errors="replace"))
        elif tag == 2:
            isz, = struct.unpack(">Q", body[:8])
            alg = body[8:40].split(b"\0")[0].decode()
            nl, sl, dl = struct.unpack(">III", body[40:52])
            name = body[116:116 + nl].decode(errors="replace")
            salt = body[116 + nl:116 + nl + sl]
            dg = body[116 + nl + sl:116 + nl + sl + dl]
            res["hash"].append((name, isz, alg, salt, dg))
        elif tag == 4:
            rbl, nl, kl = struct.unpack(">III", body[:12])
            res["chain"].append((body[76:76 + nl].decode(errors="replace"), rbl,
                                 body[76 + nl:76 + nl + kl]))
        p += 16 + nf
    return res


def key_info(pk, algo):
    """Impronte della chiave AVB. Per RSA il blob è uint32 bit || n0inv || n || rr, per ML-DSA
    uint32 lunghezza || chiave grezza; material è ciò che si cerca nel bootloader."""
    head = struct.unpack(">I", pk[:4])[0] if len(pk) >= 4 else 0
    if algo in MLDSA_KEY_TYPES:
        bits, ktype, material = None, MLDSA_KEY_TYPES[algo], pk[4:4 + head]
    else:
        bits = head
        ktype = "RSA-{}".format(bits) if bits else None
        material = pk[8:8 + bits // 8] if bits else b""
    return {"sha256": hashlib.sha256(pk).hexdigest(), "sha1": hashlib.sha1(pk).hexdigest(),
            "bits": bits, "type": ktype, "material": material}


def test_key_name(sha):
    if sha in AOSP_TEST_KEYS:
        return "aosp", AOSP_TEST_KEYS[sha]
    if sha in MANUFACTURER_TEST_KEYS:
        return "manufacturer", MANUFACTURER_TEST_KEYS[sha]
    return None, None


def lzma_streams(data):
    """Flussi LZMA (formato alone) dentro un'immagine, es. il LinuxLoader dell'ABL Qualcomm."""
    for m in re.finditer(rb"\x5d\x00\x00", data):
        try:
            out = lzma.LZMADecompressor(format=lzma.FORMAT_ALONE).decompress(
                data[m.start():], max_length=64 * 1024 * 1024)
        except Exception:
            continue
        if len(out) >= 10000:
            yield out


def months_between(a, b):
    ya, ma = int(a[:4]), int(a[5:7])
    yb, mb = int(b[:4]), int(b[5:7])
    return (yb - ya) * 12 + (mb - ma)


# --------------------------------------------------------------------------------------------
# Analisi di una cartella di immagini
# --------------------------------------------------------------------------------------------

def find(folder, stem):
    for ext in (".img", ".bin"):
        p = os.path.join(folder, stem + ext)
        if os.path.exists(p):
            return p
    return None


def analyze_folder(folder, item):
    files = sorted(f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f)))
    out = {"device": item.get("device"), "codename": item.get("codename"),
           "version": item.get("version"), "android": item.get("android"),
           "avb": None, "verifiedbootstate": "unknown", "notice": [],
           "avb_sha1": None, "avb_bits": None, "avb_key_type": None, "verifiedbootstate_basis": None,
           "platform": None, "verified_boot_hash": None, "security_patch": {},
           "fingerprint": None, "chain": [], "files": files, "folder": folder}
    notice = out["notice"]
    lower = {f.lower(): f for f in files}
    stems = {re.sub(EXTENSIONS, "", f.lower()): f for f in files}

    # piattaforma: "lk" esatto (o lk_a, lk-...) è MediaTek; lksecapp, aboot ed emmc_appsboot
    # sono partizioni Qualcomm (bootloader LK dei SoC più vecchi)
    if any(re.match(r"lk($|[_\-.])", s) or s.startswith("preloader") for s in stems):
        out["platform"] = "MediaTek"
    elif any(s.startswith(("abl", "xbl", "lksecapp", "aboot", "emmc_appsboot")) for s in stems):
        out["platform"] = "Qualcomm"
    pixel_bl = None
    for s, f in stems.items():
        if s.startswith("bootloader"):
            with open(os.path.join(folder, f), "rb") as fh:
                if fh.read(4) == b"FBPK":
                    pixel_bl = f
                    out["platform"] = "Google Pixel"
    # Pixel senza bootloader nel pacchetto (es. /e/OS): si riconosce dal nome del dispositivo
    is_pixel = bool(pixel_bl) or str(item.get("device") or "").startswith("Google Pixel")
    if is_pixel:
        out["platform"] = "Google Pixel"

    vb = find(folder, "vbmeta")
    blob, top_part = None, "vbmeta"
    if vb:
        _, blob = read_vbmeta(vb)
    if blob is None:
        for part in FOOTER_FALLBACK:
            p = find(folder, part)
            if p:
                _, blob = read_vbmeta(p)
                if blob is not None:
                    top_part = part
                    break
        if blob is None:
            tried = [os.path.basename(find(folder, x)) for x in FOOTER_FALLBACK if find(folder, x)]
            notice.append(msg("no_avb", files=", ".join(tried) or "-") if not vb else msg("no_vbmeta"))
            return out
        notice.append(msg("vbmeta_from_footer", file=os.path.basename(find(folder, top_part))))
    top = parse_vbmeta(blob)
    ki = key_info(top["pk"], top["algo"])
    out.update(avb=ki["sha256"], avb_sha1=ki["sha1"], avb_bits=ki["bits"], avb_key_type=ki["type"])
    out["chain"].append({"partition": top_part, "algorithm": top["algo_name"],
                         "key": ki["sha256"], "rollback_index": top["rollback"],
                         "signature": top["sig"], "tool": top["release"]})

    kind, name = test_key_name(ki["sha256"])
    if kind == "aosp":
        notice.append(msg("aosp_test_key", name=name))
    elif kind == "manufacturer":
        notice.append(msg("mfr_test_key", name=name))
    if top["flags"]:
        notice.append(msg("flags", flags=top["flags"]))
    top_file = os.path.basename(find(folder, top_part))
    if top["sig"] == "unsigned":
        notice.append(msg("unsigned", file=top_file))
    elif top["sig"] == "fail":
        notice.append(msg("sig_fail", file=top_file))
    elif top["sig"] == "unchecked":
        notice.append(msg("sig_unchecked", file=top_file, algo=top["algo_name"]))

    props = list(top["props"])
    hashes = [(top, h) for h in top["hash"]]
    digest = hashlib.sha256(blob)
    chain_complete = True
    keys = {ki["sha256"]}
    rollbacks = [top["rollback"]]
    for part, rbl, pinned in top["chain"]:
        p = find(folder, part)
        if not p:
            chain_complete = False
            notice.append(msg("chain_not_extracted" if part in NOT_EXTRACTED else "chain_missing",
                              part=part))
            continue
        data, cblob = read_vbmeta(p)
        if cblob is None:
            chain_complete = False
            notice.append(msg("chain_missing", part=part))
            continue
        c = parse_vbmeta(cblob)
        cki = key_info(c["pk"], c["algo"])
        keys.add(cki["sha256"])
        rollbacks.append(c["rollback"])
        out["chain"].append({"partition": part, "algorithm": c["algo_name"], "key": cki["sha256"],
                             "rollback_index": c["rollback"], "rollback_location": rbl,
                             "signature": c["sig"], "pinned_key_match": c["pk"] == pinned})
        if c["pk"] != pinned:
            notice.append(msg("chain_key_mismatch", file=os.path.basename(p)))
        if c["sig"] == "fail":
            notice.append(msg("sig_fail", file=os.path.basename(p)))
        elif c["sig"] == "unsigned":
            notice.append(msg("unsigned", file=os.path.basename(p)))
        ck, cn = test_key_name(cki["sha256"])
        if ck and cki["sha256"] != ki["sha256"]:
            notice.append(msg("chain_test_key", part=part, name=cn))
        props += c["props"]
        hashes += [(c, h) for h in c["hash"]]
        digest.update(cblob)
    if chain_complete:
        out["verified_boot_hash"] = digest.hexdigest()
    if len(keys) > 1:
        notice.append(msg("multi_keys", n=len(keys)))
    if all(r == 0 for r in rollbacks):
        notice.append(msg("rollback_zero"))

    # hash delle immagini disponibili
    for _owner, (part, isz, alg, salt, dg) in hashes:
        p = find(folder, part)
        if not p:
            continue
        with open(p, "rb") as f:
            data = f.read(isz)
        if hashlib.new(alg, salt + data).digest() != dg:
            notice.append(msg("hash_fail", part=part))

    # proprietà di build
    pd = {}
    for k, v in props:
        pd.setdefault(k, v)
    fps = [v for k, v in pd.items() if k.endswith(".fingerprint")]
    out["fingerprint"] = pd.get("com.android.build.system.fingerprint") or (fps[0] if fps else None)
    for part in ("system", "vendor", "boot"):
        v = pd.get(f"com.android.build.{part}.security_patch")
        if v:
            out["security_patch"][part] = v
    for tag in ("dev-keys", "test-keys"):
        if any(tag in fp for fp in fps):
            notice.append(msg("dev_keys", tag=tag))
            break
    spl = out["security_patch"]
    if "system" in spl and "vendor" in spl and months_between(spl["vendor"], spl["system"]) > 6:
        notice.append(msg("vendor_old", vendor=spl["vendor"], system=spl["system"],
                          months=months_between(spl["vendor"], spl["system"])))
    pub = (item.get("avb") or "").lower()
    if pub:
        notice.append(msg("published_match") if pub == ki["sha256"] else
                      msg("published_mismatch", pub=pub))

    # stato di verified boot atteso
    modulus = ki["material"]
    custom = None
    for s, f in stems.items():
        if s.startswith(CUSTOM_KEY_PREFIX):
            with open(os.path.join(folder, f), "rb") as fh:
                ck = fh.read()
            if ck == top["pk"]:
                custom = f
            else:
                notice.append(msg("custom_key_mismatch", file=f, sha=hashlib.sha256(ck).hexdigest()))
    embedded = None
    test_strings = {}
    for s, f in sorted(stems.items()):
        if not s.startswith(BOOTLOADER_PREFIX + ("preloader", "tee")):
            continue
        with open(os.path.join(folder, f), "rb") as fh:
            data = fh.read()
        blobs = [data]
        if s.startswith("abl"):
            blobs += list(lzma_streams(data))
        for b in blobs:
            if s.startswith(BOOTLOADER_PREFIX) and not embedded and modulus and \
                    (top["pk"] in b or modulus in b):
                embedded = f
            for m in TEST_CERT_PATTERN.finditer(b):
                # toglie i byte DER finiti tra i caratteri stampabili (es. "*" iniziale, "1" finale)
                text = re.sub(r"^[^A-Za-z(]+|[^A-Za-z)]+$", "", m.group(0).decode(errors="replace"))
                test_strings.setdefault(f, set()).add(text)
    for f, ss in test_strings.items():
        notice.append(msg("test_cert", file=f, strings="; ".join(sorted(ss)[:4])))

    # una chiave compilata nel bootloader vince su avb_custom_key: il bootloader
    # controlla prima le chiavi incorporate, la chiave utente dà solo lo stato giallo
    if embedded:
        out["verifiedbootstate"] = "green"
        out["verifiedbootstate_basis"] = msg("basis_embedded", file=embedded)
    elif custom:
        out["verifiedbootstate"] = "yellow"
        out["verifiedbootstate_basis"] = msg("basis_custom", file=custom)
    elif is_pixel:
        out["verifiedbootstate"] = "yellow"
        out["verifiedbootstate_basis"] = msg("basis_pixel")
        if not custom:
            ext = EXTERNAL_CUSTOM_KEYS.get(ki["sha256"])
            notice.append(msg("external_custom_key", url=ext) if ext else msg("pixel_no_custom_key"))
    elif ki["sha256"] in OBSERVED_STATES:
        st, note = OBSERVED_STATES[ki["sha256"]]
        out["verifiedbootstate"] = st
        out["verifiedbootstate_basis"] = msg("basis_observed", note=note)
    else:
        out["verifiedbootstate_basis"] = msg("basis_unknown")
        notice.append(msg("state_unknown"))
    if out["verifiedbootstate"] == "green" and kind:
        notice.append(msg("green_test_key"))
    return out


# --------------------------------------------------------------------------------------------
# Download ed estrazione
# --------------------------------------------------------------------------------------------

def wanted(name):
    """Nome con cui salvare il file estratto, None se il file non interessa.

    Le partizioni si riconoscono anche con un suffisso dopo "-" (es. /e/OS:
    recovery-e-4.5.1-...-FP6.img), e vengono salvate col nome canonico (recovery.img).
    """
    base = os.path.basename(name)
    m = re.search(EXTENSIONS, base.lower())
    if not m:
        return None
    stem = base.lower()[:m.start()]
    if stem in WANTED_EXACT:
        return base
    for part in WANTED_EXACT:
        if stem.startswith(part + "-"):
            return part + m.group(0)
    if stem.startswith(WANTED_PREFIX):
        return base
    return None


def download(url, dest, sha256=None, ctx=None):
    req = urllib.request.Request(url, headers={"User-Agent": "avb-firmware-audit"})
    h = hashlib.sha256()
    with urllib.request.urlopen(req, context=ctx, timeout=120) as r, open(dest, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        done, last = 0, 0
        free = shutil.disk_usage(os.path.dirname(dest)).free
        if total and total > free:
            raise RuntimeError(f"spazio su disco insufficiente: servono {total} byte, liberi {free}")
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
            h.update(chunk)
            done += len(chunk)
            if time.time() - last > 2:
                pct = f"{done * 100 / total:5.1f}%" if total else ""
                print(f"\r    {done / 1e6:9.1f} MB {pct}", end="", flush=True)
                last = time.time()
    print(f"\r    {done / 1e6:9.1f} MB scaricati          ")
    got = h.hexdigest()
    if sha256 and got != sha256.lower():
        raise RuntimeError(f"SHA-256 non corrispondente: atteso {sha256}, ottenuto {got}")
    return got


def extract_wanted(zip_path, dest, depth=0):
    """Estrae i file utili (anche da zip annidati) in dest, usando solo il nome base."""
    extracted = []
    with zipfile.ZipFile(zip_path) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            base = os.path.basename(info.filename)
            if not base:
                continue
            name = wanted(base)
            if name:
                target = os.path.join(dest, name)
                if os.path.exists(target):
                    target = os.path.join(dest, f"{depth}_{name}")
                with zf.open(info) as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst, 1 << 20)
                extracted.append(os.path.basename(target))
            elif base.lower().endswith(".zip") and depth < 2:
                with tempfile.TemporaryDirectory(dir=dest) as tmp:
                    inner = os.path.join(tmp, base)
                    with zf.open(info) as src, open(inner, "wb") as dst:
                        shutil.copyfileobj(src, dst, 1 << 20)
                    try:
                        extracted += extract_wanted(inner, dest, depth + 1)
                    except zipfile.BadZipFile:
                        pass
    return extracted


# --------------------------------------------------------------------------------------------
# Interfaccia
# --------------------------------------------------------------------------------------------

def parse_selection(text, n):
    text = text.strip().lower()
    if text in ("all", "tutti", "*"):
        return list(range(1, n + 1))
    sel = []
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            sel += list(range(int(a), int(b) + 1))
        else:
            sel.append(int(part))
    bad = [i for i in sel if i < 1 or i > n]
    if bad:
        raise ValueError(f"numeri fuori elenco: {bad}")
    return list(dict.fromkeys(sel))


def safe_name(s):
    return re.sub(r"[^A-Za-z0-9._-]", "_", str(s))


def main():
    global LANG
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("json", nargs="?", help="JSON dei dispositivi (device, codename, version, android, url)")
    ap.add_argument("--select", help='numeri separati da virgola, intervalli (2-5) o "all"')
    ap.add_argument("--workdir", default="avb_audit", help="cartella di lavoro (default: avb_audit)")
    ap.add_argument("--out", help="JSON dei risultati (default: <workdir>/avb_audit_results.json)")
    ap.add_argument("--keep-zip", action="store_true", help="non cancellare gli zip scaricati")
    ap.add_argument("--skip-download", action="store_true",
                    help="non scaricare: analizza le cartelle <codename>_<version> già presenti")
    ap.add_argument("--analyze-dir", action="append", default=[],
                    help="analizza una cartella di immagini già estratte (ripetibile)")
    ap.add_argument("--cafile", help="bundle di certificati CA per HTTPS (proxy aziendali)")
    ap.add_argument("--lang", choices=("it", "en"), default="it", help="lingua delle note")
    args = ap.parse_args()
    LANG = args.lang
    os.makedirs(args.workdir, exist_ok=True)
    out_path = args.out or os.path.join(args.workdir, "avb_audit_results.json")
    results = []

    for d in args.analyze_dir:
        name = os.path.basename(os.path.normpath(d))
        cn, _, ver = name.partition("_")
        print(f"== analisi di {d}")
        results.append(analyze_folder(d, {"device": None, "codename": cn, "version": ver or None}))

    if args.json:
        with open(args.json, encoding="utf-8") as f:
            items = json.load(f)
        for i, it in enumerate(items, 1):
            print(f"[{i}] {it.get('device')} | {it.get('codename')} | {it.get('version')} | "
                  f"Android {it.get('android')} | {it.get('url')}")
        sel_text = args.select
        if sel_text is None:
            sel_text = input('\nScegli i numeri (es. 1 oppure 1,3,5 oppure 2-4 oppure "all"): ')
        selection = parse_selection(sel_text, len(items))
        ctx = ssl.create_default_context(cafile=args.cafile) if args.cafile else None
        dl_dir = os.path.join(args.workdir, "_downloads")
        os.makedirs(dl_dir, exist_ok=True)
        for i in selection:
            it = items[i - 1]
            folder = os.path.join(args.workdir, f"{safe_name(it['codename'])}_{safe_name(it['version'])}")
            print(f"\n[{i}] {it.get('device')} ({it['codename']} {it['version']})")
            zip_path = None
            try:
                if not args.skip_download:
                    os.makedirs(folder, exist_ok=True)
                    zip_name = safe_name(it.get("filename") or os.path.basename(it["url"].split("?")[0]))
                    zip_path = os.path.join(dl_dir, zip_name)
                    print(f"    download {it['url']}")
                    download(it["url"], zip_path, it.get("sha256"), ctx)
                    got = extract_wanted(zip_path, folder)
                    print(f"    estratti {len(got)} file: {', '.join(sorted(got))}")
                    if not args.keep_zip:
                        os.remove(zip_path)
                if not os.path.isdir(folder):
                    raise RuntimeError(f"cartella {folder} assente")
                res = analyze_folder(folder, it)
            except Exception as e:  # un errore su un pacchetto non ferma gli altri
                print(f"    {msg('error', err=e)}")
                res = {"device": it.get("device"), "codename": it.get("codename"),
                       "version": it.get("version"), "android": it.get("android"),
                       "avb": None, "verifiedbootstate": "unknown", "notice": [msg("error", err=e)]}
                if zip_path and os.path.exists(zip_path) and not args.keep_zip:
                    os.remove(zip_path)
                if os.path.isdir(folder) and not os.listdir(folder):
                    os.rmdir(folder)
            results.append(res)
            print(f"    avb={res.get('avb')}  verifiedbootstate={res.get('verifiedbootstate')}")
            for n in res.get("notice", []):
                print(f"    - {n}")

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=1, ensure_ascii=False)
    print(f"\nRisultati: {out_path}")


if __name__ == "__main__":
    main()
