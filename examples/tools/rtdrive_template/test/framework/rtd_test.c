//@[ init
#include "rtd_test.h"

#include <setjmp.h>
#include <stdio.h>
#include <string.h>
#ifdef _WIN32
#include <windows.h>
#else
#include <time.h>
#endif

static jmp_buf s_jump;
static const char *s_only;
static int s_run;
static int s_failed;

static double now_s(void)
{
#ifdef _WIN32
    LARGE_INTEGER f, c;
    QueryPerformanceFrequency(&f);
    QueryPerformanceCounter(&c);
    return (double)c.QuadPart / (double)f.QuadPart;
#else
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + (double)ts.tv_nsec * 1e-9;
#endif
}

void t_init(int argc, char **argv)
{
    s_only = (argc > 1) ? argv[1] : NULL;
    s_run = 0;
    s_failed = 0;
}

void t_fail(const char *file, int line, const char *what)
{
    printf("%s:%d: assertion failed: %s\n", file, line, what);
    longjmp(s_jump, 1);
}

void t_run(const char *name, void (*fn)(void))
{
    volatile double start;
    volatile int ok = 0;

    if (s_only != NULL && strcmp(s_only, name) != 0) {
        return;
    }
    printf("TSEL|start|%s\n", name);
    fflush(stdout);
    start = now_s();
    if (setjmp(s_jump) == 0) {
        fn();
        ok = 1;
    }
    printf("TSEL|end|%s|%s|%.7f\n", name, ok ? "passed" : "failed", now_s() - start);
    fflush(stdout);
    s_run++;
    if (!ok) {
        s_failed++;
    }
}

int t_end(void)
{
    printf("%d tests, %d failed\n", s_run, s_failed);
    return (s_failed != 0) ? 1 : 0;
}
//@]
