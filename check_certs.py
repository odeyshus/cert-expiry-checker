"""Report how many days are left on each website's security certificate."""

import argparse
import socket
import ssl
import sys
import time
from pathlib import Path

SITES_FILE = Path(__file__).with_name("sites.txt")


def days_left(host):
    """Connect to host over HTTPS and return the whole days left on its certificate."""
    # The default context refuses expired, untrusted and wrong-name certificates.
    context = ssl.create_default_context()
    with socket.create_connection((host, 443), timeout=10) as connection:
        with context.wrap_socket(connection, server_hostname=host) as secure:
            certificate = secure.getpeercert()
    expires = ssl.cert_time_to_seconds(certificate["notAfter"])
    return int((expires - time.time()) // 86400)


def check(host, warn_days):
    """Return (status, detail) for one site. Status is OK, SOON or FAILED."""
    try:
        days = days_left(host)
    except ssl.SSLCertVerificationError as error:
        return "FAILED", f"bad certificate: {error.verify_message}"
    except socket.gaierror:
        return "FAILED", "could not connect: site name not found"
    except (OSError, UnicodeError) as error:
        return "FAILED", f"could not connect: {error}"
    return ("SOON" if days <= warn_days else "OK"), f"{days} days left"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=21,
                        help="warn when this many days or fewer are left (default: 21)")
    warn_days = parser.parse_args().days

    # utf-8-sig copes with the invisible marker some Windows editors add.
    sites = SITES_FILE.read_text(encoding="utf-8-sig").split()
    if not sites:
        sys.exit("sites.txt is empty, so nothing was checked")

    needs_attention = 0
    for site in sites:
        status, detail = check(site, warn_days)
        print(f"{status:<7} {site}: {detail}")
        if status != "OK":
            needs_attention += 1
    print(f"{needs_attention} of {len(sites)} sites need attention")
    return 1 if needs_attention else 0


if __name__ == "__main__":
    sys.exit(main())
