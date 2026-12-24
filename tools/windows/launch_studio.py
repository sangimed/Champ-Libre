"""Windows executable entry point."""

import sys

from osmocam import main


if __name__ == "__main__":
    if len(sys.argv) == 1:
        sys.argv.extend(("--studio", "--studio-port", "0"))
    main()
