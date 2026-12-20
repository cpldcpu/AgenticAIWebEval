import assert from 'node:assert/strict';
import test from 'node:test';
import { preparePlayback } from './pacing.mjs';

// Exercise the exact code inserted into browser builds.
const make = new Function('location', preparePlayback('return FRAME_PACER()'));
for (const hz of [30, 60, 75, 90, 120, 144, 165, 240]) {
  test(hz + ' Hz display', () => {
    const due = make({search: ''}), uncapped = make({search: '?uncapped'});
    let frames = 0;
    for (let i = 0; i < hz * 10; i++) {
      const now = 1000 + i * 1000 / hz;
      if (due(now)) frames++;
      assert.ok(uncapped(now));
    }
    assert.equal(frames, 10 * Math.min(hz, 60));
  });
}
test('stall and replay', () => {
  const due = make({search: ''});
  assert.ok(due(0));
  assert.ok(due(5000));
  assert.ok(!due(5004));
  assert.ok(make({search: ''})(5004));
});
