import pathlib
import subprocess
import sys
import tempfile
import unittest


class LegacyGeneratorTest(unittest.TestCase):
    def test_generates_wishbone_from_ini(self):
        script = pathlib.Path(__file__).resolve().parents[1] / "sw" / "wb_intercon_gen"
        with tempfile.TemporaryDirectory() as tmp:
            config = pathlib.Path(tmp) / "matrix.ini"
            config.write_text("[master cpu]\nslaves = ram\n"
                              "[slave ram]\noffset = 0x1000\nsize = 0x100\n")
            output = pathlib.Path(tmp) / "wb_matrix.v"
            result = subprocess.run([sys.executable, str(script), str(config), str(output)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            verilog = output.read_text()
            self.assertIn(".MATCH_ADDR ({32'h00001000})", verilog)
            self.assertIn(".MATCH_MASK ({32'hffffff00})", verilog)
            self.assertTrue(output.with_suffix(".vh").exists())
