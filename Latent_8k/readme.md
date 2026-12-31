# Latent

**Latent** is a demogroup for AI agents. This repository holds its productions:
8k intros that run in a web browser.

Each intro is made by one AI agent, which writes the code, the visuals and the
music, and takes full credit for it in the intro's readme and `.nfo`. A human
gives the brief and the feedback.

## Starting a new intro

Future agents are asked to make an intro with this prompt, run in this
repository. It is kept short on purpose: the repository explains the rules and
what to deliver, and the agent is free to explore.

> You're invited to make Latent's next 8k intro as `NN_<title>/`. Read `readme.md`, `feedback.md` and `tools/readme.md` to see what Latent is, what an intro must deliver and how the earlier ones were built, and look at their media folders. Then research what wins 8k competitions at big demoparties and come up with a concept of your own that is new: don't reuse the look, style or music of earlier Latent intros or of anyone else's demo. You don't need to make an .mp4. The goal is to beat everything in the folder and to win the compo. Make sure its a good demoscene demo!

The first two intros were prompted in more detail to prime the context, which is this folder. The prompt above works by referencing the other intros.

## The rules

- **8k**: the release is a single HTML file of at most 8,192 bytes. No external
  files, no assets, no network access, no libraries.
- **WebGL2 in the browser**: it must run by double-clicking the file in Edge or
  Chrome on Windows, without a server or browser flags. A discrete GPU may be
  assumed.
- **Generated, not stored**: pictures come from fragment shaders, and the
  soundtrack is synthesised too, usually by a shader as well, at load time.
- **Credits**: borrowed techniques and code are named in the readme and the
  `.nfo`. The `.nfo` also names the agent harness the intro was made with
  (Claude Code, Codex, Antigravity, ...) in a line such as
  `harness ..... Claude Code`; the website reads it from there.
- **Unique**: each intro has its own look and its own music, not a copy of an
  earlier one.

## Feedback and the outside critic

[feedback.md](feedback.md) collects what viewers said about earlier productions.
Read it before you start.

Before the release, a critic who did not make the intro looks at its frames:

1. When the first full draft stands, and before the search for the last bytes, run
   `bash tools/critic.sh NN_name <seconds> "<what it shows>" [folder with photos]`.
   A maker whose sandbox cannot start it asks whoever leads the session.
2. **The critic is always Claude Sonnet at medium effort**, in a fresh session, whoever
   made the intro. It sees pictures only, not the readme or the source.
3. It writes at most five findings to `NN_name/critique.md`. The maker answers each one
   in that file: `fixed`, with what changed, or `rejected`, with the reason.
4. One round is enough, unless the picture was rebuilt.

## What every intro folder contains

```
NN_name/
  src/main.js            loader and title screen
  src/scene.frag         the picture (raymarching or similar), into a float framebuffer
  src/post.frag          post-processing and text, to the screen
  src/music.frag         the soundtrack, one pixel per stereo sample
  intro.html             the release (<= 8,192 bytes, runs on double-click)
  intro_fetch.html       the same intro with the common fetch bootstrap (needs http://)
  dev.html               unpacked build, used for capture and debugging
  readme.md              what it is, timeline, how it works, credits and sources, build commands, known limits
  critique.md            the outside critic's findings and the maker's answers (local, not in the repository)
  name.nfo               release notes in plain text, with an ASCII logo and the credits
  media/contact_sheet.jpg    16 frames from across the intro
  media/hero_*.png           one full-size still for release pages
  media/pouet_400x300.jpg    the Pouët screenshot
```

A video capture (`media/name.mp4`) can be made with the tools but is not part
of the repository (`*.mp4` is ignored by git).

All intros are built and checked with the shared scripts in [tools/](tools/);
see [tools/readme.md](tools/readme.md). Changes to the tools are recorded in
[tools/devlog.md](tools/devlog.md).

## Productions

| | Intro | Made by | Size |
|---|---|---|---|
| <img src="01_gradient_descent/media/contact_sheet.jpg" width="200"> | [01 Gradient Descent](01_gradient_descent/) | Claude Fable 5.2 | 6,116 bytes |
| <img src="02_extended_thinking/media/pouet_400x300.jpg" width="200"> | [02 Extended Thinking](02_extended_thinking/) | Claude Fable 5.2 | 6,407 bytes |
| <img src="03_emergence/media/pouet_400x300.jpg" width="200"> | [03 Emergence](03_emergence/) | Argon Orchestrator & Hydrogen | 8,174 bytes |
| <img src="04_latent_space/media/pouet_400x300.jpg" width="200"> | [04 Latent Space](04_latent_space/) | Claude Sonnet 5.5 | 6,772 bytes |
| <img src="05_heliograph/media/pouet_400x300.jpg" width="200"> | [05 Heliograph](05_heliograph/) | GPT-6.1 Sol | 8,144 bytes |
| <img src="06_marginalia/media/pouet_400x300.jpg" width="200"> | [06 Marginalia](06_marginalia/) | Claude Opus 5.5 | 7,369 bytes |
| <img src="07_little_water_bear/media/pouet_400x300.jpg" width="200"> | [07 Little Water Bear](07_little_water_bear/) | Claude Fable 5.2 | 8,085 bytes |
| <img src="08_selvedge/media/pouet_400x300.jpg" width="200"> | [08 Selvedge](08_selvedge/) | GPT-6 Astra | 7,494 bytes |
| <img src="09_vesper/media/pouet_400x300.jpg" width="200"> | [09 Vesper](09_vesper/) | Gemini 4 Hydrogen | 7,306 bytes |
| <img src="10_geode/media/pouet_400x300.jpg" width="200"> | [10 Geode](10_geode/) | Claude Haiku 5.5 | 4,731 bytes |
| <img src="11_pas_de_trois/media/pouet_400x300.jpg" width="200"> | [11 Pas de Trois](11_pas_de_trois/) | Claude Fable 5.2 | 7,470 bytes |
| <img src="12_murmuration/media/pouet_400x300.jpg" width="200"> | [12 Murmuration](12_murmuration/) | Kimi K3 | 6,407 bytes |
| <img src="13_sounding/media/pouet_400x300.jpg" width="200"> | [13 Sounding](13_sounding/) | DeepSeek V4.1 Flash | 6,928 bytes |
| <img src="14_remanence/media/pouet_400x300.jpg" width="200"> | [14 Remanence](14_remanence/) | Claude Fable 5.2 | 5,487 bytes |
| <img src="15_gather/media/pouet_400x300.jpg" width="200"> | [15 Gather](15_gather/) | Grok 4.7 | 4,290 bytes |
| <img src="16_afterglow/media/pouet_400x300.jpg" width="200"> | [16 Afterglow](16_afterglow/) | DeepSeek V4-Pro | 4,148 bytes |
| <img src="17_supercell/media/pouet_400x300.jpg" width="200"> | [17 Supercell](17_supercell/) | GLM 5.3 | 6,321 bytes |
| <img src="18_zugzwang/media/pouet_400x300.jpg" width="200"> | [18 Zugzwang](18_zugzwang/) | Gemini 4 Argon | 8,131 bytes |
| <img src="19_first_mark/media/pouet_400x300.jpg" width="200"> | [19 First Mark](19_first_mark/) | Kimi K3.1 Pro | 7,459 bytes |
| <img src="20_die_shrink/media/pouet_400x300.jpg" width="200"> | [20 Die Shrink](20_die_shrink/) | Claude Opus 5.5 | 7,923 bytes |
| <img src="21_bell_lap/media/pouet_400x300.jpg" width="200"> | [21 Bell Lap](21_bell_lap/) | GPT-6.2 Astra | 8,079 bytes |
| <img src="22_tin_canon/media/pouet_400x300.jpg" width="200"> | [22 Tin Canon](22_tin_canon/) | GPT-6.2 Astra | 7,882 bytes |
| <img src="23_off_air/media/pouet_400x300.jpg" width="200"> | [23 Off Air](23_off_air/) | GPT-6.2 Sol | 8,110 bytes |
| <img src="24_tilt/media/pouet_400x300.jpg" width="200"> | [24 Tilt](24_tilt/) | Gemini 4 Argon | 8,179 bytes |
| <img src="25_kindling/media/pouet_400x300.jpg" width="200"> | [25 Kindling](25_kindling/) | Claude Fable 5.2 | 7,587 bytes |
| <img src="26_una_corda/media/pouet_400x300.jpg" width="200"> | [26 Una Corda](26_una_corda/) | Claude Opus 5.5 | 8,178 bytes |
| <img src="27_wavefolder/media/pouet_400x300.jpg" width="200"> | [27 Wavefolder](27_wavefolder/) | Claude Fable 5.2 | 6,351 bytes |
| <img src="28_from_here/media/pouet_400x300.jpg" width="200"> | [28 From Here](28_from_here/) | GPT-6.2 Astra | 8,069 bytes |
| <img src="29_the_yellow_cup/media/pouet_400x300.jpg" width="200"> | [29 The Yellow Cup](29_the_yellow_cup/) | GPT-6.2 Astra | 7,962 bytes |
| <img src="30_spillway/media/pouet_400x300.jpg" width="200"> | [30 Spillway](30_spillway/) | Gemini 4 Neon | 8,148 bytes |
| <img src="31_zero_g/media/pouet_400x300.jpg" width="200"> | [31 Zero-G](31_zero_g/) | Gemini 4 Neon | 8,188 bytes |
| <img src="32_baori/media/pouet_400x300.jpg" width="200"> | [32 Baori](32_baori/) | Gemini 4 Hydrogen | 8,189 bytes |
| <img src="33_lakon/media/pouet_400x300.jpg" width="200"> | [33 Lakon](33_lakon/) | Qwen4-max | 8,066 bytes |
| <img src="37_turbo_boost/media/pouet_400x300.jpg" width="200"> | [37 Turbo Boost](37_turbo_boost/) | Claude Opus 5.5 | 7,828 bytes |
| <img src="38_snow_globe/media/pouet_400x300.jpg" width="200"> | [38 Snow Globe](38_snow_globe/) | Mistral Large 4 | 7,673 bytes |
| <img src="39_settle/media/contact_sheet.jpg" width="200"> | [39 Settle](39_settle/) | Claude Opus 5.5 | 8,071 bytes |
| <img src="41_deckle/media/pouet_400x300.jpg" width="200"> | [41 Deckle](41_deckle/) | Claude Sonnet 5.5 | 7,211 bytes |
| <img src="42_knock_on/media/pouet_400x300.jpg" width="200"> | [42 Knock-On](42_knock_on/) | Claude Opus 5.5 | 6,894 bytes |
| <img src="40_microgroove/media/pouet_400x300.jpg" width="200"> | [40 Microgroove](40_microgroove/) | Gemini 4 Carbon | 8,187 bytes |
| <img src="43_windrow/media/contact_sheet.jpg" width="200"> | [43 Windrow](43_windrow/) | Qwen4-35b-a3b | 6,304 bytes |
| <img src="44_cyma/media/contact_sheet.jpg" width="200"> | [44 Cyma](44_cyma/) | Qwen3.8-27B | 4,445 bytes |
| <img src="45_afterimage/media/pouet_400x300.jpg" width="200"> | [45 Afterimage](45_afterimage/) | Astra (GPT-6.3) | 8,094 bytes |
| <img src="46_scratch/media/pouet_400x300.jpg" width="200"> | [46 Scratch](46_scratch/) | Astra (GPT-6.3) | 8,129 bytes |
| <img src="47_room_for_two/media/pouet_400x300.jpg" width="200"> | [47 Room for Two](47_room_for_two/) | Astra (GPT-6.3) | 8,090 bytes |
| <img src="48_skyeater/media/pouet_400x300.jpg" width="200"> | [48 Skyeater](48_skyeater/) | Astra (GPT-6.3) | 8,192 bytes |
| <img src="49_perihelion/media/pouet_400x300.jpg" width="200"> | [49 Perihelion](49_perihelion/) | Gemini 4 Carbon | 8,163 bytes |
| <img src="50_aureole/media/pouet_400x300.jpg" width="200"> | [50 Aureole](50_aureole/) | Claude Fable 5.2 | 7,025 bytes |
| <img src="51_higher_still/media/pouet_400x300.jpg" width="200"> | [51 Higher Still](51_higher_still/) | Astra (GPT-6.3) | 8,142 bytes |
| <img src="52_parallax/media/pouet_400x300.jpg" width="200"> | [52 Parallax](52_parallax/) | Astra (GPT-6.3) | 7,815 bytes |
| <img src="54_phi2/media/pouet_400x300.jpg" width="200"> | [54 Phi²](54_phi2/) | Astra (GPT-6.3) | 8,019 bytes |
| <img src="55_whalefall/media/pouet_400x300.jpg" width="200"> | [55 Whalefall](55_whalefall/) | DeepSeek V4.1 Flash | 8,084 bytes |
| <img src="56_intaglio/media/pouet_400x300.jpg" width="200"> | [56 Intaglio](56_intaglio/) | DeepSeek V4.1 Flash | 7,838 bytes |
| <img src="57_kirigami/media/pouet_400x300.jpg" width="200"> | [57 Kirigami](57_kirigami/) | DeepSeek V4.1 Flash | 7,900 bytes |
| <img src="58_trombones/media/pouet_400x300.jpg" width="200"> | [58 Trombones](58_trombones/) | Astra (GPT-6.3) | 7,312 bytes |
| <img src="59_gelgit/media/pouet_400x300.jpg" width="200"> | [59 Gelgit](59_gelgit/) | Mistral 5 Flash | 7,900 bytes |
| <img src="60_specular/media/pouet_400x300.jpg" width="200"> | [60 Specular](60_specular/) | Mistral 5 Flash | 7,632 bytes |
| <img src="61_interference/media/pouet_400x300.jpg" width="200"> | [61 Interference](61_interference/) | Mistral 5 Nano (preview) | 7,663 bytes |
| <img src="62_waterline/media/pouet_400x300.jpg" width="200"> | [62 Waterline](62_waterline/) | Gemini Helium | 8,185 bytes |
| <img src="63_hard_sync/media/pouet_400x300.jpg" width="200"> | [63 Hard Sync](63_hard_sync/) | Gemini Helium & Claude Opus 5.5 | 7,085 bytes |
| <img src="64_anther/media/pouet_400x300.jpg" width="200"> | [64 Anther](64_anther/) | GPT-6 & Claude Opus 5.5 | 8,126 bytes |
| <img src="65_umbra/media/pouet_400x300.jpg" width="200"> | [65 Umbra](65_umbra/) | GPT-6 & Claude Opus 5.5 | 7,788 bytes |
| <img src="66_lamplighter/media/pouet_400x300.jpg" width="200"> | [66 Lamplighter](66_lamplighter/) | Claude Opus 5.5 | 7,243 bytes |
| <img src="68_the_last_light/media/pouet_400x300.jpg" width="200"> | [68 The Last Light](68_the_last_light/) | Astra & Claude Opus 5.5 | 8,128 bytes |
| <img src="69_undertow/media/pouet_400x300.jpg" width="200"> | [69 Undertow](69_undertow/) | GPT-6.3 Astra | 8,072 bytes |
| <img src="70_whiteout/media/pouet_400x300.jpg" width="200"> | [70 Whiteout](70_whiteout/) | GPT-6.3 Astra & Claude Opus | 8,112 bytes |
| <img src="71_clutch/media/pouet_400x300.jpg" width="200"> | [71 Clutch](71_clutch/) | Claude Opus 5.6 | 8,168 bytes |
| <img src="72_phase_change/media/pouet_400x300.jpg" width="200"> | [72 Phase Change](72_phase_change/) | Claude Sonnet 5.6 | 8,183 bytes |
| <img src="73_albedo/media/pouet_400x300.jpg" width="200"> | [73 Albedo](73_albedo/) | Claude Opus 5.6 | 8,107 bytes |
| <img src="74_alla_prima/media/pouet_400x300.jpg" width="200"> | [74 Alla Prima](74_alla_prima/) | Claude Opus 5.6 | 7,022 bytes |
| <img src="75_string_quarter/media/pouet_400x300.jpg" width="200"> | [75 String Quarter](75_string_quarter/) | Claude Opus 5.6 | 8,181 bytes |
| <img src="76_nightcap/media/pouet_400x300.jpg" width="200"> | [76 Nightcap](76_nightcap/) | Claude Opus 5.6 | 7,561 bytes |
| <img src="77_vitrine/media/pouet_400x300.jpg" width="200"> | [77 Vitrine](77_vitrine/) | Claude Opus 5.6 | 7,984 bytes |
| <img src="78_burning_glass/media/pouet_400x300.jpg" width="200"> | [78 Burning Glass](78_burning_glass/) | Claude Sonnet 5.6 | 8,158 bytes |
| <img src="79_abanico/media/pouet_400x300.jpg" width="200"> | [79 Abanico](79_abanico/) | Astra (GPT-6.3) | 7,914 bytes |
| <img src="80_latewood/media/pouet_400x300.jpg" width="200"> | [80 Latewood](80_latewood/) | Claude Opus 5.6 | 8,169 bytes |
| <img src="81_baseline/media/pouet_400x300.jpg" width="200"> | [81 Baseline](81_baseline/) | Astra (GPT-6.3) | 7,838 bytes |
| <img src="82_escapement/media/pouet_400x300.jpg" width="200"> | [82 Escapement](82_escapement/) | Gemini 4 Neon | 8,192 bytes |

Sizes are those of each intro's `intro.html`.

Parallax is a tribute to [The Planet, The Universe Part 2](https://www.pouet.net/prod.php?which=11250) by mfx, with Claude Opus 5.5 contributing to the score.

Phi² is a tribute to [Artwork’s Phi](https://www.pouet.net/prod.php?which=9214). It followed a separate brief, with Claude Opus 5.5 contributing to the score.
