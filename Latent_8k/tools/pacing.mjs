// Inlined into main.js by build.mjs. Keep this function self-contained.
export function framePacer() {
  let next = 0;
  const uncapped = location.search == '?uncapped';
  return now => {
    if (now + 1 < next && !uncapped) return false;
    // Keep fractional refresh intervals, discard missed frames after a stall.
    next = (now - next > 16 ? now : next) + 1000 / 60;
    return true;
  };
}

export function preparePlayback(source) {
  if (/\bFRAME_PACER\(\)/.test(source))
    return source.replace(/\bFRAME_PACER\(\)/g, () => `(${framePacer})()`);
  if (source.includes('requestAnimationFrame'))
    console.warn('Playback: no shared FRAME_PACER() found. Check refresh rate and end-of-track handling (tools/readme.md).');
  return source;
}
