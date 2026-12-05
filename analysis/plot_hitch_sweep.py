"""Plot the SolidWorks hitch-angle sweep (analysis/hitch_sweep.csv)."""
import csv, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(here, "hitch_sweep.csv"))))
free = [r for r in rows if r["clash"] == "none"]
x = [float(r["hitch_angle_deg"]) for r in free]
y = [float(r["bed_to_tractor_clearance_mm"]) for r in free]

INK, INK2, GRID, AXIS, BLUE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#257de0"
fig, ax = plt.subplots(figsize=(8, 4.2), dpi=160)
ax.plot(x, y, color=BLUE, lw=2, marker="o", ms=4.5, mfc=BLUE, mec="white", mew=1)
for s in (-92, 92):
    ax.axvline(s, color=AXIS, lw=1, ls=(0, (4, 3)))
ax.text(-91, 29.2, "stop −92°", color=INK2, fontsize=9, ha="left", va="top")
ax.text(91, 29.2, "stop +92°", color=INK2, fontsize=9, ha="right", va="top")
i = y.index(min(y))
ax.annotate(f"min {min(y):.1f} mm", (x[i], y[i]), xytext=(0, -16),
            textcoords="offset points", ha="center", color=INK, fontsize=9)
ax.set_xlim(-100, 100); ax.set_ylim(0, 30)
ax.set_xticks(range(-90, 91, 30))
ax.set_xlabel("Hitch angle (deg)", color=INK2, fontsize=10)
ax.set_ylabel("Clearance (mm)", color=INK2, fontsize=10)
ax.set_title("Trailer bed to tractor clearance over the hitch range (measured in CAD)",
             color=INK, fontsize=11, loc="left", pad=10)
ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(AXIS)
ax.tick_params(colors=INK2, length=0, labelsize=9)
fig.tight_layout()
out = os.path.join(here, "..", "docs", "images", "hitch_clearance.png")
fig.savefig(out, facecolor="white")
print("wrote", os.path.normpath(out))
