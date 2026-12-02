#!/usr/bin/env python3
"""Slash Navigator 2.0.3 — read-only directory navigation in a terminal."""
from __future__ import annotations

import argparse
import os
import sys
import unicodedata
import stat
import threading
import time
from contextlib import ExitStack
from functools import wraps
from dataclasses import dataclass
from pathlib import Path

VERSION = '2.0.3'


def identity(st):
    return (st.st_dev, st.st_ino)


def stamp(st):
    return (*identity(st), st.st_ctime_ns)


HAS_DESCRIPTOR_SUPPORT = (os.name == 'posix' and hasattr(os, 'O_DIRECTORY') and
    hasattr(os, 'O_CLOEXEC') and os.open in os.supports_dir_fd and
    os.stat in os.supports_dir_fd and os.scandir in os.supports_fd)


def open_directory(path, *, dir_fd=None):
    return os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC, dir_fd=dir_fd)


@dataclass(frozen=True)
class Listing:
    names: tuple[str, ...] = ()
    error: str = ''
    skipped: int = 0
    base_identity: tuple = ()
    base_stamp: tuple = ()
    identities: tuple = ()


def scan(base: Path | int) -> Listing:
    """Observe names and identity; borrowed descriptors are not closed."""
    names, stamps = [], []
    skipped = 0
    try:
        with ExitStack() as stack:
            if isinstance(base, int):
                handle = base
            elif HAS_DESCRIPTOR_SUPPORT:
                handle = open_directory(base)
                stack.callback(os.close, handle)
            else:
                handle = base
            get_stat = lambda: os.fstat(handle) if isinstance(handle, int) else os.stat(handle)
            initial = get_stat()
            with os.scandir(handle) as entries:
                for entry in entries:
                    try:
                        observed = entry.stat(follow_symlinks=True)
                        if stat.S_ISDIR(observed.st_mode):
                            names.append(entry.name)
                            stamps.append((entry.name, stamp(observed)))
                    except OSError:
                        skipped += 1
            final = get_stat()
            if stamp(initial) != stamp(final):
                return Listing(error='SENTINEL_STALE: enumeration changed')
            return Listing(tuple(sorted(names, key=lambda n: (n.casefold(), n))),
                           skipped=skipped, base_identity=identity(final),
                           base_stamp=stamp(final), identities=tuple(stamps))
    except OSError as exc:
        return Listing(error=str(exc))


class InterlockError(Exception):
    def __init__(self, sentinel, message):
        self.sentinel = sentinel
        super().__init__(message)


def serialized(fn):
    @wraps(fn)
    def wrapped(self, *args, **kwargs):
        with self._lock:
            return fn(self, *args, **kwargs)
    return wrapped


def ancestor(path: Path, steps: int) -> Path:
    for _ in range(steps):
        parent = path.parent
        if parent == path:
            break
        path = parent
    return path


class Navigator:
    """Independent state machine. Never changes process cwd or writes files."""
    def __init__(self, start: Path, *, checkpoint=None, timeout=5.0):
        self._lock = threading.RLock()
        self._committing = False
        self.generation = 0
        self.sentinel = 'SENTINEL_READY'
        self.needs_refresh = False
        self.checkpoint = checkpoint
        if not 0 < timeout <= 3600:
            raise ValueError('invalid interlock timeout')
        self.timeout = timeout
        self.cwd = start.resolve(strict=True)
        if not self.cwd.is_dir():
            raise NotADirectoryError(str(start))
        self.current_identity = identity(self.cwd.stat())
        self.command = ''
        self.index = 0
        self.status = 'Ready'
        self.cache: dict[Path, Listing] = {}
        self.cycle: tuple[str, ...] = ()
        self.cycle_index = 0
        self.cycle_prefix = ''
        self.refresh()

    @serialized
    def parse(self):
        if self.command.startswith('/'):
            n = len(self.command) - len(self.command.lstrip('/'))
            return '/', self.command[:n], ancestor(self.cwd, n), self.command[n:]
        if self.command.startswith('\\'):
            return '\\', '\\', self.cwd, self.command[1:]
        return '', '', self.cwd, ''

    @serialized
    def listing(self, base):
        if base not in self.cache:
            self.cache[base] = scan(base)
        return self.cache[base]

    @serialized
    def refresh(self):
        self.generation += 1
        self.cache.clear()
        self.needs_refresh = False
        self.sentinel = 'SENTINEL_READY'
        self.reset_cycle()
        self.index = 0
        self.listing(self.cwd)
        self.listing(self.cwd.parent)
        self.status = 'Refreshed'
        current = self.listing(self.cwd)
        if current.error or current.base_identity != self.current_identity:
            self.needs_refresh = True
            self.sentinel = 'SENTINEL_STALE'
            self.status = current.error or 'Current directory identity changed; restart required'

    @serialized
    def reset_cycle(self):
        self.cycle = ()
        self.cycle_index = 0
        self.cycle_prefix = ''

    @serialized
    def matches(self):
        mode, _, base, query = self.parse()
        if not mode:
            return ()
        names = self.listing(base).names
        folded = query.casefold()
        return tuple(sorted((n for n in names if n.casefold().startswith(folded)),
                            key=lambda n: (n != query, n.casefold() != folded, n.casefold(), n)))

    @serialized
    def selected(self):
        names = self.matches()
        return names[min(self.index, len(names)-1)] if names else ''

    @serialized
    def edit(self, command):
        self.generation += 1
        self.command = command
        self.index = 0
        self.reset_cycle()
        self.status = ''

    @serialized
    def append(self, char):
        # Slash is a level operator only in the initial upward prefix.
        if not self.command and char not in ('/', '\\'):
            self.status = 'Start with / or \\'
            return
        if char == '/' and self.command and self.command.strip('/'):
            self.status = 'Complete one directory at a time'
            return
        if char == '\\' and self.command:
            self.status = 'Complete one directory at a time'
            return
        if char.isprintable():
            self.edit(self.command + char)

    @serialized
    def move(self, delta):
        names = self.matches()
        if names:
            self.generation += 1
            self.index = (self.index + delta) % len(names)
            self.reset_cycle()

    @serialized
    def complete(self, direction=1):
        mode, prefix, _, _ = self.parse()
        if not mode:
            return
        if not self.cycle:
            self.cycle = self.matches()
            if not self.cycle:
                self.status = 'No matching directories'
                return
            self.cycle_prefix = prefix
            self.cycle_index = self.index if direction > 0 else (self.index - 1) % len(self.cycle)
        else:
            self.cycle_index = (self.cycle_index + direction) % len(self.cycle)
        self.generation += 1
        self.command = self.cycle_prefix + self.cycle[self.cycle_index]
        self.index = 0
        self.status = 'Completed; Enter to navigate'

    @serialized
    def ghost(self):
        mode, _, _, query = self.parse()
        name = self.selected()
        # A bare upward operator commits the ancestor, not a displayed sibling.
        if mode == '/' and not query:
            return ''
        # Only show a suffix when the typed portion aligns with the actual name.
        return name[len(query):] if name[:len(query)].casefold() == query.casefold() else ''

    def _check(self, stage, generation, deadline):
        if self.checkpoint is not None:
            self.checkpoint(stage)
        if self.generation != generation:
            raise InterlockError('SENTINEL_GENERATION_MISMATCH', 'Navigation intent changed')
        if time.monotonic() >= deadline:
            raise InterlockError('SENTINEL_TIMEOUT', 'Navigation deadline expired')

    def _require(self, condition, message):
        if not condition:
            raise InterlockError('SENTINEL_IDENTITY_MISMATCH', message)

    def commit(self):
        if not self._lock.acquire(blocking=False):
            return False
        try:
            if self._committing:
                return False
            self._committing = True
            try:
                return self._commit()
            finally:
                self._committing = False
        finally:
            self._lock.release()

    def _commit(self):
        mode, _, base, query = self.parse()
        if not mode:
            return False
        if self.needs_refresh:
            self.status = 'SENTINEL_STALE: refresh required before retry'
            return False
        if not HAS_DESCRIPTOR_SUPPORT:
            self.sentinel = 'SENTINEL_UNSUPPORTED'
            self.status = 'Descriptor-bound navigation unsupported on this platform'
            return False
        observed = self.listing(base)
        bare = mode == '/' and not query
        chosen = '' if bare else self.selected()
        if not bare and not chosen:
            self.status = observed.error or 'No matching directories'
            return False
        generation = self.generation
        deadline = time.monotonic() + self.timeout
        original = self.cwd
        target = base if bare else base / chosen
        expected = observed.base_stamp if bare else dict(observed.identities).get(chosen, ())
        self.sentinel = 'SENTINEL_PENDING'
        committed = False
        try:
            if observed.error:
                raise InterlockError('SENTINEL_STALE', observed.error)
            self._require(bool(expected), 'Missing observed target identity')
            self._check('selected', generation, deadline)
            with ExitStack() as handles:
                def acquire(path, *, dir_fd=None):
                    fd = open_directory(path, dir_fd=dir_fd)
                    handles.callback(os.close, fd)
                    return fd
                current_fd = acquire(original)
                self._require(identity(os.fstat(current_fd)) == self.current_identity,
                              'Current directory replaced')
                base_fd = acquire(base)
                self._require(identity(os.fstat(base_fd)) == observed.base_identity,
                              'Search base replaced')
                self._check('base_acquired', generation, deadline)
                target_fd = base_fd if bare else acquire(chosen, dir_fd=base_fd)
                self._require(stamp(os.fstat(target_fd)) == expected, 'Selected directory changed')
                self._check('target_acquired', generation, deadline)
                listing = scan(target_fd)
                if listing.error:
                    raise InterlockError('SENTINEL_STALE', listing.error)
                self._require(listing.base_stamp == expected, 'Target changed during enumeration')
                self._check('target_scanned', generation, deadline)
                resolved = target.resolve(strict=True)
                parent_listing = scan(resolved.parent)
                self._check('before_validate', generation, deadline)
                self._require(identity(os.stat(original)) == self.current_identity,
                              'Current name binding changed')
                self._require(identity(os.stat(base)) == observed.base_identity,
                              'Search base name binding changed')
                self._require(stamp(os.stat(base) if bare else os.stat(chosen, dir_fd=base_fd)) == expected,
                              'Selected name binding changed')
                self._require(stamp(os.stat(resolved)) == expected, 'Resolved name binding changed')
                self._require(stamp(os.fstat(target_fd)) == expected, 'Acquired directory changed')
                if self.generation != generation:
                    raise InterlockError('SENTINEL_GENERATION_MISMATCH', 'Navigation intent changed')
                if time.monotonic() >= deadline:
                    raise InterlockError('SENTINEL_TIMEOUT', 'Navigation deadline expired')
                self.cwd = resolved
                self.current_identity = expected[:2]
                self.command = ''
                self.index = 0
                self.reset_cycle()
                self.cache = {resolved.parent: parent_listing, resolved: listing}
                self.generation += 1
                self.sentinel = 'SENTINEL_COMMITTED'
                self.status = f'Entered {resolved}'
                committed = True
                return True
        except (OSError, RuntimeError, ValueError, InterlockError) as exc:
            self.needs_refresh = True
            if committed:
                self.sentinel = 'SENTINEL_CLEANUP_FAILED'
                self.status = f'Committed; descriptor cleanup error: {exc}'
                return True
            self.sentinel = exc.sentinel if isinstance(exc, InterlockError) else 'SENTINEL_UNRESOLVED'
            self.status = str(exc)
            return False

    @serialized
    def export_path(self):
        """Reject an observed stale current binding before advisory path output."""
        if identity(self.cwd.stat()) != self.current_identity:
            raise InterlockError('SENTINEL_IDENTITY_MISMATCH', 'Current directory replaced before exit')
        return self.cwd

    @serialized
    def panes(self):
        mode, _, base, _ = self.parse()
        upper_base = base if mode == '/' else self.cwd.parent
        upper = self.listing(upper_base)
        lower = self.listing(self.cwd)
        return upper_base, upper, lower, self.matches()


def visible(value):
    # Filenames may contain escape sequences or line breaks on POSIX.
    return ''.join('\\\\' if c == '\\' else c if c.isprintable() else repr(c)[1:-1] for c in str(value))


def cells(c):
    if unicodedata.combining(c):
        return 0
    return 2 if unicodedata.east_asian_width(c) in ('W', 'F') else 1


def clip(value, width):
    out = ''
    for c in value:
        n = cells(c)
        if n > width:
            break
        out += c
        width -= n
    return out


def tail_clip(value, width):
    """Keep the visible suffix in one backward pass; no repeated slicing."""
    if width < 0:
        return ''
    start = len(value)
    for c in reversed(value):
        n = cells(c)
        if n > width:
            break
        width -= n
        start -= 1
    return value[start:]


def window_slice(names, index, capacity):
    if capacity <= 0:
        return 0, ()
    offset = max(0, min(index - capacity // 2, len(names) - capacity))
    return offset, names[offset:offset + capacity]


def terminal(screen, nav, curses):
    screen.keypad(True)
    try:
        curses.curs_set(1)
    except curses.error:
        pass

    def put(y, x, value, attr=0, *, encoded=False):
        h, w = screen.getmaxyx()
        if not (0 <= y < h and 0 <= x < w):
            return
        width = w - x - (1 if y == h - 1 else 0)
        if width <= 0:
            return
        try:
            screen.addstr(y, x, clip(value if encoded else visible(value), width), attr)
        except curses.error:
            pass

    def pane(names, start, stop, active, listing):
        capacity = max(0, stop - start)
        if not capacity:
            return
        index = nav.index if active else 0
        # Reserve a line for overflow information.
        count = capacity - 1 if len(names) > capacity and capacity > 1 else capacity
        offset, shown = window_slice(names, index, count)
        if not shown:
            put(start, 0, listing.error or '(no directories)', curses.A_DIM)
        for i, name in enumerate(shown):
            selected = active and offset + i == index
            put(start + i, 0, ('> ' if selected else '  ') + name,
                curses.A_REVERSE if selected else 0)
        if len(names) > count and count < capacity:
            put(stop - 1, 0, f'[{offset + 1}–{offset + len(shown)} of {len(names)}]', curses.A_DIM)

    while True:
        screen.erase()
        h, w = screen.getmaxyx()
        mid = h // 2
        mode, _, _, _ = nav.parse()
        base, upper, lower, matches = nav.panes()
        if h < 8 or w < 12:
            put(0, 0, 'Resize terminal; Esc quits')
        else:
            put(0, 0, f'/  {base}', curses.A_BOLD)
            pane(matches if mode == '/' else upper.names, 1, mid, mode == '/', upper)
            prefix = nav.parse()[1]
            cmd = prefix + visible(nav.command[len(prefix):])
            prompt = '> '
            available = max(1, w - 3)
            # Keep the insertion point visible even on long names.
            cmd = tail_clip(cmd, available)
            put(mid, 0, prompt + cmd, curses.A_BOLD, encoded=True)
            cursor = min(w-1, 2 + sum(map(cells, cmd)))
            put(mid, cursor, nav.ghost(), curses.A_DIM)
            put(mid + 1, 0, '\\  ' + visible(nav.cwd), curses.A_BOLD, encoded=True)
            pane(matches if mode == '\\' else lower.names, mid + 2, h - 2, mode == '\\', lower)
            active_listing = nav.listing(nav.parse()[2]) if mode else None
            notice = active_listing.error if active_listing else ''
            if not notice and active_listing and active_listing.skipped:
                notice = f'{active_listing.skipped} unreadable entries skipped'
            status = nav.status
            if nav.needs_refresh or nav.sentinel == 'SENTINEL_UNSUPPORTED':
                status = f'{nav.sentinel}: {status}'
            put(h-2, 0, notice or status, curses.A_DIM)
            put(h-1, 0, 'Tab complete | Enter open | arrows select | F5 refresh | Esc clear/exit', curses.A_DIM)
            try:
                screen.move(mid, cursor)
            except curses.error:
                pass
        screen.refresh()
        key = screen.get_wch()
        if key == '\x1b':
            if nav.command:
                nav.edit('')
            else:
                return
        elif key == '\x03':
            return
        elif key in ('\r', '\n', curses.KEY_ENTER):
            nav.commit()
        elif key == '\t':
            nav.complete()
        elif key == curses.KEY_BTAB:
            nav.complete(-1)
        elif key == curses.KEY_UP:
            nav.move(-1)
        elif key == curses.KEY_DOWN:
            nav.move(1)
        elif key in ('\b', '\x7f', curses.KEY_BACKSPACE):
            nav.edit(nav.command[:-1])
        elif key == curses.KEY_F5:
            nav.refresh()
        elif isinstance(key, str):
            nav.append(key)


class SafeArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        super().error(visible(message))


def main():
    parser = SafeArgumentParser(prog=visible(Path(sys.argv[0]).name), description=__doc__)
    parser.add_argument('start', nargs='?', type=Path)
    parser.add_argument('--version', action='version', version=VERSION)
    args = parser.parse_args()
    try:
        nav = Navigator(args.start if args.start is not None else Path.cwd())
    except (OSError, RuntimeError, ValueError) as exc:
        parser.error(str(exc))
    try:
        import curses
    except ImportError:
        print('Install windows-curses: py -m pip install windows-curses', file=sys.stderr)
        return 1
    try:
        curses.wrapper(lambda screen: terminal(screen, nav, curses))
    except KeyboardInterrupt:
        return 130
    except curses.error as exc:
        print(f'Terminal initialization or input failed: {visible(exc)}', file=sys.stderr)
        return 1
    # Never emit raw control characters from a filesystem-controlled name.
    try:
        result = nav.export_path()
    except (OSError, InterlockError) as exc:
        print(f'Exit path unresolved: {visible(exc)}', file=sys.stderr)
        return 1
    print(visible(result))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
