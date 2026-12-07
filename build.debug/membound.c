/* membound.c — reference workloads for interpreting Top-Down stall ratios.
 *   ./membound chase <KB>    dependent random pointer chase (latency-bound)
 *   ./membound chase8 <KB>   8 independent chases (MLP)
 *   ./membound stream <KB>   sequential read+write a[i]=b[i]*s (bandwidth-bound)
 *   ./membound compute       register-only FP loop (compute-bound)
 * Each element of the chase is one 64-byte cache line. ~2-5 s per mode. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct line { struct line *next; long pad[7]; } line_t;

static line_t *build(size_t n, size_t **perm_out)
{
    line_t *a = aligned_alloc(64, n * sizeof(line_t));
    size_t *perm = malloc(n * sizeof(size_t));
    for (size_t i = 0; i < n; i++) perm[i] = i;
    srand(1);
    for (size_t i = n - 1; i > 0; i--) {
        size_t j = ((size_t) rand() * RAND_MAX + rand()) % (i + 1);
        size_t t = perm[i]; perm[i] = perm[j]; perm[j] = t;
    }
    for (size_t i = 0; i < n; i++) a[perm[i]].next = &a[perm[(i + 1) % n]];
    *perm_out = perm;
    return a;
}

int main(int argc, char **argv)
{
    const char *mode = argc > 1 ? argv[1] : "compute";
    size_t kb = argc > 2 ? strtoul(argv[2], NULL, 10) : 1048576;
    volatile uintptr_t sink;

    if (strcmp(mode, "chase") == 0 || strcmp(mode, "chase8") == 0) {
        size_t n = kb * 1024 / sizeof(line_t), *perm;
        line_t *a = build(n, &perm);
        long steps = 60000000;
        if (strcmp(mode, "chase") == 0) {
            line_t *p = &a[perm[0]];
            for (long i = 0; i < steps; i++) p = p->next;
            sink = (uintptr_t) p;
        } else {
            line_t *q[8];
            for (int k = 0; k < 8; k++) q[k] = &a[perm[(n / 8) * k]];
            for (long i = 0; i < steps; i++)
                for (int k = 0; k < 8; k++) q[k] = q[k]->next;
            sink = (uintptr_t) q[0] ^ (uintptr_t) q[7];
        }
    } else if (strcmp(mode, "stream") == 0) {
        size_t n = kb * 1024 / sizeof(double) / 2;
        double *a = malloc(n * sizeof(double)), *b = malloc(n * sizeof(double));
        for (size_t i = 0; i < n; i++) { a[i] = 0; b[i] = (double) i; }
        for (int r = 0; r < 20; r++)
            for (size_t i = 0; i < n; i++) a[i] = b[i] * 1.0001 + a[i];
        sink = (uintptr_t) a[n / 2];
    } else {
        double x = 1.0, y = 0.5, z = 0.25, w = 0.125;
        for (long i = 0; i < 1500000000L; i++) {
            x = x * 1.0000001 + 0.1; y = y * 0.9999999 + 0.2;
            z = z * 1.0000002 - 0.1; w = w * 0.9999998 + 0.3;
        }
        sink = (uintptr_t) (x + y + z + w);
    }
    (void) sink;
    return 0;
}
