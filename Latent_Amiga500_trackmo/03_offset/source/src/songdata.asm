; The song's tables and event lists (song/pack.mjs) and the three sounds embedded in main (thud, clank, hiss),
; so the music can start on the first frame, before any file is loaded.
	xdef	song_blob
	xdef	emb_snd
	section	.rodata,data
	cnop	0,4
song_blob:
	incbin	"../data/song.bin"
	cnop	0,4
emb_snd:
	incbin	"../song/out/main_embedded.bin"
	cnop	0,4
