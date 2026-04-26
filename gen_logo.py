#!/usr/bin/env python3
"""
Generate animated GIF logos for dot_swarm.

Usage:
    python gen_logo.py                          # default hexagon-text background
    python gen_logo.py --bg path/to/image.png   # overlay swarm on any image

Outputs:
    logo.gif   – wide animated banner (640×240)
    icon.gif   – square animated icon (128×128)
"""

import argparse
import math
import random
import numpy as np
from collections import deque
from PIL import Image, ImageDraw

# ── CLI ───────────────────────────────────────────────────────────────────────
parser = argparse.ArgumentParser()
parser.add_argument("--bg", default=None,
                    help="Path to a background image (overrides hex-text default)")
parser.add_argument("--frames",  type=int, default=120)
parser.add_argument("--fps",     type=int, default=20)
parser.add_argument("--boids",       type=int,   default=90)
parser.add_argument("--width",       type=int,   default=640)
parser.add_argument("--height",      type=int,   default=240)
parser.add_argument("--sprite",      default=None,
                    help="PNG or GIF sprite to replace dots (transparency preserved)")
parser.add_argument("--sprite-size", type=int,   default=None,
                    help="Sprite diameter in px (default: 4 × DOT_R)")
parser.add_argument("--dot-color",   default="#000000",
                    help="Dot fill colour as #RRGGBB (default black)")
parser.add_argument("--bg-fill",     default=None,
                    help="Composite transparent bg PNGs over this solid colour instead of preserving transparency (e.g. #ffffff)")
parser.add_argument("--out",         default="logo.gif",
                    help="Output filename for the logo GIF (default logo.gif)")
parser.add_argument("--out-icon",    default="icon.gif",
                    help="Output filename for the icon GIF (default icon.gif)")
parser.add_argument("--outlined",    action="store_true",
                    help="Render shapes as white fill with thin black outlines on a "
                         "fully transparent background. Works in both dark and light "
                         "markdown/GitHub viewing. Overrides --bg and --dot-color.")
parser.add_argument("--outline-width", type=int, default=1,
                    help="Outline stroke width in px when --outlined (default 1)")
args = parser.parse_args()

W, H       = args.width, args.height
FPS        = args.fps
N_FRAMES   = args.frames
N_BOIDS    = args.boids
DOT_R      = 3.5

# ── 5×9 pixel-font bitmaps ────────────────────────────────────────────────────
FONT = {
    'D': [0b11110,0b10001,0b10001,0b10001,0b10001,0b10001,0b10001,0b10001,0b11110],
    'O': [0b01110,0b10001,0b10001,0b10001,0b10001,0b10001,0b10001,0b10001,0b01110],
    'T': [0b11111,0b00100,0b00100,0b00100,0b00100,0b00100,0b00100,0b00100,0b00100],
    'S': [0b01111,0b10000,0b10000,0b10000,0b01110,0b00001,0b00001,0b00001,0b11110],
    'W': [0b10001,0b10001,0b10001,0b10001,0b10101,0b10101,0b10101,0b01010,0b01010],
    'A': [0b00100,0b01010,0b01010,0b10001,0b10001,0b11111,0b10001,0b10001,0b10001],
    'R': [0b11110,0b10001,0b10001,0b10001,0b11110,0b10100,0b10010,0b10001,0b10001],
    'M': [0b10001,0b11011,0b11011,0b10101,0b10101,0b10001,0b10001,0b10001,0b10001],
    ' ': [0b00000]*9,
}
CHAR_COLS = 5
CHAR_ROWS = 9
CHAR_GAP  = 1
TEXT      = "DOT SWARM"

# ── Helpers ───────────────────────────────────────────────────────────────────
def hex_vertices(cx, cy, r):
    """Flat-top hexagon vertices."""
    return [(cx + r * math.cos(math.radians(60*i)),
             cy + r * math.sin(math.radians(60*i))) for i in range(6)]

def pixel_set(text):
    on = set()
    col = 0
    for ch in text:
        bmp = FONT.get(ch, FONT[' '])
        for ri, row in enumerate(bmp):
            for ci in range(CHAR_COLS):
                if row & (1 << (CHAR_COLS - 1 - ci)):
                    on.add((col + ci, ri))
        col += CHAR_COLS + CHAR_GAP
    return on, col

# ── Background ────────────────────────────────────────────────────────────────
def make_hex_background(w, h):
    HEX_R    = 11
    HEX_H    = HEX_R * math.sqrt(3)
    COL_STEP = HEX_R * 2 * 0.75
    ROW_STEP = HEX_H

    on_pixels, total_cols = pixel_set(TEXT)
    grid_w = total_cols * COL_STEP + HEX_R * 0.5
    grid_h = CHAR_ROWS  * ROW_STEP + HEX_H  * 0.5
    off_x  = (w - grid_w) / 2
    off_y  = (h - grid_h) / 2

    img  = Image.new("RGB", (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    for gc in range(total_cols):
        for gr in range(CHAR_ROWS):
            cx = off_x + gc * COL_STEP + HEX_R
            cy = off_y + gr * ROW_STEP + HEX_H / 2
            if gc % 2 == 1: cy += ROW_STEP / 2
            pts   = hex_vertices(cx, cy, HEX_R - 1)
            is_on = (gc, gr) in on_pixels
            fill  = (10, 10, 10) if is_on else (230, 230, 230)
            out   = (0, 0, 0)    if is_on else (200, 200, 200)
            draw.polygon(pts, fill=fill, outline=out)

    return img

def load_custom_background(path, w, h, fill=None):
    img = Image.open(path)
    if img.mode == "RGBA":
        # Crop to the bounding box of opaque content so the source PNG's
        # transparent padding doesn't shrink the visible area after resize.
        bbox = img.split()[3].getbbox()   # (left, top, right, bottom) of non-transparent pixels
        if bbox:
            img = img.crop(bbox)
        if fill is not None:
            img = img.resize((w, h), Image.LANCZOS)
            bg = Image.new("RGB", img.size, fill)
            bg.paste(img.convert("RGB"), mask=img.split()[3])
            return bg
        img = img.resize((w, h), Image.LANCZOS)
        return img  # keep RGBA — transparent output
    return img.convert("RGB").resize((w, h), Image.LANCZOS)

def rgba_to_gif_frame(frame_rgba, transparent_idx=254):
    """Quantize RGBA frame to palette GIF frame preserving binary transparency.
    Index `transparent_idx` is reserved as the transparent palette entry."""
    alpha   = np.array(frame_rgba.split()[3])
    rgb     = frame_rgba.convert("RGB")
    p       = rgb.quantize(colors=transparent_idx, method=Image.Quantize.MEDIANCUT)
    palette = p.getpalette()
    palette[transparent_idx * 3: transparent_idx * 3 + 3] = [0, 0, 0]
    p.putpalette(palette)
    data = np.array(p)
    data[alpha < 128] = transparent_idx
    result = Image.frombytes("P", frame_rgba.size, data.tobytes())
    result.putpalette(palette)
    return result

def load_sprite_frames(path, size):
    """Load a PNG or animated GIF → list of RGBA Images scaled to size×size.
    Transparency is preserved; each frame is ready for paste() with mask."""
    src = Image.open(path)
    frames = []
    try:
        while True:
            frames.append(src.convert("RGBA").resize((size, size), Image.LANCZOS).copy())
            src.seek(src.tell() + 1)
    except EOFError:
        pass
    if not frames:
        frames = [src.convert("RGBA").resize((size, size), Image.LANCZOS)]
    return frames

def parse_hex_color(hex_str):
    """Parse #RRGGBB or #RGB → (R, G, B) tuple."""
    h = hex_str.lstrip("#")
    if len(h) == 3:
        h = "".join(c*2 for c in h)
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

# ── Boid simulation (main canvas) ─────────────────────────────────────────────
class Boid:
    MAX_SPEED     = 2.8
    MAX_FORCE     = 0.14
    SEP_RADIUS    = 38.0   # keep-apart zone
    ALI_RADIUS    = 75.0   # alignment awareness
    COH_RADIUS    = 95.0   # cohesion awareness
    # Force weights — all pass through steer() so each is capped at MAX_FORCE
    SEP_W         = 2.8    # avoidance: highest priority
    ALI_W         = 1.2    # alignment: flow together
    COH_W         = 0.5    # cohesion: weak, just maintains loose group
    ORBIT_W       = 0.45   # tangential circling around group centre
    WANDER_W      = 1.2    # exploration (fades as inverse of home ramp)
    HOME_KP       = 7.0    # position return gain  (P term)
    HOME_KD       = 3.0    # velocity matching gain (D term) — corrects heading
    HOME_KLANE    = 2.5    # approach-lane gain: pulls onto the correct entry corridor
    HOME_KDIR     = 3.0    # velocity-direction gain: aligns heading with launch vector
    SEP_RETURN_BOOST = 2.0 # extra separation multiplier at return_progress=1 (keeps trajectories clear)
    MAX_JERK      = 0.07   # max |da/dt| per step — limits jerk = d²v/dt²
    MAX_SNAP      = 0.018  # max |d(jerk)/dt| per step — limits snap = d³v/dt³
    TRAJ_FRAC     = 1/3    # fraction of animation recorded as Launch_Path
    WANDER_RADIUS = 20.0
    WANDER_DIST   = 28.0
    WANDER_JITTER = 0.4

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.pos = np.array([random.uniform(0, w), random.uniform(0, h)], dtype=float)
        a = random.uniform(0, 2*math.pi)
        self.vel = np.array([math.cos(a), math.sin(a)]) * random.uniform(1.0, self.MAX_SPEED)
        self.acc = np.zeros(2)
        self.origin     = None   # set by capture_origin() after warmup
        self.origin_vel = None
        self.wander_theta = random.uniform(0, 2*math.pi)
        self.sprite_phase = random.uniform(0, 100)   # per-boid animation offset
        self._rp = 0.0                               # last return_progress (for update)
        self.acc_smooth_prev  = np.zeros(2)   # smooth bundle acc from last step
        self.acc_smooth       = np.zeros(2)   # current smooth bundle acc
        self.jerk_vec_prev    = np.zeros(2)   # jerk vector applied last step (for snap)
        self._jerk_actual     = np.zeros(2)   # jerk applied this step (saved for update)
        self._vel_history  = deque(maxlen=32)  # rolling velocity window (~1.6 s @ 20 fps)
        self._jerk_history = deque(maxlen=32)  # rolling |Δacc_flock| window
        self._vel_history.append(self.vel.copy())
        self.launch_path  = []               # [(pos, vel), …] recorded during Launch phase
        self._approach_spline = None          # lazily computed Hermite spline for final approach

    def capture_origin(self):
        """Record current state as the loop origin (call after warmup)."""
        self.origin     = self.pos.copy()
        self.origin_vel = self.vel.copy()

    def _limit(self, v, mag):
        n = np.linalg.norm(v)
        return v / n * mag if n > mag else v

    def _torus_vec(self, target):
        """Shortest vector from self.pos to target on the torus."""
        dx = target[0] - self.pos[0]
        dy = target[1] - self.pos[1]
        if abs(dx) > self.w / 2: dx -= math.copysign(self.w, dx)
        if abs(dy) > self.h / 2: dy -= math.copysign(self.h, dy)
        return np.array([dx, dy])

    def flock(self, boids, return_progress=0.0):
        sep = np.zeros(2); sc = 0
        ali = np.zeros(2); ac = 0
        coh = np.zeros(2); cc = 0

        for o in boids:
            if o is self: continue
            dv = self._torus_vec(o.pos)
            d  = np.linalg.norm(dv)
            if 0 < d < self.SEP_RADIUS:
                sep += -dv / d; sc += 1        # push away
            if 0 < d < self.ALI_RADIUS:
                ali += o.vel;    ac += 1
            if 0 < d < self.COH_RADIUS:
                coh += dv;       cc += 1        # relative offset, not absolute pos

        def steer(desired):
            n = np.linalg.norm(desired)
            if n == 0: return np.zeros(2)
            return self._limit(desired / n * self.MAX_SPEED - self.vel, self.MAX_FORCE)

        # smooth_t: 0 at start → 1 at end  |  explore_t: exact complement
        t         = return_progress
        smooth_t  = t * t * (3.0 - 2.0 * t)
        explore_t = 1.0 - smooth_t
        ali_scale = 1.0 - return_progress * 0.6          # 1.0 → 0.4 over animation
        # Cohesion + orbit pull toward centre — must reach 0 before home force
        # dominates, otherwise they cause mid-transit center-clustering.
        coh_scale = max(0.0, 1.0 - return_progress / 0.65)

        # ── f_sep: separation — bypasses snap+jerk (immediate collision avoidance) ──
        # Boost during return so trajectory targets don't cause boids to cluster.
        sep_scale = 1.0 + return_progress * self.SEP_RETURN_BOOST
        f_sep = np.zeros(2)
        if sc: f_sep += steer(sep / sc) * self.SEP_W * sep_scale

        # Elastic collision impulse: when boids overlap within half SEP_RADIUS,
        # exchange the normal velocity component (Newtonian equal-mass bounce).
        COLL_R = self.SEP_RADIUS * 0.5
        for o in boids:
            if o is self: continue
            dv   = self._torus_vec(o.pos)
            dist = np.linalg.norm(dv)
            if 0 < dist < COLL_R:
                n       = dv / dist                        # normal: self → other
                rel_vel = np.dot(self.vel - o.vel, n)      # closing speed along n
                if rel_vel < 0:                            # approaching
                    f_sep -= n * rel_vel * self.MAX_FORCE  # repulsive impulse force

        # ── f_smooth: ali + coh + orbit + wander — full snap→jerk pipeline ──
        f_smooth = np.zeros(2)
        if ac:
            av = ali / ac; n = np.linalg.norm(av)
            f_smooth += steer(av / n * self.MAX_SPEED if n else np.zeros(2)) * self.ALI_W * ali_scale
        if cc:
            f_smooth += steer(coh / cc) * self.COH_W * coh_scale
            avg_offset = coh / cc
            tang = np.array([-avg_offset[1], avg_offset[0]])
            f_smooth += steer(tang) * self.ORBIT_W * coh_scale
        if explore_t > 0:
            self.wander_theta += random.uniform(-self.WANDER_JITTER, self.WANDER_JITTER)
            vn = np.linalg.norm(self.vel)
            if vn > 0:
                ahead  = self.pos + (self.vel / vn) * self.WANDER_DIST
                target = ahead + np.array([math.cos(self.wander_theta), math.sin(self.wander_theta)]) * self.WANDER_RADIUS
                f_smooth += steer(self._torus_vec(target)) * self.WANDER_W * explore_t

        # Snap constraint (limits d(jerk)/dt): how fast jerk itself can change
        da_desired = f_smooth - self.acc_smooth_prev
        snap_vec   = da_desired - self.jerk_vec_prev
        snap_mag   = np.linalg.norm(snap_vec)
        if snap_mag > self.MAX_SNAP:
            snap_vec = snap_vec / snap_mag * self.MAX_SNAP
        jerk_vec = self.jerk_vec_prev + snap_vec

        # Jerk constraint (limits da/dt): applied after snap shaping
        jerk_mag = np.linalg.norm(jerk_vec)
        if jerk_mag > self.MAX_JERK:
            jerk_vec = jerk_vec / jerk_mag * self.MAX_JERK

        self.acc_smooth    = self.acc_smooth_prev + jerk_vec
        self._jerk_actual  = jerk_vec.copy()
        self._jerk_history.append(jerk_mag)

        # ── f_home: Launch/Landing trajectory tracking ──────────────────────────
        # Launch_Path  = first TRAJ_FRAC of the animation, recorded at render time.
        # Landing_Path = time-reversed view of Launch_Path:
        #   at frame T-t the attractor waypoint is Launch_Path[t]
        # This guarantees the agent arrives at (origin_pos, origin_vel) at t=T with
        # a natural approach arc, not a sudden endpoint snap.
        f_home = np.zeros(2)
        if self.origin is not None:
            vel_avg   = (np.mean(np.stack(self._vel_history), axis=0)
                         if len(self._vel_history) > 1 else self.vel.copy())
            mean_jerk = np.mean(self._jerk_history) if self._jerk_history else 0.0
            kd_scale  = 1.0 / (1.0 + mean_jerk * 5.0)
            kp_scale  = 1.0 / (1.0 + mean_jerk * 3.0)

            K = len(self.launch_path)
            if K > 0 and return_progress > self.TRAJ_FRAC:
                # Walk Landing_Path backward using a *float* index so the attractor
                # moves continuously (no step-function snap from integer quantisation).
                phase_in_return = (return_progress - self.TRAJ_FRAC) / (1.0 - self.TRAJ_FRAC)
                f_idx  = (1.0 - phase_in_return) * (K - 1)   # float index into launch_path
                traj_idx = max(0, int(f_idx))                 # integer lower bound (for branch)
                APPROACH_H = max(1, K // 6)

                if traj_idx < APPROACH_H:
                    # ── Cubic Hermite spline: C1-smooth final approach ────────────
                    # Lazily computed once per boid; float s gives continuous movement.
                    if self._approach_spline is None:
                        h    = min(APPROACH_H, K - 1)
                        sp0, sv0 = self.launch_path[h]
                        sp1      = self.origin
                        raw      = sp1 - sp0
                        dp       = np.array([
                            (raw[0] + self.w/2) % self.w - self.w/2,
                            (raw[1] + self.h/2) % self.h - self.h/2,
                        ])
                        m0 = sv0             * APPROACH_H
                        m1 = self.origin_vel * APPROACH_H
                        self._approach_spline = (sp0, dp, m0, m1, h)

                    sp0, dp, m0, m1, AH = self._approach_spline
                    s  = (AH - f_idx) / AH              # float 0→1 over the corridor
                    s2 = s * s;  s3 = s2 * s
                    h10 = s3 - 2*s2 + s
                    h01 = 3*s2 - 2*s3
                    h11 = s3 - s2
                    tgt_pos = (sp0 + h10*m0 + h01*dp + h11*m1) % np.array([self.w, self.h])
                    dh10 = 3*s2 - 4*s + 1
                    dh01 = 6*s - 6*s2
                    dh11 = 3*s2 - 2*s
                    tgt_vel = (dh10*m0 + dh01*dp + dh11*m1) / (AH * AH)
                else:
                    # ── Outer trajectory: float-lerp between adjacent waypoints ───
                    idx_lo = traj_idx
                    idx_hi = min(K - 1, idx_lo + 1)
                    alpha  = f_idx - idx_lo            # fractional part [0, 1)
                    p_lo, v_lo = self.launch_path[idx_lo]
                    p_hi, v_hi = self.launch_path[idx_hi]
                    raw_d  = p_hi - p_lo
                    dp_l   = np.array([
                        (raw_d[0] + self.w/2) % self.w - self.w/2,
                        (raw_d[1] + self.h/2) % self.h - self.h/2,
                    ])
                    tgt_pos = (p_lo + alpha * dp_l) % np.array([self.w, self.h])
                    tgt_vel = v_lo + alpha * (v_hi - v_lo)

                pos_err_traj = self._torus_vec(tgt_pos)
                dist_traj    = np.linalg.norm(pos_err_traj)

                # Velocity guidance: blend heading-toward-waypoint (far) with
                # matching waypoint velocity (near)
                blend       = min(dist_traj / 30.0, 1.0)
                toward_tgt  = pos_err_traj / max(dist_traj, 1e-4) * self.MAX_SPEED
                desired_vel = blend * toward_tgt + (1.0 - blend) * tgt_vel
                f_home += steer(desired_vel - vel_avg) * self.HOME_KD * smooth_t * kd_scale

                # Position lock: engages once in the approach corridor
                lock_t = max(0.0, 1.0 - traj_idx / max(APPROACH_H, 1.0))
                f_home += steer(pos_err_traj) * self.HOME_KP * lock_t * kp_scale
            else:
                # Before trajectory is available: simple heading-toward-origin guidance
                pos_err  = self._torus_vec(self.origin)
                pos_dist = np.linalg.norm(pos_err)
                blend       = min(pos_dist / 30.0, 1.0)
                toward_orig = pos_err / max(pos_dist, 1e-4) * self.MAX_SPEED
                desired_vel = blend * toward_orig + (1.0 - blend) * self.origin_vel
                f_home += steer(desired_vel - vel_avg) * self.HOME_KD * smooth_t * kd_scale
                pos_end_t = max(0.0, (smooth_t - 0.8) / 0.2)
                f_home += steer(pos_err) * self.HOME_KP * pos_end_t * kp_scale

        self._rp  = return_progress
        self.acc  = self.acc_smooth + f_sep + f_home

    def update(self):
        self.vel  = self._limit(self.vel + self.acc, self.MAX_SPEED)
        self.vel *= 0.98                                    # gentle damping
        self.pos      = (self.pos + self.vel) % np.array([self.w, self.h])
        self._vel_history.append(self.vel.copy())       # record after vel update
        self.jerk_vec_prev   = self._jerk_actual.copy() # save jerk for snap calc
        self.acc_smooth_prev = self.acc_smooth.copy()   # save acc for jerk calc
        self.acc            *= 0

# ── Icon boid (orbital vortex) ────────────────────────────────────────────────
class IconBoid:
    MAX_SPEED  = 2.2
    MAX_FORCE  = 0.14
    SEP_RADIUS = 14.0
    ALI_RADIUS = 30.0
    COH_RADIUS = 34.0

    def __init__(self, w, h):
        self.w, self.h = w, h
        angle = random.uniform(0, 2*math.pi)
        r     = random.uniform(10, 50)
        cx, cy = w/2, h/2
        self.pos = np.array([cx + math.cos(angle)*r, cy + math.sin(angle)*r], dtype=float)
        tang = np.array([-math.sin(angle), math.cos(angle)], dtype=float)
        self.vel = tang * random.uniform(0.8, self.MAX_SPEED)
        self.acc = np.zeros(2)

    def _limit(self, v, mag):
        n = np.linalg.norm(v)
        return v/n*mag if n > mag else v

    def flock_and_orbit(self, boids):
        sep = np.zeros(2); sc = 0
        ali = np.zeros(2); ac = 0
        coh = np.zeros(2); cc = 0
        cx, cy = self.w/2, self.h/2
        for o in boids:
            if o is self: continue
            d = np.linalg.norm(o.pos - self.pos)
            if 0 < d < self.SEP_RADIUS: sep += (self.pos-o.pos)/d; sc+=1
            if 0 < d < self.ALI_RADIUS: ali += o.vel;              ac+=1
            if 0 < d < self.COH_RADIUS: coh += o.pos;              cc+=1

        def steer(desired):
            n = np.linalg.norm(desired)
            if n == 0: return np.zeros(2)
            return self._limit(desired/n*self.MAX_SPEED - self.vel, self.MAX_FORCE)

        f = np.zeros(2)
        if sc: f += steer(sep/sc) * 2.0
        if ac: av=ali/ac; n=np.linalg.norm(av); f += steer(av/n*self.MAX_SPEED if n else av)
        if cc: f += steer(coh/cc - self.pos)

        to_c = np.array([cx, cy]) - self.pos
        dist = np.linalg.norm(to_c)
        if dist > 0:
            rhat = to_c / dist
            tang = np.array([-rhat[1], rhat[0]])   # CCW tangent
            f += tang * 0.12
            f += rhat * 0.06 * (dist - 42.0) / 42.0   # spring to ring r=42

        self.acc = f

    def update(self):
        self.vel = self._limit(self.vel + self.acc, self.MAX_SPEED)
        self.pos += self.vel
        margin = 8
        for i in range(2):
            sz = [self.w, self.h][i]
            if self.pos[i] < margin:   self.vel[i] += 0.3
            elif self.pos[i] > sz-margin: self.vel[i] -= 0.3
        self.acc *= 0

# ── Draw helpers ──────────────────────────────────────────────────────────────
def draw_boid(draw, pos, vel, r=DOT_R, color=(0,0,0), outline=None, outline_w=1):
    x, y = pos
    if outline is not None:
        draw.ellipse([x-r, y-r, x+r, y+r], fill=color, outline=outline, width=outline_w)
    else:
        draw.ellipse([x-r, y-r, x+r, y+r], fill=color)

def supersampled_icon_frame(boids_list, size=128, scale=4, outlined=False, outline_w=1):
    IS = size * scale
    if outlined:
        # Fully transparent canvas — shapes carry their own outlines
        img  = Image.new("RGBA", (IS, IS), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        for b in boids_list:
            x, y = b.pos[0]*scale, b.pos[1]*scale
            r = 3*scale
            draw.ellipse([x-r, y-r, x+r, y+r],
                         fill=(255,255,255,255),
                         outline=(0,0,0,255),
                         width=outline_w*scale)
            # Tail dot (smaller, also outlined)
            angle = math.atan2(b.vel[1], b.vel[0])
            tx, ty = x - math.cos(angle)*r*1.8, y - math.sin(angle)*r*1.8
            tr = r*0.45
            draw.ellipse([tx-tr, ty-tr, tx+tr, ty+tr],
                         fill=(255,255,255,255),
                         outline=(0,0,0,255),
                         width=max(1, outline_w*scale // 2))

        # Circular mask to clip content to ring interior
        mask = Image.new("L", (IS, IS), 0)
        pad  = 6*scale
        ImageDraw.Draw(mask).ellipse([pad, pad, IS-pad, IS-pad], fill=255)
        # Multiply existing alpha with circular mask (don't overwrite — preserves per-shape transparency)
        import numpy as _np
        ca = _np.array(img.split()[3])
        ma = _np.array(mask)
        merged = ((ca.astype(_np.uint16) * ma.astype(_np.uint16)) // 255).astype(_np.uint8)
        img.putalpha(Image.fromarray(merged))

        # Black ring outline (thin, matches shape outlines)
        ring = Image.new("RGBA", (IS, IS), (0,0,0,0))
        ImageDraw.Draw(ring).ellipse([pad-2, pad-2, IS-pad+2, IS-pad+2],
                                      outline=(0,0,0,255), width=outline_w*scale*2)
        img = Image.alpha_composite(img, ring)

        return img.resize((size, size), Image.LANCZOS)

    # ── Legacy filled mode ────────────────────────────────────────────────────
    img  = Image.new("RGBA", (IS, IS), (255,255,255,255))
    draw = ImageDraw.Draw(img)

    # hex tile background
    hr = 12 * scale
    hh = hr * math.sqrt(3)
    cs = hr * 2 * 0.75
    rs = hh
    for ix in range(-1, int(IS/cs)+2):
        for iy in range(-1, int(IS/rs)+2):
            hcx = ix*cs + hr
            hcy = iy*rs + hh/2
            if ix%2 == 1: hcy += rs/2
            pts = hex_vertices(hcx, hcy, hr - scale)
            draw.polygon(pts, fill=(238,238,238), outline=(205,205,205))

    for b in boids_list:
        x, y = b.pos[0]*scale, b.pos[1]*scale
        r = 3*scale
        draw.ellipse([x-r, y-r, x+r, y+r], fill=(0,0,0,255))
        angle = math.atan2(b.vel[1], b.vel[0])
        tx, ty = x - math.cos(angle)*r*1.8, y - math.sin(angle)*r*1.8
        tr = r*0.45
        draw.ellipse([tx-tr, ty-tr, tx+tr, ty+tr], fill=(50,50,50,255))

    # circular mask
    mask = Image.new("L", (IS, IS), 0)
    pad  = 6*scale
    ImageDraw.Draw(mask).ellipse([pad, pad, IS-pad, IS-pad], fill=255)
    img.putalpha(mask)

    # ring overlay
    ring = Image.new("RGBA", (IS, IS), (0,0,0,0))
    ImageDraw.Draw(ring).ellipse([pad-2, pad-2, IS-pad+2, IS-pad+2],
                                  outline=(0,0,0,255), width=scale*4)
    img = Image.alpha_composite(img, ring)

    return img.resize((size, size), Image.LANCZOS)

# ── Main ──────────────────────────────────────────────────────────────────────
random.seed(42);  np.random.seed(42)

# Background
bg_fill = parse_hex_color(args.bg_fill) if args.bg_fill else None
if args.outlined:
    print("Outlined mode: fully transparent background.")
    bg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
elif args.bg:
    print(f"Loading background: {args.bg}")
    bg = load_custom_background(args.bg, W, H, fill=bg_fill)
else:
    print("Generating hex-text background…")
    bg = make_hex_background(W, H)

# ── Parse rendering options ──────────────────────────────────────────────────
dot_color     = parse_hex_color(args.dot_color)
sprite_size   = args.sprite_size or int(DOT_R * 4)
sprite_frames = []
if args.sprite:
    print(f"Loading sprite: {args.sprite} @ {sprite_size}px…")
    sprite_frames = load_sprite_frames(args.sprite, sprite_size)
    print(f"  {len(sprite_frames)} sprite frame(s) loaded.")
sprite_r = sprite_size // 2   # half-size for centring

# ── Grid initialization: spread boids evenly across canvas with jitter ────────
print("Initialising main boids (grid spread)…")
cols = math.ceil(math.sqrt(N_BOIDS * W / H))
rows = math.ceil(N_BOIDS / cols)
cell_w, cell_h = W / cols, H / rows
boids = []
for i in range(N_BOIDS):
    b = Boid(W, H)
    col, row = i % cols, i // cols
    b.pos = np.array([
        (col + 0.5) * cell_w + random.uniform(-cell_w * 0.3, cell_w * 0.3),
        (row + 0.5) * cell_h + random.uniform(-cell_h * 0.3, cell_h * 0.3),
    ], dtype=float)
    b.pos[0] = max(5, min(W - 5, b.pos[0]))
    b.pos[1] = max(5, min(H - 5, b.pos[1]))
    boids.append(b)

# Warmup with separation-only so boids settle into natural spread (no cohesion pulling together)
print("Warmup (separation only, 60 steps)…")
for _ in range(60):
    for b in boids:
        sep = np.zeros(2); sc = 0
        for o in boids:
            if o is b: continue
            dv = b._torus_vec(o.pos)
            d  = np.linalg.norm(dv)
            if 0 < d < b.SEP_RADIUS:
                sep += -dv / d; sc += 1
        if sc:
            n = np.linalg.norm(sep / sc)
            desired = sep / sc / n * b.MAX_SPEED if n > 0 else np.zeros(2)
            b.acc = b._limit(desired - b.vel, b.MAX_FORCE) * b.SEP_W
    for b in boids: b.update()

# Re-inject non-zero velocities before capture so origin_vel is a meaningful
# heading target for the Kd term (warmup damping decays vel to ~0.3x original)
for b in boids:
    a = random.uniform(0, 2 * math.pi)
    b.vel = np.array([math.cos(a), math.sin(a)]) * random.uniform(1.2, b.MAX_SPEED)

# Capture origin AFTER warmup — frame 0 will match this state exactly
for b in boids: b.capture_origin()
print("Captured origin positions for seamless loop.")

# Icon boids
print("Initialising icon boids…")
ICON_SIZE  = 128
ICON_BOIDS = 120
icon_boids = [IconBoid(ICON_SIZE, ICON_SIZE) for _ in range(ICON_BOIDS)]
for _ in range(100):
    for b in icon_boids: b.flock_and_orbit(icon_boids)
    for b in icon_boids: b.update()

print(f"Rendering {N_FRAMES} frames…")
main_frames = []
icon_frames = []

bg_transparent = (bg.mode == "RGBA")
dot_color_draw = (*dot_color, 255) if bg_transparent else dot_color

# In outlined mode: white fill + thin black outline, larger radius for legibility
if args.outlined:
    OUTLINE_FILL    = (255, 255, 255, 255)
    OUTLINE_STROKE  = (0, 0, 0, 255)
    OUTLINE_RADIUS  = DOT_R + 1.5   # slightly larger so outline is clearly visible

for f in range(N_FRAMES):
    # Render BEFORE stepping so frame 0 = exact origin state, frame N-1 ≈ origin
    if sprite_frames:
        frame = bg.convert("RGBA").copy()
        for b in boids:
            fidx = int(b.sprite_phase) % len(sprite_frames)
            spr  = sprite_frames[fidx]
            px   = int(b.pos[0]) - sprite_r
            py   = int(b.pos[1]) - sprite_r
            frame.paste(spr, (px, py), spr)
        if not bg_transparent:
            frame = frame.convert("RGB")
    else:
        frame = bg.copy()          # RGBA or RGB depending on source
        draw  = ImageDraw.Draw(frame)
        for b in boids:
            if args.outlined:
                draw_boid(draw, b.pos, b.vel,
                          r=OUTLINE_RADIUS,
                          color=OUTLINE_FILL,
                          outline=OUTLINE_STROKE,
                          outline_w=args.outline_width)
            else:
                draw_boid(draw, b.pos, b.vel, color=dot_color_draw)
    main_frames.append(frame)      # store raw; convert at save time

    icon_frame = supersampled_icon_frame(icon_boids, ICON_SIZE,
                                         outlined=args.outlined,
                                         outline_w=args.outline_width)
    if args.outlined:
        # Preserve transparency via palette quantisation with reserved transparent index
        icon_frames.append(icon_frame)  # keep RGBA, quantise at save
    else:
        icon_frames.append(icon_frame.convert("P", palette=Image.ADAPTIVE, colors=16))

    # Record Launch_Path during first TRAJ_FRAC of animation (at render time = pre-step)
    if f < int(N_FRAMES * Boid.TRAJ_FRAC):
        for b in boids:
            b.launch_path.append((b.pos.copy(), b.vel.copy()))

    if f % 10 == 0: print(f"  frame {f}/{N_FRAMES}")

    # Step physics AFTER rendering
    return_progress = (f + 1) / N_FRAMES
    for b in boids: b.flock(boids, return_progress=return_progress)
    for b in boids:
        b.update()
        # Advance sprite animation: faster boids cycle frames faster
        b.sprite_phase += np.linalg.norm(b.vel) * 0.12

    for b in icon_boids: b.flock_and_orbit(icon_boids)
    for b in icon_boids: b.update()

logo_out = args.out
icon_out = args.out_icon
ms = int(1000 / FPS)

print(f"Saving {logo_out}…")
if bg_transparent:
    TIDX = 254
    gif_main = [rgba_to_gif_frame(f, TIDX) for f in main_frames]
    gif_main[0].save(logo_out, save_all=True, append_images=gif_main[1:],
                     loop=0, duration=ms, optimize=False,
                     transparency=TIDX, disposal=2)
else:
    p_main = [f.convert("P", palette=Image.ADAPTIVE, colors=16) for f in main_frames]
    p_main[0].save(logo_out, save_all=True, append_images=p_main[1:],
                   loop=0, duration=ms, optimize=False)

print(f"Saving {icon_out}…")
if args.outlined:
    # Icon frames are RGBA — quantise while preserving transparency
    TIDX = 254
    gif_icon = [rgba_to_gif_frame(f, TIDX) for f in icon_frames]
    gif_icon[0].save(icon_out, save_all=True, append_images=gif_icon[1:],
                     loop=0, duration=ms, optimize=False,
                     transparency=TIDX, disposal=2)
else:
    p_icon = [f.convert("P", palette=Image.ADAPTIVE, colors=16) for f in icon_frames]
    p_icon[0].save(icon_out, save_all=True, append_images=p_icon[1:],
                   loop=0, duration=ms, optimize=False)

print(f"Done!  →  {logo_out}  {icon_out}")
