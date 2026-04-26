# Fluid Swarm Dynamic Sim

A boids-based fluid dynamics simulation engine for generating animated swarm GIFs.
Originally developed as the dot_swarm / SwarmCity logo generator.

**License**: MIT. See [LICENSE](LICENSE).

**Roadmap**: See [FUTURE_WORK.md](FUTURE_WORK.md) for the 2D→3D generalization path,
including self-driving cars, drone swarms, weather particles, sensor fusion, and
the delineation between this project and `oasis-firmware`.

## Current State

`gen_logo.py` — primary script (640-line full-featured generator):
- Boids simulation with cohesion, separation, alignment, obstacle avoidance
- Jerk + snap constraints for smooth trajectories
- Hermite spline C1-smooth looping (loop position error: 2.10 → 0.0057 px, 99.7% improvement)
- Background image overlay, custom sprite support, color theming
- Outputs: banner GIF (640×240), icon GIF (128×128)

`generate_logo.py` — earlier prototype (kept for reference / ablation)

## Generated Assets

| File | Description |
|---|---|
| `logo.gif` | Wide animated banner (640×240) |
| `logo_black.gif` / `logo_white.gif` | Dark/light variants |
| `icon.gif` / `icon_black.gif` / `icon_white.gif` | Square icons (128×128) |
| `logo.png` | Static PNG (used as GitHub social preview) |
| `dot_swarm_background_text.png` | Background plate — dot pattern + text |
| `*-removebg-preview.png` | Background-removed variants |

## Next: Converging 'O' Animation

**Goal**: Use this engine to generate the Oasis-X loading animation.

**Concept**: Dots spawn at maximum-entropy positions (uniform random across the canvas).
Each frame, they are attracted toward the outline of the letter 'O' as a target attractor.
The attractor field strengthens over time — dots converge from chaos into form.
Once the 'O' is fully formed, it holds briefly, then the dots scatter back (loop).

**Implementation notes**:
- Replace the current `swarm_center` / `swarm_target` attractor with a parametric
  circle attractor: N evenly-spaced target points on a circle of radius R
- Each boid is assigned its nearest target point; alignment force pulls toward it
- Entropy decay: attractor strength ramps from 0 → 1 over first 60 frames
- Hermite spline ensures smooth loop: final frame velocity = initial frame velocity
- Output: `oasis_O.gif` — transparent background, configurable dot color and size

**Parameters to tune**:
```
--boids 80          # one dot per "pixel" on the O outline
--frames 120        # 6 seconds at 20fps
--width 256
--height 256
--target-shape O    # new argument (circle parametric)
--entropy-frames 60 # frames before convergence begins
```

## Research Paper Candidate

The seamless loop technique (jerk/snap constraints + Hermite splines) is the subject
of SWC-008 — a proposed SIGGRAPH 2027 Talks submission.

Key metric: loop position error reduced from 2.10 px → 0.0057 px (99.7% improvement).

See: `oasis-x/.swarm/queue.md` SWC-008 for full paper outline.
