import os
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta

from waterlog import append_tick


class WaterLogTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder)
        self.path = os.path.join(self.folder, 'waterlog.txt')
        self.tick = datetime(2025, 4, 18, 9, 7, 1, 123)
        self.line = b'25-04-18 09:07:01.000123\n'

    def read(self, path):
        with open(path, 'rb') as log:
            return log.read()

    def test_creates_and_appends_to_the_active_log(self):
        append_tick(self.path, self.tick)
        append_tick(self.path, self.tick + timedelta(seconds=1))
        self.assertEqual(self.read(self.path), self.line + b'25-04-18 09:07:02.000123\n')
        self.assertEqual(os.listdir(self.folder), ['waterlog.txt'])

    def test_rotates_before_the_next_tick_would_exceed_one_mb(self):
        with open(self.path, 'wb') as log:
            log.write(self.line * 39999)
        append_tick(self.path, self.tick)
        self.assertEqual(os.path.getsize(self.path), 1000000)
        self.assertEqual(os.listdir(self.folder), ['waterlog.txt'])

        append_tick(self.path, self.tick + timedelta(seconds=1))
        archive = os.path.join(self.folder, 'waterlog-20250418-090702-000123.txt')
        self.assertEqual(self.read(archive), self.line * 40000)
        self.assertEqual(self.read(self.path), b'25-04-18 09:07:02.000123\n')

    def test_oversized_logs_do_not_overwrite_an_earlier_archive(self):
        for marker in (b'a', b'b'):
            with open(self.path, 'wb') as log:
                log.write(marker * 1000001)
            append_tick(self.path, self.tick)
        stem = os.path.join(self.folder, 'waterlog-20250418-090701-000123')
        self.assertEqual(self.read(stem + '.txt'), b'a' * 1000001)
        self.assertEqual(self.read(stem + '-1.txt'), b'b' * 1000001)
        self.assertEqual(self.read(self.path), self.line)
