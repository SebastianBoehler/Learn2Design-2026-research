"""Create the final seal only after fresh full-source revalidation and a reviewed use audit."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as save
from lab.public_reference.identity import ROOT
from .development_evidence import validate_capture
from . import panel_seal


def freeze_panel(capture, audit_path):
    if panel_seal.SEAL.exists():
        raise FileExistsError('confirmation seal already exists; never replace it')
    reserved = json.loads(panel_seal.RESERVATION.read_text())
    report = validate_capture(capture)
    audit = json.loads(audit_path.read_text())
    worktrees = subprocess.check_output(['git','worktree','list','--porcelain'],cwd=ROOT,text=True)
    expected = {line.removeprefix('worktree ') for line in worktrees.splitlines() if line.startswith('worktree ')}
    if (audit.get('passed') is not True or audit.get('untouched') is not True
            or audit.get('objective_evaluations') != 0 or audit.get('evaluated_matches') != []
            or audit.get('reservation_sha256') != reserved['reservation_sha256']
            or {row['worktree'] for row in audit['worktrees']} != expected
            or len(audit['worktrees']) != len(expected)
            or any(row.get('passed') is not True or row.get('objective_evaluations') != 0
                   or row.get('evaluated_matches') != [] for row in audit['worktrees'])):
        raise ValueError('panel subsequent-use audit is incomplete or failed')
    now = datetime.now(timezone.utc)
    validation_path = capture.parent/('seal-validation-'+now.strftime('%Y%m%d-%H%M%S-%f')+'.json')
    save(validation_path,report)
    seal = dict(schema='reset-age-confirmation-seal-v1',sealed_at=now.isoformat(),
        reservation_sha256=reserved['reservation_sha256'],scientific_files=reserved['scientific_files'],
        development=dict(source=report['source'],results=report['results'],validated_at=report['validated_at'],
            capture_sha256=report['capture_sha256'],
            validation_sha256=hashlib.sha256(validation_path.read_bytes()).hexdigest()),
        panel_audit=dict(sha256=hashlib.sha256(audit_path.read_bytes()).hexdigest(),untouched=True,
                         objective_evaluations=0,completed_at=audit['observed_at']),
        evidence_paths=dict(capture=str(capture.resolve()),validation=str(validation_path.resolve()),
                            audit=str(audit_path.resolve())))
    panel_seal.validate_seal(seal)
    save(panel_seal.SEAL,seal)
    return seal


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--capture',type=Path,required=True)
    parser.add_argument('--audit',type=Path,required=True)
    args = parser.parse_args()
    print(json.dumps(freeze_panel(args.capture,args.audit),indent=2))
