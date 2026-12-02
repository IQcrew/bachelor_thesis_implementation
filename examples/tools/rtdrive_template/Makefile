#@[ init
# Host build: drivers run against the register mock in mock/.
ifeq ($(origin CC),default)
CC      := gcc
endif
CFLAGS  := -std=c11 -O1 -g -Wall -Wextra -Iinclude -Imock -Itest/framework
LDLIBS  := -lm

LIB_SRC   := $(wildcard src/*/*.c) $(wildcard mock/*.c) test/framework/rtd_test.c
TEST_SRC  := $(wildcard test/*/test_*.c)
TEST_BINS := $(patsubst %.c,build/%.exe,$(notdir $(TEST_SRC)))
vpath test_%.c $(sort $(dir $(TEST_SRC)))

.PHONY: all test clean
all: $(TEST_BINS)

build:
	-@mkdir build

build/%.exe: %.c $(LIB_SRC) | build
	$(CC) $(CFLAGS) $< $(LIB_SRC) -o $@ $(LDLIBS)

test: $(TEST_BINS:.exe=.run)

build/%.run: build/%.exe
	$(CURDIR)/$<

clean:
	-@rm -rf build
#@]
