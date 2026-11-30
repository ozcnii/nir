"""Recreate research figures from documented observations; no new experiments.
Run: uv run --no-project --with matplotlib==3.11.2 python scripts/make_figures.py
"""
from pathlib import Path
import csv
import argparse
import statistics
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser(description="Recreate the research figures from the recorded measurements.")
parser.add_argument("--output", type=Path, default=ROOT / "figures")
OUT = parser.parse_args().output
OUT.mkdir(parents=True, exist_ok=True)
rows = {}
with (ROOT / "measurements-issue39.csv").open(encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f, delimiter=";"):
        key = (row["series"], row["method"], row["metric"])
        values = tuple(float(row[f"measurement_{i}"]) for i in range(1, 6))
        expected = tuple(float(row[k]) for k in ("min", "median", "max"))
        assert (min(values), statistics.median(values), max(values)) == expected, key
        assert key not in rows, key
        rows[key] = values
assert len(rows) == 22 * 6, len(rows)

font_path = Path("/System/Library/Fonts/Supplemental/Times New Roman.ttf")
if font_path.exists():
    font_manager.fontManager.addfont(str(font_path))
    family = font_manager.FontProperties(fname=str(font_path)).get_name()
else:
    family = "DejaVu Serif"
plt.rcParams.update({
    "font.family": family, "font.size": 11, "axes.labelsize": 11,
    "axes.titlesize": 12, "xtick.labelsize": 10, "ytick.labelsize": 11,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "0.25", "axes.linewidth": .8,
    "figure.facecolor": "white", "axes.facecolor": "white",
    "savefig.facecolor": "white", "hatch.linewidth": .65,
})
def save(fig, name):
    fig.savefig(OUT / name, dpi=450, pad_inches=.08, bbox_inches="tight")
    plt.close(fig)

# #37: main 120 = 60+60, union adds 48; #38: 113/55 grouped split.
fig, ax = plt.subplots(figsize=(6.3,2.1))
for y, parts in [(1,[(60,"Циан", "0.8",""),(60,"Домклик","0.9",""),(48,"Дополнительные","white","")]), (0,[(113,"Разработочная","0.8",""),(55,"Закрытая","0.96","")])]:
    left=0
    for v,l,c,h in parts:
        ax.barh(y,v,left=left,height=.52,color=c,edgecolor="0.25",hatch=h,linewidth=.7)
        ax.text(left+v/2,y,f"{l}\n{v}",ha="center",va="center",fontsize=9.5)
        left+=v
    assert left == 168
ax.set_yticks([0,1],["Разбиение","Формирование"])
ax.set_xlim(0,170)
ax.set_xticks([0,40,80,120,168])
ax.set_xlabel("Число уникальных объявлений")
ax.spines["left"].set_visible(False)
ax.tick_params(axis="y",length=0)
fig.tight_layout()
save(fig,"figure_corpus.png")

# #39: exactly two true duplicate pairs; both normalized; neither admitted/merged.
fig, ax = plt.subplots(figsize=(6.3,2.3))
steps=["Подтверждённые совпадения","Оба объявления нормализованы","Пары дошли до отбора","Пары объединены"]
values=[2,2,0,0]
ys=list(range(3,-1,-1))
ax.barh(ys,values,color="0.72",edgecolor="0.25",height=.45,linewidth=.7)
for y,v in zip(ys,values):
    ax.text(v+.055,y,f"{v} из 2",ha="left",va="center")
ax.set_yticks(ys,steps)
ax.set_xlim(0,2.7)
ax.set_xticks([0,1,2])
ax.set_xlabel("Число подтверждённых пар")
ax.grid(axis="x",color=".88",linewidth=.6)
ax.set_axisbelow(True)
ax.spines["left"].set_visible(False)
ax.tick_params(axis="y",length=0)
fig.tight_layout()
save(fig,"figure_duplicate_losses.png")

# #39: five independent technical repetitions; plot actual observed points,
# min/max interval and median. Horizontal axes deliberately separate.
fig, axs = plt.subplots(1,2,figsize=(6.5,2.55),sharey=True)
for ax,s,title,xlim,tick in [
    (axs[0],"main","а) Основная серия (41 объявление)",(125,255),25),
    (axs[1],"hard","б) Сложная серия (16 объявлений)",(55,85),10)]:
    for y,m in enumerate(["M2","M1","M0"]):
        vs=rows[(s,m,"Offline целиком")]
        ax.hlines(y,min(vs),max(vs),color="0.35",linewidth=1,zorder=2)
        ax.vlines([min(vs),max(vs)],y-.11,y+.11,color="0.35",linewidth=1,zorder=2)
        ax.scatter(vs,[y+j for j in [-.16,-.08,0,.08,.16]],s=21,facecolor="white",edgecolor="0.18",linewidth=.8,zorder=3)
        ax.scatter(statistics.median(vs),y,s=39,marker="D",facecolor="0.15",edgecolor="white",linewidth=.4,zorder=4)
    ax.set_title(title, fontsize=10)
    ax.set_xlim(*xlim)
    ax.set_ylim(-.45,2.48)
    ax.xaxis.set_major_locator(MultipleLocator(tick))
    ax.set_xlabel("Время, мс")
    ax.set_yticks([0,1,2],["M2","M1","M0"])
    ax.grid(axis="x",linewidth=.6,color=".88")
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y",length=0)
fig.tight_layout(w_pad=1.1)
save(fig,"figure_offline_times.png")

# Quantitative re-computation for prose.
assert math.comb(168,2)==14028 and math.comb(120,2)==7140
assert math.comb(41,2)==820 and math.comb(16,2)==120
assert sum([6,13169,853])==14028
assert sum([0,776,44])==820 and sum([2,1,5])==8
print("Parsed source rows:",len(rows))
for s in ("main","hard"):
    for m in ("M0","M1","M2"):
        vals=rows[(s,m,"Offline целиком")]
        rss=rows[(s,m,"python_peak_rss_bytes")]
        print(s,m, "time min/median/max", min(vals), statistics.median(vals), max(vals), "median RSS MiB", round(statistics.median(rss)/2**20,2))
print("candidate proportions main 102/820",102/820,"hard all 14/120",14/120,"hard target 1/8",1/8)
