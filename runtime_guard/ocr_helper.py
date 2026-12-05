#!/usr/bin/env python3
"""Safely restore the owner execute bit of the SDK's known OCR helper.

Only applies to an existing, regular, user-owned ELF at /tmp/ttvocrsrv.
Uses an O_NOFOLLOW descriptor and fchmod to avoid following symlinks.
No sudo, ownership changes, global /tmp permission changes or SDK modifications.
"""
import os
import stat
import sys
from pathlib import Path

HELPER = Path('/tmp/ttvocrsrv')
MAX_SIZE = 64 * 1024 * 1024


def repair(path=HELPER):
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_CLOEXEC', 0)
    try:
        fd = os.open(path, flags)
    except FileNotFoundError:
        return 'not-present'
    except OSError as exc:
        raise RuntimeError(f'Could not safely inspect OCR helper: {exc}') from exc
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise RuntimeError('OCR helper is not a regular file')
        if info.st_uid != os.geteuid():
            raise RuntimeError('OCR helper belongs to a different user; refusing to modify it')
        if not 4 <= info.st_size <= MAX_SIZE:
            raise RuntimeError('OCR helper has an unexpected size')
        if os.read(fd, 4) != b'\x7fELF':
            raise RuntimeError('OCR helper is not a Linux ELF executable')
        if info.st_mode & stat.S_IXUSR:
            return 'already-executable'
        os.fchmod(fd, stat.S_IMODE(info.st_mode) | stat.S_IXUSR)
        return 'repaired'
    finally:
        os.close(fd)


if __name__ == '__main__':
    try:
        outcome = repair()
        if outcome == 'repaired':
            print('TRUVERION: Restored OCR helper owner-execute permission.', file=sys.stderr)
        elif outcome == 'not-present' and '--require-present' in sys.argv:
            print('TRUVERION: OCR helper does not exist yet; cannot repair.', file=sys.stderr)
            sys.exit(2)
    except Exception as exc:
        print(f'TRUVERION: OCR helper was not changed: {exc}', file=sys.stderr)
        sys.exit(1)
