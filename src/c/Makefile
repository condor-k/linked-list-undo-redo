# ------------------------------------------------------------------
# Makefile for the Undo/Redo C implementation
#
# Usage:
#   make            Build the demo binary
#   make clean      Remove build artefacts
#   make run        Build and run
# ------------------------------------------------------------------

CC      = cc
CFLAGS  = -Wall -Wextra -Wpedantic -std=c11 -O2
TARGET  = undo_redo_demo
SRCS    = undo_redo.c main.c
OBJS    = $(SRCS:.c=.o)

.PHONY: all clean run

all: $(TARGET)

$(TARGET): $(OBJS)
	$(CC) $(CFLAGS) -o $@ $(OBJS)

%.o: %.c undo_redo.h
	$(CC) $(CFLAGS) -c $< -o $@

run: $(TARGET)
	./$(TARGET)

clean:
	rm -f $(OBJS) $(TARGET)
