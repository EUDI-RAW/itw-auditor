import { before, describe, it } from 'node:test';
import * as assert from 'node:assert/strict';
import * as crypto from 'crypto';
import * as fs from 'fs';
import * as path from 'path';
import { EOS_ALLOWED_SIGNERS, EOS_ALLOWLIST_SNAPSHOT, EOsAllowlist } from '../src/eosAllowlist';
import {
  createAttestation,
  createTestRoot,
  FIXTURES_DIR,
  grapheneOsParams,
  testOptions,
  verifyEncoded as verifyAttestation,
  type TestRoot,
} from './helpers';

const read = (name: string) => fs.readFileSync(path.join(FIXTURES_DIR, name), 'utf-8');

// Real files published by e Foundation and Murena, downloaded on 2027-01-02
const ATTESTATION_JSON = read('eos-attestation.json');
const ATTESTATION_SIG = read('eos-attestation.json.sig');
const EOS_TIMESTAMP = 1795514116;
const PRINCIPAL = 'device-OS-app-integrity@e.foundation';

const sshString = (value: Buffer | string) => {
  const data = Buffer.isBuffer(value) ? value : Buffer.from(value, 'utf-8');
  const length = Buffer.alloc(4);
  length.writeUInt32BE(data.length, 0);
  return Buffer.concat([length, data]);
};

/**
 * Creates a throwaway Ed25519 key, its allowed_signers line and a signer which produces the same
 * signatures as `ssh-keygen -Y sign -n <namespace>`.
 */
const createSshSigner = (namespace = 'attestation keys') => {
  const { publicKey, privateKey } = crypto.generateKeyPairSync('ed25519');
  const raw = publicKey.export({ format: 'der', type: 'spki' }).subarray(-32);
  const publicKeyBlob = Buffer.concat([sshString('ssh-ed25519'), sshString(raw)]);
  const allowedSigners = `${PRINCIPAL} ssh-ed25519 ${publicKeyBlob.toString('base64')}`;
  const sign = (message: string) => {
    const hash = crypto.createHash('sha512').update(message).digest();
    const signedData = Buffer.concat([
      Buffer.from('SSHSIG', 'utf-8'),
      sshString(namespace),
      sshString(''),
      sshString('sha512'),
      sshString(hash),
    ]);
    const signature = crypto.sign(null, signedData, privateKey);
    const blob = Buffer.concat([
      Buffer.from('SSHSIG', 'utf-8'),
      Buffer.from([0, 0, 0, 1]),
      sshString(publicKeyBlob),
      sshString(namespace),
      sshString(''),
      sshString('sha512'),
      sshString(Buffer.concat([sshString('ssh-ed25519'), sshString(signature)])),
    ]);
    const lines = blob.toString('base64').match(/.{1,70}/g) ?? [];
    return ['-----BEGIN SSH SIGNATURE-----', ...lines, '-----END SSH SIGNATURE-----', ''].join('\n');
  };
  return { allowedSigners, sign };
};

describe('EOsAllowlist', () => {
  it('uses the bundled snapshot until a signed list is applied', () => {
    const allowlist = new EOsAllowlist();
    assert.equal(allowlist.getTimestamp(), 0);
    assert.deepEqual([...allowlist.getKeys()], EOS_ALLOWLIST_SNAPSHOT.verifiedBootKeys);
  });

  it('pins the allowed_signers published by e Foundation', () => {
    assert.equal(EOS_ALLOWED_SIGNERS, read('eos-allowed_signers').trim());
  });

  it('verifies the real list signed by e Foundation and bundles its keys', () => {
    const allowlist = new EOsAllowlist();
    allowlist.apply(ATTESTATION_JSON, ATTESTATION_SIG);
    assert.equal(allowlist.getTimestamp(), EOS_TIMESTAMP);
    assert.deepEqual(
      [...allowlist.getKeys()].sort(),
      [...EOS_ALLOWLIST_SNAPSHOT.verifiedBootKeys].sort()
    );
  });

  it('ignores the extra fields of the /e/OS format', () => {
    const signer = createSshSigner();
    const allowlist = new EOsAllowlist({ allowedSigners: signer.allowedSigners });
    const json = JSON.stringify({
      verifiedBootKeys: ['AB'.repeat(32)],
      timestamp: 1,
      version: 1,
      os: '/e/OS',
      devices: [{ codename: 'shiba', verifiedBootState: 'yellow' }],
    });
    allowlist.apply(json, signer.sign(json));
    assert.deepEqual([...allowlist.getKeys()], ['ab'.repeat(32)]);
  });

  it('rejects a tampered list', () => {
    const allowlist = new EOsAllowlist();
    assert.throws(() => allowlist.apply(ATTESTATION_JSON.replace('bf7cb6d5', 'bf7cb6d6'), ATTESTATION_SIG));
    assert.equal(allowlist.getTimestamp(), 0);
  });

  it('rejects a list which is not signed by the pinned /e/OS key and keeps the current list', () => {
    const signer = createSshSigner();
    const allowlist = new EOsAllowlist();
    const json = JSON.stringify({ verifiedBootKeys: ['ab'.repeat(32)], timestamp: EOS_TIMESTAMP + 1 });
    assert.throws(() => allowlist.apply(json, signer.sign(json)));
    assert.equal(allowlist.getTimestamp(), 0);
  });

  it('rejects a list signed with another namespace', () => {
    const signer = createSshSigner('file');
    const allowlist = new EOsAllowlist({ allowedSigners: signer.allowedSigners });
    const json = JSON.stringify({ verifiedBootKeys: ['ab'.repeat(32)], timestamp: 1 });
    assert.throws(() => allowlist.apply(json, signer.sign(json)));
  });

  it('rejects a downgrade to an older signed list', () => {
    const signer = createSshSigner();
    const allowlist = new EOsAllowlist({ allowedSigners: signer.allowedSigners });
    const newer = JSON.stringify({ verifiedBootKeys: ['ab'.repeat(32)], timestamp: 2 });
    const older = JSON.stringify({ verifiedBootKeys: ['cd'.repeat(32)], timestamp: 1 });
    allowlist.apply(newer, signer.sign(newer));
    assert.throws(
      () => allowlist.apply(older, signer.sign(older)),
      /\/e\/OS attestation keys downgrade detected: 1 < 2/
    );
    assert.deepEqual([...allowlist.getKeys()], ['ab'.repeat(32)]);
  });

  it('rejects a signed list with an invalid schema', () => {
    const signer = createSshSigner();
    const allowlist = new EOsAllowlist({ allowedSigners: signer.allowedSigners });
    const json = JSON.stringify({ verifiedBootKeys: ['not a key'], timestamp: 1 });
    assert.throws(() => allowlist.apply(json, signer.sign(json)), /Invalid \/e\/OS attestation keys file/);
  });

  it('refreshes from the network at most once per day', async () => {
    const responses: Record<string, string> = {
      'https://test/attestation.json': ATTESTATION_JSON,
      'https://test/attestation.json.sig': ATTESTATION_SIG,
    };
    let downloads = 0;
    const fetchFn = (async (url: string) => {
      downloads++;
      return new Response(responses[url] ?? '', { status: responses[url] ? 200 : 404 });
    }) as typeof fetch;
    const allowlist = new EOsAllowlist({
      attestationUrl: 'https://test/attestation.json',
      signatureUrl: 'https://test/attestation.json.sig',
      fetchFn,
    });
    await Promise.all([allowlist.ensureFresh(), allowlist.ensureFresh()]);
    assert.equal(allowlist.getTimestamp(), EOS_TIMESTAMP);
    assert.equal(downloads, 2);
    await allowlist.ensureFresh();
    assert.equal(downloads, 2);
  });

  it('keeps the current list when the refresh fails', async () => {
    const allowlist = new EOsAllowlist({
      fetchFn: (async () => new Response('', { status: 503 })) as typeof fetch,
    });
    await assert.rejects(allowlist.refresh(), /503/);
    await allowlist.ensureFresh();
    assert.equal(allowlist.getTimestamp(), 0);
    assert.equal(allowlist.getKeys().size, 3);
  });
});

describe('/e/OS attestation policy', () => {
  // Google Pixels relocked with the /e/OS key (yellow)
  const EOS_BOOT_KEY = 'bf7cb6d5ea5327cba4ad35a5ae709131cfad52b318319c90e07a6e3be4dcb175';
  let root: TestRoot;

  before(async () => {
    root = await createTestRoot();
  });

  it('accepts a locked device running /e/OS with a key of the signed list', async () => {
    const { encoded } = await createAttestation(root, grapheneOsParams({ verifiedBootKey: EOS_BOOT_KEY }));
    const result = await verifyAttestation(
      encoded,
      testOptions(root, { eOsBootKeys: new Set(EOS_ALLOWLIST_SNAPSHOT.verifiedBootKeys) })
    );
    assert.equal(result.os, 'eos');
  });

  it('rejects /e/OS when its keys are not allowed', async () => {
    const { encoded } = await createAttestation(root, grapheneOsParams({ verifiedBootKey: EOS_BOOT_KEY }));
    await assert.rejects(verifyAttestation(encoded, testOptions(root)), /Verified boot key is not allowed/);
  });

  it('rejects /e/OS without an attest key', async () => {
    const { encoded } = await createAttestation(root, grapheneOsParams({ verifiedBootKey: EOS_BOOT_KEY }), {
      attestKey: null,
    });
    await assert.rejects(
      verifyAttestation(encoded, testOptions(root, { eOsBootKeys: new Set([EOS_BOOT_KEY]) })),
      /An attest key is required/
    );
  });
});
