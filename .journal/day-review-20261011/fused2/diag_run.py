"""Run fused_runner.py with periodic Python stack dumps to stderr (INIT1 overrun diagnosis, Oct 31).

A daemon thread sends SIGUSR1 to this process every DIAG_DUMP_S seconds; faulthandler dumps all threads from its C
signal handler, so the dump also works while the main thread sits inside an XLA call. (faulthandler's own repeating
timer kept the process alive after the run finished in the CPU smoke test.)

    PYTHONUNBUFFERED=1 python diag_run.py <fused_runner.py args>
"""
import faulthandler
import os
import runpy
import signal
import sys
import threading
import time


def _ticker(every):
    while True:
        time.sleep(every)
        os.kill(os.getpid(), signal.SIGUSR1)


faulthandler.register(signal.SIGUSR1, file=sys.stderr, all_threads=True)
threading.Thread(target=_ticker, args=(int(os.environ.get('DIAG_DUMP_S', '300')),), daemon=True).start()
here = os.path.dirname(os.path.abspath(__file__))
sys.argv = [os.path.join(here, 'fused_runner.py')] + sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
