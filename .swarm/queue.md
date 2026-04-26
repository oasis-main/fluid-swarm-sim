# Queue — fluid-swarm-sim

Items listed in priority order within each section.
Item IDs: `FSS-<NNN>` — assigned sequentially, never reused.

---

## Active

(none)

## Pending

- [ ] [FSS-001] [OPEN] Converging-O animation for Oasis-X loading surface
      priority: high | project: oasis-welcome polish
      notes: Spec in README.md. Dots spawn at max-entropy positions (uniform
             random across canvas). Each frame, attracted toward letter-O
             outline as a parametric circle attractor (N evenly-spaced target
             points, radius R). Attractor strength ramps 0→1 over first 60
             frames (entropy decay). Hermite spline ensures C1 loop.
             Output: `oasis_O.gif` — transparent background, configurable
             dot color and size.
             New CLI args:
               --target-shape O     (parametric circle)
               --entropy-frames 60  (pre-convergence window)
               --boids 80           (one dot per pixel on the O outline)
               --frames 120         (6 s @ 20 fps)
               --width/--height 256
             Blocks: oasis-welcome v1 loading-state polish.

- [ ] [FSS-002] [OPEN] Scope the self-serve swarm programmer
      priority: medium | project: product-incubation
      notes: Interactive UI (web, probably JS/WebGL or Pyodide) where a user
             can:
               - Pick/edit a target shape (circle, polygon, letterform, SVG)
               - Tune boid parameters (cohesion / separation / alignment /
                 jerk-limit / snap-limit / Hermite strength) and see loop
                 error update in real time
               - Export the seamless GIF/MP4/WebM
             Pre-work:
               1. Refactor `gen_logo.py` into a clean `Swarm` class with
                  normalised units (canvas-independent) — same refactor as
                  SWC-009 Phase 2, can share code
               2. Decide transport: Pyodide+WASM vs JS port vs server-side
                  endpoint (latency vs maintenance tradeoff)
               3. Pricing/access model — oasis-x subscription tier? Standalone?

- [ ] [FSS-003] [OPEN] Traffic simulation prototype (swarm engine repurposed)
      priority: medium | project: product-incubation
      notes: Replace the circular/shape attractor with a road-graph attractor.
             Each boid follows a path through a directed graph with:
               - Lane-follow constraint (stays on its side of the centerline)
               - Intersection yield rules (stop / yield / green-light pass)
               - Speed limits per edge
               - Simple car-following distance (separation, extended)
             Jerk/snap constraints still apply — produces smoothly animated
             traffic without per-vehicle simulation code.
             Adjacent prior work: `Motorist_Data_Network/`,
             `MobilityDataNetwork/` in Runes root. Could consume real road
             graphs from those projects.

- [ ] [FSS-004] [OPEN] Refactor `gen_logo.py` into reusable `Swarm` class
      priority: medium | project: engine
      notes: Shared with dot_swarm's SWC-009 Phase 2. Normalised units,
             callback hooks for per-frame render overrides, renderer
             abstraction (GIF today, MP4/WebM later). Zero deps beyond
             NumPy + Pillow. Publish path TBD (PyPI standalone vs internal
             oasis-x util).

- [ ] [FSS-005] [OPEN] Ablation study for seamless-loop technique (SWC-008 support)
      priority: low | project: research
      notes: Remove each constraint (jerk-only / snap-only / no Hermite /
             no trajectory capture) and measure (a) loop position error and
             (b) a perceptual score (user study or CLIP-sim proxy).
             Data for the SIGGRAPH Talks short paper. Depends on FSS-004
             for a clean eval harness. Paper owner remains dot_swarm
             (SWC-008).

## Done

(none yet in this trail — bootstrap on 2026-04-25)
