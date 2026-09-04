"""Fixed scientific matrix for the Round 2 basin screen."""
EXPERIMENT = 'EXP-084-matched-basin-screen'
TOPOLOGIES = (340, 341, 342, 343)
ARMS = ('control', 'random', 'corpus')
BUDGET_SECONDS = 3600
DONOR_SHA256 = 'fb23ff0c9d8de63aa4b8be4e32d2f02072673d4102e4a1956e236509887555e5'
CONTROL_SHA256 = '97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8'
EXPECTED_EVALUATOR = '96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68'
GPU_KIND = 'NVIDIA A100-PCIE-40GB'


def tasks():
    return tuple((topology, 84101 + index, 84201 + index, arm)
                 for index, topology in enumerate(TOPOLOGIES)
                 for arm in ARMS[index % 3:] + ARMS[:index % 3])


def task_id(topology, optimizer, proposal, arm):
    if (topology, optimizer, proposal, arm) not in tasks():
        raise ValueError('task outside frozen basin matrix')
    return f'exp084-t{topology}-o{optimizer}-p{proposal}-{arm}'
