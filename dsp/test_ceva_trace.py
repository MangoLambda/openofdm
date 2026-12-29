# SPDX-License-Identifier: MIT
import unittest
import ceva_asm as asm
from ceva_trace import iter_packets


class TraceTests(unittest.TestCase):
    def test_widths_and_bundle(self):
        a = asm.enc_vb_alu("vxor", 0, 1, 2)
        b = asm.enc_vlddw(0, 3)
        words = asm.bundle_vliw([a, b], 32) + asm.enc_halt()
        rows = list(iter_packets(words, 32))
        self.assertEqual([32, 40], [r["pc"] for r in rows])
        self.assertEqual(2, len(rows[0]["slots"]))
        self.assertEqual(words, sum((r["cells"] for r in rows), []))

    def test_incomplete(self):
        for words in ([0x3D01], [0xF800, 0], [0xBFFF], [0xFFFF, 0]):
            with self.subTest(words=words), self.assertRaises(ValueError):
                list(iter_packets(words))

    def test_extension(self):
        words = asm.enc_va_vmpyxp(0, 1, 2) + asm.enc_mov32_r(22, 3)
        self.assertEqual([1, 1], [len(r["slots"]) for r in iter_packets(words)])


if __name__ == "__main__":
    unittest.main()
