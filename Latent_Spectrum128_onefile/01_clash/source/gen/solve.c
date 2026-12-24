// Fits pictures in black, red and cyan to two Spectrum screens with up to two switches per line.
//   solve <pictures> <solution> [naive <who gets shared cells: a byte per picture, 0 the one with more dots, 1 red, 2 cyan>]
// In:  192 x 256 bytes per picture, 0 black, 1 red, 2 cyan
// Out: per picture bitmap A, bitmap B (6144 each, line by line), attributes A, B (768 each), 192 x 3 bytes (first screen, first and second switch in
//      pairs of cells, 16 = none), then the picture as it will be seen (192 x 256)
// A cell has one of three pairs: black and red, black and cyan, red and cyan. 3 is white and 4 is blue: such a cell is black and white or black and blue.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8;
enum { KR, KC, RC };
enum { TOP = 8, END = 161 };                                    // the lines of the raster, as in pack.py
static u8 T[192][256], att[2][24][32], old[2][24][32], bits[2][192][32], obits[2][192][32], seg[192][3], oseg[192][3], seen[192][256];
static float cost[3][192][32];                                  // of one row of a cell under each pair of colours
static const float WRONG[3][3] = { { 0, 0, 1 }, { 0, 1, 0 }, { 1.3f, 0, 0 } };
static int naive; 

static float line(int y, u8 *best) {                            // the best switches of a line for the present attributes
    float p[2][17] = { { 0 } }; int r = y >> 3;
    for (int s = 0; s < 2; s++) for (int i = 0; i < 16; i++) p[s][i + 1] = p[s][i] + cost[att[s][r][i * 2] % 3][y][i * 2] + cost[att[s][r][i * 2 + 1] % 3][y][i * 2 + 1];
    if (y < TOP || y >= END) { if (best) best[0] = 0, best[1] = best[2] = 16; return p[0][16]; }    // outside of the raster: the first screen
    float m = 1e9f;
    for (int s = 0; s < 2; s++) for (int a = 1; a <= 16; a++) for (int b = a == 16 ? 16 : a + 2; b <= 16 || b == 17; b++) {
        int c = b > 16 ? 16 : b; if (b == 17 && a != 15) break;
        float v = p[s][a] + p[!s][c] - p[!s][a] + p[s][16] - p[s][c] + (a < 16) * .02f + (c < 16) * .02f;
        if (best) v += .03f * ((s != oseg[y][0]) + (a != oseg[y][1]) + (c != oseg[y][2]));
        if (v < m) { m = v; if (best) best[0] = s, best[1] = a, best[2] = c; }
        if (c == 16) break;
    }
    return m;
}
static float row(int r) { float v = 0; for (int y = r * 8; y < r * 8 + 8; y++) v += line(y, 0); return v; }

int main(int n, char **v) {
    FILE *f = fopen(v[1], "rb"), *o = fopen(v[2], "wb"); naive = n > 3; FILE *wf = naive ? fopen(v[4], "rb") : 0; int k = 0; long worst = 0, sum = 0;
    for (int s = 0; s < 2; s++) for (int r = 0; r < 24; r++) for (int c = 0; c < 32; c++) old[s][r][c] = s;
    for (int y = 0; y < 192; y++) oseg[y][1] = oseg[y][2] = 16;
    while (fread(T, 1, sizeof T, f) == sizeof T) {
        for (int a = 0; a < 3; a++) for (int y = 0; y < 192; y++) for (int c = 0; c < 32; c++) { float q = 0; for (int x = 0; x < 8; x++) q += (T[y][c * 8 + x] > 2 ? 0 : WRONG[a][T[y][c * 8 + x]]); cost[a][y][c] = q; }
        if (naive) {                                            // what happens without any care: one screen, one colour and black per cell
            for (int y = 0; y < 192; y++) seg[y][0] = 0, seg[y][1] = seg[y][2] = 16;
            int w = fgetc(wf);
            for (int r = 0; r < 24; r++) for (int c = 0; c < 32; c++) { int q[5] = { 0 }; for (int i = 0; i < 64; i++) q[T[r * 8 + i / 8][c * 8 + i % 8]]++; if (w > 0 && q[w] > 3) q[w] += 64; att[0][r][c] = q[3] ? 3 : q[4] ? 4 : q[2] > q[1] ? KC : q[1] ? KR : old[0][r][c]; att[1][r][c] = 1; }
        } else {
            for (int r = 0; r < 24; r++) for (int c = 0; c < 32; c++) {     // each row of the cell may choose: which two pairs are best?
                float m = 1e9f; for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++) {
                    float q = (a == KC || b == KR) * .6f + (a == RC) * .2f + (b == RC) * .2f + .15f * ((a != old[0][r][c]) + (b != old[1][r][c]));
                    for (int y = r * 8; y < r * 8 + 8; y++) q += cost[a][y][c] < cost[b][y][c] ? cost[a][y][c] : cost[b][y][c];
                    if (q < m) m = q, att[0][r][c] = a, att[1][r][c] = b;
                }
            }
            for (int r = 0; r < 24; r++) {                      // then improve cell by cell, and neighbouring pairs of cells together, with the real switches
                float now = row(r);
                for (int pass = 0, better = 1; pass < 6 && better && now > .5f; pass++) {
                    better = 0;
                    for (int w = 1; w <= 2; w++) for (int c = 0; c + w <= 32; c++) {
                        u8 h[2][2]; for (int i = 0; i < w; i++) h[0][i] = att[0][r][c + i], h[1][i] = att[1][r][c + i];
                        int bo = -1; for (int z = 0; z < (w == 1 ? 9 : 81); z++) {
                            int q = z; for (int i = 0; i < w; i++) att[0][r][c + i] = q % 3, q /= 3, att[1][r][c + i] = q % 3, q /= 3;
                            float t = row(r); if (t < now - .3f) now = t, bo = z;
                        }
                        if (bo >= 0) { better = 1; for (int i = 0; i < w; i++) att[0][r][c + i] = bo % 3, bo /= 3, att[1][r][c + i] = bo % 3, bo /= 3; }
                        else for (int i = 0; i < w; i++) att[0][r][c + i] = h[0][i], att[1][r][c + i] = h[1][i];
                    }
                }
            }
            for (int y = 0; y < 192; y++) line(y, seg[y]);
            for (int r = 22; r < 24; r++) for (int c = 0; c < 32; c++) for (int x = 0; x < 64; x++) if (T[r * 8 + x / 8][c * 8 + x % 8] == 3) att[0][r][c] = 3;

            // a cell that nobody sees keeps its attribute
            for (int s = 0; s < 2; s++) for (int r = 0; r < 24; r++) for (int c = 0; c < 32; c++) {
                int vis = 0; for (int y = r * 8; y < r * 8 + 8; y++) { int p = c / 2, on = seg[y][0] ^ (p >= seg[y][1] && p < seg[y][2]); vis |= on == s; }
                if (!vis) att[s][r][c] = old[s][r][c];
            }
        }
        long bad = 0;
        for (int y = 0; y < 192; y++) for (int c = 0; c < 32; c++) for (int s = 0; s < 2; s++) {
            int p = c / 2, on = seg[y][0] ^ (p >= seg[y][1] && p < seg[y][2]), a = att[s][y >> 3][c];
            if (on != s) { bits[s][y][c] = obits[s][y][c]; continue; }     // unseen: leave it as it was
            static const u8 C[5][2] = { { 0, 1 }, { 0, 2 }, { 1, 2 }, { 0, 3 }, { 0, 4 } }; int b = 0;
            for (int x = 0; x < 8; x++) {
                int t = T[y][c * 8 + x], i;
                if (naive) i = t != 0;                          // the figure is drawn, the cell decides the colour
                else if (C[a][0] == t) i = 0; else if (C[a][1] == t) i = 1;
                else if (a != RC) i = 0;                        // the other figure: black
                else { int l = 0; for (int d = 1; d < 8 && !l; d++) { if (c * 8 + x >= d) l = T[y][c * 8 + x - d]; if (!l && c * 8 + x + d < 256) l = T[y][c * 8 + x + d]; } i = l == 2; }
                b = b << 1 | i; seen[y][c * 8 + x] = C[a][i]; bad += C[a][i] != t;
            }
            bits[s][y][c] = b;
        }
        fwrite(bits, 1, sizeof bits, o); fwrite(att, 1, sizeof att, o); fwrite(seg, 1, sizeof seg, o); fwrite(seen, 1, sizeof seen, o);
        memcpy(old, att, sizeof old); memcpy(obits, bits, sizeof obits); memcpy(oseg, seg, sizeof oseg); if (bad > worst) worst = bad; sum += bad; k++;
        printf("%ld ", bad);
    }
    printf("\n%d pictures, wrong dots: %.1f on average, %ld at most\n", k, (double)sum / k, worst);
}
