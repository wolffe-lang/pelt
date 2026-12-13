"""The prompt test fixture only overrides what geteuid reports to pelt."""
from pathlib import Path
import subprocess
import sys


def build_euid_fixture(directory):
    library = Path(directory).resolve() / 'prompt-euid.so'
    source = Path(__file__).with_name('prompt-euid.c')
    flags = ['-dynamiclib'] if sys.platform == 'darwin' else ['-shared', '-fPIC']
    subprocess.run(['cc', *flags, '-Wall', '-Wextra', '-Werror', str(source),
                    '-o', str(library)], check=True)
    return library


def fixture_env(library, mode='unknown'):
    loader = 'DYLD_INSERT_LIBRARIES' if sys.platform == 'darwin' else 'LD_PRELOAD'
    return {loader: str(library), 'PELT_TEST_EUID': mode, 'SHELL': '/bin/sh'}
