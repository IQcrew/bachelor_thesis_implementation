/* Forced into cJSON test files (gcc -include): per-test outcome and duration.
 * Replaces Unity's RUN_TEST, which every Unity version only defines if absent. */
#ifndef UNITY_TSEL_H
#define UNITY_TSEL_H

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
/* declared here: <windows.h> would clash with names used by the tests */
__declspec(dllimport) int __stdcall QueryPerformanceCounter(void *);
__declspec(dllimport) int __stdcall QueryPerformanceFrequency(void *);
#include "unity.h"
#include "unity_internals.h"

static double tsel_now(void)
{
    long long f, c;
    QueryPerformanceFrequency(&f);
    QueryPerformanceCounter(&c);
    return (double)c / (double)f;
}

static int tsel_skipped(const char *name)
{
    const char *list = getenv("TSEL_SKIP");
    size_t len = strlen(name);

    while (list != NULL && *list != '\0') {
        const char *end = strchr(list, ',');
        size_t n = end ? (size_t)(end - list) : strlen(list);
        if (n == len && strncmp(list, name, n) == 0) {
            return 1;
        }
        list = end ? end + 1 : NULL;
    }
    return 0;
}

#undef RUN_TEST
#define RUN_TEST(func, ...)                                                    \
    do {                                                                       \
        if (!tsel_skipped(#func)) {                                            \
            unsigned long failures_ = (unsigned long)Unity.TestFailures;       \
            double start_;                                                     \
            printf("\nTSEL|start|%s\n", #func);                                \
            fflush(stdout);                                                    \
            start_ = tsel_now();                                               \
            UnityDefaultTestRun(func, #func, __LINE__);                        \
            printf("\nTSEL|end|%s|%s|%.7f\n", #func,                           \
                   (unsigned long)Unity.TestFailures == failures_              \
                       ? "passed" : "failed",                                  \
                   tsel_now() - start_);                                       \
            fflush(stdout);                                                    \
        }                                                                      \
    } while (0)

#endif
