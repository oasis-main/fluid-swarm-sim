# Memory — fluid-swarm-sim

Append-only. Non-obvious decisions, constraints, and rationale.
Format: `## <ISO8601-date> — <topic> (<agent-id>)`

---

## 2026-04-25 — fluid-swarm-sim is an oasis-x portfolio project, not a dot_swarm subproject (human-ML + claude-code)

**Decision**: This directory is the canonical home for the boids engine;
dot_swarm consumes the generated GIFs only.

**Why**: The roadmap has diverged from logo generation. fluid-swarm-sim is
being extended into:
1. A self-serve swarm programmer (interactive parameter UI, shape library,
   export controls) — a standalone product with its own users
2. A traffic simulation tool (road-graph attractor, lane-follow constraints,
   intersection rules) — adjacent to Motorist_Data_Network and
   MobilityDataNetwork

Keeping it under `oasis-x/portfolio/` avoids conflating dot_swarm's
coordination-protocol scope with a general-purpose simulation product.

**Practical implication**:
- Engine code changes happen here; dot_swarm only gets regenerated GIFs
- SWC-008 (SIGGRAPH Talks paper on the seamless-loop technique) stays
  associated with dot_swarm for historical/authorship reasons, but the
  engine work that underwrites it continues in this repo
- When/if this project graduates to a standalone product, it moves to a
  top-level division (new `FSS` codebase repo)

---

## 2026-04-25 — Drop black/white logo variants (human-ML + claude-code)

**Decision**: Keep only the themed `icon.gif` + `logo.gif`. Remove
`icon_black.gif`, `icon_white.gif`, `logo_black.gif`, `logo_white.gif` from
the source tree.

**Why**: Nothing in dot_swarm's README, docs, or packaging references the
black/white variants. They accumulated during early brand exploration and
were never pruned. The current branded assets work on both dark and light
GitHub / site backgrounds.

**Tradeoff**: If a future dark-mode-strict deployment needs a white-on-
transparent icon, regenerate from `gen_logo.py` with `--theme light-on-
dark` (or similar). The engine still supports arbitrary theming; we just
stopped committing the alternate outputs.

---

## Seamless loop technique — reference numbers

Loop position error reduced from **2.10 px → 0.0057 px** (99.7 %
improvement) by combining:

1. Jerk constraint (limits da/dt) — borrowed from minimum-jerk trajectory
   planning (Flash & Hogan 1985)
2. Snap constraint (limits d²a/dt²) — additional smoothness for perceptual
   quality
3. Trajectory-capture looping — record launch-phase positions, use them as
   a landing attractor in the final frames
4. Hermite spline C1-smooth final approach — velocity-continuous return to
   the origin point

This is the SWC-008 paper's core contribution. Ablation study (removing each
constraint and measuring loop error + perceptual score) is the main
outstanding research-side work.

---

## 2026-04-26 — Public GitHub repo + MIT license + FUTURE_WORK.md roadmap (opencode)

**Decision**: Published as `oasis-main/fluid-swarm-sim` under MIT license.
Added `FUTURE_WORK.md` documenting the 2D→3D generalization roadmap and
the delineation vs `oasis-firmware`.

**Why**: The project has matured enough to be a public portfolio piece.
The roadmap captures the intended expansion (self-driving cars, drone
swarms, weather particles, sensor fusion, SLAM benchmarks) so future
contributors understand the direction.

**Delineation vs oasis-firmware** (key insight):

| fluid-swarm-sim | oasis-firmware |
|---|---|
| Simulates the **world**: agents, media, fields, dynamics | Simulates the **device**: circuit, sensors, firmware |
| Kinematic/dynamic ensembles | Cyber-physical device details |
| Idealized or noise-injected state | ADC, SPI, I²C, RTOS, interrupts |
| Path planning, swarm emergence, collision | Signal processing, on-device SLAM |
| Owns ground truth | Consumes ground truth via World Contract |

The contract between them is a typed `World` protocol:

```python
class World(Protocol):
    def step(self, dt: float) -> None: ...
    def apply_control(self, agent_id: AgentId, u: AgentControl) -> None: ...
    def sample_sensor(self, agent_id: AgentId, sensor: Sensor) -> Reading: ...
    def ground_truth(self, agent_id: AgentId) -> AgentState: ...
```

Neither project imports the other at runtime. They share a tiny
`oasis-sim-contract` interface package if needed.

**Practical implication**:
- Physically plausible simulations of swarms/flows stay here.
- Detailed sensor/actuator/firmware simulation stays in oasis-firmware.
- HIL/SIL integration uses the World Contract as the bridge.
