const DEFAULT_STATE = Object.freeze({
  chapter: "overview",
  selectedTopology: 147,
  coordinateZ: 0,
  physicalTheta: 0.5,
  currentFeasible: true,
  currentPoint: Object.freeze([1.1, -0.4]),
  archivePoint: Object.freeze([-0.8, 0.6]),
  archiveLoss: -0.42,
  gradient: Object.freeze([0.55, -0.35]),
  firstMoment: Object.freeze([0.3, -0.2]),
  secondMoment: Object.freeze([0.09, 0.04]),
  adamStep: 37,
  clockFraction: 0.6,
  resetAction: "continue",
  evidenceAvailable: false,
  answers: Object.freeze({}),
});

let learnerState = DEFAULT_STATE;
const listeners = new Set();

export function createLearnerState(seed = 147) {
  return { ...DEFAULT_STATE, selectedTopology: seed, answers: {} };
}

export function getState() {
  return learnerState;
}

export function resetState(seed = 147) {
  learnerState = createLearnerState(seed);
  return learnerState;
}

export function subscribe(listener) {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

export function updateState(patch) {
  for (const key of Object.keys(patch)) {
    if (!(key in DEFAULT_STATE)) throw new Error(`unknown learner state field: ${key}`);
  }
  learnerState = { ...learnerState, ...patch };
  listeners.forEach((listener) => listener(learnerState));
  return learnerState;
}

export function validateEvidenceBundle(bundle) {
  if (!bundle || bundle.schema_version !== 2) throw new Error("unsupported evidence schema version");
  for (const name of ["exp051", "exp052_053", "exp055", "exp065"]) {
    if (!bundle.datasets || !(name in bundle.datasets)) throw new Error(`missing dataset: ${name}`);
  }
  return bundle;
}
