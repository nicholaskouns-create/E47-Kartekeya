CC = gcc
CFLAGS = -Wall -Wextra -Werror -O3 -std=c99
all: aes_encryptor
aes_encryptor: aes.c
	$(CC) $(CFLAGS) -o $@ $<
test: aes_encryptor
	./aes_encryptor
clean:
	rm -f aes_encryptor
.PHONY: all test clean
