// MOLT and LOOM load the merged Shrinkler executable directly after the boot block.
const BLOCK = 1024;
const DISK = 901120;
function checksum(block) {
  let sum = 0;
  for (let i = 0; i < BLOCK; i += 4) {
    sum += block.readUInt32BE(i);
    if (sum > 0xffffffff) sum -= 0xffffffff;
  }
  return 0xffffffff - sum;
}

export function verifyRawDisk(disk, exe) {
  if (disk.length !== DISK || disk.toString('latin1', 0, 4) !== 'DOS\0' || checksum(disk) !== 0)
    throw new Error('Invalid raw disk size, DOS signature or boot checksum');
  // boot.s copies seven longs from the first CODE hunk and patches FreeMem
  // in the second so the intro can reuse the loader buffer.
  if (exe.length < 0xd4 || exe.length > 40960 ||
      exe.readUInt32BE(0) !== 1011 || exe.readUInt32BE(8) !== 2 ||
      exe.readUInt32BE(28) !== 1001 || exe.readUInt32BE(32) !== 7 ||
      exe.readUInt32BE(64) !== 1001 || exe.readUInt32BE(0xd0) !== 0x4eaeff2e)
    throw new Error('Incompatible two-hunk Shrinkler layout or FreeMem instruction');
  if (!disk.subarray(BLOCK, BLOCK + exe.length).equals(exe))
    throw new Error('Raw disk payload differs from the packed executable');
  if (disk.subarray(BLOCK + exe.length).some(byte => byte !== 0))
    throw new Error('Unexpected data after raw disk payload');
}

export function rawDisk(boot, exe) {
  if (boot.length > BLOCK || boot.length < 12 || boot.readUInt32BE(4) !== 0)
    throw new Error('Expected a boot block of at most 1024 bytes with a zero checksum field');
  const disk = Buffer.alloc(DISK);
  boot.copy(disk);
  disk.writeUInt32BE(checksum(disk), 4);
  exe.copy(disk, BLOCK);
  verifyRawDisk(disk, exe);
  return disk;
}
