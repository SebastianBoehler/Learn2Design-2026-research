"""An explicit short diagnostic stop without compressing the four-hour schedule."""
from dfbench import Objective


class PrefixObjective(Objective):
    @property
    def budget_exceeded(self):
        return super().budget_exceeded or self.time_elapsed >= 5400


def objective_factory(stage, arm_index, *, panel_start=None):
    if stage == 'confirmation' and not callable(panel_start):
        raise ValueError('confirmation requires its scored coordinator')
    base = PrefixObjective if stage == 'diagnostic' else Objective
    class CampaignObjective(base):
        def start_logging(self, *args, **kwargs):
            from .deadline import require_score_admission
            require_score_admission(stage, arm_index)
            from datetime import datetime, timezone
            self.scoring_started_at = datetime.now(timezone.utc).isoformat()
            result = super().start_logging(*args, **kwargs)
            if stage == 'confirmation':
                self.panel_coordination = panel_start(self.scoring_started_at)
            return result
    return CampaignObjective
