"""Complete archive metadata coverage using verified replacement identities."""
import hashlib
import json
import re
import tarfile
import zipfile
from pathlib import Path
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from .protocol import ROOT, HERE, RUN_DIR


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def complete():
    prior = json.loads((RUN_DIR / 'prior-audit/prior.json').read_text())
    seed = re.compile(rb'"(?:topology_seed|target_seed|problem_seed)"\s*:\s*(411|412|413|414)\b')
    base = re.compile(rb'"base_hash"\s*:\s*"([a-f0-9]{64})"')
    topology = re.compile(rb'"(?:topology|topology_string)"\s*:\s*"([A-Z]+-[A-Z]+)"')
    matches, inventory, errors = [], {}, []
    hashes, topologies = set(prior['base_hashes']), set(prior['topologies'])
    members = 0

    def inspect(blob, path, name):
        if seed.search(blob):
            matches.append(dict(path=str(path.relative_to(ROOT)), member=name))
        hashes.update(value.decode() for value in base.findall(blob))
        topologies.update(value.decode() for value in topology.findall(blob))

    for folder in ('run_data', '.weco', 'research_artifact'):
        for path in sorted((ROOT / folder).rglob('*')):
            if not path.is_file() or not path.name.endswith(('.tar.gz', '.tgz', '.zip')):
                continue
            relative = str(path.relative_to(ROOT))
            inventory[relative] = digest(path)
            try:
                if path.suffix == '.zip':
                    with zipfile.ZipFile(path) as archive:
                        for name in archive.namelist():
                            if name.endswith(('.json', '.jsonl')):
                                inspect(archive.read(name), path, name)
                                members += 1
                else:
                    with tarfile.open(path, 'r|gz') as archive:
                        for member in archive:
                            if member.isfile() and member.name.endswith(('.json', '.jsonl')):
                                stream, tail = archive.extractfile(member), b''
                                while chunk := stream.read(1048576):
                                    inspect(tail + chunk, path, member.name)
                                    tail = chunk[-256:]
                                members += 1
            except (OSError, EOFError, tarfile.TarError, zipfile.BadZipFile) as error:
                errors.append(dict(path=relative, error=str(error)))
    known = {
        'run_data/exp118/final-row-20260912-1231.tar.gz',
        'run_data/exp118/final-row-20260913-093217.tar.gz',
        'run_data/exp118/final-row-20260912-1152.tar.gz',
        'run_data/exp118/terminal-targeted-20260912-0810/new-results.tar.gz',
        'run_data/exp118/terminal-targeted-20260912-0810/science-results.tar.gz',
        'run_data/exp120/terminal-evidence-20260913-093218.tar.gz'}
    if matches or {entry['path'] for entry in errors} != known:
        raise ValueError('archive seed collision or unreviewed coverage gap')
    receipt = ROOT / 'run_data/exp118/per-file-closure-20260919/consolidated-validation.json'
    closure = json.loads(receipt.read_text())
    if closure['source'] != '9029647ebcea6483139373231b6e9a3f444180c0b612e7ada7021fd6bad1fc60' or closure['local_rows_revalidated'] != 26:
        raise ValueError('EXP118 replacement metadata not complete')
    for name, expected in closure['files'].items():
        if digest(ROOT / name) != expected:
            raise ValueError('EXP118 retained evidence changed')
    protocol = ROOT / 'run_data/exp120/prepared-repo/lab/public_panel/protocol.py'
    context = ROOT / 'run_data/exp120/prepared-repo/lab/public_panel/bases.json'
    import subprocess
    import sys
    code = "import sys;sys.path.insert(0,'run_data/exp120/prepared-repo');from lab.public_panel.identity import require_source;require_source('708ffbdc9ba7037028c37a610f059fcc81fb75ab72ec7957d9847457398cdbef');from lab.public_panel.protocol import assignment;assert all(assignment(lane,index)['topology_seed'] not in (411,412,413,414) for index in range(7) for lane in ('a','b'))"
    subprocess.run([sys.executable, '-c', code], cwd=ROOT, check=True, timeout=30)
    inspect(context.read_bytes(), context, 'complete EXP120 frozen base identities')
    if matches:
        raise ValueError('replacement metadata seed collision')
    replacement = {str(path.relative_to(ROOT)): digest(path) for path in (receipt, protocol, context)}
    report = dict(archives=inventory, metadata_members=members, seed_matches=matches,
        incomplete_archives=errors, replacement_metadata=replacement,
        resolution='Five partial118 transfers replaced by all26 revalidated raw identities; partial120 transfer identity scope replaced by its source-verified complete14 assignments and frozen bases. No claim of complete120 loss/array validation.')
    frozen(RUN_DIR / 'archive-audit.json', report)
    prior.update(base_hashes=sorted(hashes), topologies=sorted(topologies),
        archive_audit_complete=True, archive_audit=report,
        scope='Local JSON and archive JSON/JSONL metadata; six known partial transfers covered by source-bound registered identity inventories, not ignored. Fresh runtime base/corpus gates remain mandatory.')
    frozen(HERE / 'prior.json', prior)
    print(json.dumps(dict(files=len(prior['files']), archives=len(inventory), members=members,
                          base_hashes=len(hashes), topology_strings=len(topologies))))


if __name__ == '__main__':
    complete()
