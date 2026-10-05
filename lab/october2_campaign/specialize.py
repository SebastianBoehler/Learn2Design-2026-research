"""Specialize retained autonomous workers; exact anchors fail closed on drift."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT/'run_data/final-four-20261001/frozen-v2'


def change(text, before, after):
    if text.count(before) != 1:
        raise ValueError('retained wrapper anchor changed: '+before[:70])
    return text.replace(before,after,1)


def sources(lanes, remote):
    names = ('driver','worker','validation','observed','manager','dispatch','infra')
    members = {}
    for name in names:
        text = (PARENT/f'repo/lab/final_round_campaign/{name}.py').read_text()
        text = text.replace('lab.final_round_campaign','lab.october2_campaign')
        text = text.replace('lab/final_round_campaign','lab/october2_campaign')
        if name=='driver':
            text = change(text,"LANES = ('N', 'SG', 'B', 'R2')",'LANES = '+repr(lanes))
            text = change(text,'ALLOCATION_SECONDS = 68700','ALLOCATION_SECONDS = 51900')
            text = change(text,'len(science) != 4','len(science) != 3')
            text = change(text,'for r in qualifications) != 1500',
                          "for r in qualifications) != plan['lanes'][lane]['qualification_cap_seconds']")
            text = change(text,'started, start_mono = wall(), mono()',
                          "allocation_seconds = plan['lanes'][lane]['allocation_seconds']\n    started, start_mono = wall(), mono()")
            text = change(text,'finish_wall-started < ALLOCATION_SECONDS',
                          'finish_wall-started < allocation_seconds')
            text = change(text,'start_mono + ALLOCATION_SECONDS','start_mono + allocation_seconds')
            text = change(text,"epoch(plan['schedule']['allocation_latest_start'])",
                          "epoch(plan['lanes'][lane]['allocation_latest_start'])")
        if name=='validation':
            before = """        if (mechanism.get('method') != assignment['method']
                or mechanism.get('qualification') is not True
                or mechanism.get('mechanism_executed') is not True):
            raise ValueError('qualification did not exercise declared mechanism')"""
            after = before+"""
        if assignment['method'] == 'NP' and (not mechanism.get('probe_disabled')
                or any(mechanism.get(k) != 0 for k in
                       ('actual_models','actual_trials','accepted','events_attempted'))):
            raise ValueError('NP qualification executed sparse work')"""
            text = change(text,before,after)
        members[f'repo/lab/october2_campaign/{name}.py'] = text.encode()
    text = (ROOT/'lab/october2_campaign/deployment.py').read_text()
    text = change(text,"LANES = ('N', 'SG', 'NP', 'R2')",'LANES = '+repr(lanes))
    text = change(text,"REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/october2-20261002-four')",
                  'REMOTE = Path('+repr(remote)+')')
    members['repo/lab/october2_campaign/deployment.py'] = text.encode()
    members['repo/lab/october2_campaign/__init__.py'] = (ROOT/'lab/october2_campaign/__init__.py').read_bytes()
    return members
