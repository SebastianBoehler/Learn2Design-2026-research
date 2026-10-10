"""Audition slot classification must follow the MAL pool layout exactly."""
import json

from lab.analysis.audition_slots import classify, counts, entry_key, parse

LINE = ("ma: natives=16 near=32 corpus=64 lib=3 rungs_done=3/3 steps=90 spent=1493s "
        "admitted_natives=4 best 0.356 native_best 0.454 slots=[114, 113, 50, 20, 0]")


def entry(topology, value):
    return dict(topology=topology, kv=json.dumps({"'a'|'b'": value}), loss='0.1')


def test_parse_and_classify_with_old_only_membership():
    entries = [entry('T1', 1.0), entry('T2', 2.0), entry('T3', 3.0)]
    old = {entry_key(entries[0]), entry_key(entries[2])}
    v4 = {entry_key(entries[0]), entry_key(entries[1])}
    ma = parse(LINE)
    assert ma['extra'] is None and ma['rungs_done'] == 3 and ma['slots'][0] == 114
    c = classify(ma, entries, None, old, v4)
    assert c['mapping_exact']
    assert [r['origin'] for r in c['slots']] == ['library', 'library', 'corpus', 'near-donor', 'native']
    assert [r['membership'] for r in c['slots'][:2]] == ['old-only', 'v4-only']
    assert counts(c) == {'library:old-only': 1, 'library:v4-only': 1, 'corpus': 1,
                         'near-donor': 1, 'native': 1}


def test_same_topology_exclusion_and_mal5_extra_batches():
    entries = [entry('TX', 1.0), entry('T2', 2.0), entry('T3', 3.0), entry('T4', 4.0)]
    line = LINE.replace('slots=[114, 113, 50, 20, 0]', 'slots=[112, 115, 3]').replace(
        'rungs_done=3/3', 'rungs_done=3/3 extra=2')
    ma = parse(line)
    c = classify(ma, entries, 'TX', set(), set())
    assert c['mapping_exact'] and ma['extra'] == 2
    assert c['slots'][0]['entry_index'] == 1
    assert c['slots'][1]['origin'] == 'mal5-extra-batch'


def test_inexact_mapping_never_names_an_entry():
    entries = [entry('T1', 1.0), entry('T2', 2.0)]
    c = classify(parse(LINE), entries, None, set(), set())
    assert not c['mapping_exact'] and 'entry_index' not in c['slots'][0]


def test_kv_key_ignores_string_versus_object_encoding():
    a = dict(topology='T', kv='{"x": 1.0000000001}', loss='0')
    b = dict(topology='T', kv={'x': 1.0}, loss='0')
    assert entry_key(a) == entry_key(b)
