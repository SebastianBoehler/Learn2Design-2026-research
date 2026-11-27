"""HX1's stdout sink (copied verbatim from lab/hx1/evaluator.py so the HX2 evaluator does not import HX1's main)."""
import io


class Tail(io.TextIOBase):
    """stdout sink keeping the first and last few kB (feedback for the worker), also mirrored to the log."""

    def __init__(self, log):
        self.head, self.tail, self.log = "", "", log

    def write(self, s):
        if len(self.head) < 2000:
            self.head += s[:2000 - len(self.head)]
        self.tail = (self.tail + s)[-3000:]
        self.log.write(s)
        return len(s)
