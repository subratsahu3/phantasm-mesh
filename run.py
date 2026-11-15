"""
Convenience entrypoint for launching PHANTASM Active Defense Mesh.
"""

import sys
from phantasm.cli import main

if __name__ == "__main__":
    if len(sys.argv) == 1:
        sys.argv.append("start")
    main()
