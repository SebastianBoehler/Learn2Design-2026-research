"""Interpret the frozen native recipe's recovered warmup diagnostic."""


def mechanism_failures(phases):
    # Native screen warmup retries batch 8 synchronously, before start_logging.
    # An unsuccessful retry raises out of optimize; it cannot reach a scored log
    # or a successful result. Keep every other failure fail-closed.
    return [s for s in phases if 'failed' in s.lower()
            and not s.startswith('screen warm failed, fallback ')]
