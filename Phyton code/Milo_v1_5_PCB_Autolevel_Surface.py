import csv
import json
import math
import os
import re
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
from matplotlib import colors as mcolors
from matplotlib import cm


APP_TITLE = "Milo v1.5 PCB Autolevel Surface"
CONFIG_FILE = "pcb_autolevel_surface_config.json"

AXIS_RE = {axis: re.compile(rf"{axis}([-+]?\d*\.?\d+)") for axis in "XYZFIJR"}
GCODE_WORD_RE = re.compile(r"([A-Z])([-+]?\d*\.?\d+)", re.IGNORECASE)
MOTION_PREFIXES = ("G0", "G00", "G1", "G01", "G2", "G02", "G3", "G03")


LANG = {
    "cz": {
        "app_title": "Milo v1.5 PCB Autolevel Surface",
        "files": "Soubory",
        "load_csv": "Načíst CSV mapu",
        "load_gcode": "Načíst G-code",
        "export_autolevel": "Export autolevel G-code",
        "clear_loaded": "Clear loaded",
        "clear_loaded": "Vymazat načtené",
        "language": "Jazyk",
        "view": "Zobrazení",
        "filter_outliers": "Filtrovat odlehlé body",
        "heatmap": "Heatmapa",
        "probe_points": "Body sondy",
        "map_grid": "Mřížka mapy",
        "original_toolpath": "Původní toolpath",
        "corrected_toolpath": "Toolpath po korekci",
        "color_correction": "Barvit korekci",
        "rapid_moves": "Rapid přesuny",
        "highlight_outliers": "Zvýraznit outliery",
        "equal_axes": "Stejné měřítko os",
        "outlier_threshold": "Práh outlieru [mm]",
        "auto_threshold": "Auto threshold",
        "histogram": "Histogram",
        "apply_below_z": "Autolevel jen pod Z [mm]",
        "segment_step": "Krok segmentace [mm]",
        "redraw": "Překreslit",
        "zoom_all": "Přiblížit na vše",
        "info": "Info",
        "status_ready": "Načti CSV mapu a G-code.",
        "csv_loaded": "Načtena mapa: {name}",
        "gcode_loaded": "Načten G-code: {name}",
        "auto_threshold_set": "Auto threshold nastaven na {value:.3f} mm",
        "export_done_status": "Export hotový: {name}",
        "missing_data_title": "Chybí data",
        "missing_probe_csv": "Nejdřív načti probe CSV mapu.",
        "missing_both": "Nejdřív načti CSV mapu i G-code.",
        "csv_error_title": "Chyba načtení CSV",
        "gcode_error_title": "Chyba načtení G-code",
        "export_error_title": "Chyba exportu",
        "done_title": "Hotovo",
        "saved_to": "Uloženo:\n{path}\n\nUpravených pohybů: {changed}",
        "select_probe_csv": "Vyber probe CSV",
        "select_gcode": "Vyber G-code",
        "save_autolevel_gcode": "Uložit autolevel G-code",
        "hist_title": "Histogram Z hodnot",
        "hist_plot_title": "Histogram Z hodnot sondy",
        "hist_xlabel": "Z [mm]",
        "hist_ylabel": "Počet bodů",
        "main_plot_title": "PCB heightmap + G-code overlay",
        "x_label": "X [mm]",
        "y_label": "Y [mm]",
        "colorbar_label": "Mapa Z [mm]",
        "info_nothing_loaded": "Zatím nic není načtené.",
        "info_csv": "CSV: {name}",
        "info_probe_grid": "Probe grid: {x} × {y}",
        "info_x_range": "X: {v1:.3f} .. {v2:.3f} mm",
        "info_y_range": "Y: {v1:.3f} .. {v2:.3f} mm",
        "info_z_minmax": "Z min/max: {v1:.4f} / {v2:.4f} mm",
        "info_diff": "Rozdíl: {value:.4f} mm",
        "info_median_z": "Medián Z: {value:.4f} mm",
        "info_threshold": "Aktuální threshold: {value:.3f} mm",
        "info_segment_step": "Krok segmentace: {value:.3f} mm",
        "info_min_correction": "Min korekce: {value:+.4f} mm",
        "info_max_correction": "Max korekce: {value:+.4f} mm",
        "warn_gcode_outside": "Varování: G-code přesahuje mapu sondy. Na krajích se použijí krajní hodnoty mapy.",
        "reload_last": "Znovu načíst poslední",
        "export_stats": "Export statistik",
        "stats_saved": "Statistiky uloženy: {name}",
        "save_stats": "Uložit statistiky",
        "info_fixed_outliers": "Opravené outliery: {count}",
        "info_gcode": "G-code: {name}",
        "info_segments": "Segmenty: {count}",
        "info_cutting": "Řezné: {count}",
        "info_rapid": "Rapid: {count}",
        "info_bounds_x": "Bounds X: {v1:.3f} .. {v2:.3f}",
        "info_bounds_y": "Bounds Y: {v1:.3f} .. {v2:.3f}",
        "info_path_switching": "Přepínání drah:",
        "info_path_original": "- Původní toolpath = černá",
        "info_path_corrected": "- Po korekci = zelená / barevná",
        "info_path_red": "- Červená = menší zanoření",
        "info_path_blue": "- Modrá = větší zanoření",
        "mouse_x": "X {value:.3f} mm",
        "mouse_y": "Y {value:.3f} mm",
        "mouse_map_z": "Mapa Z {value:+.4f} mm",
        "mouse_orig_z": "Původní Z {value:+.4f} mm",
        "mouse_corrected_z": "Po korekci {value:+.4f} mm",
        "mouse_diff": "Rozdíl {value:+.4f} mm",
        "mouse_no_change": "Po korekci beze změny",
    },
    "en": {
        "app_title": "Milo v1.5 PCB Autolevel Surface",
        "files": "Files",
        "load_csv": "Load CSV map",
        "load_gcode": "Load G-code",
        "export_autolevel": "Export autolevel G-code",
        "language": "Language",
        "view": "View",
        "filter_outliers": "Filter outliers",
        "heatmap": "Heatmap",
        "probe_points": "Probe points",
        "map_grid": "Map grid",
        "original_toolpath": "Original toolpath",
        "corrected_toolpath": "Corrected toolpath",
        "color_correction": "Color correction",
        "rapid_moves": "Rapid moves",
        "highlight_outliers": "Highlight outliers",
        "equal_axes": "Equal axis scale",
        "outlier_threshold": "Outlier threshold [mm]",
        "auto_threshold": "Auto threshold",
        "histogram": "Histogram",
        "apply_below_z": "Autolevel only below Z [mm]",
        "segment_step": "Segment step [mm]",
        "redraw": "Redraw",
        "zoom_all": "Zoom all",
        "info": "Info",
        "status_ready": "Load CSV map and G-code.",
        "csv_loaded": "Map loaded: {name}",
        "gcode_loaded": "G-code loaded: {name}",
        "auto_threshold_set": "Auto threshold set to {value:.3f} mm",
        "export_done_status": "Export done: {name}",
        "missing_data_title": "Missing data",
        "missing_probe_csv": "Load probe CSV map first.",
        "missing_both": "Load both CSV map and G-code first.",
        "csv_error_title": "CSV load error",
        "gcode_error_title": "G-code load error",
        "export_error_title": "Export error",
        "done_title": "Done",
        "saved_to": "Saved to:\n{path}\n\nModified moves: {changed}",
        "select_probe_csv": "Select probe CSV",
        "select_gcode": "Select G-code",
        "save_autolevel_gcode": "Save autolevel G-code",
        "hist_title": "Z value histogram",
        "hist_plot_title": "Probe Z value histogram",
        "hist_xlabel": "Z [mm]",
        "hist_ylabel": "Count",
        "main_plot_title": "PCB heightmap + G-code overlay",
        "x_label": "X [mm]",
        "y_label": "Y [mm]",
        "colorbar_label": "Z map [mm]",
        "info_nothing_loaded": "Nothing loaded yet.",
        "info_csv": "CSV: {name}",
        "info_probe_grid": "Probe grid: {x} × {y}",
        "info_x_range": "X: {v1:.3f} .. {v2:.3f} mm",
        "info_y_range": "Y: {v1:.3f} .. {v2:.3f} mm",
        "info_z_minmax": "Z min/max: {v1:.4f} / {v2:.4f} mm",
        "info_diff": "Difference: {value:.4f} mm",
        "info_median_z": "Median Z: {value:.4f} mm",
        "info_threshold": "Current threshold: {value:.3f} mm",
        "info_segment_step": "Segment step: {value:.3f} mm",
        "info_min_correction": "Min correction: {value:+.4f} mm",
        "info_max_correction": "Max correction: {value:+.4f} mm",
        "warn_gcode_outside": "Warning: G-code exceeds the probe map. Edge correction will use clamped map values.",
        "reload_last": "Reload last",
        "export_stats": "Export stats",
        "stats_saved": "Stats saved: {name}",
        "save_stats": "Save statistics",
        "info_fixed_outliers": "Corrected outliers: {count}",
        "info_gcode": "G-code: {name}",
        "info_segments": "Segments: {count}",
        "info_cutting": "Cutting: {count}",
        "info_rapid": "Rapid: {count}",
        "info_bounds_x": "Bounds X: {v1:.3f} .. {v2:.3f}",
        "info_bounds_y": "Bounds Y: {v1:.3f} .. {v2:.3f}",
        "info_path_switching": "Path legend:",
        "info_path_original": "- Original toolpath = black",
        "info_path_corrected": "- Corrected = green / colored",
        "info_path_red": "- Red = shallower cut",
        "info_path_blue": "- Blue = deeper cut",
        "mouse_x": "X {value:.3f} mm",
        "mouse_y": "Y {value:.3f} mm",
        "mouse_map_z": "Map Z {value:+.4f} mm",
        "mouse_orig_z": "Original Z {value:+.4f} mm",
        "mouse_corrected_z": "Corrected {value:+.4f} mm",
        "mouse_diff": "Difference {value:+.4f} mm",
        "mouse_no_change": "No correction applied",
    },
}


class ProbeMap:
    def __init__(self, xs, ys, grid, raw_grid=None, changed_points=None):
        self.xs = np.array(xs, dtype=float)
        self.ys = np.array(ys, dtype=float)
        self.grid = np.array(grid, dtype=float)
        self.raw_grid = np.array(raw_grid if raw_grid is not None else grid, dtype=float)
        self.changed_points = changed_points or []
        self.source_path = None

    @property
    def bounds(self):
        return float(self.xs.min()), float(self.xs.max()), float(self.ys.min()), float(self.ys.max())

    @property
    def z_min(self):
        return float(np.nanmin(self.grid))

    @property
    def z_max(self):
        return float(np.nanmax(self.grid))

    def interpolate(self, x, y, clamp=True):
        xs = self.xs
        ys = self.ys
        grid = self.grid

        if clamp:
            x = float(np.clip(x, xs[0], xs[-1]))
            y = float(np.clip(y, ys[0], ys[-1]))
        else:
            if x < xs[0] or x > xs[-1] or y < ys[0] or y > ys[-1]:
                return None

        ix = np.searchsorted(xs, x, side="right") - 1
        iy = np.searchsorted(ys, y, side="right") - 1
        ix = int(np.clip(ix, 0, len(xs) - 2))
        iy = int(np.clip(iy, 0, len(ys) - 2))

        x1, x2 = xs[ix], xs[ix + 1]
        y1, y2 = ys[iy], ys[iy + 1]
        q11 = grid[iy, ix]
        q21 = grid[iy, ix + 1]
        q12 = grid[iy + 1, ix]
        q22 = grid[iy + 1, ix + 1]

        if x2 == x1 and y2 == y1:
            return float(q11)
        if x2 == x1:
            return float(q11 + (q12 - q11) * (y - y1) / (y2 - y1))
        if y2 == y1:
            return float(q11 + (q21 - q11) * (x - x1) / (x2 - x1))

        tx = (x - x1) / (x2 - x1)
        ty = (y - y1) / (y2 - y1)
        z = (
            q11 * (1 - tx) * (1 - ty)
            + q21 * tx * (1 - ty)
            + q12 * (1 - tx) * ty
            + q22 * tx * ty
        )
        return float(z)

    def dense_surface(self, nx=180, ny=180):
        x_dense = np.linspace(self.xs[0], self.xs[-1], nx)
        y_dense = np.linspace(self.ys[0], self.ys[-1], ny)
        z_dense = np.empty((ny, nx), dtype=float)
        for j, yy in enumerate(y_dense):
            for i, xx in enumerate(x_dense):
                z_dense[j, i] = self.interpolate(xx, yy)
        return x_dense, y_dense, z_dense


class GCodeData:
    def __init__(self, segments, bounds):
        self.segments = segments
        self.bounds = bounds

    @property
    def cutting_segments(self):
        return [s for s in self.segments if s["kind"] == "cut"]

    @property
    def rapid_segments(self):
        return [s for s in self.segments if s["kind"] == "rapid"]


def extract_axis(text, axis):
    m = AXIS_RE[axis].search(text.upper())
    return float(m.group(1)) if m else None


def strip_inline_comments(line):
    line = line.split(";", 1)[0]
    line = re.sub(r"\(.*?\)", "", line)
    return line.strip()


def parse_words(line):
    clean = strip_inline_comments(line).upper()
    return [(m.group(1), m.group(2)) for m in GCODE_WORD_RE.finditer(clean)]


def median(values):
    vals = sorted(values)
    n = len(vals)
    if not n:
        return None
    if n % 2:
        return vals[n // 2]
    return 0.5 * (vals[n // 2 - 1] + vals[n // 2])


def load_probe_csv(path, filter_outliers=True, threshold=0.08):
    rows = []
    with open(path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append((float(row["x"]), float(row["y"]), float(row["z"])))

    xs = sorted({r[0] for r in rows})
    ys = sorted({r[1] for r in rows})
    raw = np.full((len(ys), len(xs)), np.nan, dtype=float)

    x_index = {x: i for i, x in enumerate(xs)}
    y_index = {y: i for i, y in enumerate(ys)}
    for x, y, z in rows:
        raw[y_index[y], x_index[x]] = z

    grid = raw.copy()
    changed = []

    if filter_outliers:
        fixed = grid.copy()
        for yi in range(len(ys)):
            for xi in range(len(xs)):
                center = grid[yi, xi]
                neighbors = []
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        nx = xi + dx
                        ny = yi + dy
                        if 0 <= nx < len(xs) and 0 <= ny < len(ys):
                            neighbors.append(grid[ny, nx])
                if len(neighbors) < 3:
                    continue
                med = median(neighbors)
                if med is None:
                    continue
                if abs(center - med) > threshold:
                    fixed[yi, xi] = med
                    changed.append((xs[xi], ys[yi], float(center), float(med)))
        grid = fixed

    pm = ProbeMap(xs, ys, grid, raw_grid=raw, changed_points=changed)
    pm.source_path = path
    return pm


def parse_gcode(path):
    segments = []
    x = y = z = 0.0
    min_x = min_y = float("inf")
    max_x = max_y = float("-inf")
    motion_mode = None
    absolute_mode = True

    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for raw_line in f:
            line = strip_inline_comments(raw_line)
            if not line:
                continue

            words = parse_words(line)
            if not words:
                continue

            for letter, value in words:
                if letter == "G":
                    g = int(float(value))
                    if g == 90:
                        absolute_mode = True
                    elif g == 91:
                        absolute_mode = False
                    elif g in (0, 1, 2, 3):
                        motion_mode = f"G{g}"

            x_val = extract_axis(line, "X")
            y_val = extract_axis(line, "Y")
            z_val = extract_axis(line, "Z")

            if motion_mode not in ("G0", "G1", "G2", "G3") and x_val is None and y_val is None and z_val is None:
                continue

            start = (x, y, z)

            if x_val is not None:
                x = x_val if absolute_mode else x + x_val
            if y_val is not None:
                y = y_val if absolute_mode else y + y_val
            if z_val is not None:
                z = z_val if absolute_mode else z + z_val

            end = (x, y, z)

            if start[:2] == end[:2]:
                continue

            kind = "rapid" if motion_mode == "G0" else "cut"
            segments.append({"start": start, "end": end, "kind": kind, "line": raw_line.rstrip("\n")})

            min_x = min(min_x, start[0], end[0])
            max_x = max(max_x, start[0], end[0])
            min_y = min(min_y, start[1], end[1])
            max_y = max(max_y, start[1], end[1])

    bounds = None if not segments else (min_x, max_x, min_y, max_y)
    return GCodeData(segments, bounds)


def point_to_segment(px, py, x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    seg_len2 = dx * dx + dy * dy
    if seg_len2 == 0:
        dist = math.hypot(px - x1, py - y1)
        return dist, 0.0, x1, y1
    t = ((px - x1) * dx + (py - y1) * dy) / seg_len2
    t = max(0.0, min(1.0, t))
    qx = x1 + t * dx
    qy = y1 + t * dy
    dist = math.hypot(px - qx, py - qy)
    return dist, t, qx, qy


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)


def app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def get_config_path():
    return os.path.join(app_dir(), CONFIG_FILE)


def format_float(value, decimals=4):
    return f"{value:.{decimals}f}"


def format_motion_line(cmd, x=None, y=None, z=None, f=None, decimals=4):
    parts = [cmd]
    if x is not None:
        parts.append(f"X{format_float(x, decimals)}")
    if y is not None:
        parts.append(f"Y{format_float(y, decimals)}")
    if z is not None:
        parts.append(f"Z{format_float(z, decimals)}")
    if f is not None:
        parts.append(f"F{format_float(f, 1)}")
    return " ".join(parts) + "\n"


def split_linear_points(x1, y1, z1, x2, y2, z2, step):
    dist = math.hypot(x2 - x1, y2 - y1)
    if dist <= 1e-12:
        return [(x2, y2, z2)]

    segments = max(1, int(math.ceil(dist / max(step, 1e-6))))
    points = []
    for i in range(1, segments + 1):
        t = i / segments
        x = x1 + (x2 - x1) * t
        y = y1 + (y2 - y1) * t
        z = z1 + (z2 - z1) * t
        points.append((x, y, z))
    return points


def arc_center_from_r(x1, y1, x2, y2, radius, clockwise):
    dx = x2 - x1
    dy = y2 - y1
    chord = math.hypot(dx, dy)
    if chord == 0 or chord > 2 * abs(radius):
        return None

    mx = (x1 + x2) / 2.0
    my = (y1 + y2) / 2.0
    h_sq = radius * radius - (chord / 2.0) ** 2
    if h_sq < 0:
        h_sq = 0
    h = math.sqrt(h_sq)

    ux = -dy / chord
    uy = dx / chord

    c1 = (mx + ux * h, my + uy * h)
    c2 = (mx - ux * h, my - uy * h)

    def sweep(center):
        cx, cy = center
        a1 = math.atan2(y1 - cy, x1 - cx)
        a2 = math.atan2(y2 - cy, x2 - cx)
        delta = a2 - a1
        if clockwise:
            if delta >= 0:
                delta -= 2 * math.pi
        else:
            if delta <= 0:
                delta += 2 * math.pi
        return delta

    if radius >= 0:
        candidates = [c1, c2]
        if clockwise:
            return min(candidates, key=lambda c: abs(sweep(c)))
        return min(candidates, key=lambda c: abs(sweep(c)))
    else:
        candidates = [c1, c2]
        if clockwise:
            return max(candidates, key=lambda c: abs(sweep(c)))
        return max(candidates, key=lambda c: abs(sweep(c)))


def split_arc_points(x1, y1, z1, x2, y2, z2, clockwise, step, i=None, j=None, r=None):
    if i is not None and j is not None:
        cx = x1 + i
        cy = y1 + j
    elif r is not None:
        center = arc_center_from_r(x1, y1, x2, y2, r, clockwise)
        if center is None:
            return [(x2, y2, z2)]
        cx, cy = center
    else:
        return [(x2, y2, z2)]

    radius = math.hypot(x1 - cx, y1 - cy)
    if radius <= 1e-12:
        return [(x2, y2, z2)]

    a1 = math.atan2(y1 - cy, x1 - cx)
    a2 = math.atan2(y2 - cy, x2 - cx)
    delta = a2 - a1

    if clockwise:
        if delta >= 0:
            delta -= 2 * math.pi
    else:
        if delta <= 0:
            delta += 2 * math.pi

    arc_len = abs(delta) * radius
    segments = max(1, int(math.ceil(arc_len / max(step, 1e-6))))

    points = []
    for idx in range(1, segments + 1):
        t = idx / segments
        angle = a1 + delta * t
        x = cx + math.cos(angle) * radius
        y = cy + math.sin(angle) * radius
        z = z1 + (z2 - z1) * t
        points.append((x, y, z))
    points[-1] = (x2, y2, z2)
    return points


def should_correct_motion(cmd, start_z, end_z, apply_below_z):
    if cmd not in ("G1", "G2", "G3"):
        return False
    return min(start_z, end_z) <= apply_below_z


def nearly_equal(a, b, eps=1e-9):
    return a is not None and b is not None and abs(a - b) <= eps


def generate_corrected_preview_segments(src_path, probe_map, apply_below_z=1.0, segment_step=1.0):
    segments = []
    current_x = current_y = current_z = 0.0
    absolute_mode = True
    last_motion = None

    with open(src_path, "r", encoding="utf-8", errors="ignore") as f:
        for raw_line in f:
            clean = strip_inline_comments(raw_line)
            if not clean:
                continue

            words = parse_words(raw_line)
            if not words:
                continue

            motion_in_line = None
            for letter, value in words:
                if letter == "G":
                    g = int(float(value))
                    if g == 90:
                        absolute_mode = True
                    elif g == 91:
                        absolute_mode = False
                    elif g in (0, 1, 2, 3):
                        motion_in_line = f"G{g}"

            if motion_in_line is not None:
                last_motion = motion_in_line

            active_motion = motion_in_line or last_motion

            x_val = extract_axis(clean, "X")
            y_val = extract_axis(clean, "Y")
            z_val = extract_axis(clean, "Z")
            i_val = extract_axis(clean, "I")
            j_val = extract_axis(clean, "J")
            r_val = extract_axis(clean, "R")

            has_any_axis = any(v is not None for v in (x_val, y_val, z_val))
            if active_motion not in ("G0", "G1", "G2", "G3") or not has_any_axis:
                continue

            start_x, start_y, start_z = current_x, current_y, current_z

            target_x = current_x if x_val is None else (x_val if absolute_mode else current_x + x_val)
            target_y = current_y if y_val is None else (y_val if absolute_mode else current_y + y_val)
            target_z = current_z if z_val is None else (z_val if absolute_mode else current_z + z_val)

            has_xy_move = (abs(target_x - start_x) > 1e-12 or abs(target_y - start_y) > 1e-12)
            if not has_xy_move:
                current_x, current_y, current_z = target_x, target_y, target_z
                continue

            if should_correct_motion(active_motion, start_z, target_z, apply_below_z):
                if active_motion == "G1":
                    points = split_linear_points(start_x, start_y, start_z, target_x, target_y, target_z, segment_step)
                else:
                    points = split_arc_points(
                        start_x, start_y, start_z,
                        target_x, target_y, target_z,
                        clockwise=(active_motion == "G2"),
                        step=segment_step,
                        i=i_val,
                        j=j_val,
                        r=r_val,
                    )
                prev_x, prev_y, prev_z = start_x, start_y, start_z
                for px, py, pz in points:
                    corr = probe_map.interpolate(px, py)
                    corrected_z = pz + corr
                    segments.append({
                        "start": (prev_x, prev_y, prev_z + probe_map.interpolate(prev_x, prev_y)),
                        "end": (px, py, corrected_z),
                        "kind": "cut",
                        "corr": corr,
                    })
                    prev_x, prev_y, prev_z = px, py, pz
            else:
                kind = "rapid" if active_motion == "G0" else "cut"
                segments.append({
                    "start": (start_x, start_y, start_z),
                    "end": (target_x, target_y, target_z),
                    "kind": kind,
                    "corr": probe_map.interpolate(0.5 * (start_x + target_x), 0.5 * (start_y + target_y)),
                })

            current_x, current_y, current_z = target_x, target_y, target_z

    return segments


def export_autoleveled_gcode(
    src_path,
    dst_path,
    probe_map,
    apply_below_z=1.0,
    segment_step=1.0,
    decimals=4
):
    current_x = 0.0
    current_y = 0.0
    current_z = 0.0
    current_f = None
    absolute_mode = True
    last_motion = None
    last_output_f = None
    last_output_z = None
    changed = 0

    with open(src_path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()

    out = []
    out.append(f"; AUTOLEVELED FROM {os.path.basename(src_path)}\n")
    out.append(f"; PROBE MAP: {os.path.basename(getattr(probe_map, 'source_path', 'probe.csv'))}\n")
    out.append(f"; APPLY BELOW Z: {apply_below_z:.4f}\n")
    out.append(f"; SEGMENT STEP: {segment_step:.4f} mm\n")

    for raw_line in lines:
        clean = strip_inline_comments(raw_line)

        if not clean:
            out.append(raw_line)
            continue

        words = parse_words(raw_line)
        if not words:
            out.append(raw_line)
            continue

        motion_in_line = None
        for letter, value in words:
            if letter == "G":
                g = int(float(value))
                if g == 90:
                    absolute_mode = True
                elif g == 91:
                    absolute_mode = False
                elif g in (0, 1, 2, 3):
                    motion_in_line = f"G{g}"

        if motion_in_line is not None:
            last_motion = motion_in_line

        active_motion = motion_in_line or last_motion

        x_val = extract_axis(clean, "X")
        y_val = extract_axis(clean, "Y")
        z_val = extract_axis(clean, "Z")
        f_val = extract_axis(clean, "F")
        i_val = extract_axis(clean, "I")
        j_val = extract_axis(clean, "J")
        r_val = extract_axis(clean, "R")

        if f_val is not None:
            current_f = f_val

        has_any_axis = any(v is not None for v in (x_val, y_val, z_val))
        if active_motion not in ("G0", "G1", "G2", "G3") or not has_any_axis:
            out.append(raw_line)
            continue

        start_x, start_y, start_z = current_x, current_y, current_z

        target_x = current_x
        target_y = current_y
        target_z = current_z

        if x_val is not None:
            target_x = x_val if absolute_mode else current_x + x_val
        if y_val is not None:
            target_y = y_val if absolute_mode else current_y + y_val
        if z_val is not None:
            target_z = z_val if absolute_mode else current_z + z_val

        only_z_move = (abs(target_x - start_x) <= 1e-12 and abs(target_y - start_y) <= 1e-12 and abs(target_z - start_z) > 1e-12)
        has_xy_move = (abs(target_x - start_x) > 1e-12 or abs(target_y - start_y) > 1e-12)

        if only_z_move and active_motion in ("G0", "G1"):
            if target_z <= apply_below_z:
                corr = probe_map.interpolate(start_x, start_y)
                corrected_z = target_z + corr
                z_to_write = None if nearly_equal(corrected_z, last_output_z) else corrected_z
                feed_to_write = None
                if current_f is not None and (last_output_f is None or not nearly_equal(current_f, last_output_f)):
                    feed_to_write = current_f
                    last_output_f = current_f
                if z_to_write is not None or feed_to_write is not None:
                    new_line = format_motion_line(
                        active_motion,
                        z=z_to_write,
                        f=feed_to_write,
                        decimals=decimals,
                    )
                    out.append(new_line)
                    changed += 1
                    if z_to_write is not None:
                        last_output_z = corrected_z
                else:
                    out.append(f"; skipped redundant corrected Z at X{start_x:.4f} Y{start_y:.4f}\n")
            else:
                out.append(raw_line)
                if z_val is not None:
                    last_output_z = target_z
                if f_val is not None:
                    last_output_f = f_val

            current_x, current_y, current_z = target_x, target_y, target_z
            continue

        if has_xy_move and should_correct_motion(active_motion, start_z, target_z, apply_below_z):
            if active_motion == "G1":
                points = split_linear_points(start_x, start_y, start_z, target_x, target_y, target_z, segment_step)
            else:
                points = split_arc_points(
                    start_x, start_y, start_z,
                    target_x, target_y, target_z,
                    clockwise=(active_motion == "G2"),
                    step=segment_step,
                    i=i_val,
                    j=j_val,
                    r=r_val,
                )

            wrote_any = False
            for px, py, pz in points:
                corr = probe_map.interpolate(px, py)
                corrected_z = pz + corr

                z_to_write = None if nearly_equal(corrected_z, last_output_z) else corrected_z
                feed_to_write = None
                if current_f is not None and (last_output_f is None or not nearly_equal(current_f, last_output_f)):
                    feed_to_write = current_f
                    last_output_f = current_f

                out.append(
                    format_motion_line(
                        "G1",
                        x=px,
                        y=py,
                        z=z_to_write,
                        f=feed_to_write,
                        decimals=decimals,
                    )
                )
                wrote_any = True
                last_output_z = corrected_z

            if wrote_any:
                changed += 1
        else:
            out.append(raw_line)
            if z_val is not None:
                last_output_z = target_z
            if f_val is not None:
                last_output_f = f_val

        current_x, current_y, current_z = target_x, target_y, target_z

    with open(dst_path, "w", encoding="utf-8", newline="") as f:
        f.writelines(out)

    return changed



class PCBHeightmapApp:
    def __init__(self, root):
        self.root = root
        self.lang = "cz"
        self.config = self.load_config()

        self.lang = self.config.get("language", "cz")
        if self.lang not in LANG:
            self.lang = "cz"

        self.probe_map = None
        self.gcode = None
        self.probe_path = None
        self.gcode_path = None
        self.image = None
        self.colorbar = None
        self.last_view_limits = None
        self.corrected_preview_segments = None
        self.hover_marker = None

        self.root.title(self.tr("app_title"))
        self.root.geometry("1440x980")

        self._build_ui()
        self.apply_config_to_ui()
        self._try_load_default_files()
        self.refresh_plot(preserve_view=False)

    def tr(self, key, **kwargs):
        text = LANG[self.lang].get(key, key)
        if kwargs:
            return text.format(**kwargs)
        return text

    def load_config(self):
        path = get_config_path()
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    return data
            except Exception:
                pass
        return {}

    def save_config(self):
        self.config["language"] = self.lang
        self.config["filter_outliers"] = self.filter_outliers_var.get()
        self.config["show_heatmap"] = self.show_heatmap_var.get()
        self.config["show_points"] = self.show_points_var.get()
        self.config["show_grid"] = self.show_grid_var.get()
        self.config["show_original"] = self.show_original_var.get()
        self.config["show_corrected"] = self.show_corrected_var.get()
        self.config["color_corrected"] = self.color_corrected_var.get()
        self.config["show_rapids"] = self.show_rapids_var.get()
        self.config["show_outliers"] = self.show_outliers_var.get()
        self.config["equal_aspect"] = self.equal_aspect_var.get()
        self.config["outlier_threshold"] = float(self.outlier_threshold_var.get())
        self.config["apply_below_z"] = float(self.apply_below_z_var.get())
        self.config["segment_step"] = float(self.segment_step_var.get())
        self.config["last_probe_path"] = self.probe_path
        self.config["last_gcode_path"] = self.gcode_path

        try:
            with open(get_config_path(), "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def apply_config_to_ui(self):
        self.filter_outliers_var.set(self.config.get("filter_outliers", True))
        self.show_heatmap_var.set(self.config.get("show_heatmap", True))
        self.show_points_var.set(self.config.get("show_points", True))
        self.show_grid_var.set(self.config.get("show_grid", True))
        self.show_original_var.set(self.config.get("show_original", True))
        self.show_corrected_var.set(self.config.get("show_corrected", False))
        self.color_corrected_var.set(self.config.get("color_corrected", True))
        self.show_rapids_var.set(self.config.get("show_rapids", False))
        self.show_outliers_var.set(self.config.get("show_outliers", True))
        self.equal_aspect_var.set(self.config.get("equal_aspect", True))
        self.outlier_threshold_var.set(self.config.get("outlier_threshold", 0.08))
        self.apply_below_z_var.set(self.config.get("apply_below_z", 1.0))
        self.segment_step_var.set(self.config.get("segment_step", 1.0))
        self.lang_var.set(self.lang)
        self._threshold_changed()

    def _build_ui(self):
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)

        left = ttk.Frame(self.root, padding=10)
        left.grid(row=0, column=0, sticky="nsew")
        left.columnconfigure(0, weight=1)
        right = ttk.Frame(self.root, padding=(0, 10, 10, 10))
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=1)

        self.filter_outliers_var = tk.BooleanVar(value=True)
        self.show_heatmap_var = tk.BooleanVar(value=True)
        self.show_points_var = tk.BooleanVar(value=True)
        self.show_grid_var = tk.BooleanVar(value=True)
        self.show_original_var = tk.BooleanVar(value=True)
        self.show_corrected_var = tk.BooleanVar(value=False)
        self.color_corrected_var = tk.BooleanVar(value=True)
        self.show_rapids_var = tk.BooleanVar(value=False)
        self.show_outliers_var = tk.BooleanVar(value=True)
        self.equal_aspect_var = tk.BooleanVar(value=True)
        self.outlier_threshold_var = tk.DoubleVar(value=0.08)
        self.apply_below_z_var = tk.DoubleVar(value=1.0)
        self.segment_step_var = tk.DoubleVar(value=1.0)
        self.lang_var = tk.StringVar(value=self.lang)

        self.left_widgets = {}
        self.option_checkbuttons = []

        self.left_widgets["files_label"] = ttk.Label(left, font=("Segoe UI", 11, "bold"))
        self.left_widgets["files_label"].grid(row=0, column=0, sticky="w")

        self.left_widgets["load_csv_btn"] = ttk.Button(left, command=self.load_csv)
        self.left_widgets["load_csv_btn"].grid(row=1, column=0, sticky="ew", pady=(6, 4))

        self.left_widgets["load_gcode_btn"] = ttk.Button(left, command=self.load_gcode)
        self.left_widgets["load_gcode_btn"].grid(row=2, column=0, sticky="ew", pady=4)

        self.left_widgets["export_btn"] = ttk.Button(left, command=self.export_gcode)
        self.left_widgets["export_btn"].grid(row=3, column=0, sticky="ew", pady=(4, 4))

        self.left_widgets["clear_btn"] = ttk.Button(left, command=self.clear_loaded_data)
        self.left_widgets["clear_btn"].grid(row=4, column=0, sticky="ew", pady=(0, 4))

        self.left_widgets["reload_last_btn"] = ttk.Button(left, command=self.reload_last_files)
        self.left_widgets["reload_last_btn"].grid(row=5, column=0, sticky="ew", pady=(0, 4))

        self.left_widgets["export_stats_btn"] = ttk.Button(left, command=self.export_stats)
        self.left_widgets["export_stats_btn"].grid(row=6, column=0, sticky="ew", pady=(0, 10))

        self.left_widgets["language_label"] = ttk.Label(left, font=("Segoe UI", 10, "bold"))
        self.left_widgets["language_label"].grid(row=7, column=0, sticky="w", pady=(2, 0))

        self.left_widgets["language_combo"] = ttk.Combobox(
            left,
            textvariable=self.lang_var,
            values=["cz", "en"],
            state="readonly",
            width=10
        )
        self.left_widgets["language_combo"].grid(row=8, column=0, sticky="ew", pady=(4, 10))
        self.left_widgets["language_combo"].bind("<<ComboboxSelected>>", self.on_language_changed)

        self.left_widgets["view_label"] = ttk.Label(left, font=("Segoe UI", 11, "bold"))
        self.left_widgets["view_label"].grid(row=9, column=0, sticky="w", pady=(6, 0))

        option_defs = [
            ("filter_outliers", self.filter_outliers_var),
            ("heatmap", self.show_heatmap_var),
            ("probe_points", self.show_points_var),
            ("map_grid", self.show_grid_var),
            ("original_toolpath", self.show_original_var),
            ("corrected_toolpath", self.show_corrected_var),
            ("color_correction", self.color_corrected_var),
            ("rapid_moves", self.show_rapids_var),
            ("highlight_outliers", self.show_outliers_var),
            ("equal_axes", self.equal_aspect_var),
        ]
        row = 10
        for key, var in option_defs:
            cb = ttk.Checkbutton(left, variable=var, command=self.on_option_changed)
            cb.grid(row=row, column=0, sticky="w")
            self.option_checkbuttons.append((key, cb))
            row += 1

        self.left_widgets["threshold_label"] = ttk.Label(left, font=("Segoe UI", 10, "bold"))
        self.left_widgets["threshold_label"].grid(row=row, column=0, sticky="w", pady=(12, 0))
        row += 1

        self.left_widgets["threshold_scale"] = ttk.Scale(
            left,
            from_=0.02,
            to=0.50,
            variable=self.outlier_threshold_var,
            orient="horizontal",
            command=lambda _=None: self._threshold_changed(),
        )
        self.left_widgets["threshold_scale"].grid(row=row, column=0, sticky="ew")
        row += 1

        self.outlier_label = ttk.Label(left, text="0.080 mm")
        self.outlier_label.grid(row=row, column=0, sticky="w")
        row += 1

        self.left_widgets["auto_threshold_btn"] = ttk.Button(left, command=self.auto_threshold)
        self.left_widgets["auto_threshold_btn"].grid(row=row, column=0, sticky="ew", pady=(8, 4))
        row += 1

        self.left_widgets["histogram_btn"] = ttk.Button(left, command=self.show_histogram)
        self.left_widgets["histogram_btn"].grid(row=row, column=0, sticky="ew", pady=(0, 4))
        row += 1

        self.left_widgets["apply_below_label"] = ttk.Label(left, font=("Segoe UI", 10, "bold"))
        self.left_widgets["apply_below_label"].grid(row=row, column=0, sticky="w", pady=(12, 0))
        row += 1

        self.left_widgets["apply_below_entry"] = ttk.Entry(left, textvariable=self.apply_below_z_var, width=12)
        self.left_widgets["apply_below_entry"].grid(row=row, column=0, sticky="w")
        row += 1

        self.left_widgets["segment_step_label"] = ttk.Label(left, font=("Segoe UI", 10, "bold"))
        self.left_widgets["segment_step_label"].grid(row=row, column=0, sticky="w", pady=(12, 0))
        row += 1

        self.left_widgets["segment_step_entry"] = ttk.Entry(left, textvariable=self.segment_step_var, width=12)
        self.left_widgets["segment_step_entry"].grid(row=row, column=0, sticky="w")
        row += 1

        self.left_widgets["redraw_btn"] = ttk.Button(left, command=self.reload_probe_and_refresh)
        self.left_widgets["redraw_btn"].grid(row=row, column=0, sticky="ew", pady=(12, 4))
        row += 1

        self.left_widgets["zoom_all_btn"] = ttk.Button(left, command=self.zoom_all)
        self.left_widgets["zoom_all_btn"].grid(row=row, column=0, sticky="ew", pady=4)
        row += 1

        self.left_widgets["info_label"] = ttk.Label(left, font=("Segoe UI", 11, "bold"))
        self.left_widgets["info_label"].grid(row=row, column=0, sticky="w", pady=(12, 0))
        row += 1

        left.rowconfigure(row, weight=1)

        self.info_frame = ttk.Frame(left)
        self.info_frame.grid(row=row, column=0, sticky="nsew", pady=(6, 0))
        self.info_frame.columnconfigure(0, weight=1)
        self.info_frame.rowconfigure(0, weight=1)

        self.info_text = tk.Text(self.info_frame, width=40, height=10, wrap="word")
        self.info_text.grid(row=0, column=0, sticky="nsew")

        self.info_scrollbar = ttk.Scrollbar(self.info_frame, orient="vertical", command=self.info_text.yview)
        self.info_scrollbar.grid(row=0, column=1, sticky="ns")
        self.info_text.configure(yscrollcommand=self.info_scrollbar.set)

        self.figure = Figure(figsize=(9, 6), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=right)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")

        self.toolbar = NavigationToolbar2Tk(self.canvas, right, pack_toolbar=False)
        self.toolbar.update()
        self.toolbar.grid(row=1, column=0, sticky="ew")

        self.status_var = tk.StringVar(value=self.tr("status_ready"))
        ttk.Label(self.root, textvariable=self.status_var, relief="sunken", anchor="w").grid(
            row=1, column=0, columnspan=2, sticky="ew"
        )

        self.canvas.mpl_connect("motion_notify_event", self.on_mouse_move)
        self.canvas.mpl_connect("draw_event", self.on_draw_event)

        self.update_ui_texts()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def on_option_changed(self):
        self.corrected_preview_segments = None
        self.save_config()
        self.refresh_plot(preserve_view=True)

    def on_language_changed(self, event=None):
        new_lang = self.lang_var.get()
        if new_lang not in LANG:
            return
        self.lang = new_lang
        self.root.title(self.tr("app_title"))
        self.update_ui_texts()
        self.save_config()
        self.refresh_plot(preserve_view=True)

    def update_ui_texts(self):
        self.root.title(self.tr("app_title"))

        self.left_widgets["files_label"].config(text=self.tr("files"))
        self.left_widgets["load_csv_btn"].config(text=self.tr("load_csv"))
        self.left_widgets["load_gcode_btn"].config(text=self.tr("load_gcode"))
        self.left_widgets["export_btn"].config(text=self.tr("export_autolevel"))
        self.left_widgets["clear_btn"].config(text=self.tr("clear_loaded"))
        self.left_widgets["reload_last_btn"].config(text=self.tr("reload_last"))
        self.left_widgets["export_stats_btn"].config(text=self.tr("export_stats"))
        self.left_widgets["language_label"].config(text=self.tr("language"))
        self.left_widgets["view_label"].config(text=self.tr("view"))

        for key, widget in self.option_checkbuttons:
            widget.config(text=self.tr(key))

        self.left_widgets["threshold_label"].config(text=self.tr("outlier_threshold"))
        self.left_widgets["auto_threshold_btn"].config(text=self.tr("auto_threshold"))
        self.left_widgets["histogram_btn"].config(text=self.tr("histogram"))
        self.left_widgets["apply_below_label"].config(text=self.tr("apply_below_z"))
        self.left_widgets["segment_step_label"].config(text=self.tr("segment_step"))
        self.left_widgets["redraw_btn"].config(text=self.tr("redraw"))
        self.left_widgets["zoom_all_btn"].config(text=self.tr("zoom_all"))
        self.left_widgets["info_label"].config(text=self.tr("info"))

        if not self.status_var.get():
            self.status_var.set(self.tr("status_ready"))

        self._update_info()

    def _threshold_changed(self):
        self.outlier_label.config(text=f"{self.outlier_threshold_var.get():.3f} mm")
        self.save_config()

    def _raw_z_values(self):
        if self.probe_map is None:
            return np.array([])
        z = np.array(self.probe_map.raw_grid, dtype=float).ravel()
        return z[~np.isnan(z)]

    def auto_threshold(self):
        z = self._raw_z_values()
        if z.size < 4:
            messagebox.showwarning(self.tr("missing_data_title"), self.tr("missing_probe_csv"))
            return

        med = float(np.median(z))
        mad = float(np.median(np.abs(z - med)))
        if mad <= 1e-9:
            thr = float(np.std(z) * 2.0)
        else:
            thr = float(3.0 * 1.4826 * mad)

        thr = max(0.02, min(0.50, thr))
        self.outlier_threshold_var.set(round(thr, 4))
        self._threshold_changed()
        self.reload_probe_and_refresh()
        self.status_var.set(self.tr("auto_threshold_set", value=thr))

    def show_histogram(self):
        z = self._raw_z_values()
        if z.size == 0:
            messagebox.showwarning(self.tr("missing_data_title"), self.tr("missing_probe_csv"))
            return

        win = tk.Toplevel(self.root)
        win.title(self.tr("hist_title"))
        win.geometry("780x520")

        fig = Figure(figsize=(7.6, 4.8), dpi=100)
        ax = fig.add_subplot(111)
        ax.hist(z, bins=min(20, max(6, z.size // 2)))

        thr = float(self.outlier_threshold_var.get())
        med = float(np.median(z))
        ax.axvline(med, linestyle="-", linewidth=1.2)
        ax.axvline(med - thr, linestyle="--", linewidth=1.2)
        ax.axvline(med + thr, linestyle="--", linewidth=1.2)
        ax.set_title(self.tr("hist_plot_title"))
        ax.set_xlabel(self.tr("hist_xlabel"))
        ax.set_ylabel(self.tr("hist_ylabel"))
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.get_tk_widget().pack(fill="both", expand=True)
        toolbar = NavigationToolbar2Tk(canvas, win, pack_toolbar=False)
        toolbar.update()
        toolbar.pack(fill="x")
        canvas.draw_idle()

    def _try_load_default_files(self):
        candidates = [("pcb_probe.csv", "2 maska.gcode"), ("pcb_probe (1).csv", "2 maska.gcode")]

        saved_probe = self.config.get("last_probe_path")
        saved_gcode = self.config.get("last_gcode_path")

        if saved_probe and os.path.exists(saved_probe):
            self.probe_path = saved_probe
            self._load_probe()
        if saved_gcode and os.path.exists(saved_gcode):
            self.gcode_path = saved_gcode
            self.gcode = parse_gcode(saved_gcode)

        if self.probe_map or self.gcode:
            return

        for base in (os.getcwd(), os.path.dirname(os.path.abspath(__file__))):
            for csv_name, gc_name in candidates:
                csv_path = os.path.join(base, csv_name)
                gc_path = os.path.join(base, gc_name)
                if os.path.exists(csv_path):
                    self.probe_path = csv_path
                    self._load_probe()
                if os.path.exists(gc_path):
                    self.gcode_path = gc_path
                    self.gcode = parse_gcode(gc_path)
                if self.probe_map or self.gcode:
                    self.save_config()
                    return

    def load_csv(self):
        path = filedialog.askopenfilename(
            title=self.tr("select_probe_csv"),
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not path:
            return
        self.probe_path = path
        self._load_probe()
        self.corrected_preview_segments = None
        self.save_config()
        self.refresh_plot(preserve_view=False)

    def _load_probe(self):
        try:
            self.probe_map = load_probe_csv(
                self.probe_path,
                filter_outliers=self.filter_outliers_var.get(),
                threshold=float(self.outlier_threshold_var.get()),
            )
            self.status_var.set(self.tr("csv_loaded", name=os.path.basename(self.probe_path)))
        except Exception as e:
            messagebox.showerror(self.tr("csv_error_title"), str(e))
            self.probe_map = None

    def load_gcode(self):
        path = filedialog.askopenfilename(
            title=self.tr("select_gcode"),
            filetypes=[("G-code", "*.gcode *.nc *.tap *.ngc"), ("All files", "*.*")]
        )
        if not path:
            return
        try:
            self.gcode_path = path
            self.gcode = parse_gcode(path)
            self.corrected_preview_segments = None
            self.status_var.set(self.tr("gcode_loaded", name=os.path.basename(path)))
            self.save_config()
            self.refresh_plot(preserve_view=False)
        except Exception as e:
            messagebox.showerror(self.tr("gcode_error_title"), str(e))
            self.gcode = None

    def reload_probe_and_refresh(self):
        if self.probe_path:
            self._load_probe()
        self.corrected_preview_segments = None
        self.save_config()
        self.refresh_plot(preserve_view=False)

    def zoom_all(self):
        bounds = []
        if self.probe_map is not None:
            bounds.append(self.probe_map.bounds)
        if self.gcode is not None and self.gcode.bounds:
            bounds.append(self.gcode.bounds)

        if bounds:
            min_x = min(b[0] for b in bounds)
            max_x = max(b[1] for b in bounds)
            min_y = min(b[2] for b in bounds)
            max_y = max(b[3] for b in bounds)
            pad_x = max((max_x - min_x) * 0.05, 1.0)
            pad_y = max((max_y - min_y) * 0.05, 1.0)
            self.ax.set_xlim(min_x - pad_x, max_x + pad_x)
            self.ax.set_ylim(min_y - pad_y, max_y + pad_y)
            self.canvas.draw_idle()

    def _remove_colorbar(self):
        if self.colorbar is None:
            return
        try:
            self.colorbar.remove()
        except Exception:
            try:
                self.figure.delaxes(self.colorbar.ax)
            except Exception:
                pass
        self.colorbar = None

    def on_draw_event(self, event):
        try:
            self.last_view_limits = (self.ax.get_xlim(), self.ax.get_ylim())
        except Exception:
            pass

    def refresh_plot(self, preserve_view=True):
        old_limits = None
        if preserve_view and self.last_view_limits is not None:
            old_limits = self.last_view_limits

        self._remove_colorbar()
        self.ax.clear()
        self.image = None
        self.hover_marker = None

        if self.probe_map is not None:
            self._draw_probe_map()
        if self.gcode is not None:
            self._draw_gcode()

        self.ax.set_title(self.tr("main_plot_title"))
        self.ax.set_xlabel(self.tr("x_label"))
        self.ax.set_ylabel(self.tr("y_label"))

        if self.equal_aspect_var.get():
            self.ax.set_aspect("equal", adjustable="box")
        else:
            self.ax.set_aspect("auto")

        self.ax.grid(False)
        self.figure.tight_layout()

        if old_limits is not None:
            try:
                self.ax.set_xlim(old_limits[0])
                self.ax.set_ylim(old_limits[1])
            except Exception:
                self.zoom_all()
        else:
            self.zoom_all()

        self._update_info()
        self.canvas.draw_idle()

    def _draw_probe_map(self):
        pm = self.probe_map
        xmin, xmax, ymin, ymax = pm.bounds

        if self.show_heatmap_var.get():
            _, _, zd = pm.dense_surface()
            self.image = self.ax.imshow(
                zd,
                extent=[xmin, xmax, ymin, ymax],
                origin="lower",
                interpolation="bilinear",
                alpha=0.85,
                cmap="viridis",
            )
            self.colorbar = self.figure.colorbar(self.image, ax=self.ax, fraction=0.046, pad=0.04)
            self.colorbar.set_label(self.tr("colorbar_label"))

        if self.show_points_var.get():
            xs_mesh, ys_mesh = np.meshgrid(pm.xs, pm.ys)
            self.ax.scatter(
                xs_mesh.ravel(),
                ys_mesh.ravel(),
                s=22,
                c="white",
                edgecolors="black",
                linewidths=0.5,
                zorder=4,
            )

        if self.show_grid_var.get():
            for x in pm.xs:
                self.ax.plot([x, x], [pm.ys[0], pm.ys[-1]], color="yellow", linewidth=0.7, alpha=0.9, zorder=2)
            for y in pm.ys:
                self.ax.plot([pm.xs[0], pm.xs[-1]], [y, y], color="yellow", linewidth=0.7, alpha=0.9, zorder=2)

        if self.hover_marker is None:
            self.hover_marker = self.ax.scatter([], [], s=40, facecolors="none", edgecolors="cyan", linewidths=1.2, zorder=8)

        if self.show_outliers_var.get() and pm.changed_points:
            ox = [p[0] for p in pm.changed_points]
            oy = [p[1] for p in pm.changed_points]
            self.ax.scatter(ox, oy, s=90, marker="x", c="red", linewidths=2.0, zorder=5)

    def _segment_should_be_corrected(self, seg):
        apply_below_z = float(self.apply_below_z_var.get())
        return seg["end"][2] <= apply_below_z or seg["start"][2] <= apply_below_z

    def _get_corrected_preview_segments(self):
        if self.probe_map is None or not self.gcode_path:
            return []
        if self.corrected_preview_segments is None:
            try:
                self.corrected_preview_segments = generate_corrected_preview_segments(
                    self.gcode_path,
                    self.probe_map,
                    apply_below_z=float(self.apply_below_z_var.get()),
                    segment_step=max(0.05, float(self.segment_step_var.get())),
                )
            except Exception:
                self.corrected_preview_segments = []
        return self.corrected_preview_segments


    def _draw_gcode(self):
        if self.show_original_var.get():
            for seg in self.gcode.cutting_segments:
                x1, y1, _ = seg["start"]
                x2, y2, _ = seg["end"]
                self.ax.plot([x1, x2], [y1, y2], color="black", linewidth=0.9, alpha=0.85, zorder=6)

        if self.show_corrected_var.get() and self.probe_map is not None:
            corrected_segments = self._get_corrected_preview_segments()
            corrections = [float(seg.get("corr", 0.0) or 0.0) for seg in corrected_segments if seg["kind"] == "cut"]
            max_abs = max([abs(c) for c in corrections], default=1.0) or 1.0
            norm = mcolors.TwoSlopeNorm(vcenter=0.0, vmin=-max_abs, vmax=max_abs)
            cmap = cm.get_cmap("coolwarm")

            for seg in corrected_segments:
                x1, y1, _ = seg["start"]
                x2, y2, _ = seg["end"]
                if seg["kind"] == "rapid":
                    continue
                corr = float(seg.get("corr", 0.0) or 0.0)
                color = cmap(norm(corr)) if self.color_corrected_var.get() else "limegreen"
                self.ax.plot([x1, x2], [y1, y2], color=color, linewidth=1.5, alpha=0.9, zorder=7)

        if self.show_rapids_var.get():
            for seg in self.gcode.rapid_segments:
                x1, y1, _ = seg["start"]
                x2, y2, _ = seg["end"]
                self.ax.plot([x1, x2], [y1, y2], color="gray", linewidth=0.7, alpha=0.6, linestyle="--", zorder=3)

        if self.gcode.bounds:
            min_x, max_x, min_y, max_y = self.gcode.bounds
            self.ax.plot(
                [min_x, max_x, max_x, min_x, min_x],
                [min_y, min_y, max_y, max_y, min_y],
                color="magenta",
                linewidth=1.0,
                alpha=0.85,
                zorder=5,
            )


    def _update_info(self):
        lines = []

        if self.probe_map:
            pm = self.probe_map
            lines.append(self.tr("info_csv", name=os.path.basename(self.probe_path)))
            lines.append(self.tr("info_probe_grid", x=len(pm.xs), y=len(pm.ys)))
            lines.append(self.tr("info_x_range", v1=pm.xs[0], v2=pm.xs[-1]))
            lines.append(self.tr("info_y_range", v1=pm.ys[0], v2=pm.ys[-1]))
            lines.append(self.tr("info_z_minmax", v1=pm.z_min, v2=pm.z_max))
            lines.append(self.tr("info_diff", value=(pm.z_max - pm.z_min)))

            raw_z = self._raw_z_values()
            if raw_z.size:
                lines.append(self.tr("info_median_z", value=float(np.median(raw_z))))
                lines.append(self.tr("info_threshold", value=float(self.outlier_threshold_var.get())))
                lines.append(self.tr("info_segment_step", value=float(self.segment_step_var.get())))
            mn_corr, mx_corr = self._correction_range()
            if mn_corr is not None:
                lines.append(self.tr("info_min_correction", value=mn_corr))
                lines.append(self.tr("info_max_correction", value=mx_corr))

            lines.append(self.tr("info_fixed_outliers", count=len(pm.changed_points)))
            if pm.changed_points:
                for x, y, old, new in pm.changed_points[:6]:
                    lines.append(f"  X{x:.1f} Y{y:.1f}: {old:.4f} → {new:.4f}")
                if len(pm.changed_points) > 6:
                    lines.append("  ...")
            lines.append("")

        if self.gcode:
            lines.append(self.tr("info_gcode", name=os.path.basename(self.gcode_path)))
            lines.append(self.tr("info_segments", count=len(self.gcode.segments)))
            lines.append(self.tr("info_cutting", count=len(self.gcode.cutting_segments)))
            lines.append(self.tr("info_rapid", count=len(self.gcode.rapid_segments)))
            if self.gcode.bounds:
                min_x, max_x, min_y, max_y = self.gcode.bounds
                lines.append(self.tr("info_bounds_x", v1=min_x, v2=max_x))
                lines.append(self.tr("info_bounds_y", v1=min_y, v2=max_y))
            if self._gcode_exceeds_probe_bounds():
                lines.append(self.tr("warn_gcode_outside"))
            lines.append("")
            lines.append(self.tr("info_path_switching"))
            lines.append(self.tr("info_path_original"))
            lines.append(self.tr("info_path_corrected"))
            lines.append(self.tr("info_path_red"))
            lines.append(self.tr("info_path_blue"))

        self.info_text.configure(state="normal")
        self.info_text.delete("1.0", "end")
        self.info_text.insert("1.0", "\n".join(lines) if lines else self.tr("info_nothing_loaded"))
        self.info_text.configure(state="disabled")

    def _nearest_cut_segment(self, x, y):
        if self.gcode is None:
            return None

        best = None
        best_dist = float("inf")

        for seg in self.gcode.cutting_segments:
            x1, y1, z1 = seg["start"]
            x2, y2, z2 = seg["end"]
            dist, t, qx, qy = point_to_segment(x, y, x1, y1, x2, y2)
            if dist < best_dist:
                z_at = z1 + t * (z2 - z1)
                best = {"seg": seg, "dist": dist, "t": t, "qx": qx, "qy": qy, "z": z_at}
                best_dist = dist

        if best is None:
            return None

        xlim = self.ax.get_xlim()
        ylim = self.ax.get_ylim()
        tol = max((xlim[1] - xlim[0]), (ylim[1] - ylim[0])) * 0.015
        return best if best["dist"] <= tol else None

    def on_mouse_move(self, event):
        if event.inaxes != self.ax or event.xdata is None or event.ydata is None:
            return

        if self.hover_marker is not None:
            self.hover_marker.set_offsets([[event.xdata, event.ydata]])
            self.canvas.draw_idle()

        parts = [
            self.tr("mouse_x", value=event.xdata),
            self.tr("mouse_y", value=event.ydata),
        ]

        corr = None
        if self.probe_map is not None:
            corr = self.probe_map.interpolate(event.xdata, event.ydata)
            if corr is not None:
                parts.append(self.tr("mouse_map_z", value=corr))

        nearest = self._nearest_cut_segment(event.xdata, event.ydata)
        if nearest is not None:
            z_original = nearest["z"]
            parts.append(self.tr("mouse_orig_z", value=z_original))
            if corr is not None and self._segment_should_be_corrected(nearest["seg"]):
                z_final = z_original + corr
                parts.append(self.tr("mouse_corrected_z", value=z_final))
                parts.append(self.tr("mouse_diff", value=corr))
            else:
                parts.append(self.tr("mouse_no_change"))

        self.status_var.set(" | ".join(parts))

    def export_gcode(self):
        if not self.probe_map or not self.gcode_path:
            messagebox.showwarning(self.tr("missing_data_title"), self.tr("missing_both"))
            return

        default_name = os.path.splitext(os.path.basename(self.gcode_path))[0] + "_autolevel.gcode"
        dst = filedialog.asksaveasfilename(
            title=self.tr("save_autolevel_gcode"),
            defaultextension=".gcode",
            initialfile=default_name,
            filetypes=[("G-code", "*.gcode"), ("All files", "*.*")],
        )
        if not dst:
            return

        try:
            segment_step = max(0.05, float(self.segment_step_var.get()))
            changed = export_autoleveled_gcode(
                self.gcode_path,
                dst,
                self.probe_map,
                apply_below_z=float(self.apply_below_z_var.get()),
                segment_step=segment_step,
            )
            self.save_config()
            messagebox.showinfo(
                self.tr("done_title"),
                self.tr("saved_to", path=dst, changed=changed)
            )
            self.status_var.set(self.tr("export_done_status", name=os.path.basename(dst)))
        except Exception as e:
            messagebox.showerror(self.tr("export_error_title"), str(e))


    def _gcode_exceeds_probe_bounds(self):
        if self.probe_map is None or self.gcode is None or not self.gcode.bounds:
            return False
        pminx, pmaxx, pminy, pmaxy = self.probe_map.bounds
        gminx, gmaxx, gminy, gmaxy = self.gcode.bounds
        eps = 1e-9
        return gminx < pminx - eps or gmaxx > pmaxx + eps or gminy < pminy - eps or gmaxy > pmaxy + eps

    def _correction_range(self):
        if self.probe_map is None or self.gcode is None:
            return None, None
        values = []
        for seg in self.gcode.cutting_segments:
            for x, y, _ in (seg["start"], seg["end"]):
                values.append(self.probe_map.interpolate(x, y))
        if not values:
            return None, None
        return float(min(values)), float(max(values))

    def _stats_text(self):
        lines = []
        if self.probe_path:
            lines.append(f"Probe CSV: {os.path.basename(self.probe_path)}")
        if self.gcode_path:
            lines.append(f"G-code: {os.path.basename(self.gcode_path)}")
        lines.append(f"Apply below Z: {float(self.apply_below_z_var.get()):.4f} mm")
        lines.append(f"Segment step: {float(self.segment_step_var.get()):.4f} mm")
        if self.probe_map is not None:
            mn, mx = self._correction_range()
            if mn is not None:
                lines.append(f"Min correction: {mn:+.4f} mm")
                lines.append(f"Max correction: {mx:+.4f} mm")
            lines.append(f"Probe bounds X: {self.probe_map.bounds[0]:.3f} .. {self.probe_map.bounds[1]:.3f}")
            lines.append(f"Probe bounds Y: {self.probe_map.bounds[2]:.3f} .. {self.probe_map.bounds[3]:.3f}")
        if self.gcode is not None and self.gcode.bounds:
            lines.append(f"G-code bounds X: {self.gcode.bounds[0]:.3f} .. {self.gcode.bounds[1]:.3f}")
            lines.append(f"G-code bounds Y: {self.gcode.bounds[2]:.3f} .. {self.gcode.bounds[3]:.3f}")
            lines.append(f"Segments: {len(self.gcode.segments)}")
            lines.append(f"Cutting: {len(self.gcode.cutting_segments)}")
            lines.append(f"Rapid: {len(self.gcode.rapid_segments)}")
        if self._gcode_exceeds_probe_bounds():
            lines.append("WARNING: G-code exceeds probe bounds; edge clamping is used.")
        return "\n".join(lines)

    def export_stats(self):
        if self.probe_map is None and self.gcode is None:
            messagebox.showwarning(self.tr("missing_data_title"), self.tr("missing_both"))
            return
        base = "autolevel_stats.txt"
        if self.gcode_path:
            base = os.path.splitext(os.path.basename(self.gcode_path))[0] + "_stats.txt"
        dst = filedialog.asksaveasfilename(
            title=self.tr("save_stats"),
            defaultextension=".txt",
            initialfile=base,
            filetypes=[("Text", "*.txt"), ("All files", "*.*")],
        )
        if not dst:
            return
        with open(dst, "w", encoding="utf-8") as f:
            f.write(self._stats_text())
        self.status_var.set(self.tr("stats_saved", name=os.path.basename(dst)))

    def reload_last_files(self):
        reloaded = False
        saved_probe = self.config.get("last_probe_path")
        saved_gcode = self.config.get("last_gcode_path")
        if saved_probe and os.path.exists(saved_probe):
            self.probe_path = saved_probe
            self._load_probe()
            reloaded = True
        if saved_gcode and os.path.exists(saved_gcode):
            self.gcode_path = saved_gcode
            self.gcode = parse_gcode(saved_gcode)
            reloaded = True
        if reloaded:
            self.corrected_preview_segments = None
            self.refresh_plot(preserve_view=False)
            self.save_config()

    def clear_loaded_data(self):
        self.probe_map = None
        self.gcode = None
        self.probe_path = None
        self.gcode_path = None
        self.image = None
        self.corrected_preview_segments = None
        self._remove_colorbar()
        self.ax.clear()
        self.hover_marker = None
        self.canvas.draw_idle()
        self.status_var.set(self.tr("status_ready"))
        self.save_config()
        self._update_info()

    def on_close(self):
        self.save_config()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()

    try:
        icon_path = resource_path("cnc_pcb_icon.ico")
        root.iconbitmap(icon_path)
    except Exception as e:
        print("Icon error:", e)

    app = PCBHeightmapApp(root)
    root.mainloop()