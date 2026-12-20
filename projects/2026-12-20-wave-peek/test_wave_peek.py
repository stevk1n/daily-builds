import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import wave

from wave_peek import inspect


class WavePeekTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "test.wav"

    def write(self, samples=(), channels=1, width=2, rate=8000):
        with wave.open(str(self.path), "wb") as target:
            target.setparams((channels, width, rate, 0, "NONE", "not compressed"))
            data = struct.pack(f"<{len(samples)}h", *samples) if width == 2 else bytes(samples)
            target.writeframes(data)

    def cli(self, *args):
        return subprocess.run([sys.executable, str(Path(__file__).with_name("wave_peek.py")),
                               str(self.path), *args], capture_output=True, text=True)

    def test_half_amplitude(self):
        self.write((0, -16384, 100))
        self.assertAlmostEqual(inspect(self.path)["peak_dbfs"], -6.0206, places=4)

    def test_stereo_frames_and_rails(self):
        self.write((-32768, 32767, -32767, 0), channels=2)
        result = inspect(self.path)
        self.assertEqual(result["frames"], 2)
        self.assertEqual(result["duration_seconds"], 2 / 8000)
        self.assertEqual(result["full_scale_samples"], 2)
        self.assertEqual(result["peak_dbfs"], 0)

    def test_multiple_batches(self):
        self.write([0] * 8192 + [32767])
        self.assertEqual(inspect(self.path)["full_scale_samples"], 1)

    def test_silence(self):
        self.write((0, 0))
        result = self.cli("--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIsNone(json.loads(result.stdout)["peak_dbfs"])

    def test_empty(self):
        self.write()
        self.assertEqual(inspect(self.path)["duration_seconds"], 0)

    def test_invalid_width(self):
        self.write((0, 1), width=1)
        result = self.cli()
        self.assertEqual(result.returncode, 2)
        self.assertIn("16-bit PCM", result.stderr)

    def test_truncated_samples(self):
        self.write((1, 2))
        self.path.write_bytes(self.path.read_bytes()[:-1])
        with self.assertRaisesRegex(ValueError, "truncated"):
            inspect(self.path)

    def test_invalid_header(self):
        self.path.write_bytes(b"not WAV")
        self.assertEqual(self.cli().returncode, 2)


if __name__ == "__main__":
    unittest.main()
