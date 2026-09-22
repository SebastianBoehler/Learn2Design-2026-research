"""Reuse complete evaluation replay with campaign-specific mechanism checks."""
from pathlib import Path
from .binding import hooks
from .initialization import check_retained
from .protocol import assignment


def mechanism(directory, row):
    from . import relax, exchange
    module = {'RELAX': relax, 'EXCHANGE': exchange}[row['method']]
    return module.validate(Path(directory), row)


def validated(directory, source, index, controls):
    from lab.architecture_search import validate as original
    assignment(index)
    directory = Path(directory)
    def checked(row, control):
        check_retained(directory, row, control)
    with hooks([(original, 'assignment', assignment), (original, 'matched', checked),
                (original, 'mechanism', mechanism)]):
        return original.validated(directory, source, index, controls)
