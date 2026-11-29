"""
CLI tests and deterministic seeded dynamic fuzzing for ZTDS Python Reference Core.
Uses active Python assert checks to verify Invariants 1-3 and ReDoS bounds.
"""

import io
import json
import os
import random
import tempfile
import time
import unittest
from contextlib import redirect_stdout

from ztds import NativeZtdsEngine, __version__
from ztds.cli import main as cli_main


class TestZtdsCliAndFuzz(unittest.TestCase):
    def test_cli_version_and_conformance(self):
        out = io.StringIO()
        with redirect_stdout(out):
            with self.assertRaises(SystemExit) as cm:
                cli_main(["--version"])
        self.assertEqual(cm.exception.code, 0)
        self.assertIn(__version__, out.getvalue())

        out_san = io.StringIO()
        with redirect_stdout(out_san):
            rc_san = cli_main(["sanitize", "Contact alice@example.org immediately"])
        self.assertEqual(rc_san, 0)
        self.assertIn("[EMAIL_1]", out_san.getvalue())
        self.assertNotIn("alice@example.org", out_san.getvalue())

        out_conf = io.StringIO()
        with redirect_stdout(out_conf):
            rc_conf = cli_main(["conformance"])
        self.assertEqual(rc_conf, 0)
        self.assertIn("CONFORMANCE", out_conf.getvalue().upper())

    def test_cli_sanitize_and_audit_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            clean_file = os.path.join(tmpdir, "clean.py")
            with open(clean_file, "w", encoding="utf-8") as fh:
                fh.write("x = 42\n")

            out_clean = io.StringIO()
            with redirect_stdout(out_clean):
                rc_clean = cli_main(["audit", "--dir", tmpdir, "--json"])
            self.assertEqual(rc_clean, 0)
            payload = json.loads(out_clean.getvalue())
            self.assertTrue(payload["audit_passed"])
            self.assertEqual(payload["findings_count"], 0)

            leaked_file = os.path.join(tmpdir, "secrets.env")
            synthetic_key = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
            with open(leaked_file, "w", encoding="utf-8") as fh:
                fh.write(f"API_TOKEN={synthetic_key}\n")

            out_dirty = io.StringIO()
            with redirect_stdout(out_dirty):
                rc_dirty = cli_main(["audit", "--dir", tmpdir, "--json"])
            self.assertEqual(rc_dirty, 1)
            dirty_payload = json.loads(out_dirty.getvalue())
            self.assertFalse(dirty_payload["audit_passed"])
            self.assertGreaterEqual(dirty_payload["findings_count"], 1)

    def test_dynamic_fuzz_invariants_and_redos(self):
        rng = random.Random(0x5A7D5113)
        engine = NativeZtdsEngine()
        iterations = 520
        domains = ["example.org", "hospital.test", "clinic.example", "corp-mail.invalid"]
        noise_pool = [
            "Ticket #991042 processed.",
            "Unicode RTL שלום проверка [SAFE_TAG].",
            "Brackets [[[literal]]] ] [ untouched.",
            "Multi\nLine\tTab",
        ]

        start_all = time.perf_counter()
        for i in range(iterations):
            sess_id = f"fuzz-py-{i % 25}"
            engine.zeroize(sess_id)
            secrets = []
            parts = []
            for k in range(1 + (i % 4)):
                mode = (i + k) % 4
                if mode == 0:
                    local = "".join(rng.choices("abcdefghijklmnopqrstuvwxyz0123456789", k=8))
                    secret = f"u{i}{local}@{rng.choice(domains)}"
                elif mode == 1:
                    suffix = "".join(rng.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789", k=24))
                    secret = f"sk-proj-{suffix}"
                elif mode == 2:
                    secret = f"4{rng.randint(100,999)}-{rng.randint(1000,9999)}-{rng.randint(1000,9999)}-{rng.randint(1000,9999)}"
                else:
                    secret = f"10.{rng.randint(1,250)}.{rng.randint(1,250)}.{rng.randint(1,250)}"
                secrets.append(secret)
                parts.append(f"{rng.choice(noise_pool)} {secret}")

            cleartext = " | ".join(parts)
            sanitized, minted = engine.sanitize(cleartext, sess_id)
            assert isinstance(sanitized, str)
            assert len(minted) >= 1

            for secret in secrets:
                assert secret not in sanitized, f"Invariant 1 leak on iteration {i}"

            restored = engine.restore(sanitized, sess_id)
            assert restored == cleartext, f"Invariant 2 roundtrip mismatch on iteration {i}"

            engine.zeroize(sess_id)
            assert engine.restore(sanitized, sess_id) == sanitized, f"Invariant 3 zeroization failed on {i}"

        boundary_cases = [
            "",
            "   \n\t   ",
            "a" * 20000,
            "1" * 20000,
            "@" * 5000,
            "[]" * 4000,
        ]
        for sample in boundary_cases:
            t0 = time.perf_counter()
            sanitized, _ = engine.sanitize(sample, "fuzz-boundary")
            elapsed = time.perf_counter() - t0
            assert elapsed < 0.5, f"ReDoS / latency budget exceeded: {elapsed:.3f}s"
            assert engine.restore(sanitized, "fuzz-boundary") == sample
            engine.zeroize("fuzz-boundary")

        total_elapsed = time.perf_counter() - start_all
        assert total_elapsed < 10.0, f"Fuzz suite exceeded time budget: {total_elapsed:.2f}s"
