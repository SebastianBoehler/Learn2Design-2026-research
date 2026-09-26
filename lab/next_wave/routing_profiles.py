"""Charged R probe batches and parent-preserving child installation."""
import numpy as np
from .routing_operator import proposals, powers, choose, retain, TIMES, CAP, GROUPS


def is_open(r, obj, started):
    return not obj.budget_exceeded and r.spent+float(obj.time_elapsed)-started < CAP


def stage(r, obj, parent, episode, slot, started):
    proposed = proposals(parent['x'], r.ctx, episode)
    if len(proposed) == 1:
        return None
    xs, losses, feasible, penalties, times, counts = [], [], [], [], [], []
    power = {k: [] for k in GROUPS}
    overrun = 0.
    for offset in range(0, len(proposed), 8):
        if not is_open(r, obj, started):
            break
        part = proposed[offset:offset+8]
        points = np.concatenate((part, np.repeat(part[-1:], 8-len(part), axis=0)))
        before, count = float(obj.time_elapsed), int(obj.eval_count)
        loss, aux = obj.vmap_value_aux(points)
        if int(obj.eval_count)-count != 8:
            if obj.budget_exceeded and int(obj.eval_count) == count:
                break
            raise ValueError('R probe call accounting differs')
        arrays, _ = powers(aux, r.ctx['thresholds'], 8)
        xs.append(points); losses.append(np.asarray(loss)); feasible.append(np.asarray(aux['is_feasible']))
        penalties.append(np.asarray(aux['penalty']))
        for k in GROUPS:
            power[k].append(arrays[k])
        times.append([before, float(obj.time_elapsed), float(obj.time_steps[-1])])
        counts.append(len(part))
        overrun = max(overrun, r.spent+float(obj.time_elapsed)-started-CAP)
    if not xs:
        return None
    x, loss, flags = np.concatenate(xs), np.concatenate(losses), np.concatenate(feasible).astype(bool)
    pv = {k: np.concatenate(power[k]) for k in GROUPS}
    _, utilization = powers({'power_values': pv}, r.ctx['thresholds'], len(x))
    eligible = np.concatenate([np.arange(8) < n for n in counts])
    eligible &= np.repeat(np.asarray(times)[:, 2] <= 14400., 8)
    chosen = choose(x, loss, flags, utilization, eligible, r.ctx)
    number = len(r.audit['stages'])
    arrays = dict(parent_x=parent['x'], parent_m=parent['m'], parent_v=parent['v'],
        parent_age=parent['age'], parent_loss=np.array(parent['loss']), candidates=proposed,
        x=x, loss=loss, feasible=flags, penalty=np.concatenate(penalties),
        utilization=utilization, eligible=eligible, times=np.asarray(times),
        requested=np.asarray(counts), selected=np.array(chosen), **{'power_'+k: v for k, v in pv.items()})
    artifact = retain(r.directory, f'r-probe-{number:02d}.npz', arrays)
    r.audit['stages'].append(dict(episode=episode, parent_slot=slot, lineage=parent['lineage'],
        parent_step=parent['step'], parent_seconds=parent['seconds'], parent_call_index=parent['call_index'], artifact=artifact,
        selected=chosen, accepted=bool(chosen), cap_overrun_seconds=overrun, reason='accepted' if chosen else 'no_qualified_child'))
    if not chosen:
        return None
    return dict(x=x[chosen].copy(), loss=float(loss[chosen]), parent=parent,
                stage=number, parent_slot=slot)


def episode(r, obj, X, m, v, best_x, best_merit, step):
    import jax.numpy as jnp
    started = float(obj.time_elapsed)
    number = r.next_episode
    available = [i for i, a in enumerate(r.archives) if a is not None]
    parents = sorted(available, key=lambda i: (r.archives[i]['loss'], i))[:4]
    # The candidate set is frozen before probing: children cannot become parents.
    chosen = [r.archives[i].copy() for i in parents]
    before = dict(x=np.asarray(X).copy(), m=np.asarray(m).copy(), v=np.asarray(v).copy(),
        age=r.age.copy(), lineage=r.lineage.copy(), until=r.until.copy(), protect=r.protect.copy(),
        best_x=best_x.copy(), best_merit=best_merit.copy())
    archive_losses = np.array([a['loss'] if a is not None else np.inf for a in r.archives])
    archive_arrays = {key: np.stack([a[key] if a is not None else np.full(r.age.shape[1], np.nan)
                                    for a in r.archives]) for key in ('x', 'm', 'v', 'age')}
    current = r.current_merit.copy()
    available_slots = [i for i in range(16) if i not in parents and r.protect[i] <= started]
    available_slots.sort(key=lambda i: (-current[i], i))
    children = []
    for slot, parent in zip(parents, chosen):
        if is_open(r, obj, started):
            child = stage(r, obj, parent, number, slot, started)
            if child is not None:
                children.append(child)
    x, mm, vv = before['x'].copy(), before['m'].copy(), before['v'].copy()
    installed = []
    for child, slot in zip(children, available_slots):
        parent = child['parent']
        mask = child['x'] != parent['x']
        if mask.sum() != 1 or np.flatnonzero(mask)[0] not in r.ctx['reflectivity']:
            raise ValueError('R child changes unexpected coordinates')
        x[slot], mm[slot], vv[slot], r.age[slot] = child['x'], parent['m'], parent['v'], parent['age']
        mm[slot, mask], vv[slot, mask], r.age[slot, mask] = 0., 0., 0
        now = float(obj.time_elapsed)
        r.until[slot] = np.where(mask, now+300., 0.)
        r.protect[slot] = now+600.
        r.lineage[slot] = r.next_lineage
        r.next_lineage += 1
        r.archives[slot] = None
        best_x[slot], best_merit[slot] = child['x'], child['loss']
        r.install_pending.add(slot)
        installed.append(dict(slot=slot, stage=child['stage'], parent_slot=child['parent_slot'],
            parent_lineage=parent['lineage'], lineage=int(r.lineage[slot]),
            coordinate=int(np.flatnonzero(mask)[0]), seconds=now, release=now+300., protected_until=now+600.))
    after = dict(x=x, m=mm, v=vv, age=r.age.copy(), lineage=r.lineage.copy(),
        until=r.until.copy(), protect=r.protect.copy(), best_x=best_x.copy(), best_merit=best_merit.copy())
    artifact = r.save('episode', **{key+'_'+phase: val for phase, state in
        (('before', before), ('after', after)) for key, val in state.items()},
        parent_slots=np.asarray(parents, int), replacement_order=np.asarray(available_slots, int), current_merit=current,
        archive_losses=archive_losses, **{'archive_'+k: v for k, v in archive_arrays.items()})
    r.audit['episodes'].append(dict(episode=number, scheduled=TIMES[number], started=started,
        finished=float(obj.time_elapsed), spent_before=r.spent, step=step, artifact=artifact,
        installed=installed, capped=not is_open(r, obj, started)))
    return jnp.asarray(x), jnp.asarray(mm), jnp.asarray(vv), best_x, best_merit
