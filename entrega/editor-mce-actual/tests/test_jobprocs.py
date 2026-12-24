import os
import sys
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import jobprocs  # noqa: E402


class JobProcs(unittest.TestCase):
    def test_kill_real_process(self):
        p = jobprocs.start("j1", [sys.executable, "-c", "import time; time.sleep(60)"])
        self.assertIsNone(p.poll())
        self.assertEqual(jobprocs.kill_job("j1"), 1)
        for _ in range(50):
            if p.poll() is not None:
                break
            time.sleep(0.1)
        self.assertIsNotNone(p.poll())
        jobprocs.done("j1", p)

    def test_windows_uses_taskkill(self):
        fake = mock.Mock(pid=4242)
        fake.poll.return_value = None
        with jobprocs._LOCK:
            jobprocs._PROCS["j2"] = {fake}
        with mock.patch.object(jobprocs.os, "name", "nt"), mock.patch.object(jobprocs.subprocess, "run") as run:
            self.assertEqual(jobprocs.kill_job("j2"), 1)
        self.assertEqual(run.call_args[0][0], ["taskkill", "/T", "/F", "/PID", "4242"])

    def test_posix_uses_killpg(self):
        if not hasattr(os, "killpg"):
            self.skipTest("POSIX only")
        fake = mock.Mock(pid=4243)
        fake.poll.return_value = None
        with jobprocs._LOCK:
            jobprocs._PROCS["j3"] = {fake}
        with mock.patch.object(jobprocs.os, "name", "posix"), mock.patch.object(jobprocs.os, "getpgid", return_value=77), \
                mock.patch.object(jobprocs.os, "killpg") as kp:
            jobprocs.kill_job("j3")
        kp.assert_called_once()

    def test_failure_does_not_raise(self):
        fake = mock.Mock(pid=1)
        fake.poll.return_value = None
        with jobprocs._LOCK:
            jobprocs._PROCS["j4"] = {fake}
        with mock.patch.object(jobprocs, "_kill_tree", side_effect=OSError("x")):
            jobprocs.kill_job("j4")
        fake.kill.assert_called_once()


if __name__ == "__main__":
    unittest.main()
