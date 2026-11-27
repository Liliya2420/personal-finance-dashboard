# -*- coding: utf-8 -*-
"""散点图纵轴修正：绿色投资1 有 82.9% 为 0，99分位又是缩尾上限 7.1378，
   直接画会把点全挤在底部。改为显示 0–2.0（覆盖 96.6% 样本），并重算拟合/r。"""
import os
import json
import numpy as np

OUT = r"E:\学委工作\课程收集\大数据金融课程\大数据金融\outputs"
P_JSON = os.path.join(OUT, "_chart_data.json")
P_JS = os.path.join(OUT, "chart_data.js")

YCAP = 2.0
d = json.load(open(P_JSON, encoding="utf-8"))
sc = d["scatter"]
for xv, v in sc["vars"].items():
    pts = [[u, w] for u, w in v["points"] if w <= YCAP]
    xs = np.array([p[0] for p in pts], dtype=float)
    ys = np.array([p[1] for p in pts], dtype=float)
    coef = np.polyfit(xs, ys, 1)
    r = float(np.corrcoef(xs, ys)[0, 1])
    xx = np.linspace(float(xs.min()), float(xs.max()), 60)
    v["points"] = pts
    v["fit"] = [[round(float(u), 3), round(float(w), 5)]
                for u, w in zip(xx, np.polyval(coef, xx))]
    v["r"] = round(r, 4)
    v["slope"] = round(float(coef[0]), 6)
    v["xmin"] = round(float(xs.min()), 3)
    v["xmax"] = round(float(xs.max()), 3)
    v["n"] = int(len(pts))
sc["ycap"] = YCAP
sc["ycap_note"] = "纵轴显示 0–2.0（覆盖约 96.6% 样本）；更大的取值未在图中绘出"
sc["zero_ratio"] = 0.8291
sc["note"] = "约 82.9% 的公司-年样本绿色投资1 记为 0，因此底部存在密集点带，属真实数据特征"

js = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
open(P_JS, "w", encoding="utf-8").write("const DATA = " + js + ";\n")
open(P_JSON, "w", encoding="utf-8").write(js)

with open(os.path.join(OUT, "_merge_report.txt"), "a", encoding="utf-8") as f:
    f.write("\n【散点图口径修正】纵轴 0–2.0，剔除 >2.0 的极值点后重算拟合线与相关系数\n")
    for xv, v in sc["vars"].items():
        f.write("  X=%-8s n=%d r=%.4f slope=%.6f\n" % (xv, v["n"], v["r"], v["slope"]))
print("PATCH DONE")
