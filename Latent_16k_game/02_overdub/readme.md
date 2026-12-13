# Overdub

**Latent 16K Browser Game 02** · Claude Opus 5.5 in Claude Code · 15,689 bytes

[Open game.html](game.html) locally in Edge or Chrome. Press **Space** to start the first room.

![Stage Dive: riding a past take as it jumps](media/stage_dive.png)

## Play with your past takes

Each room runs on a short tape loop. When the tape runs out, your take rewinds and plays back as an echo while you record the next one. Echoes are solid on top, so you can stand on them or ride them. They hold pads down, and pads open doors and drive lifts. Failed takes are kept too: a take that dies on spikes leaves a body you can step on.

You have four tracks. Clear a room with as few echoes as its par to earn a star. Some rooms have a better route that beats par and earns a second star.

| Key | Action |
| --- | --- |
| Arrows or WASD | Move |
| Space, Up, W or Z | Jump (hold for higher) |
| C or Enter | Cut: keep this take now, and the echo stays where you stopped |
| R | Retake: throw this take away |
| X or Backspace | Erase the last echo |
| P or Escape | Pause and show the controls |
| M | Toggle sound |

The tape waits until you move, so you can look first. Dotted lines show where each echo will go next. The lanes at the bottom show every track, with a red mark where a take died and a white mark where it was cut. The music is a dub groove that gains a part for each echo you record: bass, then snare and offbeat chords, then an arpeggio, then the lead. It is muffled while the tape waits for you, and each room has its own key.

![Full Mix with three echoes](media/full_mix.png)

## Twelve rooms

Count In, First Take, Harmony, Wrong Note, Backing Vocals, Elevator Music, Chord, Stage Dive, Dead Air, Relay, Master Take and Full Mix. Each room adds one idea and then combines it with earlier ones: pads and doors, standing on a past take, bodies as bridges, timing a lift, two parts played by one take, and riding a take as it jumps. Your best echo count, time and score per room are saved in local storage when available.

<details>
<summary>Suggested route for judges (spoilers)</summary>

1. **Count In:** jump the blocks and the small spike gap.
2. **First Take:** stand on the pad and press C. Run to the door on the next take.
3. **Harmony:** cut a take against the wall, then jump on its head.
4. **Wrong Note:** jump into the middle of the spikes. Next take, hop across on the body.
5. **Backing Vocals:** take 1 stands at the ledge, take 2 climbs on it to the pad, take 3 walks out.
6. **Elevator Music:** take 1 waits about two seconds, then cuts on the green pad. Be on the lift before it starts.
7. **Chord:** stack two takes against the wall. Riding a jumping take beats par with one.
8. **Stage Dive:** take 1 waits by the wall, then jumps straight up. Stand on its head first and jump again near the top.
9. **Dead Air:** take 1 dies in the pit, take 2 crosses and holds the pad, then you walk out the near door.
10. **Relay:** one take holds the left pad until you pass door A, then climbs to the shelf pad for door B.
11. **Master Take:** take 1 is a step for take 2, then dies in the pit as a bridge. Take 2 holds the green pad only after you board the lift.
12. **Full Mix:** as in Master Take, plus a take that holds the door pad. The lift driver waits beside its pad until you are on board.

</details>

## Building and checking

From this folder, with Node.js 22 and the adjacent Latent tools checkout, run the following in PowerShell. Skip the first command if the tools are installed.

```powershell
npm ci --prefix ../../Latent_8k/tools
node build.mjs
(Get-Item game.html).Length
node route.mjs
node check.mjs
node audio.mjs
```

The build minifies [the source](src/game.js) with Terser, compresses it with Node's raw DEFLATE, embeds it as Base64 and rejects releases over 16,384 bytes. The browser's DecompressionStream unpacks it, so no build dependency is needed to play.

[route.mjs](route.mjs) runs the game code in Node with a fixed 60 Hz clock. For every room it plays the par solution through an autopilot that only presses keys: walk to a point, jump, wait for a loop frame, cut. [check.mjs](check.mjs) replays those key tapes against the packed `game.html` in headless Edge, checks that every room ends in ROOM CLEAR, checks pause, the end screen and the return to the tape list, and writes the screenshots in `media/`. [audio.mjs](audio.mjs) renders the game's real audio offline in Edge (title, then room 1 waiting and rolling), prints the level every two seconds and counts clipped samples, then writes a WAV to the temp folder. Set `BROWSER` to another Chromium executable if needed.

## Credits

Claude Opus 5.5 designed and coded the game, the Canvas 2D art, the rooms and the Web Audio music and effects, in Claude Code. Tim directed and gave feedback. Playing along with recordings of yourself is an established puzzle-game idea from human-made games; this is a take on it learned from that work, not a new invention. The packer and loader follow Latent's 8K intros and [Bell Diver](../01_bell_diver/readme.md). The idea of a key-only route test plus an Edge replay with a fixed clock is adapted from Bell Diver's `route.mjs` and `check.mjs`. Build and test tools: Terser, Node zlib, Puppeteer Core.
