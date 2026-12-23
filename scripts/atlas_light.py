"""Bake relief, wave reflections and soft terrain shadows into the calendar pigments."""

import numpy as np
from scipy.ndimage import map_coordinates


def sample(field, x, y):
    return map_coordinates(field, (y, x), order=1, mode="nearest", prefilter=False)


def ocean_height(x, y, depth):
    """A static realization of crossing swells, in calendar-cell units."""
    fetch = 0.46 + 0.54 * np.tanh(depth * 1.6)
    wind = 0.13 * np.sin(0.9*x + 0.6*y) + 0.09 * np.sin(0.6*x - 1.2*y)
    primary = 0.020 * np.sin(2.6*x + 7.7*y + 3.7*wind)
    swell = 0.011 * np.sin(-4.2*x + 12.1*y + np.sin(0.8*x + 0.7*y))
    ripples = 0.005 * np.sin(5.9*x + 21.7*y + 7.4*wind)
    modulation = 0.74 + 0.26 * np.sin(0.9*y - 0.5*x)
    return fetch * (primary + swell + modulation * ripples)


def ray_hits(surface, px, py, resolution, view):
    """March near-vertical camera rays to their first air-to-surface crossing."""
    high, low = float(surface.max()) + 0.012, float(surface.min()) - 0.012
    step = (high - low) / 42
    drift_x, drift_y = resolution * view[:2] / view[2]
    hit_z = np.full(surface.shape, np.nan, dtype=np.float32)
    previous_gap = high - sample(surface, px + drift_x*high, py + drift_y*high)
    for z in np.linspace(high-step, low, 42):
        gap = z - sample(surface, px + drift_x*z, py + drift_y*z)
        crossed = (gap <= 0) & np.isnan(hit_z)
        if crossed.any():
            # Interpolate the first bracket instead of quantizing the highlights.
            delta = previous_gap[crossed] - gap[crossed]
            hit_z[crossed] = z - step * gap[crossed] / np.maximum(delta, 1e-8)
        previous_gap = gap
    if not np.isfinite(hit_z).all():
        raise ValueError("Camera rays failed to intersect the bounded height field")
    return px + drift_x*hit_z, py + drift_y*hit_z, hit_z


def light_map(color, land, height, depth, shoreline, x, y, resolution):
    """Light a real height field while keeping calendar colors anchored to dates."""
    coast = np.clip(shoreline / 1.2, 0, 1)
    coast = coast**2 * (3 - 2*coast)
    water = ocean_height(x, y, depth) * np.clip(-shoreline*3, 0, 1)
    surface = np.where(land, coast * (0.025 + 0.56*height), water).astype(np.float32)
    py, px = np.indices(surface.shape, dtype=np.float32)
    view = np.array([0.15, -0.08, 1.0], dtype=np.float32)
    view /= np.linalg.norm(view)
    sun = np.array([-0.51, -0.53, 0.72], dtype=np.float32)
    sun /= np.linalg.norm(sun)
    hx, hy, hz = ray_hits(surface, px, py, resolution, view)
    slope_y, slope_x = np.gradient(surface, 1/resolution)
    nx, ny = -sample(slope_x, hx, hy), -sample(slope_y, hx, hy)
    normal_length = np.sqrt(nx**2 + ny**2 + 1)
    diffuse = np.clip((nx*sun[0] + ny*sun[1] + sun[2])/normal_length, 0, 1)

    # March toward the light. A finite angular band softens the cast-shadow edge.
    horizon = np.full_like(hz, -1)
    for distance in np.linspace(0.045, 1.15, 23):
        ahead = sample(surface, hx + sun[0]*distance*resolution,
                       hy + sun[1]*distance*resolution)
        obstruction = (ahead - hz - 0.012)/distance - sun[2]
        horizon = np.maximum(horizon, obstruction)
    visibility = 1 - np.clip((horizon + 0.04)/0.22, 0, 1)
    direct = diffuse * visibility
    paint = np.asarray(color) * np.where(land, 0.74 + 0.38*direct,
                                         0.87 + 0.18*direct)[..., None]

    halfway = sun + view
    halfway /= np.linalg.norm(halfway)
    n_dot_h = np.clip((nx*halfway[0] + ny*halfway[1] + halfway[2])/normal_length, 0, 1)
    # A broad sky reflection and a narrower sun glint share the same wave normal.
    sky_patch = 0.35 + 0.65*np.exp(-((x - 9 - y*.40)/8.5)**2)
    glint = (0.21*n_dot_h**30 + 0.32*n_dot_h**115) * visibility * sky_patch
    glint = np.where(land, 0, glint)[..., None]
    return paint * (1-glint) + np.array([237, 247, 252]) * glint
