# Context — fluid-swarm-sim

**Level**: Division (oasis-x portfolio project)
**Division code**: FSS
**Last updated**: 2026-04-25

## What This Division Is

**Fluid Swarm Dynamic Sim** — a boids-based fluid-dynamics simulation engine,
originally built as the dot_swarm / SwarmCity logo generator (`gen_logo.py`).
It is now an oasis-x **portfolio project** with a larger product roadmap:

1. **Today**: logo/icon GIF generator consumed by dot_swarm and (eventually)
   other oasis-x surfaces (oasis-welcome loading animations, etc.).
2. **Near-term goal — self-serve swarm programmer**: expose the boids
   primitives (cohesion, separation, alignment, custom attractor fields,
   jerk/snap constraints, Hermite-spline looping) as a user-facing editor so
   designers / engineers can specify a target pattern and get a clean seamless
   animation out without writing Python.
3. **Near-term goal — traffic simulation tool**: repurpose the same swarm
   engine with road-graph attractors, lane-following constraints, and
   intersection yield rules to simulate urban traffic flow. Natural fit for
   mobility-adjacent work (Motorist_Data_Network, MobilityDataNetwork).

## Architecture Constraints

1. **Pure Python + Pillow + NumPy**: no heavy ML deps. The engine must remain
   trivially embeddable (e.g. in a web Pyodide build or server-side endpoint).
2. **Deterministic output**: given a seed + parameter set, the generated GIF
   must be byte-identical across runs. Needed for CI-based regeneration of
   logo assets.
3. **Seamless loop is a first-class concern**: jerk constraint, snap
   constraint, trajectory capture, and Hermite C1 approach are the core
   contribution (loop position error 2.10 → 0.0057 px, 99.7 % improvement).
   Do not degrade loop quality for new features without measuring.
4. **Canonical source of truth for the engine**: this directory, not
   `dot_swarm/`. dot_swarm consumes the generated assets only.
5. **Portfolio hygiene**: sits under `oasis-x/portfolio/` alongside other
   incubating product ideas. When/if it graduates to a standalone product
   it moves to a top-level division.

## Current Focus Areas

1. **Logo generation (stable)**: `gen_logo.py` used to regenerate dot_swarm's
   `icon.gif` + `logo.gif`. Last regen 2026-04-25.
2. **"Converging O" animation (planned)**: generate the Oasis-X loading
   animation — dots spawn at max entropy, attract toward letter-O outline,
   form, hold, scatter. Spec in `README.md`. Blocks downstream oasis-welcome
   polish.
3. **Self-serve swarm programmer (roadmap)**: interactive parameter UI,
   shape library (circle, polygon, letterform, custom SVG), export controls.
4. **Traffic simulation (roadmap)**: road-graph attractor, lane-follow
   constraint, intersection rules. Ties into Motorist_Data_Network.

## Key Files

- `gen_logo.py` — primary engine (~640 lines): boids + jerk/snap + Hermite
  looping + obstacle avoidance + sprite/color theming. Outputs 640×240 banner
  and 128×128 icon GIFs.
- `generate_logo.py` — earlier prototype, kept for reference/ablation.
- `README.md` — engine docs + "Converging O" spec + roadmap notes.
- `logo.gif`, `icon.gif` — current canonical assets shipped to dot_swarm.
- `dot_swarm_background_text.png` + `*-removebg-preview.png` variants —
  background plates used by the generator.

## Related

- `dot_swarm/.swarm/` — consumes the generated GIFs. Do not edit engine code
  there; edit here and regenerate.
- `oasis-x/.swarm/queue.md` — SWC-008 (SIGGRAPH Talks candidate paper on the
  seamless-loop technique). Engine evolution papers accrue here.
- `oasis-x/.swarm/memory.md` — for cross-division decisions touching this
  project.
