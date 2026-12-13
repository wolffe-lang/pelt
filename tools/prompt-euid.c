/* Fixture only: report a fixed effective uid to pelt without changing its
 * real credentials, terminal, or filesystem permissions. */
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static uid_t fixture_euid(void) {
    const char *mode = getenv("PELT_TEST_EUID");
    return mode && strcmp(mode, "root") == 0 ? 0 : (uid_t)-1;
}

#ifdef __APPLE__
__attribute__((used, section("__DATA,__interpose")))
static const struct { uid_t (*replace)(void); uid_t (*original)(void); } binding = {
    fixture_euid, geteuid,
};
#else
uid_t geteuid(void) { return fixture_euid(); }
#endif
