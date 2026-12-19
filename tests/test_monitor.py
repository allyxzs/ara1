import sys, types, unittest
from pathlib import Path
from collections import namedtuple
# Stub psutil so the module imports without the native dependency.
fake = types.ModuleType("psutil")
Net = namedtuple("Net", "bytes_recv bytes_sent")
fake.net_io_counters = lambda: Net(0, 0)
fake.cpu_percent = lambda interval=None, percpu=False: [0.0] if percpu else 0.0
sys.modules.setdefault("psutil", fake)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import monitor

class MonitorTest(unittest.TestCase):
    def test_gb_conversion(self):
        self.assertEqual(monitor.gb(1024 ** 3), 1.0)
        self.assertEqual(monitor.gb(0), 0.0)
        self.assertEqual(monitor.gb(512 * 1024 ** 2), 0.5)
    def test_mime_map_covers_web_assets(self):
        for ext in (".html", ".css", ".js", ".svg"):
            self.assertIn(ext, monitor.MIME)
    def test_root_points_to_web_dir(self):
        self.assertEqual(monitor.ROOT.name, "web")

if __name__ == "__main__": unittest.main()
