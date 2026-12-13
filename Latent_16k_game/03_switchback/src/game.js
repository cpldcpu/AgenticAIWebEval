// Switchback / Latent 03
const cv = document.querySelector('canvas'),
  g = cv.getContext('2d'),
  { sin, cos, PI, abs, min, max, sign, floor, round, pow, random } = Math,
  ink = '#13112b',
  cream = '#fff5d5',
  red = '#ff3049',
  cyan = '#39ffec',
  yellow = '#ffcf45',
  names = ['HONEY PASS', 'NEON BAY', 'STORM PEAK'],
  lengths = [2100, 2900, 3700],
  limits = [55, 68, 82],
  gold = [37, 49, 61],
  // Each key describes 100 m of road, signed in units of turning force.
  roads = [
    [0, 0, 4, 6, 6, 0, -6, -6, -3, 0, 8, 8, 4, 0, -7, -8, -4, 4, 6, 0, 0],
    [0, -5, -9, -9, 4, 8, 0, -5, -5, 0, 8, 10, 10, 1, -9, -10, 0, 0, 9, 9, -9, -8, 2, 7, 10, -7, -6, 0, 0],
    [
      0, 4, 10, 11, 0, -9, -11, 6, 9, 0, -8, -11, -10, 5, 11, 10, 0, -10, -10, 10, 10, -9, 1, 7, 10, 0, -11,
      -11, -8, 0, 11, 11, -11, -9, 5, 0, 0,
    ],
  ]
let champion = false,
  mode = 'menu',
  stage = 0,
  keys = {},
  clock = 0,
  at = 0,
  time = 0,
  speed = 0,
  side = 0,
  steer = 0,
  pan = 0,
  slide = 0,
  charge = 0,
  boost = 0,
  drift = false,
  brake = false,
  safe = 0,
  hit = 0,
  notice = '',
  hold = 0,
  vehicles = [],
  gates = [],
  tape = [],
  saves = [],
  smoke = [],
  gap = 0,
  split = 0,
  clean = 0,
  streak = 0,
  pb = false,
  count = 0,
  passed = 0,
  audio,
  master,
  engine,
  hum,
  hiss,
  muted = false,
  beat = 0,
  next = 0,
  ghost = true
try {
  saves = JSON.parse(localStorage.switchback03 || '[]')
} catch {}
function clamp(n, m = 1) {
  return min(m, max(-m, n))
}
function mix(a, b, t) {
  return a + (b - a) * t
}
function bend(d) {
  if (d < 0) return 0
  let i = floor(d / 100),
    road = roads[stage],
    k = d / 100 - i
  return mix(road[i] || 0, road[i + 1] || 0, k * k * (3 - 2 * k)) * 0.1
}
function fmt(n) {
  return n.toFixed(2) + 's'
}
function km() {
  return round(speed * 3.6)
}
function msg(m) {
  notice = m
  hold = 1.1
}
function setup() {
  at = time = speed = side = steer = pan = slide = charge = boost = hit = safe = passed = 0
  champion = false
  hold = gap = split = clean = streak = 0
  drift = brake = pb = false
  tape = []
  vehicles = []
  smoke = []
  gates = []
  keys = {}
  for (let d = 168, i = 0; d < lengths[stage] - 100; d += 237 - 22 * stage, i++) {
    gates.push({ d, x: [0.57, -0.57, 0, -0.57, 0.57, 0][i % 6] })
  }
  for (let i = 0; i < 9 + stage * 5; i++) {
    vehicles.push({
      d: 122 + i * (142 - stage * 16),
      x: [-0.6, 0.6, 0, 0.6, -0.6][i % 5],
      v: 20 + ((i * 17) % 13),
      id: i,
    })
  }
}
function begin() {
  if (duel) {
    setup()
    side = 0.33
    count = 2.35
    other = state()
  }
  setup()
  if (duel) side = -0.33
  mode = 'race'
  count = 2.35
  beat = 0
  next = 0
  note(57, 0.28, 0.18)
}
function key(k) {
  if (!audio) sound()
  audio.resume()
  if (k == 'KeyM') {
    muted = !muted
    master.gain.value = muted ? 0 : 0.55
    return
  }
  if (k == 'KeyG') {
    ghost = !ghost
    return
  }
  if (k == 'KeyV' && mode == 'menu') {
    duel = true
    begin()
    return
  }
  if (k == 'KeyR') {
    begin()
    return
  }
  if (k == 'Escape' || k == 'KeyP') {
    if (mode == 'race') {
      mode = 'pause'
      keys = {}
    } else if (mode == 'pause') mode = 'race'
    else {
      mode = 'menu'
      duel = false
      setup()
    }
    return
  }
  if (k == 'KeyQ') {
    mode = 'menu'
    duel = false
    setup()
    return
  }
  let dir = (k == 'ArrowRight' || k == 'KeyD') - (k == 'ArrowLeft' || k == 'KeyA')
  if (mode == 'menu' && dir) {
    stage = (stage + dir + 3) % 3
    setup()
    note(68 + stage * 3, 0.16, 0.12)
  }
  if (duel && mode == 'done' && k != 'Enter') return
  if (k != 'Enter' && k != 'Space') return
  if (mode == 'pause') mode = 'race'
  else if (mode != 'race') {
    if (mode == 'win') stage = (stage + 1) % 3
    begin()
  }
}
onkeydown = (e) => {
  if (e.ctrlKey || e.altKey || e.metaKey) return
  let k = e.code
  if (k == 'Space' || k.startsWith('Arrow')) e.preventDefault()
  if (!e.repeat) key(k)
  keys[k] = 1
}
onkeyup = (e) => (keys[e.code] = 0)
onblur = () => {
  keys = {}
  if (mode == 'race') mode = 'pause'
}
function finish() {
  mode = at >= lengths[stage] ? 'win' : 'loss'
  if (mode == 'win') {
    champion =
      time <= gold[stage] &&
      (!saves[stage] || saves[stage].time > gold[stage]) &&
      saves.filter((s, i) => s && s.time <= gold[i]).length == 2
    if (!saves[stage] || time < saves[stage].time) {
      pb = true
      saves[stage] = { time, tape }
      try {
        localStorage.switchback03 = JSON.stringify(saves)
      } catch {}
    }
    ;[50, 57, 62, 66, 69, 74].forEach((n, i) => note(n, 0.9, 0.13, i * 0.115))
  } else note(49, 1, 0.25, 0, -24)
}
function burst() {
  boost = min(3, boost + charge * 2.35)
  msg(charge > 0.94 ? 'MAX TURBO' : 'TURBO')
  charge = 0
  note(44, 0.55, 0.13, 0, 28)
}
// Integrate at 120 Hz, record the ghost at 20 Hz.
function update(dt) {
  if (count > 0) {
    let n = Math.ceil(count)
    count = max(0, count - dt)
    if (!second && n != Math.ceil(count)) note(count ? 57 : 81, 0.32, 0.16)
    return
  }
  time += dt
  hold -= dt
  safe -= dt
  hit = max(0, hit - dt)
  boost = max(0, boost - dt)
  let input = duel
    ? second
      ? (keys.ArrowRight || 0) - (keys.ArrowLeft || 0)
      : (keys.KeyD || 0) - (keys.KeyA || 0)
    : (keys.ArrowRight || keys.KeyD || 0) - (keys.ArrowLeft || keys.KeyA || 0)
  brake = duel ? (second ? keys.ArrowDown : keys.KeyS) : !!(keys.ArrowDown || keys.KeyS)
  let curve = bend(at),
    gravel = abs(side) > 0.88
  let sliding = duel ? (second ? keys.ArrowUp : keys.KeyW) : !!(keys.Space || keys.ShiftLeft)
  if (!sliding && charge > 0.12) burst()
  drift = sliding && speed > 32 && !gravel && !brake && input * curve > 0.14
  if (drift) {
    let old = charge
    charge = min(1, charge + dt * (0.24 + 0.52 * abs(curve)))
    if (old < 1 && charge == 1) note(85, 0.36, 0.1)
  } else if (!sliding) charge = 0
  let target = brake ? 22 : gravel ? 32 : boost ? 83 : drift ? 54 : 58
  speed += clamp(target - speed, dt * (target > speed ? (boost ? 39 : 19) : gravel ? 37 : brake ? 48 : 20))
  let ratio = speed / 58
  steer = mix(steer, input, min(1, dt * 10))
  slide = mix(slide, drift ? input : 0, dt * 6)
  let turn = (1.74 + 0.12 * abs(slide)) * steer - curve * (drift ? 1.57 : 1.26) * min(1.22, ratio)
  side += dt * min(1, ratio * 1.6) * turn
  if (abs(side) > 1.04) {
    side = sign(side) * 1.04
    speed = min(speed, 31)
    if (!hit && safe <= 0) {
      hit = 0.18
      safe = 0.65
      note(41, 0.22, 0.11, 0, -18)
    }
  }
  let prev = at
  at += speed * dt
  pan += speed * dt * curve * 0.004
  for (let v of vehicles) {
    v.d += dt * v.v
    if (!v.hit && !v.past && at > v.d + 4) {
      v.past = true
      if (abs(side - v.x) < 0.47) {
        clean++
        boost = min(3, boost + 0.38)
        msg('CLOSE PASS')
        note(89, 0.25, 0.07, 0, -12)
      }
    }
    if (!v.hit && abs(v.d - at) < 4.1 && abs(side - v.x) < 0.294 && safe <= 0) {
      v.hit = true
      streak = 0
      speed = 26
      boost = charge = 0
      hit = 0.4
      safe = 1.65
      msg('CONTACT')
      note(44, 0.45, 0.21, 0, -32)
    }
  }
  for (let a of gates)
    if (prev < a.d && at >= a.d && abs(a.x - side) < 0.27) {
      passed++
      streak++
      boost = min(3, boost + 0.89)
      msg(streak > 1 ? 'CHAIN x' + streak : 'BOOST PAD')
      note(75, 0.25, 0.1)
      note(82, 0.42, 0.1, 0.085)
    }
  split -= dt
  if (floor(at / 500) > floor(prev / 500)) {
    let old = saves[stage]?.tape.findIndex((a) => a[0] >= floor(at / 500) * 5000)
    if (old >= 0) {
      gap = time - old / 20
      split = 2
    }
  }
  if (tape.length <= time * 20) tape.push([round(at * 10), round(side * 100), round(slide * 10)])
  if (!duel && (at >= lengths[stage] || time >= limits[stage])) finish()
}

// Soundtrack and engine
function sound() {
  audio = new AudioContext()
  master = audio.createGain()
  master.gain.value = 0.55
  let limiter = audio.createDynamicsCompressor()
  master.connect(limiter)
  limiter.connect(audio.destination)
  engine = audio.createOscillator()
  engine.type = 'sawtooth'
  hum = audio.createGain()
  hum.gain.value = 0
  let filter = audio.createBiquadFilter()
  filter.frequency.value = 310
  engine.connect(filter)
  filter.connect(hum)
  hum.connect(master)
  engine.start()
  let b = audio.createBuffer(1, 44100, 44100),
    data = b.getChannelData(0)
  for (let i = 0; i < data.length; i++) data[i] = random() * 2 - 1
  let noise = audio.createBufferSource()
  noise.buffer = b
  noise.loop = true
  hiss = audio.createGain()
  hiss.gain.value = 0
  noise.connect(hiss)
  hiss.connect(master)
  noise.start()
}
function note(n, d = 0.22, v = 0.09, delay = 0, sweep = 0, type = 'triangle') {
  if (!audio || muted) return
  let o = audio.createOscillator(),
    a = audio.createGain(),
    start = audio.currentTime + delay
  o.type = type
  o.frequency.value = 440 * 2 ** ((n - 69) / 12)
  o.frequency.exponentialRampToValueAtTime(o.frequency.value * 2 ** (sweep / 12), start + d)
  a.gain.setValueAtTime(0, start)
  a.gain.linearRampToValueAtTime(v, start + 0.007)
  a.gain.exponentialRampToValueAtTime(0.0001, start + d)
  o.connect(a)
  a.connect(master)
  o.start(start)
  o.stop(start + d)
}
function music() {
  if (!audio) return
  let run = mode == 'race',
    now = audio.currentTime
  hum.gain.setTargetAtTime(run ? 0.083 : 0, now, 0.04)
  hiss.gain.setTargetAtTime(run ? (hit ? 0.16 : drift ? 0.043 : (0.009 * speed) / 60) : 0, now, 0.05)
  engine.frequency.setTargetAtTime(34 + speed * 0.77 + (speed % 18) * 1.6 + sin(clock * 40) * 1.5, now, 0.055)
  if (!run || count || now < next) return
  next = max(now, next) + 15 / (144 + stage * 8)
  let i = beat++ % 64,
    root = [38, 34, 41, 36][i >> 4] + stage * 2
  if (i % 4 == 0) note(55, 0.23, 0.39, 0, -36, 'sine')
  if (i % 8 == 4) {
    note(49, 0.17, 0.22, 0, -8)
    for (let j = 0; j < 7; j++) note(88 + j * 2, 0.115, 0.023, j * 0.002, -13, 'square')
  }
  if (i % 2 == 0) note(root + (i % 4 ? 12 : 0), 0.21, 0.19, 0, 0, 'triangle')
  if (i % 4 == 2) for (let n of [12, 19, 26]) note(root + n, 0.21, 0.038, 0, 0, 'sawtooth')
  if (i % 2 || boost) note(root + 24 + [0, 7, 12, 14, 7, 12, 19, 14][i % 8], 0.23, 0.05)
  if (beat > 64 && [0, 3, 6, 10, 12].includes(i % 16)) {
    let n = 62 + stage * 2 + [7, 12, 10, 5, 7, 0, 3, 5, 7, 10, 12, 15, 12, 10, 5, 2][floor(i / 4)]
    note(n, 0.47, 0.074, 0, 0, 'square')
    note(n, 0.46, 0.035, 0.205)
  }
}
function rect(x, y, w, h, c) {
  g.fillStyle = c
  g.fillRect(x, y, w, h)
}
function poly(c, ...p) {
  g.beginPath()
  for (let i = 0; i < p.length; i += 2) g.lineTo(p[i], p[i + 1])
  g.fillStyle = c
  g.fill()
}
function line(c, w, ...p) {
  g.beginPath()
  for (let i = 0; i < p.length; i += 2) g.lineTo(p[i], p[i + 1])
  g.strokeStyle = c
  g.lineWidth = w
  g.stroke()
}
function circle(x, y, r, c) {
  g.beginPath()
  g.arc(x, y, r, 0, PI * 2)
  g.fillStyle = c
  g.fill()
}
function gradient(y, h, ...colors) {
  let a = g.createLinearGradient(0, y, 0, y + h)
  colors.forEach((c, i) => a.addColorStop(i / (colors.length - 1), c))
  return a
}
function save(x = 0, y = 0, s = 1, t = s) {
  g.save()
  g.translate(x, y)
  g.scale(s, t)
}
function pop() {
  g.restore()
}
function label(s, x, y, n, c = cream, align = 'center', bold = false) {
  g.fillStyle = c
  g.textAlign = align
  g.font = bold ? 'italic 1000 ' + n + 'px Arial Black,Arial' : 'bold ' + n + 'px monospace'
  g.fillText(s, x, y)
}
function glow(x, y, r, c) {
  let a = g.createRadialGradient(x, y, 0, x, y, r)
  a.addColorStop(0, c)
  a.addColorStop(1, c.slice(0, 7) + '00')
  rect(x - r, y - r, 2 * r, 2 * r, a)
}
let seed
function rand() {
  return (seed = (seed * 16807) % 2147483647) / 2147483647
}
function wrap(n, w) {
  return ((n % w) + w) % w
}
function sky() {
  let night = stage == 1,
    rain = stage == 2
  rect(
    0,
    -50,
    1280,
    480,
    gradient(
      0,
      293,
      ...[
        ['#533083', '#f56980', '#ffb164', '#ffed96'],
        ['#151339', '#32318e', '#ff5298', '#ffa39d'],
        ['#101834', '#334578', '#6691a9', '#c9ffee'],
      ][stage],
    ),
  )
  let sun = wrap(899 - 229 * pan, 1760) - 240
  glow(sun, 157, 256, night ? '#89bfff99' : '#ffb255aa')
  circle(sun, 159, night ? 55 : 89, night ? '#c7ffff' : cream)
  if (night) circle(sun - 19, 140, 51, '#2c2874')
  seed = 107
  for (let i = 0; i < 75; i++) {
    let x = wrap(rand() * 1800 - pan * 62 + clock * 3, 1800) - 260,
      y = rand() * 230
    if (night) rect(x, y, 2, 2, cream)
    else {
      let w = rand() * 222
      poly(
        rain ? '#26365177' : '#ffdba455',
        x,
        y,
        x + w,
        y - 2,
        x + w * 0.42,
        y - rand() * 12,
        x + w * 0.36,
        y - 4,
      )
    }
  }
  for (let j = 0; j < 3; j++) {
    let p = [-20, 420]
    for (let x = -20; x <= 1330; x += 16) {
      let z = x + pan * (152 + j * 98) + j * 700
      p.push(x, 176 + 45 * j + sin(z * 0.008) * 48 + cos(z * 0.026) * 17 + 8 * sin(z * 0.082))
    }
    poly(
      [
        ['#b95270', '#793962', '#382951'],
        ['#56307a', '#302363', '#181738'],
        ['#446380', '#243952', '#151e3b'],
      ][stage][j],
      ...p,
      1330,
      420,
    )
    if (night && j == 1) {
      for (let i = 0; i < 82; i++) {
        let x = wrap(rand() * 1500 - pan * 280, 1500) - 100,
          h = rand() * 157 + 30
        rect(x, 310 - h, 42, h, '#191638')
        rect(x + 8, 302 - h, 21, 11, ink)
        for (let y = 317 - h; y < 300; y += 9)
          for (let l = 0; l < 4; l++)
            if (rand() < 0.38) rect(x + l * 9 + 4, y, 5, 3, rand() < 0.5 ? '#ff8fd0' : '#70dbff')
      }
    }
  }
}
// A ribbon sampled on fixed world-space boundaries keeps the markings stable.
// The non-contact gold rival has its own racing line and a fixed finish time.
function pace() {
  let t = min(time, gold[stage]),
    u = t / gold[stage]
  let z = (t - 1.55 * (1 - Math.exp(-t / 1.55)) + 0.24 * sin(u * PI * 8)) / (gold[stage] - 1.55)
  return z * lengths[stage]
}
function project() {
  let rows = [],
    z = -2.4,
    off = 0,
    slope = 0,
    s = side * 5.9
  while (z < 455) {
    let scale = 760 / (z + 6.6)
    rows.push({ x: 640 + (off - s) * scale, y: 265 + 2.94 * scale, k: scale, z })
    let dz = z < 38 ? 0.75 : z < 128 ? 2 : 5
    let force = bend(at + z) * 0.0048
    off += dz * (slope + 0.5 * dz * force)
    slope += dz * force
    z += dz
  }
  return rows
}
function point(rows, d) {
  let lo = 0,
    hi = rows.length - 1
  while (hi - lo > 1) {
    let i = (hi + lo) >> 1
    if (rows[i].z < d) lo = i
    else hi = i
  }
  let a = rows[lo],
    b = rows[hi],
    k = 760 / (d + 6.6)
  return { x: mix(a.x, b.x, (d - a.z) / (b.z - a.z)), y: 265 + 2.94 * k, k }
}
function road(rows) {
  rect(
    -30,
    269,
    1340,
    520,
    gradient(
      269,
      411,
      ...[
        ['#fa9474', '#94405a', '#2c183a'],
        ['#ed5199', '#3a285e', '#181735'],
        ['#78a5b4', '#21435a', '#0d1533'],
      ][stage],
    ),
  )
  water()
  for (let i = rows.length - 2; i >= 0; i--) {
    let a = rows[i],
      b = rows[i + 1],
      d = at + a.z
    function band(u, v, c) {
      poly(c, a.x + u * a.k, a.y + 1, a.x + v * a.k, a.y + 1, b.x + v * b.k, b.y, b.x + u * b.k, b.y)
    }
    let stripe = floor(d / 4) % 2
    band(-7, 7, stripe ? '#eb4a52' : cream)
    band(
      -6.34,
      6.34,
      stripe ? ['#34304a', '#241f41', '#27344b'][stage] : ['#38334d', '#292348', '#2a3851'][stage],
    )
    for (let j of [-1, 1]) {
      band(j * 5.92, j * 6.06, cream)
      if (floor(d / 6) % 2) band(j * 1.94, j * 2.06, '#ffe9bd')
      band(j * 4.44, j * 5.04, '#11183133')
    }
  }
  for (let a of gates)
    if (a.d - at > 0 && a.d - at < 300) {
      for (let i = 0; i < 3; i++) {
        let d = a.d - at + i * 1.4,
          { x, y, k } = point(rows, d)
        x += a.x * k * 5.9
        poly(
          cyan,
          x - 1.6 * k,
          y,
          x,
          y - (1.9 * k * k) / 260,
          x + 1.6 * k,
          y,
          x + 1.6 * k,
          y + (0.59 * k * k) / 260,
          x,
          y - (1.3 * k * k) / 260,
          x - 1.6 * k,
          y + (0.59 * k * k) / 260,
        )
      }
    }
}

// Roadside furniture
function pine(x, y, k, id) {
  save(x, y, k)
  rect(-0.22, -5, 0.44, 5, ink)
  for (let i = 0; i < 3; i++) {
    let w = 2 - i * 0.39,
      h = -1 - i * 1.65
    poly(stage == 2 ? '#0c2032' : ink, -w, h, 0, h - 4, w, h)
    poly(stage == 2 ? '#9bcad1' : '#863950', -w, h, 0, h - 4, -w * 0.22, h - 1.6)
  }
  pop()
}
function scenery(rows) {
  let items = []
  landmarks(items, rows)
  for (let i = floor(at / 8) + 1; i * 8 < at + 410; i++) {
    let d = i * 8 - at,
      p = point(rows, d)
    for (let j of [-1, 1]) {
      let x = p.x + j * 7.65 * p.k
      items.push([
        d,
        () => {
          let a = point(rows, max(-2.2, d - 8)),
            u = a.x + j * 7.65 * a.k
          poly(
            stage == 1 ? '#933499' : '#9e6672',
            x,
            p.y - 0.72 * p.k,
            u,
            a.y - 0.72 * a.k,
            u,
            a.y - 0.31 * a.k,
            x,
            p.y - 0.31 * p.k,
          )
          line(stage == 1 ? cyan : cream, max(1, p.k * 0.09), x, p.y - 0.72 * p.k, u, a.y - 0.72 * a.k)
          rect(x, p.y - 0.82 * p.k, 0.18 * p.k, 0.82 * p.k, ink)
          if (i % 2 == 0) {
            rect(x, p.y - 1.18 * p.k, 0.18 * p.k, 0.46 * p.k, cream)
            rect(x, p.y - 1.1 * p.k, 0.18 * p.k, 0.19 * p.k, red)
          }
        },
      ])
      if (x < -350 || x > 1630) continue
      if (i % 4 == 0) {
        items.push([
          d,
          () => {
            let h = p.k * 7
            let b = point(rows, d + 32),
              bx = b.x + j * 8.6 * b.k
            save(x + j * p.k, p.y, p.k * j, p.k)
            rect(-0.11, -7, 0.22, 7, ink)
            if (stage == 1) {
              poly(ink, 0, -7, -3, -7, -4, -6.7, 0, -6.7)
              rect(-4, -6.7, 2, 0.16, cyan)
              glow(-3, -6.7, 2, '#55ffff77')
            } else {
              rect(-1, -6.65, 2, 0.16, ink)
              for (let s of [-1, 1]) rect(s * 0.74, -6.84, 0.12, 0.3, ink)
            }
            pop()
            if (stage != 1)
              for (let s of [-1, 1]) {
                let px = x + j * p.k + s * 0.75 * p.k,
                  tx = bx + s * 0.75 * b.k
                g.beginPath()
                g.moveTo(px, p.y - h * 0.96)
                g.quadraticCurveTo(mix(px, tx, 0.76), p.y - h * 0.38, tx, b.y - 6.72 * b.k)
                g.strokeStyle = ink
                g.lineWidth = max(1, p.k * 0.025)
                g.stroke()
              }
          },
        ])
      } else if (stage != 1)
        items.push([d, () => pine(x + j * p.k * (3 + sin(i) * 2), p.y, p.k * (1 + 0.37 * cos(i)), i)])
      if (i % 3 == 0 && bend(i * 8) * j < -0.43)
        items.push([
          d,
          () => {
            save(x, p.y, p.k * j, p.k)
            rect(-0.08, -2, 0.16, 2, ink)
            rect(-0.85, -2.62, 1.7, 1.34, yellow)
            poly(ink, -0.7, -1.95, -0.1, -2.52, 0.62, -2.52, 0, -1.95, 0.62, -1.39, -0.1, -1.39)
            pop()
          },
        ])
    }
  }
  let end = lengths[stage] - at
  if (end < 400)
    items.push([
      end,
      () => {
        let { x, y, k } = point(rows, max(end, 0))
        save(x, y, k)
        for (let j of [-7, 7]) rect(j - 0.18, -6, 0.36, 6, ink)
        rect(-7, -6.2, 14, 1.8, ink)
        for (let i = 0; i < 28; i++) rect(i * 0.5 - 7, -6.1 + (i % 2) * 0.5, 0.5, 0.5, cream)
        rect(-3, -6.2, 6, 1.8, red)
        save(0, -4.8, 0.01)
        label('FINISH', 0, 0, 124, cream, 'center', true)
        pop()
        pop()
      },
    ])
  for (let v of vehicles)
    if (mode != 'menu' && v.d - at > -2 && v.d - at < 330)
      items.push([v.d - at, () => drawCar(rows, v.d - at, v.x, 0, v.id)])
  let rival = pace(),
    delta = rival - at
  if (duel && other[0] > at - 1 && other[0] - at < 290) {
    let z = other[0] - at
    items.push([
      z,
      () => {
        let { x, y, k } = point(rows, z)
        x += other[3] * 5.9 * k
        g.globalAlpha = 0.8
        save(x, y, k / 100)
        car(other[6], second ? red : cyan, false)
        pop()
        g.globalAlpha = 1
        label(second ? 'P1' : 'P2', x, y - k - 7, 17, cream)
      },
    ])
  }
  if (!duel && mode == 'race' && delta > 1 && delta < 265 && time < gold[stage]) {
    items.push([
      delta,
      () => {
        let { x, y, k } = point(rows, delta),
          turn = bend(rival + 30)
        x += k * (3.25 * turn + sin(rival * 0.017))
        g.globalAlpha = min(0.89, delta * 0.17)
        save(x, y, k / 100)
        car(turn * 0.77, yellow, false)
        pop()
        g.globalAlpha = 1
        if (delta < 124) {
          panel(x - 47, y - k - 42, 94, 27)
          label('GOLD', x, y - k - 22, 18, yellow)
          poly(yellow, x - 6, y - k - 11, x + 6, y - k - 11, x, y - k - 5)
        }
      },
    ])
  }
  let a = saves[stage]?.tape,
    i = floor(time * 20)
  if (!duel && mode == 'race' && ghost && a && a[i]) {
    let f = time * 20 - i,
      p = a[i],
      q = a[i + 1] || p,
      d = mix(p[0], q[0], f) / 10 - at
    if (d > 1 && d < 330)
      items.push([
        d,
        () => {
          g.globalAlpha = min(0.44, d * 0.12)
          drawCar(rows, d, mix(p[1], q[1], f) / 100, p[2] / 10, -1)
          g.globalAlpha = 1
        },
      ])
  }
  items.sort((a, b) => b[0] - a[0])
  for (let [, draw] of items) draw()
}
function drawCar(rows, d, s, t, id) {
  let { x, y, k } = point(rows, d)
  save(x + s * 5.9 * k, y, k / 100)
  car(t, id == -1 ? cyan : ['#ffe356', '#8286ff', '#f4e3db', '#60eacc'][id % 4], false)
  pop()
}
// Rear view coupe. Shear the cabin into the drift, expose the inner flank.
function car(turn, c, player) {
  let heat = player && boost > 0
  save(0, -3)
  g.scale(1, 1)
  g.beginPath()
  g.ellipse(0, -4, 128, 15, 0, 0, PI * 2)
  g.fillStyle = '#100c24aa'
  g.fill()
  if (player && stage == 2) rect(-74, -2, 148, 5, '#adcfff44')
  if (heat) glow(0, -19, 141, '#26fdfcb0')
  for (let j of [-1, 1]) rect(j * 80 - 15, -43, 30, 44, ink)
  let n = turn * 44
  poly(ink, -101, -19, -102, -53, n - 59, -94, n + 59, -94, 102, -53, 101, -19, 80, -9, -80, -9)
  poly(c, -97, -54, n - 56, -91, n + 56, -91, 97, -54, 95, -19, -95, -19)
  poly(ink, n - 54, -86, n + 54, -86, n * 0.46 + 76, -57, n * 0.46 - 76, -57)
  poly('#534472', n - 46, -83, n + 50, -83, n * 0.46 + 64, -64, n * 0.46 - 63, -64)
  poly('#ffa485', n - 46, -83, n + 45, -83, n + 21, -77, n - 48, -77)
  poly('#29233e', n + 25, -82, n + 42, -82, n * 0.46 + 28, -64, n * 0.46 + 14, -64)
  poly('#ffffff55', -94, -54, -55 + n * 0.4, -63, 75 + n * 0.4, -61, 95, -54)
  rect(-96, -51, 192, 25, ink)
  rect(-98, -24, 196, 7, '#531b39')
  rect(-87, -16, 174, 6, ink)
  for (let j of [-1, 1]) {
    save(0, 0, j, 1)
    rect(36, -46, 55, 14, '#862239')
    for (let m = 0; m < 3; m++) rect(40 + m * 17, -44, 14, 9, player && brake ? cream : '#ff4641')
    rect(40, -44, 48, 3, '#ffb08d')
    if (player) glow(65, -40, brake ? 48 : 27, '#ff301a99')
    rect(57, -65, 7, 14, ink)
    poly(ink, n * 0.5 + 74, -64, n * 0.5 + 98, -70, n * 0.5 + 101, -62, n * 0.5 + 74, -59)
    if (heat) {
      let w = 28 + random() * 55
      poly(cyan, 44, -14, 68, -14, 60, w)
      poly(cream, 49, -14, 63, -14, 56, w * 0.67)
    }
    circle(55, -12, 7, '#8f8492')
    circle(55, -12, 5, heat ? cream : ink)
    pop()
  }
  rect(-101, -68, 202, 7, ink)
  rect(-100, -69, 200, 3, c)
  for (let j of [-1, 1]) {
    save(0, 0, j, 1)
    for (let i = 0; i < 4; i++) rect(71 + i * 4, -20, 2, 5, ink)
    poly('#ffffff66', 95, -53, 93, -49, 48, -53)
    rect(69, -6, 25, 2, '#26233c')
    pop()
  }
  rect(-25, -40, 50, 16, cream)
  label(player ? 'LNT 03' : '///', 0, -28, 12, ink)
  rect(-14, -49, 28, 2, red)
  pop()
}
function fx() {
  let s = stage == 2
  seed = 173
  if (s || boost)
    for (let i = 0; i < (s ? 196 : 72); i++) {
      let x = rand() * 1520 - 120,
        y = wrap(rand() * 900 + clock * 1200, 900) - 60
      if (s) line('#c9edff66', 1, x, y, x - 9, y + 29)
      else if (abs(x - 640) > 290) line('#9fffff88', 2, x, y, x + (x - 640) * 0.16, y + (y - 280) * 0.16)
    }
}
function draw() {
  let menu = mode == 'menu'
  save(640, 350, 1.03)
  g.rotate(-steer * 0.016 - slide * 0.025)
  g.translate(-640 + hit * random() * 30, -350 + hit * random() * 21)
  sky()
  let rows = project()
  road(rows)
  details(rows)
  scenery(rows)
  if (!menu) {
    trails()
    save(640 - slide * 23, 608 + sin(at * 2) * speed * 0.013, 1.16)
    g.rotate(0.028 * steer)
    car(slide * 0.96 + steer * 0.23, second ? cyan : red, true)
    pop()
  }
  pop()
  fx()
  if (duel) duelHud()
  else if (menu) title()
  else hud()
}

function panel(x, y, w, h, c = ink) {
  poly(c, x + 12, y, x + w, y, x + w - 12, y + h, x, y + h)
}
function title() {
  rect(0, 0, 1280, 720, gradient(0, 720, '#090d2911', '#090d2900', '#0d082dcd'))
  save(94, 117)
  g.rotate(-0.07)
  label('L A T E N T     /     M O T O R     C L U B', 28, -29, 18, cream, 'left')
  for (let i = 14; i >= 0; i -= 2)
    label('SWITCHBACK', 0, 87 + i, 125, i ? (i > 6 ? ink : red) : cream, 'left', true)
  panel(19, 123, 378, 35, red)
  label('03   /   MOUNTAIN TIME ATTACK', 40, 147, 19, cream, 'left')
  pop()
  save(857, 581, 3.04)
  g.rotate(-0.045)
  car(-0.84, red, true)
  pop()
  panel(67, 355, 401, 164, '#100d2bef')
  label('<   PASS  0' + (stage + 1) + ' / 03   >', 263, 395, 21, cyan)
  label(names[stage], 262, 449, 41, cream, 'center', true)
  for (let i = 0; i < 3; i++) {
    let best = saves[i]?.time
    let x = 237 + i * 32
    poly(best ? (best <= gold[i] ? yellow : cyan) : '#746287', x - 8, 322, x, 314, x + 8, 322, x, 330)
  }
  label(
    'GOLD  ' + gold[stage] + 's    BEST  ' + (saves[stage] ? fmt(saves[stage].time) : '--'),
    257,
    490,
    18,
    yellow,
  )
  panel(57, 536, 396, 58, yellow)
  label('SPACE   SOLO', 157, 575, 22, ink)
  label('V   2 PLAYERS', 348, 575, 21, ink)
  rect(250, 546, 3, 36, ink)
  panel(33, 638, 1214, 56)
  label('LEFT / RIGHT   Steer      SPACE   Drift into turn, release to boost      DOWN   Brake', 640, 673, 21)
}
function hud() {
  rect(0, 0, 1280, 150, gradient(0, 150, '#080720cc', '#08072000'))
  panel(30, 26, 251, 73)
  label(names[stage], 155, 56, 22, cream, 'center', true)
  label((max(0, lengths[stage] - at) / 1000).toFixed(2) + ' KM LEFT', 150, 83, 17, cyan)
  panel(510, 20, 260, 77)
  label('TIME LEFT', 640, 44, 16, yellow)
  label(
    max(0, limits[stage] - time).toFixed(2),
    640,
    86,
    42,
    limits[stage] - time < 10 ? red : cream,
    'center',
    true,
  )
  panel(994, 26, 250, 73)
  label('GOLD    ' + gold[stage] + '.00', 1118, 55, 19, yellow)
  label('RUN     ' + time.toFixed(2), 1118, 82, 19)
  let u = min(1, at / lengths[stage])
  rect(312, 109, 656, 6, ink)
  rect(312, 109, 656 * u, 6, cyan)
  rect(310 + 656 * u, 102, 5, 20, cream)
  let px = 312 + (656 * pace()) / lengths[stage]
  poly(yellow, px - 7, 97, px + 7, 97, px, 108)
  if (saves[stage] && ghost) {
    let pos = saves[stage].tape[floor(time * 20)]
    if (pos) rect(310 + (656 * pos[0]) / 10 / lengths[stage], 112, 5, 12, red)
  }
  panel(36, 590, 281, 93)
  label(String(km()).padStart(3, '0'), 66, 658, 66, boost ? cyan : cream, 'left', true)
  label('KM/H', 255, 654, 18)
  panel(914, 590, 321, 93)
  label(
    boost ? 'TURBO' : charge >= 1 ? 'RELEASE!' : 'DRIFT',
    946,
    624,
    22,
    boost ? cyan : cream,
    'left',
    true,
  )
  for (let i = 0; i < 14; i++)
    panel(
      940 + i * 18,
      641,
      26,
      21,
      i < (boost ? boost / 3 : charge) * 14 ? (boost ? cyan : yellow) : '#514866',
    )
  if (count > 0 || time < 0.68) {
    let s = count > 0 ? Math.ceil(count) : 'GO!'
    label(s, 640, 296, 114, ink, 'center', true)
    label(s, 640, 288, 114, yellow, 'center', true)
    panel(349, 621, 582, 46)
    label('AUTO THROTTLE   /   STEER WITH ARROWS OR A D', 640, 652, 21)
  } else if (hold > 0 || drift || abs(side) > 0.88) {
    let s = abs(side) > 0.88 ? 'OFF ROAD' : drift ? (charge == 1 ? 'RELEASE!' : 'DRIFT') : notice
    panel(526, 148, 228, 42)
    label(s, 640, 178, 24, cyan, 'center', true)
  }
  telemetry()
  if (mode == 'race') return
  if (champion) {
    podium()
    return
  }
  rect(0, 0, 1280, 720, '#10082caa')
  let win = mode == 'win',
    pause = mode == 'pause'
  panel(206, 139, 868, 442, '#100f2afa')
  label(names[stage], 640, 197, 22, cyan)
  label(
    pause ? 'PAUSED' : win ? (time <= gold[stage] ? 'GOLD RUN' : 'FINISH') : 'TIME UP',
    640,
    295,
    75,
    yellow,
    'center',
    true,
  )
  label(
    pause
      ? 'Hold SPACE while steering into a bend. Release for turbo.'
      : win
        ? fmt(time) + '   /   ' + passed + ' PADS   ' + (pb ? 'NEW BEST' : 'BEST ' + fmt(saves[stage].time))
        : 'Cut over the blue pads for a free burst of speed.',
    640,
    362,
    21,
  )
  label(
    pause
      ? 'G   Ghost ' + (ghost ? 'on' : 'off') + '     M   Sound ' + (muted ? 'off' : 'on')
      : 'R   Retry pass',
    640,
    411,
    20,
    cyan,
  )
  if (!pause)
    label(
      clean + ' CLOSE PASSES    /    ' + saves.filter((s, i) => s && s.time <= gold[i]).length + ' OF 3 GOLD',
      640,
      453,
      19,
      yellow,
    )
  else label('GOLD is a pace ghost. Blue pads and close passes give turbo.', 640, 454, 18, yellow)
  label('SPACE   ' + (pause ? 'Resume' : win ? 'Next pass' : 'Retry') + '      Q   Pass select', 640, 511, 23)
}
let last = 0,
  acc = 0
function frame(ms) {
  let dt = min(0.08, (ms - last) / 1000)
  last = ms
  if (mode != 'pause') {
    clock += dt
    if (mode == 'race') {
      spray(dt)
      if (duel) {
        swap()
        spray(dt)
        swap()
      }
    }
  }
  if (mode == 'menu') {
    at = 115 + 12 * sin(clock * 0.32)
    pan = 0.15 * sin(clock * 0.24)
  }
  acc += dt
  while (acc >= 1 / 120) {
    if (mode == 'race') {
      update(1 / 120)
      if (duel) {
        swap()
        update(1 / 120)
        swap()
        if (max(at, other[0]) >= lengths[stage] || time >= limits[stage]) {
          mode = 'done'
          note(76, 0.75, 0.19)
          note(83, 0.95, 0.18, 0.23)
        }
      }
    }
    acc -= 1 / 120
  }
  music()
  if (duel) versus()
  else draw()
  requestAnimationFrame(frame)
}
setup()
requestAnimationFrame(frame)

// Tire smoke and sparks remain behind as the camera travels.
function spray(dt) {
  for (let p of smoke) {
    p.x += p.u * dt
    p.y += p.v * dt
    p.age += dt
  }
  smoke = smoke.filter((p) => p.age < p.life)
  if (!count && (drift || hit || brake || abs(side) > 0.88 || (stage == 2 && speed > 20))) {
    for (let i = 0; i < dt * 78; i++) {
      let j = i % 2 ? 1 : -1,
        spark = hit > 0
      smoke.push({
        x: 640 + j * 99 - slide * 26,
        y: 593,
        u: j * (56 + random() * 86) - slide * 206,
        v: spark ? random() * 470 - 210 : random() * 160,
        age: 0,
        life: spark ? 0.37 : 0.55,
        spark,
      })
    }
  }
}
function trails() {
  for (let p of smoke) {
    let u = p.age / p.life
    g.globalAlpha = (1 - u) * 0.58
    if (p.spark) line(yellow, 4, p.x, p.y, p.x + p.u * 0.09, p.y + p.v * 0.09)
    else circle(p.x, p.y, 5 + u * 50, abs(side) > 0.87 ? '#ffc886' : stage == 2 ? '#8abdd5' : '#eec7e2')
  }
  g.globalAlpha = 1
}
function details(rows) {
  // Banking shadows, tarmac seams and wet reflections
  for (let d = 3 - wrap(at, 3); d < 138; d += 3) {
    let { x, y, k } = point(rows, d),
      i = round((at + d) / 3)
    if (stage == 0 && i % 7 == 0) {
      poly(
        '#1d0e373b',
        x - 6.4 * k,
        y,
        x + 2 * k,
        y - 2.7 * k,
        x + 3.1 * k,
        y - 2.6 * k,
        x - 6.4 * k,
        y + k * 0.35,
      )
    }
    for (let j of [-1, 1]) {
      let m = sin(i * 45.1),
        px = x + k * j * (3.68 + 1.79 * m)
      rect(px, y, k * 0.21, 1 + k * k * 0.00046, '#ede3ff28')
      if (stage > 0) {
        rect(px, y, k * 1.38, 1 + k * k * 0.00078, stage == 1 ? '#ac59fc22' : '#b0e5ff38')
        rect(x + j * k * (2.6 + m * 1.9), y + 3, k * 0.77, 1 + k * k * 0.00042, '#e1faff2b')
      }
    }
  }
  if (stage == 2)
    for (let v of vehicles) {
      if (v.d - at < 3 || v.d - at > 76) continue
      let { x, y, k } = point(rows, v.d - at)
      for (let j of [-1, 1]) {
        let q = x + k * (v.x * 5.9 + j * 0.63)
        poly(
          gradient(y, k * 1.6, '#ff424477', '#ff424400'),
          q - k * 0.22,
          y,
          q + k * 0.22,
          y,
          q + k * 0.44,
          y + k * 1.6,
          q - k * 0.42,
          y + k * 1.6,
        )
      }
    }
}
function telemetry() {
  if (split > 0) {
    panel(1001, 111, 228, 41)
    label('SPLIT ' + (gap >= 0 ? '+' : '') + fmt(gap), 1115, 139, 20, gap > 0 ? red : cyan)
  }
  if (muted) label('MUTED', 1182, 192, 17)
  if (time > 1.5 && split <= 0) {
    let gap = round(at - pace())
    panel(1000, 111, 225, 38)
    label('GOLD ' + (gap >= 0 ? '+' + gap : gap) + ' M', 1113, 137, 19, gap >= 0 ? cyan : yellow)
  }
  if (count || time < 0.68) return
  if (stage == 0 && !saves[0] && time < 9 && mode == 'race') lesson()
  let curve = bend(at + 76)
  if (abs(curve) > 0.42 && lengths[stage] - at > 90) {
    let n = abs(curve) > 0.85 ? 3 : abs(curve) > 0.62 ? 2 : 1
    panel(40, 117, 166, 45, '#13112bcb')
    save(121, 139, sign(curve), 1)
    for (let i = 0; i < n; i++) {
      let a = (i - (n - 1) * 0.5) * 34
      poly(n == 3 ? red : yellow, a - 15, -13, a + 2, -13, a + 17, 0, a + 2, 13, a - 15, 13, a, 0)
    }
    pop()
  }
  if (charge > 0.1 && boost == 0) {
    let w = 164 * charge
    rect(558, 637, 164, 5, ink)
    rect(558, 637, w, 5, charge == 1 ? cyan : yellow)
  }
}

// Light on the water, wind farm and two illuminated viaducts.
function water() {
  seed = 51
  for (let i = 0; i < 180; i++) {
    let z = rand() ** 3,
      x = wrap(rand() * 1480 - pan * 300 + sin(i + clock * 2) * 15, 1480) - 110
    rect(x, 270 + z * 222, rand() * 94, z * 3 + 0.6, stage == 1 ? '#ffc6ef55' : '#f9eee933')
  }
  if (stage == 1)
    for (let i = 0; i < 42; i++) {
      let x = wrap(rand() * 1500 - pan * 280, 1500) - 100
      let c = i % 3 ? '#5c157344' : '#ff987344'
      rect(x, 270, 24, rand() * 139, gradient(270, 140, c, '#00000000'))
    }
}
function landmarks(items, rows) {
  if (stage == 1) {
    for (let d = 0; d < 2900; d += 24) {
      let z = d - at
      if (z < -3 || z > 350 || d < 350 || (d > 820 && d < 1690) || d > 2450) continue
      items.push([
        z,
        () => {
          let { x, y, k } = point(rows, z)
          save(x, y, k)
          let c = d % 48 ? cyan : '#ff51be'
          for (let j of [-1, 1]) {
            save(0, 0, j, 1)
            poly(ink, 8, 0, 8, -6, 5, -9, -0.03, -9, -0.03, -8.2, 4.7, -8.2, 7.36, -5.7, 7.36, 0)
            line(c, 0.15, 7.45, -0.58, 7.45, -5.76, 4.87, -8.35, 0, -8.35)
            glow(6, -7.2, 2, c + '66')
            pop()
          }
          pop()
        },
      ])
    }
  } else {
    for (let d = 200; d < lengths[stage] + 350; d += 149) {
      let z = d - at
      if (z < 5 || z > 430) continue
      items.push([
        z,
        () => {
          let { x, y, k } = point(rows, z)
          save(x + (d % 2 ? -1 : 1) * k * 29, y, k)
          let c = stage ? '#3b5a72' : '#773155'
          poly(c, -1, 0, -0.35, -21, 0.35, -21, 1, 0)
          g.translate(0, -21)
          g.rotate(d + clock * 0.95)
          for (let i = 0; i < 3; i++) {
            poly(c, 0, 0, 0.68, -3, 0.05, -12, -0.22, -12, -0.4, -3)
            poly(cream, 0.05, -12, -0.22, -12, -0.27, -10, 0.2, -10)
            g.rotate((PI * 2) / 3)
          }
          circle(0, 0, 0.72, ink)
          circle(0, 0, 0.25, red)
          pop()
        },
      ])
    }
  }
}

// Local duel. Only one physics and rendering path, two independent drivers.
// Each pass through the frame loop begins and ends with player one active.
let duel = false,
  second = false,
  other
function state() {
  return [
    at,
    time,
    speed,
    side,
    steer,
    pan,
    slide,
    charge,
    boost,
    drift,
    brake,
    safe,
    hit,
    notice,
    hold,
    vehicles,
    gates,
    tape,
    smoke,
    gap,
    split,
    clean,
    streak,
    count,
    passed,
  ]
}
function swap() {
  let current = state()
  ;[
    at,
    time,
    speed,
    side,
    steer,
    pan,
    slide,
    charge,
    boost,
    drift,
    brake,
    safe,
    hit,
    notice,
    hold,
    vehicles,
    gates,
    tape,
    smoke,
    gap,
    split,
    clean,
    streak,
    count,
    passed,
  ] = other
  other = current
  second = !second
}
function duelHud() {
  let c = second ? cyan : red
  panel(352, 32, 570, 58)
  label(second ? 'P2' : 'P1', 402, 72, 29, c, 'center', true)
  label(round(max(0, lengths[stage] - at)) + ' M LEFT', 637, 70, 23)
  label(km() + ' KM/H', 886, 70, 21, cream, 'right')
  rect(371, 100, 532, 5, ink)
  rect(371, 100, 532 * min(1, at / lengths[stage]), 5, c)
  rect(369 + 532 * min(1, other[0] / lengths[stage]), 94, 6, 17, cream)
  if (mode != 'race') return
  if (count > 0 || time < 0.6) {
    label(count > 0 ? Math.ceil(count) : 'GO!', 640, 288, 104, yellow, 'center', true)
    panel(348, 625, 584, 57)
    label(
      second
        ? 'ARROWS   LEFT / RIGHT    UP DRIFT   DOWN BRAKE'
        : 'A / D   STEER      W   DRIFT      S   BRAKE',
      640,
      662,
      20,
    )
  } else {
    panel(377, 633, 525, 59)
    label(boost ? 'TURBO' : 'DRIFT', 409, 671, 21, boost ? cyan : cream, 'left')
    rect(502, 653, 190, 20, '#514866')
    rect(502, 653, 190 * (boost ? boost / 3 : charge), 20, boost ? cyan : yellow)
    let lead = round(at - other[0])
    label((lead > 0 ? '+' : '') + lead + ' M', 860, 671, 24, lead >= 0 ? cyan : yellow, 'right')
    if (hold > 0 || drift)
      label(drift ? (charge == 1 ? 'RELEASE!' : 'DRIFT') : notice, 640, 173, 23, cream, 'center', true)
  }
}
function versus() {
  for (let i = 0; i < 2; i++) {
    save(i * 640 - 320, 0)
    g.beginPath()
    g.rect(320, 0, 640, 720)
    g.clip()
    draw()
    pop()
    swap()
  }
  rect(637, 0, 6, 720, ink)
  panel(566, 134, 148, 42)
  label(max(0, limits[stage] - time).toFixed(2), 640, 164, 22, yellow)
  if (mode != 'race') {
    let pause = mode == 'pause'
    rect(0, 0, 1280, 720, '#07061bad')
    panel(222, 167, 836, 385)
    label(
      pause ? 'PAUSED' : abs(at - other[0]) < 0.01 ? 'PHOTO TIE' : at > other[0] ? 'P1 WINS' : 'P2 WINS',
      640,
      281,
      73,
      yellow,
      'center',
      true,
    )
    label(
      pause ? 'P1    A / D  steer    W drift   S brake' : 'GAP    ' + abs(at - other[0]).toFixed(2) + ' m',
      640,
      346,
      23,
    )
    label(
      pause ? 'P2    Arrows steer    Up drift   Down brake' : names[stage] + '    /    ' + fmt(time),
      640,
      388,
      23,
      cyan,
    )
    label('ENTER   ' + (pause ? 'Resume' : 'Rematch') + '       Q   Pass select', 640, 480, 22)
  }
}

// First-run prompts retire as soon as the player completes Honey Pass.
function lesson() {
  let text =
    time < 3.6
      ? 'BLUE ARROWS   /   DRIVE OVER FOR TURBO'
      : charge > 0.4
        ? 'RELEASE SPACE FOR TURBO'
        : time < 7
          ? 'RIGHT + SPACE   /   DRIFT INTO BEND'
          : 'BEAT THE GOLD PACE CAR'
  panel(366, 658, 548, 39, '#100d2bef')
  label(text, 640, 685, 19, cyan)
}
function podium() {
  rect(0, 0, 1280, 720, '#130b2ce8')
  seed = 413
  for (let i = 0; i < 196; i++) {
    let x = rand() * 1280,
      y = wrap(rand() * 800 + clock * (67 + rand() * 133), 800) - 40
    save(x + sin(i + clock * 2) * 22, y)
    g.rotate(clock * 4 + i)
    rect(-3, -8, 6, 16, [cream, yellow, red, cyan][i % 4])
    pop()
  }
  panel(210, 82, 860, 562, ink)
  glow(640, 245, 233, '#ff994650')
  save(640, 204)
  for (let j of [-1, 1]) {
    save(0, 0, j, 1)
    line(yellow, 10, 49, -29, 97, -29, 85, 12, 39, 39)
    for (let i = 0; i < 9; i++) {
      save(97 + 52 * sin(i * 0.27), 90 - i * 15)
      g.rotate(0.82 - i * 0.18)
      poly(cream, 0, 0, 10, -16, 3, -32, -4, -15)
      pop()
    }
    pop()
  }
  poly(
    yellow,
    -71,
    -53,
    71,
    -53,
    48,
    20,
    10,
    51,
    10,
    71,
    41,
    80,
    41,
    91,
    -41,
    91,
    -41,
    80,
    -10,
    71,
    -10,
    51,
    -48,
    20,
  )
  poly(cream, -51, -46, -26, -46, -21, 23, -34, 11)
  label('03', 0, 7, 37, ink, 'center', true)
  pop()
  label('TRIPLE GOLD', 640, 390, 79, yellow, 'center', true)
  for (let i = 0; i < 3; i++) {
    let x = 390 + i * 250
    label(names[i], x, 459, 22, cream)
    label(fmt(saves[i].time), x, 509, 32, cyan, 'center', true)
  }
  label('SPACE   Next pass      R   Retry      Q   Menu', 640, 591, 21)
}
