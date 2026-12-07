/* pmu_remap.c — LD_PRELOAD shim: swap the 3 raw PMU events that the formal
 * ejsvm binaries (out50) open for their whole/gc/mutator counters, so the same
 * unmodified binaries can measure other events.
 *
 * The VM opens, in this order (labels it prints in parentheses):
 *   slot0 0x1FF1 (L2_LINES_IN.ALL)  slot1 0x2224 (L2_RFO_MISS)  slot2 0x2124 (L2_DEMAND_RD_MISS)
 * EJS_PMU_REMAP="cfg0[:config1],cfg1[:config1],cfg2[:config1]" replaces them (hex).
 *
 * Build: gcc -O2 -shared -fPIC -o pmu_remap.so pmu_remap.c -ldl
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <linux/perf_event.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/syscall.h>

static const unsigned long long orig[3] = { 0x1FF1ULL, 0x2224ULL, 0x2124ULL };
static unsigned long long cfg[3], cfg1[3];
static int have[3], parsed;

static void parse(void)
{
    parsed = 1;
    const char *s = getenv("EJS_PMU_REMAP");
    if (s == NULL)
        return;
    char buf[512];
    strncpy(buf, s, sizeof(buf) - 1);
    buf[sizeof(buf) - 1] = '\0';
    char *save = NULL, *tok = strtok_r(buf, ",", &save);
    for (int i = 0; i < 3 && tok != NULL; i++, tok = strtok_r(NULL, ",", &save)) {
        char *colon = strchr(tok, ':');
        if (colon != NULL) {
            *colon = '\0';
            cfg1[i] = strtoull(colon + 1, NULL, 16);
        }
        cfg[i] = strtoull(tok, NULL, 16);
        have[i] = 1;
    }
}

long syscall(long n, ...)
{
    static long (*real)(long, ...) = NULL;
    if (real == NULL)
        real = (long (*)(long, ...)) dlsym(RTLD_NEXT, "syscall");

    va_list ap;
    va_start(ap, n);
    long a[6];
    for (int i = 0; i < 6; i++)
        a[i] = va_arg(ap, long);
    va_end(ap);

    if (n == __NR_perf_event_open) {
        struct perf_event_attr *attr = (struct perf_event_attr *) a[0];
        if (!parsed)
            parse();
        if (attr != NULL && attr->type == PERF_TYPE_RAW) {
            for (int i = 0; i < 3; i++) {
                if (attr->config == orig[i] && have[i]) {
                    attr->config = cfg[i];
                    attr->config1 = cfg1[i];
                    fprintf(stderr, "[pmu_remap] slot%d 0x%llx -> config=0x%llx config1=0x%llx\n",
                            i, orig[i], cfg[i], cfg1[i]);
                    break;
                }
            }
        }
    }
    return real(n, a[0], a[1], a[2], a[3], a[4], a[5]);
}
