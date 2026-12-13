# Switchback

**Latent 16K Browser Game 03** · Astra (GPT-6.3) in Codex · 14,836 bytes

[Open game.html](game.html) locally in Edge or Chrome. Pick a pass with the arrow keys. Press **Space** for solo or **V** for two drivers on one keyboard.

![Switchback title screen](media/title.png)

## Hold the bend. Release on the exit.

The throttle is automatic. Hold **Space** while steering into a bend to fill the yellow drift meter. You can ease off the steering without losing the charge. Release Space once the meter has a few bars to turn that charge into turbo. Charging costs speed, so look for a straight where you can use the burst.

The first blue pad is on the right. Drive over the arrows, drift into the right curve and release as you line up for the next pad on the left. A close pass gives you a little turbo too. Contact kills your boost, and the shoulders are slow.

![Drifting at Neon Bay](media/1drift.png)

| Mode | Steer | Drift | Brake |
| --- | --- | --- | --- |
| Solo | Left / Right or A / D | Space or left Shift | Down or S |
| Duel, red | A / D | W | S |
| Duel, cyan | Left / Right | Up | Down |

**P** or **Escape** pauses a race. **R** restarts, **Q** returns to pass select, **M** mutes and **G** toggles your personal ghost. Press **Enter** for a rematch. Some keyboards drop simultaneous key combinations in a duel.

## Solo time attack

Beat the clock to finish. Beat the yellow pace car to earn gold. The gap in metres shows how far ahead or behind you are. The red marker on the progress bar is your saved best, with a split every 500 m. The pace car and your translucent ghost are non-contact. The unmarked traffic is solid. Local storage keeps a best run per course when available.

| Pass | Length | Cutoff | Gold | Automated run |
| --- | ---: | ---: | ---: | ---: |
| [Honey Pass](media/0boost.png) | 2.1 km | 55 s | 37 s | 30.57 s |
| [Neon Bay](media/1boost.png) | 2.9 km | 68 s | 49 s | 40.53 s |
| [Storm Peak](media/2drift.png) | 3.7 km | 82 s | 61 s | 52.77 s |

## Split-screen duel

First over the line wins. If the clock runs out, the driver who covered more ground wins. Both players race the same traffic pattern. You can pass through each other. Duel results stay separate from solo records.

![Local duel on Honey Pass](media/duel.png)

## Build and verification

With Node.js 22, run the following in this folder. Skip the first command if the adjacent Latent tools are installed.

```powershell
npm ci --prefix ../../Latent_8k/tools
node build.mjs
(Get-Item game.html).Length
node route.mjs
node check.mjs
```

[The game source](src/game.js) uses a projected road with integrated curvature, procedurally drawn scenery, and Web Audio synthesis for the engine and score. Physics runs at 120 Hz. The ghost stores distance, lateral position and slide at 20 Hz. Both players share the same simulation code and get independent cameras.

The build adapts Bell Diver's Terser and raw DEFLATE loader. It counts the complete Base64-wrapped HTML file and rejects anything over 16,384 bytes. All race code, artwork and sound are original to this entry.

The route test steers using road curvature, traffic and pad positions. The browser test uses Puppeteer Core and Edge, or the Chromium executable in `BROWSER`. It replays those inputs offline against the release using a fixed animation clock and skips painting between captures. It checks the three times, a duel and rematch, timeout, restart, pause, mute, ghost toggle, saved best and split after reload. It regenerates the screenshots in `media/`.
