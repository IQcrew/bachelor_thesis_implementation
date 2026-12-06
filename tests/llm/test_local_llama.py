"""LocalLlama against a small stand-in server; no model runs."""
import json
import socket
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from tsel import registry
from tsel import types as t
from tsel.config import ConfigError, load_config
from tsel.modules.llm.local_llama import LocalLlama
from tsel.ports.llm import LlmError

TEMPLATE = (Path(__file__).resolve().parents[2] / "workspace_template" / "workspace.toml"
            ).read_text(encoding="utf-8")


def reply(text):
    return 200, json.dumps({"choices": [{"message": {"role": "assistant", "content": text}}]}).encode()


class StandIn:
    """Answers every request with self.response and keeps what was sent."""

    def __init__(self, case):
        self.response, self.requests = reply("ok"), []
        stand_in = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = self.rfile.read(int(self.headers["Content-Length"]))
                stand_in.requests.append((self.path, json.loads(body)))
                status, data = stand_in.response
                self.send_response(status)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        case.addCleanup(server.server_close)
        case.addCleanup(server.shutdown)
        self.url = f"http://127.0.0.1:{server.server_address[1]}"


class LocalLlamaTest(unittest.TestCase):
    def setUp(self):
        self.server = StandIn(self)

    def test_sends_the_prompt_and_returns_the_text(self):
        self.server.response = reply("hello é")
        self.assertEqual(LocalLlama(self.server.url + "/").complete("say é"), "hello é")
        path, body = self.server.requests[0]
        self.assertEqual(path, "/v1/chat/completions")
        self.assertEqual(body["messages"], [{"role": "user", "content": "say é"}])
        self.assertEqual(body["temperature"], 0)                       # repeatable
        self.assertEqual(body["chat_template_kwargs"], {"enable_thinking": False})
        self.assertNotIn("model", body)                                # llama-server serves one

    def test_model_name_is_sent_when_set(self):
        LocalLlama(self.server.url, model="qwen3.5:4b").complete("x")
        self.assertEqual(self.server.requests[0][1]["model"], "qwen3.5:4b")

    def test_thinking_is_not_part_of_the_answer(self):
        self.server.response = reply("<think>hm\nhm</think>\n\nyes")
        self.assertEqual(LocalLlama(self.server.url).complete("x"), "yes")

    def test_bad_responses(self):
        cases = {"http error": (400, b'{"error": "context size exceeded"}'),
                 "not json": (200, b"<html>"),
                 "no choices": (200, b'{"choices": []}'),
                 "no text": (200, b'{"choices": [{"message": {"content": null}}]}')}
        for name, response in cases.items():
            with self.subTest(name), self.assertRaises(LlmError):
                self.server.response = response
                LocalLlama(self.server.url).complete("x")

    def test_http_error_says_why(self):
        self.server.response = (400, b'{"error": "context size exceeded"}')
        with self.assertRaisesRegex(LlmError, "context size exceeded"):
            LocalLlama(self.server.url).complete("x")

    def test_no_server(self):
        with socket.socket() as free:
            free.bind(("127.0.0.1", 0))
            port = free.getsockname()[1]
        with self.assertRaisesRegex(LlmError, "llm start"):
            LocalLlama(f"http://127.0.0.1:{port}", timeout_s=5).complete("x")

    def test_address_must_be_http(self):
        for url in ("127.0.0.1:8080", "file:///c:/x"):
            with self.subTest(url), self.assertRaises(ValueError):
                LocalLlama(url)


class SettingsTest(unittest.TestCase):
    def load(self, text):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        (Path(tmp.name) / "workspace.toml").write_text(text, encoding="utf-8")
        return load_config(tmp.name)

    def test_defaults_without_a_section(self):
        text = TEMPLATE.split("\n[llm]")[0]
        client = registry.build("llm", self.load(text))
        self.assertEqual((client.name, client.url, client.model), ("local_llama", "http://127.0.0.1:8080", ""))

    def test_address_and_model_from_the_workspace(self):
        text = TEMPLATE.split("\n[llm]")[0] + '\n[llm]\nurl = "http://127.0.0.1:11434"\nmodel = "q"\n'
        client = registry.build("llm", self.load(text))
        self.assertEqual((client.url, client.model), ("http://127.0.0.1:11434", "q"))

    def test_unknown_key(self):
        with self.assertRaises(ConfigError):
            self.load(TEMPLATE.split("\n[llm]")[0] + '\n[llm]\nadress = "x"\n')

    def test_tagger_from_the_template_asks_the_set_server(self):
        server = StandIn(self)
        server.response = reply('{"main": [], "no_functional_change": true}')
        config = self.load(TEMPLATE)
        config.llm.url = server.url
        tagger = registry.build("tagger", config, llm=registry.build("llm", config))
        self.assertEqual((tagger.name, tagger.client.name), ("llm_tagger", "local_llama"))
        tagger.tag_change(t.Diff("x", "y", [t.FileDiff("a.c", "added", patch="+int a;")]), t.TagSet())
        self.assertEqual(len(server.requests), 1)
