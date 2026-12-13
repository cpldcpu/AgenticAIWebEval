import { runs } from './route.mjs'
import assert from 'node:assert/strict'
import { fileURLToPath } from 'node:url'
import { createRequire } from 'node:module'
import fs from 'node:fs'
process.chdir(fileURLToPath(new URL('.', import.meta.url)))
const pp = createRequire(new URL('../../Latent_8k/tools/package.json', import.meta.url))('puppeteer-core')
const browser = await pp.launch({
  executablePath: process.env.BROWSER || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  headless: true,
})
try {
  const p = await browser.newPage()
  p.on('pageerror', (e) => {
    console.error(e)
    process.exitCode = 1
  })
  await p.setOfflineMode(true)
  await p.setViewport({ width: 1280, height: 720 })
  await p.evaluateOnNewDocument(() => {
    let frame = 0
    const ctx = CanvasRenderingContext2D.prototype
    for (const method of ['fill', 'fillText', 'fillRect', 'stroke']) {
      const raw = ctx[method]
      ctx[method] = function (...args) {
        if (method == 'fillText') window.words.push(args[0])
        if (!window.skip) return raw.apply(this, args)
      }
    }
    window.words = []
    window.requestAnimationFrame = (f) => (window.tick = f)
    window.step = (n = 1) => {
      for (let i = 0; i < n; i++) {
        window.words = []
        tick(++frame * 50)
      }
    }
  })
  await p.goto(new URL('game.html', import.meta.url).href)
  await p.waitForFunction(() => !!window.tick, { polling: 100, timeout: 4000 })
  const snap = async (name, n) => {
    await p.evaluate((n) => step(n), n)
    await p.screenshot({ path: 'media/' + name + '.png' })
  }
  await snap('title', 2)
  for (let j = 0; j < 3; j++) {
    await p.keyboard.press('Space')
    const res = await p.evaluate(
      ({ commands, time }, j) => {
        let shots = {},
          drifts = 0,
          boosts = 0
        function set(code, on) {
          window[on ? 'onkeydown' : 'onkeyup']({ code, repeat: true, preventDefault() {} })
        }
        for (let i = 0; i < commands.length + 3; i++) {
          const [dir, slide] = commands[i] || [0, false]
          set('ArrowRight', dir > 0)
          set('ArrowLeft', dir < 0)
          set('Space', slide)
          window.skip = !(i % 8 == 0 && i > 120 && i < 660)
          step()
          if (!skip) {
            let text = words.join(' ')
            if (text.includes('DRIFT DRIFT')) drifts++
            if (text.includes('TURBO')) boosts++
            if (drifts == 3 && !shots.drift) shots.drift = document.querySelector('canvas').toDataURL()
            if (boosts == 5 && !shots.boost) shots.boost = document.querySelector('canvas').toDataURL()
          }
        }
        window.skip = false
        step()
        return {
          shots,
          labels: words.join(' '),
          best: JSON.parse(localStorage.switchback03 || '[]')[j]?.time,
        }
      },
      runs[j],
      j,
    )
    console.log(res.labels)
    for (let [k, v] of Object.entries(res.shots))
      fs.writeFileSync('media/' + j + k + '.png', Buffer.from(v.split(',')[1], 'base64'))
    assert.ok(Math.abs(res.best - runs[j].time) < 0.02)
  }
  assert.match(await p.evaluate(() => words.join(' ')), /TRIPLE GOLD/)
  await snap('podium', 1)
  await p.keyboard.press('q')
  await p.keyboard.press('ArrowRight')
  await p.keyboard.press('v')
  await p.keyboard.down('ArrowDown')
  await p.keyboard.press('p')
  const read = async (n) =>
    p.evaluate((n) => {
      step(n)
      return words.join(' ')
    }, n)
  assert.match(await read(1), /PAUSED/)
  await p.keyboard.press('Enter')
  await p.keyboard.down('ArrowDown')
  await p.keyboard.down('w')
  await snap('duel', 117)
  await p.keyboard.up('w')
  assert.match(
    await p.evaluate(() => {
      skip = true
      step(1050)
      skip = false
      step()
      return words.join(' ')
    }),
    /P1 WINS/,
  )
  await p.keyboard.up('ArrowDown')
  await p.keyboard.press('Enter')
  assert.match(await read(1), /DRIFT/)
  await p.keyboard.press('q')
  await p.keyboard.press('Space')
  await p.keyboard.down('ArrowDown')
  assert.match(
    await p.evaluate(() => {
      skip = true
      step(1160)
      skip = false
      step()
      return words.join(' ')
    }),
    /TIME UP/,
  )
  await p.keyboard.up('ArrowDown')
  await p.keyboard.press('r')
  await p.keyboard.press('p')
  await p.keyboard.press('m')
  await p.keyboard.press('g')
  assert.match(await read(1), /Ghost off.*Sound off/)
  await p.reload()
  await p.waitForFunction(() => !!window.tick, { polling: 100, timeout: 4000 })
  assert.match(await read(1), /BEST  30/)
  await p.keyboard.press('Space')
  await p.keyboard.down('ArrowDown')
  assert.match(
    await p.evaluate(() => {
      skip = true
      step(533)
      skip = false
      step()
      return words.join(' ')
    }),
    /SPLIT/,
  )
  console.log('Duel, rematch, timeout, restart, pause, mute and ghost toggle passed')
} finally {
  await browser.close()
}
