"""Append water meter ticks without letting the current log grow indefinitely."""

import os

MAX_LOG_BYTES = 1000000


def append_tick(path, timestamp):
    line = (timestamp.strftime('%y-%m-%d %H:%M:%S.%f') + '\n').encode('ascii')
    if os.path.isfile(path) and os.path.getsize(path) + len(line) > MAX_LOG_BYTES:
        root, ext = os.path.splitext(path)
        stem = root + timestamp.strftime('-%Y%m%d-%H%M%S-%f')
        archive = stem + ext
        # A Pi without a real-time clock can see the same date after a reboot.
        suffix = 1
        while os.path.lexists(archive):
            archive = '%s-%d%s' % (stem, suffix, ext)
            suffix += 1
        os.rename(path, archive)

    with open(path, 'ab') as log:
        log.write(line)
