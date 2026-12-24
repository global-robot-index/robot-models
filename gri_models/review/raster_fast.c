/* Compiled twin of raster._samples: same sample positions, same rounding, nearest surface wins.
 * Built on first use by raster.py; without a compiler the numpy version is used. */
#include <math.h>
#include <stdint.h>

static inline void put(int64_t c, int64_t r, double z, int64_t t, int64_t W, int64_t H, double *zb, int64_t *tb) {
    if (c < 0 || c >= W || r < 0 || r >= H) return;
    int64_t i = r * W + c;
    if (tb[i] < 0 || z > zb[i]) { zb[i] = z; tb[i] = t; }
}

/* px, py, pz: n x 3 (pixel x, pixel y, depth, larger = nearer); zb: H*W; tb: H*W filled with -1 -> triangle number */
void gri_zbuffer(const double *px, const double *py, const double *pz, int64_t n, int64_t W, int64_t H,
                 double step, double big, double *zb, int64_t *tb) {
    for (int64_t t = 0; t < n; t++) {
        const double *x = px + 3 * t, *y = py + 3 * t, *z = pz + 3 * t;
        double x0 = fmin(x[0], fmin(x[1], x[2])), x1 = fmax(x[0], fmax(x[1], x[2]));
        double y0 = fmin(y[0], fmin(y[1], y[2])), y1 = fmax(y[0], fmax(y[1], y[2]));
        if (!(x1 >= 0 && x0 < W && y1 >= 0 && y0 < H)) continue;
        double e = fmax(hypot(x[1] - x[0], y[1] - y[0]), fmax(hypot(x[2] - x[1], y[2] - y[1]), hypot(x[0] - x[2], y[0] - y[2])));
        if (e <= big) {
            int k = (int)fmax(1.0, ceil(e / step));
            for (int i = 0; i <= k; i++)
                for (int j = 0; i + j <= k; j++) {
                    double a = (double)i / k, b = (double)j / k, g = 1 - a - b;
                    put((int64_t)rint(a * x[0] + b * x[1] + g * x[2]), (int64_t)rint(a * y[0] + b * y[1] + g * y[2]),
                        a * z[0] + b * z[1] + g * z[2], t, W, H, zb, tb);
                }
            continue;
        }
        double d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2]);
        if (fabs(d) < 1e-12) continue;
        int64_t c0 = (int64_t)fmax(floor(x0), 0), c1 = (int64_t)fmin(ceil(x1), W - 1);
        int64_t r0 = (int64_t)fmax(floor(y0), 0), r1 = (int64_t)fmin(ceil(y1), H - 1);
        for (int64_t r = r0; r <= r1; r++)
            for (int64_t c = c0; c <= c1; c++) {
                double a = ((y[1] - y[2]) * (c - x[2]) + (x[2] - x[1]) * (r - y[2])) / d;
                double b = ((y[2] - y[0]) * (c - x[2]) + (x[0] - x[2]) * (r - y[2])) / d;
                double g = 1 - a - b;
                if (a >= -1e-6 && b >= -1e-6 && g >= -1e-6) put(c, r, a * z[0] + b * z[1] + g * z[2], t, W, H, zb, tb);
            }
    }
}
