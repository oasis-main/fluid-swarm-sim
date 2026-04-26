# State — fluid-swarm-sim

**Last touched**: 2026-04-26T12:20-04:00 by opencode (Mike)
**Current focus**: Public release complete. Roadmap documented.
**Active items**: (none)
**Blockers**: None
**Ready for pickup**: FSS-001 (Converging-O), FSS-004 (Swarm class refactor), FSS-003 (traffic-sim)

---

## Handoff Note

**2026-04-26 (opencode — public repo + MIT + roadmap):**

- **Public GitHub repo created**: https://github.com/oasis-main/fluid-swarm-sim
- **MIT license added** (`LICENSE`)
- **FUTURE_WORK.md written**: 7-phase roadmap from 2D→3D generalization,
  including:
  - Phase 0: Refactor into `Swarm` class (FSS-004)
  - Phase 1: Domain-typed 2D agents (Vehicle2D, Particle, PedestrianLike)
  - Phase 2: 3D lift (Drone, Quadrotor, RainDrop, etc.)
  - Phase 3: Environmental complexity (wind, terrain, weather coupling)
  - Phase 4: Sensors + noise models (lidar, camera, IMU, GNSS)
  - Phase 5: Sensor fusion / SLAM under simulated noise
  - Phase 6: Multi-modal fusion + heterogeneous swarms
  - Phase 7: Closed-loop planning benchmarks
- **Delineation vs oasis-firmware**: captured in memory.md + FUTURE_WORK.md.
  fluid-swarm-sim = world simulation; oasis-firmware = device simulation.

**Previous session (2026-04-25)**:

- Regenerated `icon.gif` and `logo.gif` from `gen_logo.py`; dropped the
  black/white variants entirely (unused by dot_swarm's current README/docs).
  Output sizes: `icon.gif` 486 KB (higher frame count), `logo.gif` 353 KB
  (re-encoded with better compression, down from 8.9 MB).
- Generated assets synced into `dot_swarm/` via its Apr 25 commit `fd1a657`.
- **This `.swarm/` directory created** — previously the project had no
  coordination trail, implicitly nested under dot_swarm's. Now that
  fluid-swarm-sim has an independent product roadmap (self-serve swarm
  programmer + traffic simulation), it owns its own trail.
- Canonical-source decision also recorded in `dot_swarm/.swarm/memory.md`
  (2026-04-25 entry) to prevent confusion for future agents.

**Next most valuable work**: FSS-004 (Swarm class refactor) enables
FSS-001 (Converging-O) and FSS-003 (traffic-sim).
