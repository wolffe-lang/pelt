/* Fixture only: report a fixed effective uid to pelt without changing its
 * real credentials, terminal, or filesystem permissions. */
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static uid_t mock_euid = (uid_t)-1;

__attribute__((constructor))
static void init_fixture(void) {
    const char *mode = getenv("PELT_TEST_EUID");
    if (mode && strcmp(mode, "root") == 0) mock_euid = 0;
    /* The loader has already installed this library. Do not export it
     * to programs the shell spawns, which may even use a different ABI. */
#ifdef __APPLE__
    (void)unsetenv("DYLD_INSERT_LIBRARIES");
#else
    (void)unsetenv("LD_PRELOAD");
#endif
    (void)unsetenv("PELT_TEST_EUID");
}

static uid_t fixture_euid(void) { return mock_euid; }

#ifdef __APPLE__
__attribute__((used, section("__DATA,__interpose")))
static const struct { uid_t (*replace)(void); uid_t (*original)(void); } binding = {
    fixture_euid, geteuid,
};
#else
uid_t geteuid(void) { return fixture_euid(); }
#endif
