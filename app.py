"""
Smart Virtual Queue Management System.
Main entry point.
Pure Python Web Application (No Flask, No JavaScript, No External Database).
"""

import sys
from server import run_server, PORT

if __name__ == "__main__":
    port = PORT
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        port = int(sys.argv[1])
    run_server(port)
