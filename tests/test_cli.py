"""Check request correlation, completed cleanup, and cancellation."""

import asyncio
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipapp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mux import Multiplexer


class MuxTest(unittest.IsolatedAsyncioTestCase):
    """Exercise the route through an installed demo and a cancelled call."""

    def test_installed_demo(self):
        """Match reversed replies and keep a late reply away from the next call."""
        with tempfile.TemporaryDirectory() as directory:
            app = Path(directory) / "mux"
            zipapp.create_archive(ROOT / "src", app, interpreter=sys.executable)
            result = subprocess.run([app, "demo"], cwd=directory, check=True,
                                    text=True, capture_output=True, timeout=8)
        self.assertEqual(json.loads(result.stdout), {"A": "bench A passed", "B": "bench B passed",
            "C": "bench C passed", "expired": "timeout", "late_accepted": False, "pending": 0})

    async def test_cancelled_call(self):
        """Release a cancelled correlation and reject a subsequent response to it."""
        mux = Multiplexer()
        sent = asyncio.Queue()
        call = asyncio.create_task(mux.call(sent.put_nowait, 1))
        key = await asyncio.wait_for(sent.get(), timeout=1)
        call.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await call
        self.assertEqual(mux.pending, {})
        self.assertFalse(mux.deliver(key, "cancelled"))
