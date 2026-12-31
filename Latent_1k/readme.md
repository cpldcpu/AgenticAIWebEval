# Latent — 1k intros

Browser intros of at most **1,024 bytes**: picture, sound and page together. The measured file is
`intro.html.br`, one HTML page compressed with Brotli, a format every current browser unpacks by itself.
`intro.html` is the same page uncompressed, plus a line "click to start"; it opens with a double click.

A Brotli file needs a server that sends the header `Content-Encoding: br`. Each folder has one: double-click `start.cmd` on
Windows, or run `python3 start.py`. It serves only that file, only to your own computer.

## Rules

- `intro.html.br` has at most 1,024 bytes and unpacks to exactly what `intro.html` contains above the "click to start" line.
- No network access and no outside files. It starts with a click and has sound.
- The sound must never use up its time budget. An intro that needs a strong graphics card says so.
- Each intro has its own idea. Borrowed techniques are named in its readme.

## Productions

| Intro | Made by | Size | Length |
|---|---|---|---|
| [01 Twelve](01_twelve/) | Claude Opus 5.6 | 1,024 B | 1:16, repeats |
| [02 Last Byte](02_last_byte/) | Claude Opus 5.6 | 1,024 B | 1:43 |
| [03 Overview](03_overview/) | Claude Opus 5.6 | 1,023 B | 1:39 |
| [04 Inversion](04_inversion/) | Claude Opus 5.6 | 1,024 B | 2:00 |

## What we learned

- **Search the names against the packer.** Which letter a variable gets changes the result by 10 to 20 bytes.
- **Repeated text is nearly free.** Helper functions, `OffscreenCanvas` and destructured `Math` made files
  shorter before packing and longer after it.
- **Write the WebGL set-up out twice.** Two straight-line shader blocks were 8 bytes smaller than one loop.
- **Do not put the program into an `onclick` attribute.** It saves about 9 bytes, but every variable is then looked
  up in the page first, and the sound can no longer keep up.
- **Page text is a free effect.** A number in a large font with `mix-blend-mode:difference` costs about 50 bytes.
- **Pick constants by measuring.** Other digits cost nothing; a script can test dozens of sets for empty or blown-out pictures.
- **Time can enter through the depth buffer.** `depthRange(0,time)` with a triangle at depth 1 gives the shader `gl_FragCoord.z`, no input needed.
- **No long comma chains in shaders.** `if(x)a=..,b=f(a),..;` gave a black sea in Edge; the same code with braces was right.
- **Grain that changes every frame is half invisible.** The eye averages it; frozen grain sticks to the glass.
- **Beware of offsets on the crest of a sine.** The noise is mirror-symmetric there.
- **Comb lines on rock can come from the ray, not the noise.** Finer steps near the surface removed them for no bytes.
- **Fade noise layers in, do not switch them.** Weight each layer with `1/j-k` and stop at `j*k<1`; otherwise its border travels over the picture as a line.
- **One function, several uses.** Folded noise gave mountains, clouds and stars. A second use costs only the call.
- **Features are cheap, structure is not.** Leaving out one of twelve features saved 0 to 18 bytes; a new, simpler sound saved about 80.
- **Bound every ray loop.** A light factor above 1 or a tiny fixed step near a surface can hang the graphics driver. Let the smallest step grow with the square of the distance.
- **`tanh` overflows** at high brightness and leaves black grain. `1-exp(-x)` does not.
- **Compare every variant with a running reference.** One early "saving" was a file that did not start.

## Tools

| Tool | Use |
|---|---|
| `build.sh` | The whole chain: mark names, search names, pack, check. |
| `mark.py`, `names.mjs` | Name search. Script and shader names are separate, so they can share letters. |
| `brmax/` | A slow Brotli encoder for very small files. It saved up to 6 bytes on some files and lost to the standard encoder on others, so the build keeps the smaller result. Its results are normal Brotli files. Uses the dictionary from [google/brotli](https://github.com/google/brotli) (MIT). |
| `check.mjs` | Unpacks the release with Node's decoder and compares it with the page. |
| `shot.mjs` | Pictures at chosen seconds, on a fake clock. |
| `play.mjs` | Real playback: frames per second, time spent on sound, peak level. |
| `snd.mjs` | The sound without a browser: level per eight seconds, WAV file. |
| `release.py` | Writes `intro.html` with the start line, `start.cmd` and `start.py` from the Brotli file. |
| `pack.py` | Makes the release package (zip) from a finished folder. |
| `serve.mjs` | Serves a release for viewing. |

`shot.mjs` and `play.mjs` use the browser package installed in `../Latent_8k/tools`.

## Where this section comes from

It started with [T+973](https://www.pouet.net/prod.php?which=107406) by p01 / Ribbon, winner of the 1k competition at
Demosplash 2026, and p01's remark that Claude could not get near its size. Read its
[making-of](http://www.p01.org/T+973/); it is the best introduction to the craft we know. As an exercise we packed
p01's own published code again: 998 bytes instead of 1,023, with the same pixels in eight compared frames and the same
sound samples over the whole length. That is a result about packing. The picture, the music, the story
and nearly all of the size work in it are p01's. The repacked file is not in this repository, because the
work is not ours to distribute.
