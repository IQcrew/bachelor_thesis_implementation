"""llm_server with a stand-in program in place of llama-server; no model runs."""
import contextlib
import io
import socket
import sys
import tempfile
import unittest
from pathlib import Path

from tsel import llm_server

STAND_IN = """
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"status":"ok"}')

HTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
"""


class LlmServerTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            self.port = probe.getsockname()[1]
        # the interpreter itself: the launcher of a .venv would start a second process
        python = getattr(sys, "_base_executable", sys.executable)
        self.command = [python, "-c", STAND_IN, str(self.port)]
        self.addCleanup(self.quietly, llm_server.stop, self.root, self.port)

    def quietly(self, function, *args, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = function(*args, **kwargs)
        return code, out.getvalue()

    def start(self):
        return self.quietly(llm_server.start, self.root, self.port, command=self.command, wait_s=30)

    def test_start_status_stop(self):
        self.assertEqual(self.quietly(llm_server.status, self.root, self.port)[0], 1)
        self.assertEqual(self.start()[0], 0)
        code, text = self.quietly(llm_server.status, self.root, self.port)
        self.assertEqual(code, 0)
        self.assertIn("started here", text)
        self.assertIn("no second one", self.start()[1])
        self.assertEqual(self.quietly(llm_server.stop, self.root, self.port)[0], 0)
        self.assertEqual(llm_server.health(self.port), "free")

    def test_a_server_started_elsewhere_is_left_running(self):
        self.assertEqual(self.start()[0], 0)
        with tempfile.TemporaryDirectory() as other:
            self.assertEqual(self.quietly(llm_server.stop, Path(other), self.port)[0], 1)
        self.assertEqual(llm_server.health(self.port), "ok")

    def test_a_server_that_ends_is_reported(self):
        self.command = [self.command[0], "-c", "print('no memory'); raise SystemExit(1)"]
        with self.assertRaisesRegex(ValueError, "no memory"):
            self.start()
        self.assertFalse((self.root / "llm" / "server.json").exists())

    def test_without_an_installation_it_names_setup(self):
        with self.assertRaisesRegex(ValueError, "setup.py"):
            llm_server.command_line(self.root, self.port)


if __name__ == "__main__":
    unittest.main()
