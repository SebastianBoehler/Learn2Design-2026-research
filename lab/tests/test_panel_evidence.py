"""Retained panel results must reproduce all five pair decisions after relocation."""
import json
import shutil
import pytest
from lab.tests.panel_results import endpoints


def test_retained_panel_reconstructs_all_five_unchanged_pairs(tmp_path):
    from lab.reset_age.panel_pair import validate_pair
    from lab.reset_age.panel_evidence import validate_pairs
    original=tmp_path/'remote';original.mkdir()
    bases={1000001+i:'b'*64 for i in range(5)}
    for index in range(5):
        directories=endpoints(original,index)
        result=validate_pair(directories,'a'*64,1000001+index,'b'*64)
        for directory in directories.values():
            (directory/'paired-validation.json').write_text(json.dumps(result))
    retained=tmp_path/'local';shutil.copytree(original,retained);shutil.rmtree(original)
    result=validate_pairs(retained,'a'*64,bases,original)
    assert result['complete_pairs']==5 and result['confirmation_gate_passed'] is True
    assert [row['delta'] for row in result['pairs']]==pytest.approx([-.03]*5)
    assert result['terminal_closure_validated'] is False
    (retained/'blocks/2/b/paired-validation.json').unlink()
    with pytest.raises(ValueError,match='gap'): validate_pairs(retained,'a'*64,bases,original)
