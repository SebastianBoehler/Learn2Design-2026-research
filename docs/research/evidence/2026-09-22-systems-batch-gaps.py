"""Read retained arrays only; reconstruct composite intervals, never GPU timings."""
import hashlib
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
VERIFICATION = ROOT/'run_data/architecture-search/complete-results-20260922/verification.json'
OUTPUT = Path(__file__).with_suffix('.json')


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        while block := stream.read(1024 * 1024):
            digest.update(block)
    return digest.hexdigest()


def main():
    validation = json.loads(VERIFICATION.read_text())
    assert validation['status'] == 'all_raw_and_science_validated'
    rows = []
    for arm in validation['arms']:
        root = ROOT/arm['directory']
        result_path = root/'result.json'
        assert sha(result_path) == arm['result_sha256']
        result = json.loads(result_path.read_text())
        batches, shards = [], []
        counts = {k: dict(actual=0, requested=0) for k in ('gradient', 'value')}
        for item in result['search_evidence']['evaluation_shards']:
            path = root/item['file']
            digest = sha(path)
            assert digest == item['sha256']
            shards.append(dict(file=item['file'], sha256=digest))
            with np.load(path, allow_pickle=False) as array:
                clock, gradient, requested = array['seconds'], array['gradient_call'], array['requested']
                requests = array['request_id']
                offset = 0
                while offset < len(clock):
                    is_gradient = bool(gradient[offset])
                    width = 4 if is_gradient else 8
                    end = offset + width
                    assert end <= len(clock)
                    assert np.all(gradient[offset:end] == is_gradient)
                    assert np.all(clock[offset:end] == clock[offset])
                    assert np.all(requests[offset:end] == requests[offset])
                    useful = int(requested[offset:end].sum())
                    assert np.array_equal(requested[offset:end], np.arange(width) < useful)
                    kind = 'gradient' if is_gradient else 'value'
                    counts[kind]['actual'] += width
                    counts[kind]['requested'] += useful
                    batches.append((float(clock[offset]), kind))
                    offset = end
        times = np.array([batch[0] for batch in batches])
        differences = np.diff(times)
        assert np.all(differences > 0)
        timing = {}
        for kind in counts:
            chosen = differences[np.array([batch[1] == kind for batch in batches[1:]])]
            if len(chosen):
                timing[kind] = dict(intervals=len(chosen), median_seconds=float(np.median(chosen)),
                                    p90_seconds=float(np.quantile(chosen, .9)),
                                    summed_composite_seconds=float(chosen.sum()))
        assert sum(v['actual'] for v in counts.values()) == arm['actual_evaluations']
        assert sum(v['actual']-v['requested'] for v in counts.values()) == arm['padding_evaluations']
        events_path = root/'events.jsonl'
        assert sha(events_path) == result['files']['events.jsonl']
        iterations = [json.loads(line) for line in events_path.read_text().splitlines()
                      if '"qn_iteration"' in line]
        dynamics = None
        if iterations:
            accepted = sum(len(event['accepted']) for event in iterations)
            admitted = sum(len(event['curvature_admitted']) for event in iterations)
            dynamics = dict(iterations=len(iterations), accepted=accepted, curvature_admitted=admitted,
                            accepted_slot_fraction=accepted/(8*len(iterations)))
        rows.append(dict(method=arm['method'], topology=arm['topology'], source=arm['source'],
            result=str(result_path.relative_to(ROOT)), result_sha256=arm['result_sha256'],
            event_sha256=sha(events_path), shards=shards, shard_count=len(shards),
            counts=counts, composite_batch_gaps=timing, dynamics=dynamics))
    artifact = dict(verification=str(VERIFICATION.relative_to(ROOT)), verification_sha256=sha(VERIFICATION),
        script_sha256=sha(Path(__file__)), scope='post-initialization retained evaluations only',
        definition='Current batch-end timestamp minus previous completed batch-end timestamp, grouped by current batch type.',
        exclusions='First batch per arm has no preceding timestamp and is excluded from timing; no other batch excluded. Counts include every padding row.',
        limitations='Not GPU kernel timings. Includes current evaluation and any intervening update, host synchronization, recording, compression and other work. No padding-time attribution.',
        arms=rows)
    OUTPUT.write_text(json.dumps(artifact, indent=2)+'\n')
    print(json.dumps(dict(output=str(OUTPUT), arms=len(rows), shards=sum(r['shard_count'] for r in rows))))


if __name__ == '__main__':
    main()
