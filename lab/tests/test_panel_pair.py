"""Only a complete raw-validated pair can advance the crossover."""
import json
import pytest
from lab.tests.panel_results import endpoints


def test_complete_pair_reconstructs_loss_and_retains_evidence_hashes(tmp_path):
    from lab.reset_age.panel_pair import validate_pair
    result = validate_pair(endpoints(tmp_path),'a'*64,1000001,'b'*64)
    assert result['delta'] == pytest.approx(-.03)
    assert result['start_skew_seconds'] == 0
    assert result['ended_at'] == '2026-09-10T13:45:00+02:00'
    assert {'a/confirmation-context.json','a/raw/rank4_reset_age-result.json',
            'b/scored-start.json','jobs.json'} <= result['evidence_sha256'].keys()
    assert not result['promotion_authorized']


@pytest.mark.parametrize('damage',['missing','partial','summary','array','skew'])
def test_one_invalid_arm_denies_pair_advancement(tmp_path,damage):
    from lab.reset_age.panel_pair import validate_pair
    directories = endpoints(tmp_path)
    raw = directories['b']/'raw/rank4-result.json'
    row = json.loads(raw.read_text())
    if damage == 'missing': raw.unlink()
    if damage == 'partial':
        row['scored_seconds'] = 7200
        raw.write_text(json.dumps(row))
    if damage == 'summary': (directories['b']/'summary.json').write_text('{"status":"failed"}')
    if damage == 'array': (directories['b']/'raw/rank4-result.starts.npz').write_bytes(b'corrupt')
    if damage == 'skew':
        row['scoring_started_at'] = '2026-09-10T09:50:01+02:00'
        raw.write_text(json.dumps(row))
    with pytest.raises((ValueError,FileNotFoundError)):
        validate_pair(directories,'a'*64,1000001,'b'*64)


def test_missing_scored_coordination_proof_denies_pair_advancement(tmp_path):
    from lab.reset_age.panel_pair import validate_pair
    directories = endpoints(tmp_path)
    path = directories['a']/'raw/rank4_reset_age-result.json'
    row = json.loads(path.read_text())
    row.pop('panel_coordination',None)
    path.write_text(json.dumps(row))
    with pytest.raises(ValueError,match='coordination'):
        validate_pair(directories,'a'*64,1000001,'b'*64)


def test_downloaded_pair_revalidates_without_rewriting_original_paths(tmp_path):
    import shutil
    from lab.reset_age.panel_pair import validate_pair
    original, retained = tmp_path/'remote', tmp_path/'retained'
    original.mkdir()
    directories = endpoints(original)
    expected = validate_pair(directories,'a'*64,1000001,'b'*64)
    shutil.copytree(original,retained)
    shutil.rmtree(original)
    downloaded = {lane:retained/'blocks/0'/lane for lane in ('a','b')}
    assert validate_pair(downloaded,'a'*64,1000001,'b'*64,retained_from=original) == expected
    with pytest.raises(ValueError):
        validate_pair(downloaded,'a'*64,1000001,'b'*64)
    with pytest.raises(ValueError):
        validate_pair(downloaded,'a'*64,1000001,'b'*64,retained_from=tmp_path/'wrong')


def test_retained_block_symlink_cannot_switch_to_a_nested_job_registry(tmp_path):
    import shutil
    from lab.reset_age.panel_pair import validate_pair
    original,retained=tmp_path/'remote',tmp_path/'retained'
    original.mkdir();endpoints(original)
    nested=retained/'nested';shutil.copytree(original,nested);shutil.rmtree(original)
    (retained/'blocks').symlink_to(nested/'blocks',target_is_directory=True)
    (retained/'jobs.json').write_text(json.dumps(dict(source='a'*64,jobs={'a':'201','b':'202'})))
    directories={lane:retained/'blocks/0'/lane for lane in ('a','b')}
    with pytest.raises(ValueError):
        validate_pair(directories,'a'*64,1000001,'b'*64,retained_from=original)
