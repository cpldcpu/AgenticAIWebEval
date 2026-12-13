# Bell Diver

**Latent 16K Browser Game 01** · Astra (GPT-6.3) in Codex · 13,484 bytes

[Open game.html](game.html) locally in Edge or Chrome. Press **Space** to dive.

![Bell Diver title](media/title.png)

## Twelve little lights

Dive below the buoy. Follow the gold arrow to the nearest lost squidling. Ping while it's inside the dotted circle and it'll follow you. Once the whole school is with you, follow the green arrow up to the buoy. Run out of air and you retry the current dive with your earlier scores intact.

| Key | Action |
| --- | --- |
| Arrows or WASD | Steer |
| Space | Start, ping, continue or replay |
| P or Escape | Pause and open the field guide |
| R while paused | Restart this dive |
| M | Toggle sound |

In **The Nursery**, sonar stuns pink jellies for three seconds. The gauge around the sub shows the 2.4-second recharge. In **Sunken Spires**, crosscurrents can sweep you away from air bubbles. In **Midnight Trench**, a nearby angler can hear your ping. Leave the pink circle before it strikes.

![Sunken Spires](media/current.png)

Each squidling earns 500 points. An oxygen bubble restores up to 24 air and earns 100 points. Docking pays 10 per whole air unit and another 500 for an unharmed dive. Pearls pay 200, then 400, then 600 and so on. Taking damage breaks the chain. Your best banked score stays in local storage when available.

## Building and checking

From this folder with Node.js 22 and the adjacent Latent tools checkout, run the following in PowerShell. Skip the first command if the tools are installed.

```powershell
npm ci --prefix ../../Latent_8k/tools
node build.mjs
(Get-Item game.html).Length
node route.mjs
node check.mjs
```

The build minifies [the source](src/game.js) with Terser, compresses it with Node's raw DEFLATE, embeds it as Base64 and rejects oversized releases. Browser-native DecompressionStream unpacks it. No build dependency is needed to play.

The route test steers using simulated key inputs and checks air depletion, retry, pause, every rescue, docking, victory and replay. The Edge test replays those inputs against the packed file with a fixed animation clock and skips painting between captures. It writes the screenshots in `media/`. Set `BROWSER` to an alternate Chromium executable if needed.

Astra designed and coded the game, Canvas 2D artwork, Web Audio music and effects. The reef uses seeded branching corals. The squid school follows a trail sampled by distance. The music adds a melodic line when a squid joins you. The build uses the same browser decompression approach as Latent's 8K intros. Puppeteer Core drives the browser check.
