import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from herdr_omnisearch import storage  # noqa: E402
from herdr_omnisearch.herdr_socket import HerdrClient, HerdrTransportError, socket_is_alive  # noqa: E402

SESSION = "0199aaaa-bbbb-4ccc-8ddd-eeeeffff0042"
KEPT_SESSION = "0199aaaa-bbbb-4ccc-8ddd-eeeeffff0043"
# U+201D ends in byte 0x9d, which cp1252 cannot decode.
TEXT = "café “walrus” 日本"

# herdr-core's answers without its `hc`, which Windows could only run as an .exe.
FAKE_CORE = """
import json, sys
from herdr_omnisearch import cli, herdr_core

def terminal(address, argv, title):
    return {"address": address, "state": "live", "parent": None, "status": None, "title": title, "name": None,
            "labels": {"herdr.space": "sp1", "herdr.tab": "tab-" + address, "where": "web / 1"},
            "cwd": sys.argv[1], "pid": 0, "argv": argv, "foreground": {"pid": 0, "name": argv[0], "argv": argv, "cwd": sys.argv[1]}}

TERMINALS = {"t1": terminal("t1", ["codex"], "Fix the login form"), "t2": terminal("t2", ["bash"], "")}
SCREENS = {"t1": bytes.fromhex(sys.argv[2]).decode("utf-8"), "t2": "$ echo walrus"}

def hc(command, *rest):
    if command == "ls":
        return json.dumps({"terminals": [{"address": address, "state": "live"} for address in TERMINALS]})
    if command == "get":
        return json.dumps(TERMINALS[rest[0]])
    return json.dumps({"text": SCREENS[rest[0]], "how": "screen", "complete": True})

herdr_core.hc = hc
sys.exit(cli.main(["app-search", "--refresh", "walrus"]))
"""


def clean_env(**extra):
    env = {key: value for key, value in os.environ.items() if not key.startswith(("HERDR_", "HC_"))}
    return {**env, "PYTHONPATH": str(SRC), **extra}


def run_python(code, *args, **env):
    return subprocess.run(
        [sys.executable, "-c", code, *args], env=clean_env(**env), capture_output=True, encoding="utf-8", timeout=60,
    )


@contextmanager
def no_unix_sockets():
    family = socket.__dict__.pop("AF_UNIX", None)
    try:
        yield
    finally:
        if family is not None:
            socket.AF_UNIX = family


class LockTests(unittest.TestCase):
    def test_another_process_sees_the_lock_reads_its_pid_and_takes_it_once_released(self):
        probe = (
            "import json, os, sys; from pathlib import Path; from herdr_omnisearch import storage\n"
            "path = Path(sys.argv[1]); held = storage.lock_is_held(path); fd = storage.try_exclusive_lock(path)\n"
            "print(json.dumps({'held': held, 'took': fd is not None, 'pid': int(path.read_text().split()[0])}))"
        )
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / "watch.pid"
            fd = storage.try_exclusive_lock(lock)
            self.assertIsNotNone(fd)
            self.assertIsNone(storage.try_exclusive_lock(lock))
            self.assertTrue(storage.lock_is_held(lock))
            during = run_python(probe, str(lock))
            self.assertEqual(during.stderr, "")
            self.assertEqual(json.loads(during.stdout), {"held": True, "took": False, "pid": os.getpid()})
            os.close(fd)
            self.assertFalse(storage.lock_is_held(lock))
            after = json.loads(run_python(probe, str(lock)).stdout)
            self.assertEqual((after["held"], after["took"]), (False, True))
            self.assertNotEqual(after["pid"], os.getpid())

    def test_a_blocking_lock_waits_for_the_process_that_holds_it(self):
        holder = (
            "import sys, time; from pathlib import Path; from herdr_omnisearch import storage\n"
            "storage.exclusive_lock(Path(sys.argv[1])); print('locked', flush=True); time.sleep(1); print(time.time())"
        )
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / "catalog.lock"
            child = subprocess.Popen(
                [sys.executable, "-c", holder, str(lock)], env=clean_env(), stdout=subprocess.PIPE, encoding="utf-8",
            )
            try:
                self.assertEqual(child.stdout.readline().strip(), "locked")
                fd = storage.exclusive_lock(lock)
                taken = time.time()
                os.close(fd)
                held_until = float(child.stdout.readline())
            finally:
                child.stdout.close()
                child.wait(timeout=30)
            self.assertGreaterEqual(taken, held_until)


class SocketTests(unittest.TestCase):
    def test_a_platform_without_unix_sockets_has_no_live_tui_socket(self):
        with no_unix_sockets():
            self.assertFalse(socket_is_alive("/run/herdr.sock"))
            with self.assertRaisesRegex(HerdrTransportError, "Unix sockets"):
                HerdrClient("/run/herdr.sock").connect()


class DecodingTests(unittest.TestCase):
    ASCII_LOCALE = {"LC_ALL": "C", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"}

    def decoded_by(self, code, *args, **env):
        result = run_python(code, TEXT.encode("utf-8").hex(), *args, **self.ASCII_LOCALE, **env)
        self.assertEqual(result.stderr, "")
        return json.loads(result.stdout)

    def test_herdr_output_is_read_as_utf8_whatever_the_locale(self):
        code = (
            "import json, sys; from herdr_omnisearch.herdr_cli import HerdrCLI\n"
            "emit = 'import sys; sys.stdout.buffer.write(bytes.fromhex(sys.argv[1]))'\n"
            "print(json.dumps(HerdrCLI(binary=sys.executable)._run(['-c', emit, sys.argv[1]])))"
        )
        self.assertEqual(self.decoded_by(code), TEXT)

    @unittest.skipIf(os.name == "nt", "a fake hc needs a shebang")
    def test_hc_output_is_read_as_utf8_whatever_the_locale(self):
        code = "import json, sys; from herdr_omnisearch.herdr_core import hc; print(json.dumps(hc('read', sys.argv[1])))"
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp) / "hc"
            fake.write_text(
                f"#!{sys.executable}\nimport sys\nsys.stdout.buffer.write(bytes.fromhex(sys.argv[2]))\n", encoding="utf-8",
            )
            fake.chmod(0o755)
            self.assertEqual(self.decoded_by(code, PATH=tmp), TEXT)


class PickerTests(unittest.TestCase):
    def test_without_curses_the_cli_loads_and_the_terminal_picker_says_what_it_needs(self):
        code = (
            "import sys; sys.modules['curses'] = None\n"
            "from types import SimpleNamespace; from herdr_omnisearch import cli, picker\n"
            "sys.exit(picker.open_picker(SimpleNamespace(native=True, fzf=False), lambda: None))"
        )
        result = run_python(code)
        self.assertEqual(
            (result.returncode, result.stdout, result.stderr.strip()),
            (1, "", "the terminal picker needs the curses module, which this Python does not have"),
        )


class LiveSearchTests(unittest.TestCase):
    def terminals(self, root, config):
        # Windows editors put a byte order mark in front of UTF-8.
        (root / "config.ini").write_text(config, encoding="utf-8-sig")
        result = run_python(
            FAKE_CORE, str(root), TEXT.encode("utf-8").hex(),
            HOME=str(root), USERPROFILE=str(root), PATH=str(root),
            HERDR_PLUGIN_STATE_DIR=str(root / "state"),
            HERDR_OMNISEARCH_CONFIG=str(root / "config.ini"),
            HERDR_SOCKET_PATH=str(root / "herdr.sock"),
        )
        self.assertEqual(result.stderr, "")
        found = json.loads(result.stdout)
        self.assertIsNone(found["error"])
        return sorted((row["address"], row["agent"], row["snippet"]) for row in found["rows"] if row["kind"] == "terminal")

    def test_a_terminal_is_found_by_its_screen_and_a_plain_shell_only_when_the_config_lists_shells(self):
        agent = ("t1", "codex", TEXT)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(self.terminals(root, ""), [agent])
            self.assertEqual(
                self.terminals(root, "[skip]\nunknown_without_agent = false\n"), [agent, ("t2", "", "$ echo walrus")],
            )


class AppSearchTests(unittest.TestCase):
    """The real command as the Herdr app's mod runs it, on a machine with neither herdr-core nor the Herdr TUI."""

    def cli(self, env, *args):
        result = subprocess.run(
            [sys.executable, "-m", "herdr_omnisearch", *args], env=env, capture_output=True, encoding="utf-8", timeout=60,
        )
        self.assertEqual((result.returncode, result.stderr), (0, ""), result.stdout)
        return result.stdout

    def sessions(self, env):
        return sorted(
            (row["session_id"], row["snippet"])
            for row in json.loads(self.cli(env, "app-search", "--archive", "walrus"))["rows"]
        )

    def test_a_refresh_indexes_sessions_in_the_background_and_archive_search_finds_them(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sessions = root / "home" / ".codex" / "sessions"
            sessions.mkdir(parents=True)
            (root / "bin").mkdir()
            (root / "config.ini").write_text("[archive]\nenabled = true\n", encoding="utf-8")
            for session_id, text in ((SESSION, TEXT), (KEPT_SESSION, "feed the walrus")):
                transcript = [
                    {"timestamp": "2026-10-27T12:00:00Z", "type": "session_meta", "payload": {"id": session_id, "cwd": str(root)}},
                    {"timestamp": "2026-10-27T12:00:01Z", "type": "response_item", "payload": {
                        "type": "message", "role": "user", "content": [{"type": "input_text", "text": text}],
                    }},
                ]
                (sessions / f"rollout-2026-10-27T12-00-00-{session_id}.jsonl").write_text(
                    "".join(json.dumps(line, ensure_ascii=False) + "\n" for line in transcript), encoding="utf-8",
                )
            env = clean_env(
                HOME=str(root / "home"),
                USERPROFILE=str(root / "home"),
                PATH=str(root / "bin"),
                HERDR_PLUGIN_STATE_DIR=str(root / "state"),
                HERDR_OMNISEARCH_CONFIG=str(root / "config.ini"),
                HERDR_SOCKET_PATH=str(root / "herdr.sock"),
            )

            refreshed = json.loads(self.cli(env, "app-search", "--refresh"))
            self.assertEqual(refreshed["rows"], [])
            self.assertIn("hc ls failed", refreshed["error"])

            deadline = time.monotonic() + 60
            while len(self.sessions(env)) < 2 and time.monotonic() < deadline:
                time.sleep(0.2)
            kept = (KEPT_SESSION, "user: feed the walrus")
            self.assertEqual(self.sessions(env), [(SESSION, f"user: {TEXT}"), kept])

            (sessions / f"rollout-2026-10-27T12-00-00-{SESSION}.jsonl").unlink()
            self.cli(env, "archive-catalog-index")
            self.assertEqual(self.sessions(env), [kept])
            self.assertEqual(len(list((root / "state" / "archive-catalog-absent").glob("*.jsonl.gz"))), 1)


if __name__ == "__main__":
    unittest.main()
