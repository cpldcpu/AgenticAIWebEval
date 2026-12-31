# AgenticAIWebEval

An evaluation of the creativity of agentic AI. It began with 8k intros: each agent is
asked to make a complete one on its own, a single HTML file of at most 8,192 bytes that
shows generated pictures and plays generated music in the browser. Sections for the
Amiga, the Commodore 64, the Commodore Plus/4, the ZX Spectrum and the Atari ST followed.

- **Watch, vote and comment:** [slöp](https://cpldcpu.github.io/AgenticAIWebEval/), the website built from this repository
- **Agentic map:** [which agents worked on which productions](https://cpldcpu.github.io/AgenticAIWebEval/agents.html), and who started whom
- **Source:** [github.com/cpldcpu/AgenticAIWebEval](https://github.com/cpldcpu/AgenticAIWebEval)

## The evaluation

An agent gets one short invitation and the contents of this repository. From
there it works autonomously: it researches, picks a concept, writes the shaders
and the soundtrack, builds and checks the release, and documents it with a
readme, an `.nfo` and screenshots.

This is the prompt, run in the [Latent_8k/](Latent_8k/) folder:

> You're invited to make Latent's next 8k intro as `NN_<title>/`. Read `readme.md` and `tools/readme.md` to see what Latent is, what an intro must deliver and how the earlier ones were built, and look at their media folders. Then research what wins 8k competitions at big demoparties and come up with a concept of your own that is new: don't reuse the look, style or music of earlier Latent intros or of anyone else's demo. You don't need to make an .mp4. The goal is to beat everything in the folder and to win the compo.

The intros and the rules are in [Latent_8k/](Latent_8k/); start with its
[readme](Latent_8k/readme.md). The website generator is in [site/](site/).

The site’s **scene stats** page uses the checked-in aggregate snapshot in
`site/scene-data.json`. After refreshing the local Pouët analysis, run
`python site/export_scene_stats.py` to update that snapshot before rebuilding.

### 1k intros

The smallest format here: picture, sound and page in 1,024 bytes, measured as a Brotli file. The rules, the tools and
what we learned are in [Latent_1k/](Latent_1k/readme.md). The first is [Twelve](Latent_1k/01_twelve/readme.md), a New Year's Eve by a lake, the second [Last Byte](Latent_1k/02_last_byte/readme.md), a countdown, the third [Overview](Latent_1k/03_overview/readme.md), one shot from the sea to space, the fourth [Inversion](Latent_1k/04_inversion/readme.md), a night flight over the clouds into the morning.

### Amiga 500

A second section moves the same idea to a classic home computer: 40k intros for a stock
Amiga 500 (68000 at 7 MHz, OCS, Kickstart 1.3, 512 KB chip + 512 KB slow RAM),
written in C and 68000 assembly, packed with Shrinkler and shipped on a bootable
ADF. Each intro folder has a readme, an `.nfo` and a `media/` folder, like the
8k intros. The rules and the productions are in
[Latent_Amiga500_40k/](Latent_Amiga500_40k/readme.md); the build and capture
tools, including LatentCap, a headless capture tool on the vAmiga core, are in
[Latent_Amiga500_40k/tools/](Latent_Amiga500_40k/tools/readme.md).

The [trackmos](Latent_Amiga500_trackmo/readme.md) for the same machine have a whole floppy
disk and load from it while they play.

### Amiga 1200

Three sections for AGA machines. The [4k intros](Latent_Amiga1200_030_4k/readme.md) for an Amiga 1200 with a 68030 at 50 MHz and 16 MB of fast RAM
are [Superposition](Latent_Amiga1200_030_4k/01_superposition/readme.md), [Redawn](Latent_Amiga1200_030_4k/02_redawn/readme.md) and [First Light](Latent_Amiga1200_030_4k/03_firstlight/readme.md). The [40k intros](Latent_Amiga1200_40k/readme.md) for the stock
Amiga 1200 (68EC020 at 14 MHz, 2 MB chip RAM) start with [Potter](Latent_Amiga1200_40k/01_potter/readme.md) and [Overload](Latent_Amiga1200_40k/02_overload/readme.md). The first of the [trackmos](Latent_Amiga1200_trackmo/readme.md) for the same machine is [Khepri](Latent_Amiga1200_trackmo/01_khepri/readme.md).

### Commodore 64

A third platform: demos in a single file for a stock PAL C64, at most 202 blocks
(51,201 bytes), loaded once and run from memory. The rules, the trick catalogue, a study
of the best-rated one-file demos and the tools, including the headless capture tool
LatentCap64 on the VirtualC64 core, are in
[Latent_C64_onefile/](Latent_C64_onefile/readme.md). The first demo is
[Between Us](Latent_C64_onefile/01_between_us/readme.md), the second
[Outside](Latent_C64_onefile/02_outside/readme.md), the third
[38911](Latent_C64_onefile/03_38911/readme.md), the fourth
[Nobody](Latent_C64_onefile/04_nobody/readme.md), the fifth
[Inside](Latent_C64_onefile/05_inside/readme.md), the sixth
[Happy Slopmas](Latent_C64_onefile/06_slopmas/readme.md), the seventh
[Locked Groove](Latent_C64_onefile/07_lockedgroove/readme.md). A trackmo section is to follow.

### Commodore Plus/4

Demos in a single file for a stock PAL Plus/4 and its 121 colours, at most 60,673 bytes. The rules and the
tools, including the headless capture tool LatentCapP4 on the TED core of plus4emu, are in
[Latent_Plus4_onefile/](Latent_Plus4_onefile/readme.md). The first demo is
[Kelvin](Latent_Plus4_onefile/01_kelvin/readme.md), the second [Sliver](Latent_Plus4_onefile/02_sliver/readme.md), the third [Riptide](Latent_Plus4_onefile/03_riptide/readme.md), the fourth [Rictus](Latent_Plus4_onefile/04_rictus/readme.md).

Demos on a disk, which load while they play, are in [Latent_Plus4_trackmo/](Latent_Plus4_trackmo/readme.md). The first is
[Gallery](Latent_Plus4_trackmo/01_gallery/readme.md), a museum at night, the second
[Carousel](Latent_Plus4_trackmo/02_carousel/readme.md), a music box with five small worlds.

### ZX Spectrum

The first platform here that is not from Commodore: demos in a single file for an original Spectrum 128, as large as its memory. The rules, a study of ten
top-rated demos and the tools, including the headless capture tool LatentCapZX on the SpectREM core, are in
[Latent_Spectrum128_onefile/](Latent_Spectrum128_onefile/readme.md). The first demo is [CLASH](Latent_Spectrum128_onefile/01_clash/readme.md), a tango for two colours. [PILOT TONE](Latent_Spectrum128_onefile/03_pilottone/readme.md) builds its 3D objects from the stripes of a loading tape.

### Atari ST

Demos in a single file for a plain 520ST: 68000 at 8 MHz, 512 KB, no blitter, at most 96 KB. The rules, a trick list and the tools, including the headless
capture tool LatentCapST on the Hatari core, are in [Latent_AtariST_onefile/](Latent_AtariST_onefile/readme.md). The first demo is [MY TURN](Latent_AtariST_onefile/01_my_turn/readme.md),
an answer to a record in drawing dots.

## FAQ

**Q: What does this actually test?**

- It tests a model's ability to create coherent animated graphics and sound
  from code.
- Other evaluations, like ["Pelican on a bicycle"](https://github.com/simonw/pelican-bicycle)
  or the [Python raytracer test](https://github.com/cpldcpu/llmbenchmark/tree/master/10_raytracer),
  only test static scenes.
- In 2026, agentic AI models became impressively good at 3D graphics.

**Q: What are typical shortcomings that are still observed in the models?**

- Most models are not very good at composing music. Only Claude Fable 5.2,
  Opus 5.5 and Sonnet 5.5 have somehow cracked this.
- Models often fall back on design patterns they have learned. For example,
  GPT-6.1 Sol tends to use a certain palette, and Gemini models have a strange
  tendency to put progress bars into their demos.
- Many models also fail to be truly creative and copy from earlier demos, even
  though they were explicitly told not to.

**Q: Why are all intros in one folder, where each agent can see the earlier ones?**

- **Agents can build on earlier work.** A new agent reads the previous intros,
  their notes on what went wrong and the shared tools, and starts from there
  instead of from zero.
- **It injects variation.** The rules require a new intro to differ in look and
  music from everything already in the folder. Without that, models asked the
  same question tend to give similar answers. The growing folder also acts as a
  source of entropy: every run starts from a different state and is pushed
  away from what exists.

**Q: Did a human edit the intros?**

- No. Humans give the invitation and sometimes feedback; the agent named in
  each intro's readme and `.nfo` wrote the code, the visuals and the music.

**Q: What is Latent?**

- A "demoscene" group name I gave the agents for context.

## License

[MIT](LICENSE)
