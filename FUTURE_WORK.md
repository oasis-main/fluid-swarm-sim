# Future Work — fluid-swarm-sim

A roadmap for generalizing this engine from a 2D boids/logo generator into
a domain-agnostic swarm / fluid / agent-path-planning simulator, and for
drawing a clean line between this project and its sibling
`oasis-firmware`.

Status: speculative / design-intent. Items here are **not** yet on the
execution queue (`.swarm/queue.md`) — they are captured so that future
refactors stay coherent.

---

## 1. Scope of the Generalization

Today the engine simulates a single modality: 2D point-agents ("boids")
with cohesion / separation / alignment / custom attractor fields, rendered
as looping GIFs. The target domains listed below all share the same
underlying mathematical substrate (agents or particles moving under
forces, constraints, and stochastic perturbations in a bounded medium),
so generalizing the core should yield one engine that serves:

- Self-driving cars on a road graph (lane-follow, yield, merge)
- Aerial drone swarms in free 3D space (formation flight, coverage)
- Underwater / space multi-body coordination (thrust-limited, 6-DOF)
- Weather particles: rain, snow, dust, ash, pollen
- Granular flows: sand, crowds, evacuations
- Fluid surrogates: smoke, plumes, mist (coarse SPH / particle-in-cell)
- Any agent-path-planning benchmark over a shared world

The common abstractions are **Agent**, **Medium**, **Force/Field**,
**Constraint**, **Sensor**, **Controller**, and **Renderer** — see §3.

---

## 2. Phased Roadmap (2D → 3D → Sensor-Fused → Noisy)

### Phase 0 — Refactor (prerequisite)
(Tracked as FSS-004 in the queue.)

Extract `gen_logo.py` into a reusable `Swarm` class with:
- Normalized units (canvas-independent; world coordinates in meters)
- Renderer abstraction (GIF today; MP4/WebM/headless next; 3D later)
- Callback hooks for per-frame overrides
- Pluggable integrator (Euler today; RK4 / symplectic next)

No dep additions beyond NumPy + Pillow.

### Phase 1 — Domain-typed 2D agents
Introduce an **Agent** abstract base class and subclass it for the
concrete modalities we care about first:

```
Agent (ABC)
├── Boid            # existing — cohesion/separation/alignment
├── Vehicle2D       # kinematic bicycle or unicycle model on a road graph
├── Particle        # passive advection + drag (rain, dust)
└── PedestrianLike  # social-force model (Helbing)
```

Each subclass declares its **state vector type** and **control vector
type** via a typed dataclass (`AgentState`, `AgentControl`). The engine
core only sees `step(agent, world, dt) -> agent'` — polymorphism, not
branching on flags. This is the oriented-object / type-based dispatch the
generalization depends on.

Deliverable: traffic-sim prototype (FSS-003) falls out naturally as a
`Vehicle2D` swarm on a `RoadGraph` medium.

### Phase 2 — 3D lift
Promote `Vec2 → Vec3`. Introduce:

- `Medium3D` with bounded volume, gravity, drag tensor, wind field
- `Agent3D` base class with 6-DOF state (pose + velocity + optionally
  angular velocity) and quaternion orientation
- New subclasses: `Drone`, `Quadrotor`, `FixedWing`, `UnderwaterVehicle`,
  `RainDrop`, `SnowFlake`, `DustMote`
- Renderer: headless by default; optional 3D renderer via a thin adapter
  (Open3D, VPython, or export-to-Blender/USD). Do **not** take a heavy
  rendering dep into the engine core.

Key invariant: the 2D engine must keep working (it's a special case of
3D with Z locked). Covered by regression tests that regenerate
`logo.gif` bit-for-bit.

### Phase 3 — Environmental complexity
Move beyond deterministic attractors to **physically motivated fields**:

- Wind fields (turbulent, gusty, vortex-shed)
- Gravity + buoyancy
- Terrain / occluders (height-field or voxel)
- Mesoscale weather coupling (rain intensity driven by a scalar
  precipitation field, which could itself be fed from oasis-weather)

These plug in as **force sources** implementing a common
`Field.sample(pos, t) -> Vec3` interface. Composition, not a monolithic
"environment" class.

### Phase 4 — Sensors, observation models, noise
Add a typed **Sensor** hierarchy:

```
Sensor (ABC, generic over reading type)
├── RangeFinder      (lidar ray, sonar ping)
├── Camera2D         (projective, pinhole)
├── IMU              (accel + gyro + optional mag)
├── GNSS             (noisy position)
├── WindVane
├── Radar / mmWave
└── ChemSensor       (for dust / smoke concentration)
```

Each sensor takes (agent, world, t) and returns a typed **Reading**
dataclass. A unified `NoiseModel` API lets us inject:
- Additive Gaussian (standard)
- Multiplicative / scale-factor drift
- Quantization (ADC resolution)
- Dropouts (packet loss / blind spots)
- Adversarial / spoofed readings (for robustness benchmarks)

This is the **interface** to `oasis-firmware` (see §4).

### Phase 5 — Sensor fusion and SLAM under simulated noise
Provide reference implementations of:

- **Kalman family**: EKF, UKF, IMM for target tracking
- **Particle filter** (Monte Carlo localization)
- **Graph SLAM** / pose-graph optimization
- **Factor graphs** (GTSAM-style) for multi-agent / multi-sensor

These are consumers of the Sensor API, not part of the engine core.
Published as `fluid_swarm_sim.fusion` submodule. They exist so that
- researchers can benchmark their own fusion stacks against a ground
  truth we own
- `oasis-firmware` can test its on-device SLAM against the same truth

Evaluation harnesses measure ATE (absolute trajectory error), RPE
(relative pose error), track-switch rate, NEES consistency.

### Phase 6 — Multi-modal fusion and heterogeneous swarms
Mixed swarms where different agent classes carry different sensor suites
and share information over a simulated comms channel (with bandwidth,
latency, and packet-loss models). Enables:

- Ground + aerial cooperative mapping
- Rain/snow particles influencing a vehicle swarm's camera readings
- Dust storms degrading IMU-only dead-reckoning, recovered by GNSS

### Phase 7 — Closed-loop planning benchmarks
Once §§4–6 are solid, the engine becomes a benchmark suite for
**agent path planners under sensing uncertainty**:

- MPC, iLQR, MPPI
- RL policies (Gym-compatible env wrapper)
- Classical planners (A*, RRT*, D* Lite) with replanning under
  observation updates
- Swarm-level planners: formation maintenance, task allocation, CBBA

---

## 3. Type-Oriented Core Abstractions

To avoid the usual simulator tar-pit (a `kind` string dispatched in
if/elif branches scattered across the codebase), the refactor commits to:

1. **Abstract base classes** for `Agent`, `Medium`, `Field`, `Sensor`,
   `NoiseModel`, `Controller`, `Renderer`.
2. **Typed dataclasses** for `AgentState`, `AgentControl`, `Reading`,
   `Command`, `Pose`, `Twist`. No dict-of-floats.
3. **Composition over inheritance** for everything except the agent
   taxonomy — e.g. an `Agent` has-a `Controller`, has-a list of
   `Sensor`s, has-a `DynamicsModel`; you don't subclass
   `NoisyCameraDroneWithMPC`.
4. **Static type annotations** throughout, checked with `mypy --strict`
   (or `pyright`). This is where the "type-based programming methods"
   ask from the session lands.
5. **Protocols over concrete classes** where sensible, so external
   implementations (an oasis-firmware sensor driver, a PyTorch
   controller) can participate without importing the engine.

---

## 4. Delineation vs `oasis-firmware`

These two projects have genuine overlap around "simulated physics
impinging on sensors", so the boundary has to be deliberate. The rule:

> **`fluid-swarm-sim` simulates the world. `oasis-firmware` simulates
> the device that lives in the world.**

| Concern | Lives in fluid-swarm-sim | Lives in oasis-firmware |
|---|---|---|
| Ground-truth agent dynamics | ✅ | — |
| Medium / wind / weather fields | ✅ | — |
| Abstract path planning (MPC, RRT, RL) | ✅ | — |
| Swarm emergence / coordination laws | ✅ | — |
| Noise models (as generators) | ✅ | consumer |
| Sensor *model* (ideal geometric readout) | ✅ | — |
| Sensor *driver* (I²C / SPI / UART timing, packet parsing) | — | ✅ |
| ADC / PWM / GPIO simulation | — | ✅ |
| Firmware task scheduling, RTOS, ISRs | — | ✅ |
| On-device signal processing / filtering | — | ✅ |
| On-device SLAM / fusion implementation | — | ✅ |
| Actuator dynamics (motor, servo) | physics only | driver + electrical |
| Hardware-in-the-loop harness | produces world | runs device |
| Circuit / analog simulation | — | ✅ |
| Control-law evaluation (benchmark) | ✅ | — |
| Control-law execution (as firmware) | — | ✅ |

### The contract between them

fluid-swarm-sim exposes a minimal, typed API — call it the **World
Contract**:

```python
class World(Protocol):
    def step(self, dt: float) -> None: ...
    def apply_control(self, agent_id: AgentId, u: AgentControl) -> None: ...
    def sample_sensor(self, agent_id: AgentId, sensor: Sensor) -> Reading: ...
    def ground_truth(self, agent_id: AgentId) -> AgentState: ...
    def time(self) -> float: ...
```

oasis-firmware consumes a `World` implementation when it wants to run
its device simulation against a physically plausible environment.
fluid-swarm-sim consumes firmware only when evaluating an end-to-end
stack (and does so through the same contract in reverse: the device is
a `Controller + Sensor pack` from the engine's perspective).

Neither project imports the other at runtime. They share a small
**interface package** (candidate name: `oasis-sim-contract`, tiny, pure
dataclasses + protocols) that both depend on. This is what keeps the
separation of concerns honest and prevents circular feature-creep.

### Cases that feel ambiguous, resolved

- **"Rain on a drone's camera"** → fluid-swarm-sim owns the rain
  particles, the wetting model, and the resulting image distortion
  *field*. oasis-firmware owns the camera driver, compression, and any
  CV pipeline running on the MCU.
- **"IMU drift over an hour"** → fluid-swarm-sim provides the
  ground-truth trajectory and the noise/drift *generator*. oasis-firmware
  runs the actual IMU driver + on-device fusion and is graded against
  that ground truth.
- **"Collision response"** → fluid-swarm-sim resolves it (world-level).
  oasis-firmware only sees the resulting sensor spike (accelerometer
  impulse) through the World Contract.
- **"Battery / power budget"** → oasis-firmware, full stop. The world
  doesn't care about electrons; it cares about whether the agent can
  still command thrust.

---

## 5. Non-Goals (for this repo)

These belong elsewhere or are explicitly out of scope:

- Photorealistic rendering (use Blender / Unreal / Isaac Sim
  downstream; export USD/glTF if needed)
- Full CFD (Navier-Stokes solvers). We stay in the
  particle-method / SPH-lite regime. For real CFD, bridge out to OpenFOAM.
- Rigid-body contact dynamics at bullet/MuJoCo fidelity. Simple
  collision-response only; for manipulation-grade contact, bridge out.
- On-device firmware code — that is oasis-firmware's domain.
- Electrical simulation — also oasis-firmware.

---

## 6. Research threads seeded by the generalization

- **Seamless-loop for 3D multi-agent animations** — extends the current
  2D Hermite-spline technique (SWC-008) into SO(3) / SE(3). Open
  question: does the loop-error metric (0.0057 px in 2D) have a
  meaningful SE(3) analogue (rotational geodesic distance + positional
  error)?
- **Ground-truth benchmarking of SLAM under simulated weather** —
  publishable dataset if sufficiently calibrated.
- **Emergent-behaviour ablations**: cohesion/separation/alignment are
  one choice of primitives. How do typed dispatch + field composition
  change the phase diagram of emergence?
- **Transfer between simulated and real robotic stacks** via the World
  Contract — a clean test of sim-to-real when the device code
  (oasis-firmware) is literally the same binary on both sides.

---

## 7. When to spin this project out

The project graduates from `oasis-x/portfolio/` into a top-level
division (`FSS`) when any two of the following are true:

- External contributors are landing PRs
- A paying or research customer depends on a tagged release
- The public API (§3) has stabilized enough to promise semver guarantees
- Download / install count is non-trivial (arbitrary threshold: 1k/mo
  PyPI pulls)

Until then, expect breaking changes between minor versions and keep the
dependency surface small.
