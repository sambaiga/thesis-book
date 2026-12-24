# Cover of the print edition: front, back and the printer wrap (RGB and CMYK). Needs the umeme repository for its style helpers:
#   cd ../umeme && uv run --with pypdf python ../thesis-book/scripts/cover.py ../thesis-book/assets/cover 202
"""Print set of the thesis cover: a wrap (back, spine, front) with bleed in RGB and CMYK, a guides sheet and the two A4 pages.

Standards as in the umeme books (umeme.style.wrap, covers, cmyk): A4 trim, 3.175 mm bleed, spine = pages x 0.0572 mm, no text
within 12 mm of the trim, no line thinner than 0.5 pt, fonts embedded, total ink at most 240 per cent in the CMYK file.
"""
import subprocess, sys, textwrap
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

from umeme.style import cmyk
from umeme.style.covers import fit
from umeme.style.diagrams import _glyph

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
PAGES = int(sys.argv[2]) if len(sys.argv) > 2 else 202
T = "/Users/anthonyfaustine/Documents/projects/thesis-book/"
mpl.rcParams.update({"pdf.fonttype": 42, "svg.fonttype": "path"})
BOLD, REG = FontProperties(fname=T + "texgyreheros-bold.otf"), FontProperties(fname=T + "texgyreheros-regular.otf")
INK, TEAL, ORANGE, ORANGE_INK = "#1E293B", "#107591", "#F69A48", "#8A4A0E"
SLATE, PALE, RULE = "#64748B", "#CBD5E1", "#E2E8F0"
BANDS = ["#E4F1F5", "#C6E1EA", "#9FCBDB"]
WALL, WALL2, WIN, DOOR, MODULE, EVBLUE = "#E9EEF4", "#D5DEE8", "#BAE6FD", "#94A3B8", "#1E3A8A", "#0369A1"
ROOFS = ("#107591", "#1E293B")
W, H = 210.0, 297.0          # the A4 trim, in millimetres
BLEED, SAFE = 3.175, 12.0
SPINE = PAGES * 0.0572
CX = W / 2
logo = plt.imread(T + "assets/ist-logo.png")
GUIDE = "#FF2D95"


def house(ax, cx, gy, w, wall, roof, roof_col, pv):
    ax.add_patch(Rectangle((cx - w / 2, gy), w, wall, facecolor=WALL, edgecolor="none", zorder=4))
    ax.add_patch(Rectangle((cx - w / 2, gy), w * 0.16, wall, facecolor=WALL2, edgecolor="none", zorder=4))
    ov = 2.2
    ax.add_patch(Polygon([(cx - w / 2 - ov, gy + wall), (cx, gy + wall + roof), (cx + w / 2 + ov, gy + wall)], closed=True, facecolor=roof_col, edgecolor="none", zorder=6))
    for dx in (-w * 0.27, w * 0.27):
        ax.add_patch(Rectangle((cx + dx - 2.6, gy + wall * 0.50), 5.2, 6.0, facecolor=WIN, edgecolor="none", zorder=5))
    ax.add_patch(Rectangle((cx - 2.0, gy), 4.0, wall * 0.50, facecolor=DOOR, edgecolor="none", zorder=5))
    if pv:
        for side in (-1, 1):
            a, b = 0.22, 0.80
            pt = lambda t, off: np.array([cx + side * (w / 2 + ov) * (1 - t), gy + wall + roof * t + off])
            ax.add_patch(Polygon([pt(a, 0.9), pt(b, 0.9), pt(b, 3.4), pt(a, 3.4)], closed=True, facecolor=MODULE, edgecolor="white", linewidth=0.6, zorder=8))
            for t in np.linspace(a, b, 5)[1:-1]:
                p, q = pt(t, 0.9), pt(t, 3.4)
                ax.plot([p[0], q[0]], [p[1], q[1]], color="white", linewidth=0.5, zorder=9)


def car(ax, cx, gy, s):
    ax.add_patch(FancyBboxPatch((cx - 11 * s, gy + 2.2 * s), 22 * s, 5.6 * s, boxstyle="round,pad=0,rounding_size=2.2", facecolor=EVBLUE, edgecolor="none", zorder=7))
    ax.add_patch(Polygon([(cx - 6.5 * s, gy + 7.6 * s), (cx - 3.5 * s, gy + 11.4 * s), (cx + 4.5 * s, gy + 11.4 * s), (cx + 8.0 * s, gy + 7.6 * s)], closed=True, facecolor=EVBLUE, edgecolor="none", zorder=7))
    ax.add_patch(Polygon([(cx - 4.8 * s, gy + 8.0 * s), (cx - 2.8 * s, gy + 10.5 * s), (cx + 0.6 * s, gy + 10.5 * s), (cx + 0.6 * s, gy + 8.0 * s)], closed=True, facecolor="white", edgecolor="none", zorder=8))
    ax.add_patch(Polygon([(cx + 1.6 * s, gy + 8.0 * s), (cx + 1.6 * s, gy + 10.5 * s), (cx + 4.0 * s, gy + 10.5 * s), (cx + 6.4 * s, gy + 8.0 * s)], closed=True, facecolor="white", edgecolor="none", zorder=8))
    for dx in (-6.8 * s, 6.8 * s):
        ax.add_patch(Circle((cx + dx, gy + 2.4 * s), 2.5 * s, facecolor=INK, edgecolor="white", linewidth=0.8, zorder=9))


def sag(p, q, depth):
    t = np.linspace(0, 1, 60)
    return p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t - depth * 4 * t * (1 - t)


def foot(ax, x, author_size, year):
    """The foot, inside the safe margin: the author and the institution."""
    ax.plot([18, W - 18], [36.0, 36.0], color=RULE, linewidth=0.8)
    ax.text(18, 27.0, "Anthony Faustine", fontproperties=BOLD, fontsize=author_size, color=INK, ha="left", va="center")
    ax.text(18, 19.0, "Instituto Superior Técnico, Universidade de Lisboa", fontproperties=REG, fontsize=9, color=SLATE, ha="left", va="center")
    if year:
        ax.text(W - 18, 27.0, "2026", fontproperties=BOLD, fontsize=author_size, color=TEAL, ha="right", va="center")


def draw_front(ax, bl):
    lw = 40.0; lh = lw * logo.shape[0] / logo.shape[1]
    ax.imshow(logo, extent=(CX - lw / 2, CX + lw / 2, 270 - lh / 2, 270 + lh / 2), aspect="auto", zorder=5, interpolation="none")
    ax.text(CX, 253.0, "PHD THESIS", fontproperties=BOLD, fontsize=10, color=TEAL, ha="center", va="center")
    lines = ("Efficient and Robust Machine Learning", "for Net-Load Forecasting in", "Low-Voltage Distribution Systems")
    size = fit(lines[0], BOLD, 0.84 * W)
    for k, s in enumerate(lines):
        ax.text(CX, 239.0 - k * 12.6, s, fontproperties=BOLD, fontsize=size, color=INK, ha="center", va="center")
    ax.plot([CX - 14, CX + 14], [206.0, 206.0], color=TEAL, linewidth=2.4, solid_capstyle="round")
    ax.text(CX, 196.0, "Probabilistic forecasts for the low-voltage substation", fontproperties=REG, fontsize=13, color=SLATE, ha="center", va="center")
    gy = 56.0
    for r_, a_ in ((19, 0.10), (15, 0.17), (12, 0.30)):
        ax.add_patch(Circle((178, 168), r_, facecolor=ORANGE, edgecolor="none", alpha=a_, zorder=1))
    ax.add_patch(Circle((178, 168), 9.0, facecolor=ORANGE, edgecolor="none", zorder=2))
    xs = np.linspace(24, W + bl + 2, 400); u = (xs - 24) / 191
    yc = gy + 61 + 30 * np.sin(np.pi * u * 0.80) - 6 * u
    for mult, colour in zip((1.0, 0.64, 0.32), BANDS):
        wd = (1.0 + 15.0 * u ** 1.15) * mult
        ax.fill_between(xs, yc - wd, yc + wd, color=colour, linewidth=0, zorder=2)
    ax.plot(xs, yc, color=TEAL, linewidth=3.4, solid_capstyle="round", zorder=3)
    ax.add_patch(Rectangle((-bl - 1, gy - 4.5), W + 2 * bl + 2, 4.5, facecolor=PALE, edgecolor="none", zorder=3))  # runs into the bleed
    px = 18.0
    ax.add_patch(Rectangle((px - 1.1, gy), 2.2, 54.0, facecolor="#64748B", edgecolor="none", zorder=5))
    ax.add_patch(Rectangle((px - 8.0, gy + 51.0), 16.0, 1.8, facecolor="#64748B", edgecolor="none", zorder=5))
    ax.add_patch(FancyBboxPatch((px + 2.0, gy + 34.0), 9.0, 13.0, boxstyle="round,pad=0,rounding_size=1.6", facecolor=INK, edgecolor="none", zorder=6))
    for dx in (4.4, 8.6):
        ax.add_patch(Rectangle((px + dx - 0.5, gy + 47.0), 1.0, 3.2, facecolor=INK, edgecolor="none", zorder=6))
    for k, (cx, rc, pv) in enumerate(((50.0, 0, False), (88.0, 1, True), (150.0, 0, False), (186.0, 1, True))):
        house(ax, cx, gy, 27.0, 22.0, 13.0, ROOFS[rc if k % 2 == 0 else 1 - rc], pv)
        x_, y_ = sag((px + 7.0, gy + 52.0), (cx - 13.5, gy + 23.0), 4.0)
        ax.plot(x_, y_, color=INK, linewidth=0.8, zorder=5)
    car(ax, 119.0, gy, 1.2)
    wx = 88.0 + 13.5
    ax.add_patch(Rectangle((wx, gy + 6.0), 1.6, 5.0, facecolor=EVBLUE, edgecolor="none", zorder=6))
    xc = np.linspace(wx + 1.6, 119.0 - 13.0, 40)
    ax.plot(xc, gy + 8.0 - 3.2 * np.sin(np.pi * (xc - xc[0]) / (xc[-1] - xc[0])), color=EVBLUE, linewidth=1.3, zorder=6)
    _glyph(ax, (119.0, gy + 21.0), "lightning-charge-fill", 15, EVBLUE)
    foot(ax, 0, 17, True)


def draw_back(ax, bl):
    L, R = 24.0, W - 24.0
    ax.text(L, 268.0, "PHD THESIS", fontproperties=BOLD, fontsize=10, color=TEAL, ha="left", va="center")
    ax.text(L, 256.0, "Forecasting the net load of the low-voltage grid", fontproperties=BOLD, fontsize=19, color=INK, ha="left", va="center")
    ax.plot([L, L + 46.0], [250.2, 250.2], color=TEAL, linewidth=2.2, solid_capstyle="round")
    ax.text(L, 241.0, "Lightweight deep neural networks for accurate, reliable and scalable probabilistic forecasts", fontproperties=BOLD, fontsize=10, color=INK, ha="left", va="center")
    abstract = ("Small-scale distributed energy resources, such as electric vehicles and photovoltaic systems, are increasingly "
                "connected to low-voltage distribution networks, and their intermittent output makes the net load at the "
                "substation hard to forecast. This thesis develops lightweight deep neural networks that forecast it "
                "probabilistically, with reliable uncertainty estimates and an inference time up to 90% lower than that of "
                "more complex networks. All methods are implemented in open-source software.")
    y = 232.0
    from matplotlib.textpath import TextPath
    def wd(t):  # width in mm of a string at 11 pt
        return TextPath((0, 0), t, size=11, prop=REG).get_extents().width / 72 * 25.4
    words, lines, cur = abstract.split(), [], []
    for w in words:  # greedy fill of the column, then justify every line but the last
        if cur and wd(" ".join(cur + [w])) > R - L:
            lines.append(cur); cur = []
        cur.append(w)
    lines.append(cur)
    for i, ln in enumerate(lines):
        if i == len(lines) - 1 or len(ln) == 1:
            ax.text(L, y, " ".join(ln), fontproperties=REG, fontsize=11, color=INK, ha="left", va="center")
        else:
            gap = ((R - L) - sum(wd(w) for w in ln)) / (len(ln) - 1)
            x = L
            for w in ln:
                ax.text(x, y, w, fontproperties=REG, fontsize=11, color=INK, ha="left", va="center"); x += wd(w) + gap
        y -= 5.8
    rows = (("bullseye", "Predictive accuracy", "Evaluate models fairly and choose the inputs that matter", "Chapters 3 and 4"),
            ("lightning-charge-fill", "Computational efficiency", "Lightweight MLPF and MLPGAM, up to 90% faster inference", "Chapter 4"),
            ("graph-up", "Reliable uncertainty", "Fully parameterised quantiles and conformal coverage", "Chapters 5 and 6"),
            ("layers-fill", "Joint modelling", "One backbone for active power, reactive power and voltage", "Chapter 7"))
    y -= 12.0
    for name, title, sub, where in rows:
        ax.add_patch(Circle((L + 6.0, y - 1.0), 6.6, facecolor="#E4F1F5", edgecolor="none"))
        _glyph(ax, (L + 6.0, y - 1.0), name, 17, TEAL)
        ax.text(L + 18.5, y + 1.6, title, fontproperties=BOLD, fontsize=12.5, color=INK, ha="left", va="center")
        ax.text(L + 18.5, y - 4.4, sub, fontproperties=REG, fontsize=10, color=SLATE, ha="left", va="center")
        ax.text(R, y + 1.6, where, fontproperties=REG, fontsize=9.5, color=SLATE, ha="right", va="center")
        y -= 21.0
    y += 3.0
    ax.plot([L, R], [y, y], color=RULE, linewidth=0.8); y -= 9.0
    ax.text(L, y, "KEYWORDS", fontproperties=BOLD, fontsize=9, color=TEAL, ha="left", va="center"); y -= 6.4
    for line in textwrap.wrap("Net-load forecasting, Low-voltage distribution networks, Distributed energy resources, Deep neural networks, Probabilistic forecasting.", 86):
        ax.text(L, y, line, fontproperties=REG, fontsize=10, color=INK, ha="left", va="center"); y -= 5.2
    foot(ax, 0, 13, False)
    ax.add_patch(Rectangle((R - 40.0, 44.0), 40.0, 24.0, facecolor="white", edgecolor="none"))  # clear area for a barcode, if an ISBN is assigned


def draw_spine(ax, x0):
    """Title reading downwards, the author at the foot, a teal tile at the head: all within the spine."""
    c = x0 + SPINE / 2
    ax.add_patch(Rectangle((x0, H - 26.0), SPINE, 26.0 + BLEED, facecolor=TEAL, edgecolor="none"))
    ax.text(c, H - 13.0, "PhD", fontproperties=BOLD, fontsize=8, color="white", rotation=-90, ha="center", va="center")
    title = "Efficient and Robust Machine Learning for Net-Load Forecasting in Low-Voltage Distribution Systems"
    ax.text(c, H - 36.0, title, fontproperties=BOLD, fontsize=min(fit(title, BOLD, 185.0), 12.0), color=INK, rotation=-90, ha="center", va="top")
    ax.text(c, 40.0, "Anthony Faustine", fontproperties=BOLD, fontsize=min(9.5, SPINE * 0.7), color=INK, rotation=-90, ha="center", va="top")


def wrap(guides=False):
    b = BLEED
    total_w, total_h = 2 * W + SPINE + 2 * b, H + 2 * b
    fig = plt.figure(figsize=(total_w / 25.4, total_h / 25.4), facecolor="white")
    main = fig.add_axes((0, 0, 1, 1)); main.set_xlim(-b, 2 * W + SPINE + b); main.set_ylim(-b, H + b); main.axis("off")
    back = fig.add_axes(((0) / total_w, 0, (W + b) / total_w, 1)); back.set_xlim(-b, W); back.set_ylim(-b, H + b); back.axis("off")
    front = fig.add_axes(((W + SPINE + b) / total_w, 0, (W + b) / total_w, 1)); front.set_xlim(0, W + b); front.set_ylim(-b, H + b); front.axis("off")
    draw_back(back, b); draw_front(front, b); draw_spine(main, W)
    for a, lims in ((back, (-b, W)), (front, (0, W + b))):
        a.set_xlim(*lims); a.set_ylim(-b, H + b)
    if guides:
        for x in (0, W, W + SPINE, 2 * W + SPINE):
            main.plot([x, x], [-b, H + b], color=GUIDE, linewidth=0.5, zorder=50)
        for y in (0, H):
            main.plot([-b, 2 * W + SPINE + b], [y, y], color=GUIDE, linewidth=0.5, zorder=50)
        for x0, x1 in ((0, W), (W + SPINE, 2 * W + SPINE)):
            main.add_patch(Rectangle((x0 + SAFE, SAFE), (x1 - x0) - 2 * SAFE, H - 2 * SAFE, facecolor="none", edgecolor=GUIDE, linewidth=0.5, linestyle=(0, (3, 3)), zorder=50))
    return fig


def page(draw, bl=0.0):
    fig = plt.figure(figsize=((W + 2 * bl) / 25.4, (H + 2 * bl) / 25.4), facecolor="white")
    ax = fig.add_axes((0, 0, 1, 1)); draw(ax, bl); ax.set_xlim(-bl, W + bl); ax.set_ylim(-bl, H + bl); ax.axis("off")
    return fig


def gs(*a):
    subprocess.run(["gs", "-q", "-dBATCH", "-dNOPAUSE", "-dSAFER", *a], check=True)


PT = 72 / 25.4
with mpl.rc_context({"pdf.compression": 0}):
    wrap().savefig(OUT / "wrap-design.pdf", format="pdf")
page(draw_front).savefig(OUT / "thesis-front.pdf", format="pdf"); page(draw_back).savefig(OUT / "thesis-back.pdf", format="pdf")
(OUT / "wrap-cmyk-design.pdf").write_bytes(cmyk.convert((OUT / "wrap-design.pdf").read_bytes()))
width, height, bl = (2 * W + SPINE + 2 * BLEED) * PT, (H + 2 * BLEED) * PT, BLEED * PT
(OUT / "boxes.ps").write_text(f"[/TrimBox [{bl:.3f} {bl:.3f} {width - bl:.3f} {height - bl:.3f}] /PAGES pdfmark\n[/BleedBox [0 0 {width:.3f} {height:.3f}] /PAGES pdfmark\n")
common = ("-sDEVICE=pdfwrite", "-dPDFSETTINGS=/prepress", "-dDownsampleColorImages=false", "-dDownsampleGrayImages=false", "-dAutoFilterColorImages=false", "-dColorImageFilter=/FlateEncode", "-dFIXEDMEDIA", "-dPDFFitPage", f"-dDEVICEWIDTHPOINTS={width:.3f}", f"-dDEVICEHEIGHTPOINTS={height:.3f}")
gs(f"-sOutputFile={OUT / 'thesis-wrap-rgb.pdf'}", *common, str(OUT / "boxes.ps"), str(OUT / "wrap-design.pdf"))
gs(f"-sOutputFile={OUT / 'thesis-wrap-cmyk.pdf'}", *common, "-sColorConversionStrategy=CMYK", "-sProcessColorModel=DeviceCMYK", str(OUT / "boxes.ps"), str(OUT / "wrap-cmyk-design.pdf"))
try:  # set the trim and bleed boxes on the page, which Ghostscript leaves equal to the media box
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import RectangleObject
    for name in ("thesis-wrap-rgb.pdf", "thesis-wrap-cmyk.pdf"):
        reader = PdfReader(OUT / name); writer = PdfWriter(clone_from=reader)
        pg = writer.pages[0]
        pg.trimbox = RectangleObject([bl, bl, width - bl, height - bl]); pg.bleedbox = RectangleObject([0, 0, width, height])
        pg.cropbox = RectangleObject([0, 0, width, height])
        writer.write(OUT / name)
except ImportError:
    print("pypdf not available: trim and bleed boxes not set")
wrap(guides=True).savefig(OUT / "thesis-wrap-guides.png", dpi=100)
page(draw_front).savefig(OUT / "thesis-front.png", dpi=150); page(draw_back).savefig(OUT / "thesis-back.png", dpi=150)
for f in ("wrap-design.pdf", "wrap-cmyk-design.pdf", "boxes.ps"):
    (OUT / f).unlink()
print(f"wrap {2 * W + SPINE + 2 * BLEED:.1f} x {H + 2 * BLEED:.1f} mm, spine {SPINE:.2f} mm at {PAGES} pages")
