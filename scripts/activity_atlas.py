"""Render a year of public GitHub profile activity as two sizes of the watercolor atlas."""

import argparse
import calendar
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from skimage.measure import find_contours

from atlas_light import light_map


USER = "joecampdb"
RES = 42
CANVAS = "#0d1117"
HATCH = "#3d444d"
INK = "#f0f6fc"
MUTED = "#9198a1"
MOSS = ("#dce8a7", "#b3d48b", "#84bc81", "#509c75", "#277c5d", "#165842")
WATER = ("#d9ebf1", "#bddbe6", "#98c6d9", "#7aafcb", "#6799b7", "#5886a4")


class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.dates = {}
        self.labels = {}
        self.target = None
        self.label_parts = []

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if tag == "td" and "data-date" in props and "id" in props:
            self.dates[props["id"]] = date.fromisoformat(props["data-date"])
        if tag == "tool-tip":
            self.target = props.get("for")
            self.label_parts = []

    def handle_data(self, data):
        if self.target is not None:
            self.label_parts.append(data)

    def handle_endtag(self, tag):
        if tag == "tool-tip" and self.target is not None:
            self.labels[self.target] = "".join(self.label_parts).strip()
            self.target = None


def read_counts(end):
    start = date(end.year, 1, 1)
    url = f"https://github.com/users/{USER}/contributions?from={start}&to={end}"
    request = Request(url, headers={"User-Agent": "Public-GitHub-Calendar-Figure/1.0",
                                    "Accept-Language": "en-US"})
    with urlopen(request, timeout=20) as response:
        parser = CalendarParser()
        parser.feed(response.read().decode("utf-8"))
        parser.close()
    counts = {}
    for cell_id, day in parser.dates.items():
        if start <= day <= end:
            label = parser.labels.get(cell_id, "")
            match = re.match(r"^(No|[\d,]+) contributions? on\b", label)
            if not match or day in counts:
                raise ValueError(f"Invalid or duplicate public contribution cell for {day}")
            counts[day] = 0 if match[1] == "No" else int(match[1].replace(",", ""))
    expected = {start + timedelta(days=i) for i in range((end - start).days + 1)}
    if expected != set(counts):
        raise ValueError("Public calendar is incomplete")
    return dict(sorted(counts.items()))


def pigment(position, palette):
    colors = np.array([ImageColor.getrgb(color) for color in palette])
    anchors = np.linspace(0, 1, len(colors))
    return np.stack([np.interp(position, anchors, channel) for channel in colors.T], axis=-1)


def wash(rng, x, y, spacing):
    """Continuous pigment variation, independent of contribution intensity."""
    samples = rng.normal(size=(int(12 / spacing) + 8, int(31 / spacing) + 8))
    return map_coordinates(samples, [y / spacing + 3, x / spacing + 3], order=3)


def paint(counts):
    grid = np.zeros((12, 31))
    valid = np.zeros_like(grid, dtype=bool)
    for day, n in counts.items():
        grid[day.month - 1, day.day - 1] = n
        valid[day.month - 1, day.day - 1] = True
    iy, ix = np.indices((12 * RES, 31 * RES))
    y, x = (iy + .5) / RES - .5, (ix + .5) / RES - .5
    seen = valid[iy // RES, ix // RES]
    rng = np.random.default_rng(23491)

    # Pin the interpolated map at each observed date; distort only between samples.
    freedom = np.minimum(1, np.hypot(np.sin(np.pi*x), np.sin(np.pi*y)))
    warped = [y + freedom * (.15*wash(rng, x, y, 1.8) + .043*wash(rng, x, y, .46)),
              x + freedom * (.17*wash(rng, x, y, 2.1) + .052*wash(rng, x, y, .52))]
    peak_scale = np.log1p(max(1, grid.max()))
    height_samples = np.log1p(grid) / peak_scale
    sign_samples = np.where(grid > 0, .58 + 1.7*height_samples, -1.12)
    def interpolate(samples):
        return (.76 * map_coordinates(samples, warped, order=3, mode="nearest")
                + .24 * map_coordinates(samples, warped, order=1, mode="nearest"))

    shoreline = interpolate(sign_samples)
    fringe = np.exp(-1.6 * shoreline**2)
    shoreline += freedom * fringe * (.16*wash(rng, x, y, .36) + .06*wash(rng, x, y, .16))
    land = shoreline > 0
    height = np.clip(interpolate(height_samples), 0, 1)
    depth = (gaussian_filter(distance_transform_edt(~land) / RES, 1.8)
             if land.any() else np.full_like(height, 3.0))
    clouds = .62*wash(rng, x, y, 2.4) + .29*wash(rng, x, y, .89) + .09*wash(rng, x, y, .22)
    depth *= np.clip(1 + .14*clouds, .70, 1.35)
    sea_color = pigment(1 - np.exp(-.62*depth), WATER)
    land_color = pigment(height, MOSS)
    color = np.where(land[..., None], land_color, sea_color)
    color = light_map(color, land, height, depth, shoreline, x, y, RES)
    # Granulation and broad washes give the map a printed, slightly uneven surface.
    grain = rng.normal(size=x.shape)
    shade = 2.7*clouds + 1.45*grain + 1.6*wash(rng, x, y, .16)
    shade -= np.where(land, 14*np.exp(-np.abs(shoreline)*9), 0)
    color += shade[..., None]
    raster = Image.fromarray(np.uint8(np.clip(color, 0, 255))).convert("RGBA")
    ink = Image.new("RGBA", raster.size)
    pen = ImageDraw.Draw(ink)
    def contour(field, levels, rgba, mask=None):
        for level in levels:
            for path in find_contours(field, level, mask=mask):
                if len(path) > 5:
                    pen.line([(float(px), float(py)) for py, px in path], fill=rgba, width=1)
    contour(depth, [.18, .42, .78, 1.3, 2.0, 3.0, 4.2, 5.6], (58, 113, 140, 60), ~land)
    contour(height, np.log1p([2, 6, 16, 39, 80, 140])/peak_scale, (31, 99, 67, 124), land)
    contour(shoreline, [0], (51, 102, 82, 178))
    raster = Image.alpha_composite(raster, ink).convert("RGB")
    # Unobserved or nonexistent dates must not look like zero-contribution water.
    hatch = (ix + iy) % 12 < 1
    neutral = np.where(hatch[..., None], ImageColor.getrgb(HATCH), ImageColor.getrgb(CANVAS)).astype("uint8")
    raster.paste(Image.fromarray(neutral), mask=Image.fromarray(np.uint8(~seen)*255))
    actual = land[RES//2::RES, RES//2::RES]
    if not np.array_equal(actual[valid], (grid > 0)[valid]):
        raise ValueError("A day center crossed the coastline")
    return raster


def card(counts, terrain, mobile):
    width, height = (520, 870) if mobile else (1200, 650)
    left, top, mw, mh = (52, 123, 444, 620) if mobile else (100, 122, 1054, 384)
    factor = 2
    sheet = Image.new("RGB", (width*factor, height*factor), CANVAS)
    draw = ImageDraw.Draw(sheet)
    families = {
        "serif": ("georgia.ttf", "LiberationSerif-Regular.ttf", "DejaVuSerif.ttf"),
        "sans": ("segoeui.ttf", "LiberationSans-Regular.ttf", "DejaVuSans.ttf"),
        "bold": ("seguisb.ttf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"),
    }
    fonts = {}
    for family, names in families.items():
        for name in names:
            try:
                fonts[family] = ImageFont.truetype(name, 24)
                break
            except OSError:
                continue
        if family not in fonts:
            raise RuntimeError(f"Install the Liberation or DejaVu fonts to render {family}")

    def label(x, y, string, size=15, fill=INK, font="sans", anchor="lm"):
        face = fonts[font].font_variant(size=round(size*factor))
        draw.text((round(x*factor), round(y*factor)), str(string), font=face, fill=fill, anchor=anchor)

    def line(points, fill, weight=1):
        draw.line([(round(x*factor),round(y*factor)) for x,y in points], fill=fill, width=round(weight*factor))

    def box(x, y, w, h, fill):
        draw.rectangle([round(x*factor),round(y*factor),round((x+w)*factor)-1,round((y+h)*factor)-1],fill=fill)

    def marker(x, y):
        for radius, stroke, weight in [(4.6, "#fef9df", 3.0), (4.6, "#173c40", 1.2)]:
            draw.ellipse(tuple(round(p*factor) for p in (x-radius,y-radius,x+radius,y+radius)),
                         outline=stroke, width=round(weight*factor))

    end = max(counts)
    peak = max(counts, key=counts.get)
    margin = 22 if mobile else 45
    label(margin, 26, "joecampdb  /  GitHub activity", 16, MUTED)
    label(width-margin, 26, f"1 Jan – {end.day} {end:%b %Y}", 15, MUTED, anchor="rm")
    label(margin, 64, "Contribution atlas", 40 if mobile else 48, INK, "serif")
    if not mobile:
        label(width-margin, 68, f"{sum(counts.values()):,} contributions", 23, INK, anchor="rm")
    shape = terrain.transpose(Image.Transpose.TRANSPOSE) if mobile else terrain
    sheet.paste(shape.resize((mw*factor, mh*factor), Image.Resampling.LANCZOS), (left*factor, top*factor))
    frame = [(left,top),(left+mw,top),(left+mw,top+mh),(left,top+mh),(left,top)]
    line(frame, "#3d444d")
    for month in range(1, 13):
        if mobile:
            cx = left + (month-.5)*mw/12
            label(cx, top-14, calendar.month_abbr[month], 14, INK, "sans", "mm")
        else:
            cy = top + (month-.5)*mh/12
            label(left-13, cy, calendar.month_abbr[month], 16, INK, "sans", "rm")
    for day in range(1, 32):
        major = day in [1,5,10,15,20,25,31]
        if mobile:
            cy = top + (day-.5)*mh/31
            line([(left-4,cy),(left,cy)], "#697581")
            if major:
                label(left-9,cy,day,14,INK,anchor="rm")
        else:
            cx = left + (day-.5)*mw/31
            line([(cx,top-4),(cx,top)], "#697581")
            if major:
                label(cx,top-15,day,15,INK,anchor="mm")
    label(left-10 if mobile else left-13,top-15,"Day",12,MUTED,"sans","rm")
    if counts[peak] > 0:
        if mobile:
            marker(left+(peak.month-.5)*mw/12,top+(peak.day-.5)*mh/31)
        else:
            marker(left+(peak.day-.5)*mw/31,top+(peak.month-.5)*mh/12)
    legend_y = top + mh + 25
    start = left if not mobile else margin
    box(start, legend_y-6, 14, 13, WATER[3])
    label(start+22, legend_y, "0 · Ocean", 15)
    ramp_x = start + (112 if mobile else 138)
    ramp_w = 94 if mobile else 132
    ramp = np.uint8(pigment(np.linspace(0,1,ramp_w*factor), MOSS))[None,:,:]
    sheet.paste(Image.fromarray(ramp).resize((ramp_w*factor,12*factor)),(ramp_x*factor,round((legend_y-6)*factor)))
    land_label = f"1–{counts[peak]} · Land" if counts[peak] > 1 else "1+ · Land"
    label(ramp_x+ramp_w+9,legend_y,land_label,15)
    neutral_x = width-margin-(103 if mobile else 160)
    box(neutral_x,legend_y-6,14,13,CANVAS)
    draw.rectangle((neutral_x*factor, (legend_y-6)*factor, (neutral_x+14)*factor-1,
                    (legend_y+7)*factor-1), outline=HATCH, width=factor)
    for d in (4,9):
        line([(neutral_x+d,legend_y-6),(neutral_x,legend_y-6+d)],HATCH)
    label(neutral_x+21,legend_y,"No date",15)
    line([(start,legend_y+24),(width-margin,legend_y+24)],"#3d444d")
    if counts[peak]:
        marker(start+6,legend_y+49)
        noun = "contribution" if counts[peak] == 1 else "contributions"
        label(start+18,legend_y+49,f"Daily peak · {peak.day} {peak:%b} · {counts[peak]} {noun}",16,font="bold")
    else:
        label(start,legend_y+49,"No contributions recorded yet this year.",16,font="bold")
    if mobile:
        label(start,legend_y+76,"Darker green marks more contributions.",15,MUTED)
    else:
        label(width-margin,legend_y+49,"Darker green marks more contributions.",16,MUTED,anchor="rm")
    return sheet.resize((width,height), Image.Resampling.LANCZOS)


def write_atlas(counts, output):
    """Write the two figure sizes and the source values to a staging directory."""
    output.mkdir(parents=True, exist_ok=True)
    terrain = paint(counts)
    for mobile, filename in [(False, "contribution-atlas.png"), (True, "contribution-atlas-mobile.png")]:
        picture = card(counts, terrain, mobile)
        path = output / filename
        picture.save(path, optimize=True)
        with Image.open(path) as saved:
            saved.verify()
    end = max(counts)
    rows = [[] for _ in range(12)]
    for day, n in sorted(counts.items()):
        rows[day.month - 1].append(n)
    (output / "calendar.json").write_text(
        json.dumps({"asOf": end.isoformat(), "counts": rows}, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    print(f"Through {end}: {sum(counts.values()):,} contributions across {len(counts)} observed dates.")


def main():
    today = datetime.now(timezone.utc).date()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--end", type=date.fromisoformat, default=today, help="Last observed day (UTC)")
    parser.add_argument("--output", type=Path, required=True, help="Directory for generated assets")
    args = parser.parse_args()
    if args.end > today:
        parser.error("The last day cannot be in the future")
    write_atlas(read_counts(args.end), args.output)


if __name__ == "__main__":
    main()
