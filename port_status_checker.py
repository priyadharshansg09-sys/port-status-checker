"""
Port Status Checker
-------------------
Checks whether a specific TCP port on a given host is open or closed
by attempting a connection.

Usage:
    python port_status_checker.py                     (interactive)
    python port_status_checker.py 80                  (checks localhost:80)
    python port_status_checker.py 443 example.com     (checks example.com:443)

Only test systems you own or have permission to test.
"""

import socket
import sys


def get_service_name(port: int) -> str:
    """Return the common service name for a port (e.g. 80 -> http)."""
    try:
        return socket.getservbyport(port, "tcp")
    except OSError:
        return "unknown"


def check_port(host: str, port: int, timeout: float = 2.0) -> str:
    """
    Try to connect to host:port and return one of:
    'open', 'closed', 'filtered' (no response / timed out), or 'error: ...'
    """
    try:
        # Resolve hostname first so DNS problems are reported clearly
        ip = socket.gethostbyname(host)
    except socket.gaierror:
        return "error: could not resolve host"

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        try:
            result = sock.connect_ex((ip, port))
        except socket.timeout:
            return "filtered"
        except OSError as exc:
            return f"error: {exc}"

    if result == 0:
        return "open"
    # Common "connection refused" codes on Windows (10061), Linux (111), macOS (61)
    if result in (111, 61, 10061):
        return "closed"
    # Timeouts / unreachable usually mean a firewall is dropping packets
    return "filtered"


def validate_port(value: str) -> int:
    """Convert input to a valid port number (0-65535) or raise ValueError."""
    port = int(value)
    if not 0 <= port <= 65535:
        raise ValueError("Port must be between 0 and 65535.")
    return port


def display_result(host: str, port: int, status: str) -> None:
    """Print the result in a readable format."""
    print("\n" + "=" * 40)
    print(f"Host    : {host}")
    print(f"Port    : {port} ({get_service_name(port)})")
    if status == "open":
        print("Status  : OPEN - a service is accepting connections.")
    elif status == "closed":
        print("Status  : CLOSED - the host refused the connection.")
    elif status == "filtered":
        print("Status  : FILTERED/NO RESPONSE - possibly blocked by a firewall.")
    else:
        print(f"Status  : {status}")
    print("=" * 40)


def main() -> None:
    # Command-line mode
    if len(sys.argv) >= 2:
        try:
            port = validate_port(sys.argv[1])
        except ValueError as exc:
            print(f"Invalid port: {exc}")
            sys.exit(1)
        host = sys.argv[2] if len(sys.argv) >= 3 else "127.0.0.1"
        display_result(host, port, check_port(host, port))
        return

    # Interactive mode
    print("=== Port Status Checker ===")
    print("(Type 'quit' to exit.)")
    while True:
        host = input("\nEnter host/IP [default: 127.0.0.1]: ").strip()
        if host.lower() == "quit":
            break
        host = host or "127.0.0.1"

        value = input("Enter port number (0-65535): ").strip()
        if value.lower() == "quit":
            break
        try:
            port = validate_port(value)
        except ValueError as exc:
            print(f"Invalid port: {exc}")
            continue

        print(f"Checking {host}:{port} ...")
        display_result(host, port, check_port(host, port))

    print("Goodbye!")


if __name__ == "__main__":
    main()
