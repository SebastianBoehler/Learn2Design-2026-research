"""Four deterministic, root-distinct proposals for the planned basin screen."""
import math

import numpy as np

from lab.corpus_transfer import transfer_donor


def select_donors(artifact, target_random_values, target_bounds, target_roles):
    bounds = np.asarray(target_bounds, dtype=np.float64)
    candidates = []
    seen = set()
    for donor in artifact['donors']:
        if donor['hash'] in seen:
            raise ValueError('duplicate donor identity')
        seen.add(donor['hash'])
        if not donor['root'] or not math.isfinite(donor['stored_loss']) or donor['stored_loss'] >= 0:
            raise ValueError('invalid donor ancestry or stored loss')
        topology = artifact['topologies'][donor['topology_id']]
        values, mapping = transfer_donor(donor['bounded_values'], topology['bounds'], topology['roles'],
                                         target_random_values, bounds, target_roles)
        if not mapping['matches']:
            continue
        matched = {m['target_index'] for m in mapping['matches']}
        candidates.append({'donor': donor, 'values': values,
            'unit': (values - bounds[0]) / (bounds[1] - bounds[0]),
            'matched': matched, 'mapping': mapping})
    selected, roots = [], set()
    for _ in range(4):
        available = [c for c in candidates if c['donor']['root'] not in roots]
        if not available:
            raise ValueError('fewer than four compatible recorded roots')

        def separation(candidate):
            distances = []
            for previous in selected:
                common = sorted(candidate['matched'] & previous['matched'])
                distances.append(float(np.linalg.norm(candidate['unit'][common] - previous['unit'][common])
                                       / math.sqrt(len(common))) if common else 0.)
            return min(distances) if distances else 0.

        # Coverage first; then max-min RMS distance on shared mapped coordinates.
        # Stored loss is a final tie-break only, never a current feasibility claim.
        chosen = min(available, key=lambda c: (-len(c['matched']), -separation(c),
                                              c['donor']['stored_loss'], c['donor']['hash']))
        selected.append(chosen)
        roots.add(chosen['donor']['root'])
    return [{'donor_hash': c['donor']['hash'], 'root': c['donor']['root'],
             'proposal': c['values'], 'mapping': c['mapping']} for c in selected]
