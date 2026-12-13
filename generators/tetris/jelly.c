// Soft-body "jelly" tetrominoes: position-based dynamics with per-body shape matching
// (rotation + some affine squash) and particle collisions between bodies.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>

#define MAXP 4096
#define MAXB 64

static int NB, NP;
static int bstart[MAXB], bcount[MAXB];
static float spawnT[MAXB], spawnX[MAXB], spawnY[MAXB], startX[MAXB], moveDur[MAXB];
static float t = 0, VDROP;
static float restx[MAXP], resty[MAXP];       // rest positions relative to body COM
static float x[MAXP], y[MAXP], px_[MAXP], py_[MAXP], vx[MAXP], vy[MAXP];
static int body[MAXP];
static int active[MAXB];
static float Aqq[MAXB][4];
static int landed[MAXB];

static float R, GRAV, WX0, WX1, FLOOR, STIFF, BETA, DAMP, FRIC;
static int FPS, FRAMES, SUB, ITER;

#define HG 32.0f
static int head[64 * 80], nextp[MAXP];

static void shape_match(int b) {
    int s = bstart[b], n = bcount[b];
    float cx = 0, cy = 0;
    for (int i = s; i < s + n; i++) { cx += px_[i]; cy += py_[i]; }
    cx /= n; cy /= n;
    float a00 = 0, a01 = 0, a10 = 0, a11 = 0;
    for (int i = s; i < s + n; i++) {
        float pxv = px_[i] - cx, pyv = py_[i] - cy;
        a00 += pxv * restx[i]; a01 += pxv * resty[i];
        a10 += pyv * restx[i]; a11 += pyv * resty[i];
    }
    float th = 0.0f;  // blocks stay upright like Tetris; only squash/stretch
    float c = cosf(th), sn = sinf(th);
    // affine A = Apq * Aqq^-1, normalised to unit determinant
    float *q = Aqq[b];
    float A00 = a00 * q[0] + a01 * q[2], A01 = a00 * q[1] + a01 * q[3];
    float A10 = a10 * q[0] + a11 * q[2], A11 = a10 * q[1] + a11 * q[3];
    float det = A00 * A11 - A01 * A10;
    if (det > 1e-6f) {
        float k = 1.0f / sqrtf(det);
        A00 *= k; A01 *= k; A10 *= k; A11 *= k;
    } else { A00 = c; A01 = -sn; A10 = sn; A11 = c; }
    float M00 = BETA * A00 + (1 - BETA) * c, M01 = BETA * A01 + (1 - BETA) * -sn;
    float M10 = BETA * A10 + (1 - BETA) * sn, M11 = BETA * A11 + (1 - BETA) * c;
    for (int i = s; i < s + n; i++) {
        float gx = cx + M00 * restx[i] + M01 * resty[i];
        float gy = cy + M10 * restx[i] + M11 * resty[i];
        px_[i] += STIFF * (gx - px_[i]);
        py_[i] += STIFF * (gy - py_[i]);
    }
    // while falling: steered like a Tetris piece; after landing: gentle pull to its column
    float xt = spawnX[b], k = 0.05f;
    if (!landed[b]) {
        float u = (t - spawnT[b]) / moveDur[b];
        if (u < 0) u = 0; if (u > 1) u = 1;
        u = 0.5f - 0.5f * cosf(3.14159265f * u);
        xt = startX[b] + (spawnX[b] - startX[b]) * u;
        k = 0.25f;
    }
    float sh = k * (xt - cx);
    for (int i = s; i < s + n; i++) px_[i] += sh;
}

int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "r");
    if (fscanf(f, "%f %f %f %f %f %f %f %f %f %d %d %d %d %f", &R, &GRAV, &WX0, &WX1, &FLOOR, &STIFF, &BETA, &DAMP, &FRIC,
               &FPS, &FRAMES, &SUB, &ITER, &VDROP) != 14) return 1;
    if (fscanf(f, "%d", &NB) != 1) return 1;
    NP = 0;
    for (int b = 0; b < NB; b++) {
        int n;
        if (fscanf(f, "%d %f %f %f %f %f", &n, &spawnT[b], &spawnX[b], &spawnY[b], &startX[b], &moveDur[b]) != 6) return 1;
        bstart[b] = NP; bcount[b] = n;
        float q00 = 0, q01 = 0, q11 = 0;
        for (int i = 0; i < n; i++) {
            if (fscanf(f, "%f %f", &restx[NP], &resty[NP]) != 2) return 1;
            body[NP] = b;
            x[NP] = startX[b] + restx[NP]; y[NP] = spawnY[b] + resty[NP];
            vx[NP] = 0; vy[NP] = VDROP;
            q00 += restx[NP] * restx[NP]; q01 += restx[NP] * resty[NP]; q11 += resty[NP] * resty[NP];
            NP++;
        }
        float d = q00 * q11 - q01 * q01;
        Aqq[b][0] = q11 / d; Aqq[b][1] = -q01 / d; Aqq[b][2] = -q01 / d; Aqq[b][3] = q00 / d;
    }
    fclose(f);
    FILE *out = fopen(argv[2], "wb");
    FILE *ev = fopen(argv[3], "w");
    float dt = 1.0f / (FPS * SUB);
    int GW = (int)(1080 / HG) + 2, GH = (int)(1920 / HG) + 2;
    for (int fr = 0; fr < FRAMES; fr++) {
        for (int sstep = 0; sstep < SUB; sstep++) {
            for (int b = 0; b < NB; b++) active[b] = (t >= spawnT[b]);
            for (int i = 0; i < NP; i++) {
                if (!active[body[i]]) { px_[i] = x[i]; py_[i] = y[i]; continue; }
                vy[i] += GRAV * dt;
                if (!landed[body[i]] && vy[i] > VDROP) vy[i] = VDROP;  // slow, steady Tetris descent
                px_[i] = x[i] + vx[i] * dt;
                py_[i] = y[i] + vy[i] * dt;
            }
            for (int it = 0; it < ITER; it++) {
                // particle collisions via hash grid
                for (int k = 0; k < GW * GH; k++) head[k] = -1;
                for (int i = 0; i < NP; i++) {
                    if (!active[body[i]]) continue;
                    int gx = (int)(px_[i] / HG), gy = (int)(py_[i] / HG);
                    if (gx < 0) gx = 0; if (gy < 0) gy = 0; if (gx >= GW) gx = GW - 1; if (gy >= GH) gy = GH - 1;
                    int k = gy * GW + gx; nextp[i] = head[k]; head[k] = i;
                }
                for (int i = 0; i < NP; i++) {
                    if (!active[body[i]]) continue;
                    int gx = (int)(px_[i] / HG), gy = (int)(py_[i] / HG);
                    for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++) {
                        int cx_ = gx + dx, cy_ = gy + dy;
                        if (cx_ < 0 || cy_ < 0 || cx_ >= GW || cy_ >= GH) continue;
                        for (int j = head[cy_ * GW + cx_]; j != -1; j = nextp[j]) {
                            if (j <= i || body[j] == body[i]) continue;
                            float ddx = px_[j] - px_[i], ddy = py_[j] - py_[i];
                            float d2 = ddx * ddx + ddy * ddy;
                            float mind = 2 * R;
                            if (d2 < mind * mind && d2 > 1e-8f) {
                                float d = sqrtf(d2), corr = 0.5f * (mind - d) / d;
                                px_[i] -= ddx * corr; py_[i] -= ddy * corr;
                                px_[j] += ddx * corr; py_[j] += ddy * corr;
                                if (!landed[body[i]] || !landed[body[j]]) {
                                    int bi = body[i], bj = body[j];
                                    if (!landed[bi] && t - spawnT[bi] >= moveDur[bi]) { landed[bi] = 1; fprintf(ev, "%d %f %f\n", bi, t, vy[i]); }
                                    if (!landed[bj] && t - spawnT[bj] >= moveDur[bj]) { landed[bj] = 1; fprintf(ev, "%d %f %f\n", bj, t, vy[j]); }
                                }
                            }
                        }
                    }
                }
                for (int i = 0; i < NP; i++) {
                    if (!active[body[i]]) continue;
                    if (px_[i] < WX0 + R) px_[i] = WX0 + R;
                    if (px_[i] > WX1 - R) px_[i] = WX1 - R;
                    if (py_[i] > FLOOR - R) {
                        py_[i] = FLOOR - R;
                        px_[i] -= (px_[i] - x[i]) * FRIC;
                        int b = body[i];
                        if (!landed[b]) { landed[b] = 1; fprintf(ev, "%d %f %f\n", b, t, vy[i]); }
                    }
                }
                for (int b = 0; b < NB; b++) if (active[b]) shape_match(b);
            }
            for (int i = 0; i < NP; i++) {
                if (!active[body[i]]) continue;
                vx[i] = (px_[i] - x[i]) / dt * DAMP;
                vy[i] = (py_[i] - y[i]) / dt * DAMP;
                x[i] = px_[i]; y[i] = py_[i];
            }
            t += dt;
        }
        for (int i = 0; i < NP; i++) { float xy[2] = {x[i], y[i]}; fwrite(xy, sizeof(float), 2, out); }
    }
    fclose(out); fclose(ev);
    return 0;
}
