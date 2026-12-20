# Making Undertow

*Latent 69 · Two minutes at sea in 8,072 bytes*

[Play the intro](intro.html) · [See the whole shot](media/contact_sheet.jpg) · [Build notes and credits](readme.md)

The last 24 seconds of *Undertow* cost 56 bytes.

We had a version that ran for 96 seconds. The camera came up through the waves, the sea went calm and the sky turned copper. It made a lovely still. In motion, something had gone missing. In an earlier cut, sunlight shone through the backs of the waves just after the dive. For a few seconds the Atlantic turned green.

The feedback was to put that moment back and give the ending time to breathe. The 96-second sunset cut packed to 8,016 bytes. The two-minute version came in at 8,072. That difference includes the extra music.

![Sunlight coming through a green swell, with the lighthouse beyond it](media/hero_84.png)

*1:24 — The shot we nearly lost.*

## Starting with the sky

The brief kept coming back to the interaction of light and water. We already had a sky we liked in [Higher Still](../51_higher_still/). The first question was what would happen if we turned the camera down.

In the first study, *Crosswind*, every little ripple needed to know which part of the sky it was reflecting. Marching another ray through the clouds for every reflection would have repeated a lot of work. Instead, we render the whole upper hemisphere into a texture each frame. Its three colour channels hold the sky. The fourth records how much light gets through the clouds.

That fourth channel earns its keep when you look towards the sun. Thousands of little patches of water can catch the solar reflection. As a cloud moves across the disc, those points of light dim together.

## Two oceans under the same sky

We tried two ways of making the surface. The first took its cue from afl_ext's water shader. Each wave nudged the coordinates used to sample the next one, pulling the smaller ripples around the larger swells. The second, inspired by [Directed Ocean](https://github.com/directed-games/directed-ocean), used an inverse fast Fourier transform (FFT) to turn a spectrum of travelling waves into a grid of heights.

We gave them the same camera and sky. These were the results from one comparison on an RTX 5090 at 3840 × 2160.

| Study | Median frame | With heavier clouds | HTML at Brotli quality 11 |
| --- | ---: | ---: | ---: |
| Procedural wave drag | 12.1 ms | 14.1 ms | 4,675 bytes |
| Two-scale FFT | 9.4 ms | 10.9 ms | 5,220 bytes |

These were interactive studies, with controls and no music. The timings included a one-pixel readback to wait for the GPU. The useful result was that the more expensive option in bytes saved about three milliseconds a frame. Once the GPU had built the wave grid, we could keep looking up the surface cheaply. That became important underwater.

There was one catch. *Crosswind* still had better fine detail.

The fix was a third patch of ocean. The first two patches repeat every 64 and 6.4 metres. The new one repeats every 64 centimetres. It only changes the surface normal, the direction each tiny facet faces. That's enough to break up a broad streak of reflected sky into hundreds of little glints.

The FFT already worked with complex numbers. By arranging the two smaller wave spectra carefully, we could recover one height field from the real part of the result and the other from the imaginary part. The third scale shared the existing transform. Even with a slider to compare the effect, it added just 177 compressed bytes to the study.

## When foam looked like snow

The storm study, *Gale*, produced great slabs of white on the crests. They looked like snow on a mountain range. We needed to see the water breaking up underneath them.

The shader now looks for high, sharply curved waves and checks which way they lean relative to the wind. Those crests deposit foam into a texture. On the next frame we sample the previous foam a little upstream, fade it and combine it with the fresh whitecaps. A broken pattern lets dark water show through. When a crest subsides, its trail hangs around just long enough to show where it was.

Even then, it was hard to tell how big the waves were. The solution was a single lighthouse. Watch how much of the island disappears behind a passing swell during the storm.

The lighthouse is a distant silhouette projected onto a vertical plane. Drawing it inside the same function that supplies the sky gives us the beacon in the reflections too. The first attempt at surf around the rocks used a sine wave. In a close-up you could trace a perfect glowing zigzag along the shore. Now patches of spray flare up independently and fade into the haze.

## Crossing the surface

![A wave passing across the camera during the dive](media/hero_49.png)

*0:49 — Air and water share the frame.*

Switching the whole image to an underwater shader when the camera went below sea level would have made the dive happen in a single frame. Instead, each viewing ray starts 16 centimetres in front of the camera. We compare that point with the moving wave height. A swell can cover one corner of the picture while the sky is still visible in another. This trick also explains the occasional thin seam when a crest passes very close to the lens.

Underwater, we turn the problem around and follow light from the sun. The GPU sends a 448 × 448 grid of rays through the moving surface. Each ray bends according to the slope it encounters. We record where it lands at six depths, 2.5 metres apart. Where many rays land together, their light adds up.

Those bright concentrations are the caustics. The seabed samples them at the depth of the rock. The water samples them at 32 points along the line of sight. That's why a bright shaft can lead your eye down to a moving patch of light on the bottom.

![Blue shafts of light falling across the rocky seabed](media/hero_60.png)

*1:00 — The same noise volume that shaped the clouds now shapes the rocks.*

Two things went wrong in the first dive. The tiny ripples that made the surface sparkle scattered the underwater rays into speckles. Filtering the slopes used for refraction brought back continuous lines of light. Then those beautiful bright lines on rippled sand made the ocean look about as deep as a swimming pool.

It was 4.2 metres deep.

The final dive takes the camera down almost eight metres. We carved a rough bottom above a 15-metre base using the noise texture already in memory for the clouds. The longer path through water takes much of the red out of the picture. The rocks catch the light unevenly, leaving dark gaps between them.

## Scoring the waterline

The first melody sounded slightly off. Claude Opus reviewed the synth code and pointed out two useful things to listen for. The lead kept the same rhythm through very different scenes, and the last note of each phrase fell over a chord change.

We rewrote the calls against pairs of chords. In the opening, the five notes are D–A–F–A–C. The C arrives after the harmony has moved on from D minor. In the storm, the first three attacks come in quick succession. Underwater, some calls have only three notes in six seconds. The treble rolls off as the lens goes under, and the chords open up as the thirds give way to ninths.

The [synth and camera](src/main.js) share a clock. At 80 beats per minute, four beats take three seconds. The lightning and low drum hits meet at 30, 39 and 45 seconds. The browser generates both stereo channels before playback, so a slow frame can't hold up the music.

## Letting the sea settle

The final cut gives the green water its own interval. As the camera comes up, the clouds thin and the swells build again. For each visible wave face, the [shader](src/scene.frag) starts just inside the water and takes up to eight steps towards the sun. That gives a rough estimate of how much water lies in the way. Red fades fastest. A thin, backlit crest glows emerald.

At 90 seconds the drums stop. At 96 seconds, where the old version ended, the score starts its last two phrases. Each now takes twelve seconds. The ocean has its own slowing clock. By the last frame, the waves and the beacon advance at one eighth of their earlier speed.

![The lighthouse and low sun reflected in a quiet copper sea](media/hero_112.png)

*1:52 — One second before the picture begins to fade.*

The 56-byte figure is the difference between two complete compressed files. A change to one part can affect how well another part packs. The final build with Zopfli alone came to 8,812 bytes. Running Roadroller's longer search first brought the double-clickable HTML down to **8,072 bytes**, leaving 120 bytes free.

The last note rises from E to F. By then the sun is almost touching the water, and there's just enough movement left to break its reflection.
