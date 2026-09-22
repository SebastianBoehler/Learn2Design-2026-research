"""Full evaluation replay with the maturation policy's proposal/state checks."""
from pathlib import Path
from lab.landscape_search.binding import hooks
from lab.landscape_search import initialization
from .protocol import assignment


def complete_mechanism(directory, row):
    from .solver import validate as replay
    report = replay(directory, row)
    if report['phase'] != 2:
        raise ValueError('MATURE full arm did not activate birth and admission')
    return report


def validated(directory, source, index, controls):
    from lab.architecture_search import validate as original
    assignment(index)
    directory = Path(directory)
    def checked(row, control):
        initialization.check_retained(directory, row, control)
    with hooks([(original, 'assignment', assignment),
                (initialization, 'assignment', assignment),
                (original, 'matched', checked), (original, 'mechanism', complete_mechanism)]):
        return original.validated(directory, source, index, controls)
