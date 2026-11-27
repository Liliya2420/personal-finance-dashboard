# -*- coding: utf-8 -*-
"""用 matplotlib 输出三张静态 PNG，方便直接贴进作业。"""
import os
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.facecolor"] = "white"

OUT = r"E:\学委工作\课程收集\大数据金融课程\大数据金融\outputs"
d = json.load(open(os.path.join(OUT, "_chart_data.json"), encoding="utf-8"))

BLUE, TEAL, ORANGE = "#2563eb", "#0d9488", "#e0870b"
GRAY, INK, GRID = "#94a3b8", "#334155", "#e8edf5"


def style(ax, gx=False, gy=True):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color("#cbd5e1")
    ax.spines["bottom"].set_color("#cbd5e1")
    ax.tick_params(colors=INK, labelsize=10)
    ax.xaxis.label.set_color(INK)
    ax.yaxis.label.set_color(INK)
    ax.set_axisbelow(True)
    if gx:
        ax.grid(axis="x", color=GRID, linewidth=0.8)
    if gy:
        ax.grid(axis="y", color=GRID, linewidth=0.8)


def title(ax, s):
    ax.set_title(s, fontsize=15, fontweight="bold", color=INK,
                 pad=15, loc="left")


def foot(fig, s):
    fig.text(0.012, 0.012, s, fontsize=9, color="#6b7280")


# ---------- 图 1 柱状图 ----------
names = d["bar"]["names"][::-1]
vals = d["bar"]["values"][::-1]
cnts = d["bar"]["counts"][::-1]
fig, ax = plt.subplots(figsize=(11, 6.4))
colors = [ORANGE if i == len(vals) - 1 else BLUE for i in range(len(vals))]
bars = ax.barh(range(len(names)), vals, height=0.62, color=colors, alpha=0.9)
for b, v, n in zip(bars, vals, cnts):
    ax.text(v + max(vals) * 0.012, b.get_y() + b.get_height() / 2,
            "%.3f  (n=%s)" % (v, format(n, ",")),
            va="center", fontsize=9, color=INK)
ax.set_yticks(range(len(names)))
ax.set_yticklabels(names, fontsize=11)
ax.set_xlim(0, max(vals) * 1.30)
ax.set_xlabel("绿色投资1 均值（资本化绿色投资 / 资产总计）", fontsize=11, labelpad=9)
title(ax, "图1  各行业门类 · 上市公司绿色投资1 均值对比（柱状图）")
style(ax, gx=True, gy=False)
foot(fig, "注：仅保留公司-年样本数≥200 的行业门类，按均值降序排列；橙色为均值最高的行业。数据已剔除金融业、ST/PT 并缩尾。")
plt.tight_layout(rect=[0, 0.045, 1, 1])
p1 = os.path.join(OUT, "图1_柱状图_行业绿色投资均值.png")
plt.savefig(p1, dpi=170, bbox_inches="tight")
plt.close()

# ---------- 图 2 散点图 ----------
v = d["scatter"]["vars"]["Size"]
xs = [p[0] for p in v["points"]]
ys = [p[1] for p in v["points"]]
fx = [p[0] for p in v["fit"]]
fy = [p[1] for p in v["fit"]]
fig, ax = plt.subplots(figsize=(11, 6.4))
ax.scatter(xs, ys, s=11, alpha=0.34, color=BLUE, edgecolors="none",
           label="样本点（n=%s）" % format(v["n"], ","))
ax.plot(fx, fy, color=ORANGE, linewidth=2.6,
        label="线性拟合线　相关系数 r = %.4f" % v["r"])
ax.set_xlabel("解释变量 X：公司规模 Size", fontsize=11, labelpad=9)
ax.set_ylabel("被解释变量 Y：绿色投资1", fontsize=11, labelpad=9)
ax.set_ylim(0, d["scatter"]["ycap"])
ax.set_xlim(v["xmin"], v["xmax"])
leg = ax.legend(loc="upper left", fontsize=10, frameon=True)
leg.get_frame().set_edgecolor("#dbe2ef")
title(ax, "图2  公司规模 Size 与绿色投资1 的关系（散点图）")
style(ax, gx=False, gy=True)
foot(fig, "注：随机抽取 3000 个公司-年观测；" + d["scatter"]["ycap_note"] +
     "。" + d["scatter"]["note"] + "。拟合线与 r 基于图中绘出的点计算。")
plt.tight_layout(rect=[0, 0.045, 1, 1])
p2 = os.path.join(OUT, "图2_散点图_公司规模与绿色投资.png")
plt.savefig(p2, dpi=170, bbox_inches="tight")
plt.close()

# ---------- 图 3 折线图 ----------
years = d["line"]["years"]
fig, ax = plt.subplots(figsize=(11, 6.4))
ax.plot(years, d["line"]["series"]["SOE=1"]["values"], marker="o", markersize=4,
        linewidth=2.2, color=BLUE, label="SOE=1（股权性质=1）")
ax.plot(years, d["line"]["series"]["SOE=0"]["values"], marker="o", markersize=4,
        linewidth=2.2, color=TEAL, label="SOE=0（股权性质=0）")
ax.plot(years, d["line"]["all"], linestyle="--", linewidth=2, color=GRAY,
        label="全体样本")
ax.set_xlabel("年份", fontsize=11, labelpad=9)
ax.set_ylabel("绿色投资1 均值", fontsize=11, labelpad=9)
ax.set_xticks(years[::2])
ax.tick_params(axis="x", rotation=45, labelsize=9)
leg = ax.legend(loc="upper left", fontsize=10, frameon=True, ncol=1)
leg.get_frame().set_edgecolor("#dbe2ef")
title(ax, "图3  2001–2024 上市公司绿色投资1 年度均值趋势（折线图）")
style(ax, gx=False, gy=True)
foot(fig, "注：按年份求绿色投资1 均值；SOE=1 / SOE=0 沿用老师数据中的股权性质字段（通常 1 表示国有企业），分组线仅覆盖两表匹配上的年份。")
plt.tight_layout(rect=[0, 0.045, 1, 1])
p3 = os.path.join(OUT, "图3_折线图_绿色投资年度趋势.png")
plt.savefig(p3, dpi=170, bbox_inches="tight")
plt.close()

print("PNG DONE")
