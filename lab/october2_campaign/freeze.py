"""Shared source closure for separately authorized campaign amendments."""
import json
from pathlib import Path
from types import ModuleType
import zipfile

from lab.final_round_campaign.package import digest, encoded


def read_frozen(parent):
    parent=Path(parent)
    manifest=json.loads((parent/'source-manifest.json').read_text())
    members={name:(parent/name).read_bytes() for name in manifest['files']}
    if any(digest(data)!=manifest['files'][name] for name,data in members.items()):
        raise ValueError('retained predecessor source differs')
    return manifest,members


def finish(output,members):
    output=Path(output)
    if (output/'source-manifest.json').exists():
        raise FileExistsError('frozen output already contains a source manifest')
    files={name:digest(data) for name,data in sorted(members.items())}
    source=digest(json.dumps(files,sort_keys=True).encode())
    for name,data in members.items():
        path=output/name;path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        path.write_bytes(data);path.chmod(0o600)
    manifest=encoded(dict(files=files,source_sha256=source))
    (output/'source-manifest.json').write_bytes(manifest)
    path=output/'repo/lab/october2_campaign/deployment.py'
    module=ModuleType('amendment_contract');module.__file__=str(path)
    exec(compile(path.read_bytes(),str(path),'exec'),module.__dict__)
    plan=json.loads(members['plan.json'])
    module.prepare_controls(output,source,plan)
    with zipfile.ZipFile(output/'source.zip','x',compression=zipfile.ZIP_DEFLATED) as archive:
        for name,data in sorted(members.items()):archive.writestr(name,data)
        archive.writestr('source-manifest.json',manifest)
    return source
