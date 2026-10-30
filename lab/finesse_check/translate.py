"""differometor setup (serialized by reference.py) -> equivalent Finesse 3 model (runs in .venv-finesse).

Convention mapping (differometor 0.0.5 -> Finesse 3.0.2, plane waves, lambda = 1064 nm):

  ports        mirror left/right -> p1/p2; beamsplitter and directional_beamsplitter
               left/top/right/bottom -> p1/p2/p3/p4 (differometor reflects left<->top and
               right<->bottom, transmits left<->right, top<->bottom: Finesse p1<->p2, p3<->p4,
               p1<->p3, p2<->p4).  Lasers/squeezers emit from p1.  differometor's circulator
               left->right->bottom->top->left is Finesse's dbs p1->p3->p4->p2->p1 (coupling 1).
  surfaces     differometor stores a normalised reflectivity rho and a loss l:
               R = (1-l) rho, T = (1-l)(1-rho), L = l.  Both codes use r = sqrt(R) e^{+2i phi cos a}
               on side 1 (left/p1), e^{-2i phi cos a} on side 2 and t = i sqrt(T); tuning phi in
               degrees in both.  alpha (45 deg for UIFO beamsplitters) maps to Beamsplitter.alpha.
  spaces       L and nr map directly; both codes treat L as macroscopic (carrier phase 1, sideband
               phase exp(-i 2 pi f nr L / c)).
  lasers       P [W] and phase [deg] map directly (differometor field sqrt(2P), power |E|^2/2 =
               Finesse |a|^2).
  squeezers    db and angle map directly (r = db / (20 log10 e), phase e^{2i angle} in both).
  masses       free_mass(target) -> FreeMass(target.mech, mass); no suspension resonance.
  signals      space_modulation  -> SignalGenerator(space.h, amplitude, phase)   (strain)
               amplitude target   -> SignalGenerator(laser.amp, ...)  amplitude = sqrt(P_laser)
               frequency target   -> SignalGenerator(laser.frq, ...)
  readout      'detector' at a port 'out' -> PowerDetectorDemod1(node, fsig) (complex transfer);
               'qnoised' (non-auxiliary) -> QuantumNoiseDetector(node);
               'qhd'(detector1, detector2, phase) -> DiffQND (below): photocurrent difference of
               two diodes with weight e^{i phase} on the second, the selection vector
               differometor's qhd uses.  The balanced homodyne beamsplitter and its local
               oscillator stay explicit optical components (not Finesse's ideal BHD).
  vacuum       Finesse injects vacuum at every open input and at every loss; differometor at
               open mirror/beamsplitter ports and losses but NOT at open directional-beamsplitter
               ports (see open_dbs_ports()).
"""

import numpy as np
import finesse
from finesse.components import (
    Beamsplitter,
    DirectionalBeamsplitter,
    FreeMass,
    Laser,
    Mirror,
    SignalGenerator,
    Space,
    Squeezer,
)
from finesse.detectors import PowerDetector, PowerDetectorDemod1, QuantumNoiseDetector
from finesse.detectors.general import Detector, NoiseDetector
from finesse.detectors.workspace import DetectorWorkspace
from finesse.components.general import NoiseType

PORTS = {
    "mirror": {"left": "p1", "right": "p2"},
    "beamsplitter": {"left": "p1", "top": "p2", "right": "p3", "bottom": "p4"},
    "directional_beamsplitter": {"left": "p1", "top": "p2", "right": "p3", "bottom": "p4"},
    "laser": {"left": "p1", "right": "p1"},
    "squeezer": {"left": "p1", "right": "p1"},
}
OPTICS = ("laser", "squeezer", "mirror", "beamsplitter", "directional_beamsplitter")


def fname(name):
    """Finesse element names must be identifiers."""
    return "n_" + name.replace("-", "_")


class DiffQND(Detector, NoiseDetector):
    """Quantum noise ASD of I = I(node1) + w I(node2) (w = e^{i phase}), DC photodiodes demodulated
    at fsig.  Same selection vector and normalisation as Finesse's QuantumNoiseDetector (QND0)."""

    def __init__(self, name, node1, node2, phase=180.0):
        Detector.__init__(self, name, node1, dtype=np.float64, unit="W/sqrt(Hz)", label="ASD")
        NoiseDetector.__init__(self, NoiseType.QUANTUM)
        self.nodes2 = (node1, node2)
        self.weight = np.exp(1j * np.radians(phase))
        self._request_selection_vector(name)

    def _has_sources(self):
        return False

    def _get_workspace(self, sims):
        return None if sims.signal is None else DiffQNDWorkspace(self, sims)


class DiffQNDWorkspace(DetectorWorkspace):
    def __init__(self, owner, sim):
        super().__init__(owner, sim, needs_noise=True)
        self.rhs_index = owner._requested_selection_vectors[owner.name]
        self.set_output_fn(DiffQNDWorkspace.output)

    def fill_selection_vector(self):
        sig, car = self.sim.signal, self.sim.carrier
        M = sig.M()
        n = M.num_equations
        s = np.zeros(n, complex)
        freqs = sig.optical_frequencies
        for w, node in zip((1.0, self.owner.weight), self.owner.nodes2):
            for i in range(freqs.size):
                fs = freqs.get_info(i)
                fc = car.optical_frequencies.get_info(fs["audio_carrier_index"])
                idx = sig.field(node, fs["index"], 0)
                c = car.get_out(node, fc["index"], 0) * np.sqrt(2)
                s[idx] += w * c if fs["audio_order"] > 0 else np.conj(w * c)
        self.s = s
        for i in range(n):
            M.set_rhs(i, s[i], self.rhs_index)

    def get_source_selection_vector(self):
        return None

    def set_covariance_matrix(self, v, name):
        self.cov = np.array(v, copy=True)

    def output(self):
        st = self.sim.model_settings
        rtn = 2 * np.sum(np.real(self.cov * np.conj(self.s)))
        return np.sqrt(st.UNIT_VACUUM * rtn * 6.62607015e-34 * st.f0 * 0.25)


def port_node(model, comp_name, comp_type, port, direction):
    p = getattr(model.get(fname(comp_name)), PORTS[comp_type][port])
    return p.o if direction == "out" else p.i


def build_model(setup, with_power_detectors=False):
    """Finesse model of one serialized differometor setup.  Returns (model, info)."""
    nodes, edges = setup["nodes"], setup["edges"]
    m = finesse.Model()
    m.lambda0 = 1064e-9
    for name, d in nodes.items():
        c, p = d["component"], d["properties"]
        if c == "laser":
            m.add(Laser(fname(name), P=p["power"], phase=p["phase"]))
        elif c == "squeezer":
            m.add(Squeezer(fname(name), db=p["db"], angle=p["angle"]))
        elif c in ("mirror", "beamsplitter"):
            loss, rho = p["loss"], p["reflectivity"]
            kw = dict(R=(1 - loss) * rho, T=(1 - loss) * (1 - rho), L=loss, phi=p["tuning"])
            if c == "mirror":
                m.add(Mirror(fname(name), **kw))
            else:
                m.add(Beamsplitter(fname(name), alpha=p["alpha"], **kw))
        elif c == "directional_beamsplitter":
            m.add(DirectionalBeamsplitter(fname(name)))
    for name, d in nodes.items():
        if d["component"] == "free_mass":
            m.add(FreeMass(fname(name), m.get(fname(d["target"])).mech, mass=d["properties"]["mass"]))
    for key, e in edges.items():
        s, t = e["source"], e["target"]
        ps = getattr(m.get(fname(s)), PORTS[nodes[s]["component"]][e["source_port"]])
        pt = getattr(m.get(fname(t)), PORTS[nodes[t]["component"]][e["target_port"]])
        m.add(
            Space(
                "s_" + key.replace("-", "_"),
                ps,
                pt,
                L=e["properties"]["length"],
                nr=e["properties"]["refractive_index"],
            )
        )
    m.fsig.f = 1.0
    info = dict(signals=[], detectors=[], qnoise=[])
    for name, d in nodes.items():
        if d["component"] != "signal":
            continue
        p, tgt = d["properties"], d["target"]
        if d.get("target_property") == "amplitude":
            node = m.get(fname(tgt)).amp.i
        elif d.get("target_property") == "frequency":
            node = m.get(fname(tgt)).frq.i
        else:
            node = m.get("s_" + tgt.replace("-", "_")).h.i
        m.add(SignalGenerator("g_" + fname(name), node, amplitude=p["amplitude"], phase=p["phase"]))
        info["signals"].append(name)
    det_nodes = {}
    for name, d in nodes.items():
        if d["component"] in ("detector", "qnoised"):
            det_nodes[name] = port_node(m, d["target"], nodes[d["target"]]["component"], d["port"], d["direction"])
        if d["component"] == "detector":
            m.add(PowerDetectorDemod1("sig_" + fname(name), det_nodes[name], f=m.fsig.f.ref, phase=None))
            m.add(PowerDetector("dc_" + fname(name), det_nodes[name]))
            info["detectors"].append(name)
    for name, d in nodes.items():
        if d["component"] == "qnoised" and not d.get("auxiliary", False):
            m.add(QuantumNoiseDetector("qn_" + fname(name), det_nodes[name]))
            info["qnoise"].append(name)
        if d["component"] == "qhd":
            m.add(
                DiffQND(
                    "qn_" + fname(name),
                    det_nodes[d["detector1"]],
                    det_nodes[d["detector2"]],
                    phase=d["properties"]["phase"],
                )
            )
            info["qnoise"].append(name)
    if with_power_detectors:
        info["power_ports"] = add_power_detectors(m, nodes)
    return m, info


def add_power_detectors(m, nodes):
    """DC power detectors at every in/out node of every mirror, beamsplitter and circulator,
    keyed like differometor's port_to_index ('node.port.in')."""
    keys = []
    for name, d in nodes.items():
        c = d["component"]
        if c not in ("mirror", "beamsplitter", "directional_beamsplitter"):
            continue
        for port in PORTS[c]:
            for direction in ("in", "out"):
                key = f"{name}.{port}.{direction}"
                m.add(PowerDetector("pw_" + fname(key.replace(".", "__")), port_node(m, name, c, port, direction)))
                keys.append(key)
    return keys


def open_dbs_ports(setup):
    """Directional-beamsplitter ports with no space attached (differometor injects no vacuum there)."""
    used = {(e["source"], e["source_port"]) for e in setup["edges"].values()}
    used |= {(e["target"], e["target_port"]) for e in setup["edges"].values()}
    return [
        f"{n}.{p}"
        for n, d in setup["nodes"].items()
        if d["component"] == "directional_beamsplitter"
        for p in PORTS["directional_beamsplitter"]
        if (n, p) not in used
    ]
