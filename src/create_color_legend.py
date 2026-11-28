
import matplotlib.pyplot as plt
import matplotlib.colors as colors
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "visualizations"
OUTPUT_DIR.mkdir(exist_ok=True)

cmap = colors.LinearSegmentedColormap.from_list(
    "retention",
    ["#F0FAF7", "#168A70"]
)

fig, ax = plt.subplots(figsize=(8, 0.65))

fig.subplots_adjust(
    bottom=0.40,
    top=0.88,
    left=0.04,
    right=0.96
)

norm = colors.Normalize(vmin=0, vmax=100)

cb = fig.colorbar(
    plt.cm.ScalarMappable(norm=norm, cmap=cmap),
    cax=ax,
    orientation="horizontal"
)

cb.set_ticks([0, 25, 50, 75, 100])
cb.set_ticklabels(["0%", "25%", "50%", "75%", "100%"])
cb.ax.tick_params(labelsize=10)
cb.outline.set_visible(False)

plt.savefig(
    OUTPUT_DIR / "retention_color_legend.png",
    dpi=300,
    bbox_inches="tight",
    transparent=True
)

plt.close()

print("Color legend created successfully!")
