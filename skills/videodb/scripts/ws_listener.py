#!/usr/bin/env python3
"""WebSocket event listener for VideoDB capture/RTStream pipelines.

Own implementation of the documented listener pattern: connect,
persist every event as JSONL with receipt stamps, publish the
connection ID and PID for other processes, reconnect with backoff,
shut down cleanly on SIGINT/SIGTERM.

Usage:
  ws_listener.py [--clear] [output_dir]

  --clear      truncate the events file on first connection
               (new session; omit on reconnect to keep history)
  output_dir   default: $VIDEODB_EVENTS_DIR, else
               $XDG_STATE_HOME/videodb, else ~/.local/state/videodb

Outputs in output_dir (created mode 0700):
  videodb_events.jsonl   one JSON event per line, with ts/unix_ts
  videodb_ws_id          current WebSocket connection ID
  videodb_ws_pid         listener PID (stop with kill $(cat ...))

Prints WS_ID=<connection_id> on each (re)connect. Requires the
videodb SDK and VIDEO_DB_API_KEY in the environment.
"""
import asyncio
import contextlib
import datetime
import json
import logging
import os
import signal
import sys
from pathlib import Path

INITIAL_BACKOFF = 1.0
MAX_BACKOFF = 60.0
MAX_RETRIES = 20

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
LOGGER = logging.getLogger("ws_listener")


def default_output_dir():
    env_dir = os.environ.get("VIDEODB_EVENTS_DIR")
    if env_dir:
        return Path(env_dir).expanduser()
    xdg = os.environ.get("XDG_STATE_HOME")
    if xdg:
        return Path(xdg).expanduser() / "videodb"
    return Path.home() / ".local" / "state" / "videodb"


def parse_args(argv):
    clear = False
    output_dir = None
    for arg in argv:
        if arg == "--clear":
            clear = True
        elif arg.startswith("-"):
            raise SystemExit(f"unknown option: {arg}\n{__doc__}")
        elif output_dir is None:
            output_dir = Path(arg).expanduser()
        else:
            raise SystemExit(f"unexpected argument: {arg}\n{__doc__}")
    return clear, output_dir or default_output_dir()


class Listener:
    def __init__(self, output_dir, clear):
        self.output_dir = output_dir
        self.clear = clear
        self.events_file = output_dir / "videodb_events.jsonl"
        self.ws_id_file = output_dir / "videodb_ws_id"
        self.pid_file = output_dir / "videodb_ws_pid"
        self.first_connection = True

    def prepare(self):
        self.output_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        with contextlib.suppress(OSError):
            self.output_dir.chmod(0o700)
        self.pid_file.write_text(str(os.getpid()), encoding="utf-8")

    def cleanup(self):
        self.pid_file.unlink(missing_ok=True)

    def record(self, message):
        event = dict(message) if isinstance(message, dict) else {"data": message}
        event.setdefault("channel", event.get("event", "unknown"))
        now = datetime.datetime.now(datetime.timezone.utc)
        event["ts"] = now.isoformat()
        event["unix_ts"] = now.timestamp()
        with self.events_file.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, ensure_ascii=False) + "\n")
        text = ""
        if isinstance(event.get("data"), dict):
            text = str(event["data"].get("text", ""))[:120]
        LOGGER.info("%s %s", event["channel"], text)

    async def listen_once(self, conn):
        wrapper = conn.connect_websocket()
        ws = await wrapper.connect()
        if self.first_connection and self.clear:
            self.events_file.unlink(missing_ok=True)
        self.first_connection = False
        self.ws_id_file.write_text(str(ws.connection_id), encoding="utf-8")
        print(f"WS_ID={ws.connection_id}", flush=True)
        async for message in ws.receive():
            self.record(message)

    async def run(self, conn, shutdown):
        backoff = INITIAL_BACKOFF
        retries = 0
        while not shutdown.is_set():
            try:
                await self.listen_once(conn)
                LOGGER.warning("connection closed by server")
            except asyncio.CancelledError:
                raise
            except Exception as exc:  # reconnect on any transport failure
                LOGGER.warning("listener error: %s", exc)
            retries += 1
            if retries > MAX_RETRIES:
                LOGGER.error("giving up after %d retries", MAX_RETRIES)
                return 1
            LOGGER.info("reconnecting in %.0fs (attempt %d/%d)",
                        backoff, retries, MAX_RETRIES)
            with contextlib.suppress(asyncio.TimeoutError):
                await asyncio.wait_for(shutdown.wait(), timeout=backoff)
            backoff = min(backoff * 2, MAX_BACKOFF)
        return 0


async def main_async(argv):
    clear, output_dir = parse_args(argv)
    try:
        import videodb
        from videodb.exceptions import AuthenticationError
    except ImportError:
        LOGGER.error("videodb SDK not installed; pip install videodb")
        return 2
    listener = Listener(output_dir, clear)
    listener.prepare()
    try:
        conn = videodb.connect()
    except AuthenticationError:
        LOGGER.error("missing or invalid VIDEO_DB_API_KEY")
        listener.cleanup()
        return 2
    shutdown = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        with contextlib.suppress(NotImplementedError):
            loop.add_signal_handler(sig, shutdown.set)
    listen_task = asyncio.create_task(listener.run(conn, shutdown))
    shutdown_task = asyncio.create_task(shutdown.wait())
    try:
        done, pending = await asyncio.wait(
            {listen_task, shutdown_task},
            return_when=asyncio.FIRST_COMPLETED)
        for task in pending:
            task.cancel()
        if listen_task in done:
            return listen_task.result()
        LOGGER.info("shutdown requested; stopping listener")
        return 0
    finally:
        for sig in (signal.SIGINT, signal.SIGTERM):
            with contextlib.suppress(NotImplementedError):
                loop.remove_signal_handler(sig)
        listener.cleanup()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main_async(sys.argv[1:])))
