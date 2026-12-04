"""Scheduling-only checks: no model fits and no experiment data."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
import reschedule_known_truth as scheduler


class SchedulerTests(unittest.TestCase):
    def test_grid_and_admission(self):
        rows = scheduler.grid()
        self.assertEqual(len(rows), 60)
        self.assertEqual(len({x[0] for x in rows}), 60)
        self.assertEqual(scheduler.available({str(i):dict(workers=16) for i in range(8)}), 0)
        self.assertEqual(scheduler.available({str(i):dict(workers=16) for i in range(7)}), 2)
        self.assertEqual(scheduler.available({str(i):dict(workers=8) for i in range(15)}), 1)

    def test_completed_and_prefix(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            name = scheduler.grid()[0][0]
            out = root / name
            out.mkdir()
            summary = dict(root='R1',proposer='planted',run_id=0,rounds=6,returned=48)
            (out/'summary.json').write_text(json.dumps(summary))
            ledger = out/'ledger.jsonl'
            ledger.write_text(''.join(json.dumps(dict(type='proposal'))+'\n' for _ in range(48)) +
                              json.dumps(dict(type='summary',**summary))+'\n')
            self.assertTrue(scheduler.completed(root,name))
            item = scheduler.prefix(ledger)
            with ledger.open('a') as f:
                f.write('extra\n')
            scheduler.check_prefix(item)
            ledger.write_text('modified')
            with self.assertRaises(AssertionError):
                scheduler.check_prefix(item)
            with self.assertRaises((AssertionError, KeyError, json.JSONDecodeError)):
                scheduler.completed(root,name)

    def test_stopping_driver_does_not_stop_child(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            child = root/'child.py'
            child.write_text('import pathlib,time,os\np=pathlib.Path(%r)\np.write_text(str(os.getpid()))\n'
                             'while True:\n pathlib.Path(%r).write_text(str(time.monotonic()))\n time.sleep(.03)\n'
                             % (str(root/'pid'), str(root/'heartbeat')))
            driver = subprocess.Popen(['bash','-c','"$1" "$2" & wait','test',sys.executable,str(child)])
            identity = scheduler.proc(driver.pid)
            child_id = None
            try:
                for _ in range(100):
                    if (root/'heartbeat').exists():
                        break
                    time.sleep(.02)
                child_id = scheduler.proc(int((root/'pid').read_text()))
                scheduler.stop(identity)
                before = (root/'heartbeat').read_text()
                time.sleep(.12)
                self.assertNotEqual(before, (root/'heartbeat').read_text())
                self.assertNotIn(scheduler.same(child_id)['state'], ('T','t'))
                scheduler.send(identity, signal.SIGCONT)
                self.assertNotEqual(scheduler.same(identity)['state'], 'T')
                fake = dict(identity, start=identity['start']+1)
                with self.assertRaises(RuntimeError):
                    scheduler.same(fake)
            finally:
                if child_id:
                    scheduler.send(child_id, signal.SIGTERM)
                if driver.poll() is None:
                    scheduler.send(identity, signal.SIGCONT)
                driver.wait(timeout=5)


if __name__ == '__main__':
    unittest.main()
