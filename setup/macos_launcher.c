/* SPDX-License-Identifier: MIT */
/* Start the bundled Python for this Mac's processor. No system Python is used. */
#include <limits.h>
#include <mach-o/dyld.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#if defined(__aarch64__)
#define RUNTIME "runtime-arm64"
#else
#define RUNTIME "runtime-x86_64"
#endif

int main(int argc, char **argv) {
    char raw[PATH_MAX], self[PATH_MAX], python[PATH_MAX], app[PATH_MAX];
    uint32_t size = sizeof(raw);
    if (_NSGetExecutablePath(raw, &size) || !realpath(raw, self)) return 1;
    for (int i = 0; i < 2; i++) { /* Contents/MacOS/name -> Contents */
        char *slash = strrchr(self, '/');
        if (!slash) return 1;
        *slash = 0;
    }
    if (snprintf(python, sizeof(python), "%s/Resources/%s/bin/python3.13", self, RUNTIME) >= (int)sizeof(python) ||
        snprintf(app, sizeof(app), "%s/Resources/app", self) >= (int)sizeof(app)) return 1;
    char *args[16] = {python, "-I", "-B", "-S", "-c",
        "import sys; sys.path.insert(0, sys.argv.pop(1)); import kh1_setup; kh1_setup.main()", app};
    int n = 7;
    for (int i = 1; i < argc && n < 15; i++) args[n++] = argv[i];
    args[n] = NULL;
    execv(python, args);
    perror("Final Mix Setup");
    return 1;
}
