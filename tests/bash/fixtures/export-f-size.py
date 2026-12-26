import sys
from pathlib import Path

sizes = {"fits": 96 * 1024, "too-big": 1152 * 1024}
size = sizes[sys.argv[1]]
Path("large-function.sh").write_bytes(
    b"demo() { : '" + b"x" * size + b"'; printf 'large-child\\n'; }\n"
)
