/* memwall.c — per-access latency on this machine:
 *   chase: dependent random pointer chase (no MLP, prefetcher defeated)
 *   indep: same random order but 8 independent chains (MLP)
 *   seq:   sequential sum over the same array (prefetch friendly)
 * Each element is one 64-byte cache line. */
#define _GNU_SOURCE
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

typedef struct line { struct line *next; long pad[7]; } line_t;

static double now(void)
{
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

int main(void)
{
    size_t sizes_kb[] = { 16, 256, 768, 4096, 32768, 1048576 };
    printf("%10s %12s %12s %12s\n", "size", "chase ns", "indep8 ns", "seq ns");
    for (size_t s = 0; s < sizeof(sizes_kb) / sizeof(sizes_kb[0]); s++) {
        size_t n = sizes_kb[s] * 1024 / sizeof(line_t);
        line_t *a = aligned_alloc(64, n * sizeof(line_t));
        size_t *perm = malloc(n * sizeof(size_t));
        for (size_t i = 0; i < n; i++) perm[i] = i;
        srand(1);
        for (size_t i = n - 1; i > 0; i--) {
            size_t j = ((size_t) rand() * RAND_MAX + rand()) % (i + 1);
            size_t t = perm[i]; perm[i] = perm[j]; perm[j] = t;
        }
        for (size_t i = 0; i < n; i++) a[perm[i]].next = &a[perm[(i + 1) % n]];
        long steps = 50000000;

        line_t *p = &a[perm[0]];
        for (size_t i = 0; i < n; i++) p = p->next;           /* warm up */
        double t0 = now();
        for (long i = 0; i < steps; i++) p = p->next;
        double chase = (now() - t0) * 1e9 / steps;

        line_t *q[8];
        for (int k = 0; k < 8; k++) q[k] = &a[perm[(n / 8) * k]];
        t0 = now();
        for (long i = 0; i < steps / 8; i++)
            for (int k = 0; k < 8; k++) q[k] = q[k]->next;
        double indep = (now() - t0) * 1e9 / steps;

        volatile long sink = 0;
        long sum = 0;
        long reps = steps / (long) n + 1;
        t0 = now();
        for (long r = 0; r < reps; r++)
            for (size_t i = 0; i < n; i++) sum += a[i].pad[0];
        double seq = (now() - t0) * 1e9 / (reps * (double) n);
        sink = sum + (long) (uintptr_t) p + (long) (uintptr_t) q[3];
        (void) sink;

        printf("%8zuKB %12.2f %12.2f %12.2f\n", sizes_kb[s], chase, indep, seq);
        free(a); free(perm);
    }
    return 0;
}
