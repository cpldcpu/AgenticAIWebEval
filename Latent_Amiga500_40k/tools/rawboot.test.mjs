import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { rawDisk, verifyRawDisk } from './rawboot.mjs';

for (const [dir, name] of [['03_molt', 'molt'], ['05_loom', 'loom']]) {
  const load = ext => readFileSync(new URL('../' + dir + '/' + name + ext, import.meta.url));
  test(name + ' raw disk round trip', () => {
    const disk = load('.adf'), exe = load('.exe');
    const boot = Buffer.from(disk.subarray(0, 1024));
    boot.writeUInt32BE(0, 4);
    assert.deepEqual(rawDisk(boot, exe), disk);
    assert.throws(() => rawDisk(Buffer.alloc(1025), exe), /boot block/);
    const stub = Buffer.from(exe);
    stub[0xd0] ^= 1;
    assert.throws(() => rawDisk(boot, stub), /FreeMem/);
    for (const [offset, reason] of [[42, /checksum/], [1400, /payload differs/],
                                    [1024 + exe.length, /Unexpected data/]]) {
      const bad = Buffer.from(disk);
      bad[offset] ^= 1;
      assert.throws(() => verifyRawDisk(bad, exe), reason);
    }
  });
}
