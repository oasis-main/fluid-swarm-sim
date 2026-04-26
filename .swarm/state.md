# State — fluid-swarm-sim

**Last touched**: 2026-04-25T19:48-04:00 by claude-code (Mike)
**Current focus**: Logo/icon regeneration for dot_swarm. Portfolio-project `.swarm/` now initialised.
**Active items**: (none)
**Blockers**: None
**Ready for pickup**: FSS-001 (Converging-O animation), FSS-002 (swarm programmer UI scoping), FSS-003 (traffic-sim prototype)

---

## Handoff Note

**2026-04-25 (claude-code — logo regen + `.swarm/` bootstrap):**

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

**No `gen_logo.py` source changes this session** — regeneration used existing
parameters. The last substantive engine edit was the Hermite-spline looping
work (loop position error 2.10 → 0.0057 px, documented in README).

**Next most valuable work**: FSS-001 (Converging-O animation) — unblocks
oasis-welcome loading-animation polish.
