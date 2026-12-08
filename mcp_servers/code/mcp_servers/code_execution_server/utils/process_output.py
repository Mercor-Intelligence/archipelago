import codecs
import io
import os
import select
import selectors
import subprocess
import time

MAX_CAPTURE_CHARACTERS = 1_000_000


class _OutputBuffer:
    def __init__(self, encoding: str) -> None:
        decoder = codecs.getincrementaldecoder(encoding)(errors="replace")
        self.decoder = io.IncrementalNewlineDecoder(decoder, translate=True)
        self.head = ""
        self.tail = ""
        self.total = 0

    def append(self, chunk: bytes) -> None:
        text = self.decoder.decode(chunk, final=not chunk)
        self.total += len(text)
        head_room = MAX_CAPTURE_CHARACTERS * 3 // 4 - len(self.head)
        self.head += text[:head_room]
        self.tail = (self.tail + text[head_room:])[-MAX_CAPTURE_CHARACTERS // 4 :]

    def capture_note(self, stream: str) -> str:
        if self.total <= MAX_CAPTURE_CHARACTERS:
            return ""
        return (
            f"[{stream}: {self.total:,} characters emitted; collection retained "
            f"{MAX_CAPTURE_CHARACTERS:,} head/tail characters before tool formatting.]"
        )

    def getvalue(self) -> str:
        dropped = self.total - len(self.head) - len(self.tail)
        if dropped == 0:
            return self.head + self.tail
        marker = f"\n...[truncated {dropped} characters while collecting output]...\n"
        return self.head + marker + self.tail


class ProcessOutput:
    def __init__(
        self,
        process: subprocess.Popen[str],
        input_text: str | None,
    ) -> None:
        self.process = process
        self.selector = selectors.DefaultSelector()
        self.stdout = _OutputBuffer(process.stdout.encoding)
        self.stderr = _OutputBuffer(process.stderr.encoding)
        self.selector.register(process.stdout, selectors.EVENT_READ, self.stdout)
        self.selector.register(process.stderr, selectors.EVENT_READ, self.stderr)
        self.input_text = input_text
        self.input_bytes = b""
        self.input_offset = 0

    def collect(self, timeout: float) -> tuple[str, str]:
        self._prepare_stdin()
        deadline = time.monotonic() + timeout
        while self.selector.get_map():
            self._read_ready(deadline)
        self.process.wait(timeout=max(0, deadline - time.monotonic()))
        return self.stdout.getvalue(), self.stderr.getvalue()

    @property
    def capture_note(self) -> str:
        notes = [self.stdout.capture_note("stdout"), self.stderr.capture_note("stderr")]
        return "\n".join(note for note in notes if note)

    def _prepare_stdin(self) -> None:
        input_text = self.input_text
        self.input_text = None
        if input_text is None:
            return
        self.input_bytes = input_text.encode(
            self.process.stdin.encoding,
            errors=self.process.stdin.errors,
        )
        if not self.input_bytes:
            self.process.stdin.close()
            return
        self.selector.register(self.process.stdin, selectors.EVENT_WRITE)

    def _read_ready(self, deadline: float) -> None:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise subprocess.TimeoutExpired(self.process.args, 0)
        for key, _ in self.selector.select(remaining):
            self._transfer(key)

    def _transfer(self, key: selectors.SelectorKey) -> None:
        if key.events == selectors.EVENT_WRITE:
            self._write_stdin(key)
            return
        chunk = os.read(key.fd, 32768)
        key.data.append(chunk)
        if not chunk:
            self._close_stream(key.fileobj)

    def _write_stdin(self, key: selectors.SelectorKey) -> None:
        # POSIX pipe readiness permits a write of up to PIPE_BUF, as in communicate().
        chunk = self.input_bytes[
            self.input_offset : self.input_offset + select.PIPE_BUF
        ]
        try:
            self.input_offset += os.write(key.fd, chunk)
        except BrokenPipeError:
            self._close_stream(key.fileobj)
            return
        if self.input_offset == len(self.input_bytes):
            self._close_stream(key.fileobj)

    def _close_stream(self, stream: io.TextIOWrapper) -> None:
        self.selector.unregister(stream)
        stream.close()

    def close(self) -> None:
        for key in list(self.selector.get_map().values()):
            self._close_stream(key.fileobj)
        self.selector.close()
        if self.process.stdin is not None and not self.process.stdin.closed:
            self.process.stdin.close()
