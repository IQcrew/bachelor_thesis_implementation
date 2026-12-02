//@[ init
#ifndef RTD_TEST_H
#define RTD_TEST_H

/* Minimal test runner. Output lines starting with "TSEL|" are machine readable. */
void t_init(int argc, char **argv);
void t_run(const char *name, void (*fn)(void));
void t_fail(const char *file, int line, const char *what);
int  t_end(void);

#define T_RUN(fn) t_run(#fn, fn)
#define T_ASSERT(c) do { if (!(c)) t_fail(__FILE__, __LINE__, #c); } while (0)
#define T_EQ(expected, actual) T_ASSERT((long long)(expected) == (long long)(actual))
#define T_NEAR(expected, actual, tol) \
    do { long long d_ = (long long)(expected) - (long long)(actual); \
         if (d_ > (tol) || d_ < -(long long)(tol)) \
             t_fail(__FILE__, __LINE__, #actual " not near " #expected); } while (0)

#endif
//@]
