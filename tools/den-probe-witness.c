#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static int notes = -1;
static volatile sig_atomic_t stubborn;
static volatile sig_atomic_t stale;

static void term(int sig) {
    static const char entered[] = "TERM\n";
    static const char late[] = "?? late-from-old-directory\n";
    (void)sig;
    if (notes >= 0) (void)write(notes, entered, sizeof(entered) - 1);
    if (!stubborn) {
        if (stale) (void)write(STDOUT_FILENO, late, sizeof(late) - 1);
        _exit(0);
    }
}

int main(int argc, char **argv) {
    char mode[32] = {0};
    if (argc != 3 || strcmp(argv[1], "status") || strcmp(argv[2], "--porcelain")) return 64;
    FILE *mode_file = fopen("mode", "r");
    if (!mode_file) return 1;
    if (fscanf(mode_file, "%31s", mode) != 1) return 65;
    fclose(mode_file);
    stubborn = !strcmp(mode, "stubborn");
    stale = !strcmp(mode, "stale");
    notes = open("signals", O_WRONLY | O_APPEND | O_CREAT, 0600);
    if (notes < 0) return 66;
    struct sigaction sa = {0};
    sa.sa_handler = term;
    sa.sa_flags = SA_RESTART;
    if (sigemptyset(&sa.sa_mask) || sigaction(SIGTERM, &sa, NULL)) return 67;
    if (!strcmp(mode, "closed")) close(STDOUT_FILENO);
    if (!strcmp(mode, "locks")) {
        const char *value = getenv("GIT_OPTIONAL_LOCKS");
        FILE *optional = fopen("optional-locks", "w");
        if (!optional) return 72;
        fprintf(optional, "%s\n", value ? value : "unset");
        if (fclose(optional)) return 73;
    }
    FILE *starts = fopen("starts", "a");
    if (!starts) return 68;
    fprintf(starts, "%ld\n", (long)getpid());
    if (fclose(starts)) return 69;
    if (!strcmp(mode, "clean")) return 0;
    if (!strcmp(mode, "two")) {
        puts("?? one\n?? two");
        return 0;
    }
    int gate = open("release", O_RDONLY);
    if (gate < 0) return 70;
    char byte;
    ssize_t n;
    do n = read(gate, &byte, 1); while (n < 0 && errno == EINTR);
    close(gate);
    if (n != 1) return 71;
    if (strcmp(mode, "closed")) puts("?? one");
    return 0;
}
