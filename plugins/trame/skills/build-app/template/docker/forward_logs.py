"""Print new lines of the session logs, each with its session id, so `docker logs` shows them.

wslink's launcher can only write a session's output to a file.
"""

import sys
import time
from pathlib import Path


def forward_new_lines(log_dir: Path, offsets: dict[Path, int]) -> None:
    """Print what was added since `offsets`, the bytes read per file, and update it.

    A line that is still being written waits for the next call.
    """
    for path in sorted(log_dir.glob('*.txt')):
        with path.open('rb') as file:
            file.seek(offsets.get(path, 0))
            for line in file:
                if not line.endswith(b'\n'):
                    break
                offsets[path] = offsets.get(path, 0) + len(line)
                print(f'[{path.stem}] {line.decode(errors="replace")}', end='')
    sys.stdout.flush()


if __name__ == '__main__':
    log_dir = Path(sys.argv[1])
    # After a restart of the container, the logs of earlier sessions are in its output already
    offsets = {path: path.stat().st_size for path in log_dir.glob('*.txt')}
    while True:
        forward_new_lines(log_dir=log_dir, offsets=offsets)
        time.sleep(1)
