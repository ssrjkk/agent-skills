"""Check that the intended stable Agent Skills version is unused on PyPI."""
from __future__ import annotations

import argparse
import re
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

PROJECT = "agent-skills-library"


def require_unused(version: str) -> None:
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("Expected a stable major.minor.patch package version")
    url = f"https://pypi.org/pypi/{PROJECT}/{version}/json"
    try:
        with urlopen(url, timeout=20) as response:  # noqa: S310 - fixed HTTPS registry URL
            status = response.status
    except HTTPError as error:
        if error.code == 404:
            return
        raise ValueError(f"PyPI version check rejected the request (HTTP {error.code})") from error
    except (URLError, TimeoutError) as error:
        raise ValueError("Could not establish whether the version is unused on PyPI") from error
    if status == 200:
        raise ValueError(f"{PROJECT} {version} already exists on PyPI; choose a new version")
    raise ValueError(f"Unexpected PyPI version check response (HTTP {status})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    args = parser.parse_args()
    try:
        require_unused(args.version)
    except ValueError as error:
        parser.exit(1, f"{error}\n")
    print(f"{PROJECT} {args.version}: not registered on PyPI")


if __name__ == "__main__":
    main()
