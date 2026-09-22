"""Full logged-evaluation replay with the third policy's coordinate-state checks."""
from pathlib import Path
from lab.landscape_search.binding import hooks
from lab.landscape_search import initialization
from .protocol import assignment


def validated(directory, source, index, controls):
    from lab.architecture_search import validate as original
    from .solver import validate as mechanism
    assignment(index)
    directory = Path(directory)
    def checked(row, control):
        initialization.check_retained(directory, row, control)
    with hooks([(original, 'assignment', assignment),
                (initialization, 'assignment', assignment),
                (original, 'matched', checked), (original, 'mechanism', mechanism)]):
        return original.validated(directory, source, index, controls)
