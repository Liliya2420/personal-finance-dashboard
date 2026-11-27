# -*- coding: utf-8 -*-
"""[作业四] 平行趋势图（事件研究法）：静态 PNG，标准学术样式
点估计 + 95% 置信区间误差棒 + y=0 参考线 + 政策前后分色 + 基准期 -1
"""
import os, csv, math
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")  # 仓库内 results/ 目录（相对路径，克隆后可复现）
CSVE = os.path.join(OUT, "平行趋势_事件研究系数.csv")
CSVB = os.path.join(OUT, "基准回归_核心系数beta.csv")
DEST = os.path.join(OUT, "跨境电商政策_平行趋势图.png")

S = 2
W, H = 1500, 1180
img = Image.new("RGB", (W * S, H * S), "#ffffff")
d = ImageDraw.Draw(img)

FT = "C:/Windows/Fonts/msyh.ttc"
FB = "C:/Windows/Fonts/msyhbd.ttc"
def f(sz, bold=False):
    return ImageFont.truetype(FB if bold else FT, sz * S)

C = dict(
    pre="#3d6fa5", post="#d1495b", link="#8b93a1",
    zero="#9aa2ad", vline="#e08a3c", grid="#e9edf2",
    text="#2b3038", muted="#7a828f", axis="#c9ced6",
    prebg="#f5f8fc", postbg="#fdf7ef",
    good="#2e7d5b", warn="#b5651d",
)

def txt(x, y, s, sz=12, fill=None, bold=False, anchor=None):
    d.text((x * S, y * S), s, font=f(sz, bold), fill=fill or C["text"], anchor=anchor)

def line(pts, fill, width=2):
    d.line([(int(x * S), int(y * S)) for x, y in pts],
           fill=fill, width=max(1, int(width * S)), joint="curve")

def dashed(pts, fill, width=1, dash=6, gap=5):
    (x0, y0), (x1, y1) = pts
    L = math.hypot(x1 - x0, y1 - y0)
    if L == 0:
        return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    p = 0.0
    while p < L:
        q = min(p + dash, L)
        line([(x0 + ux * p, y0 + uy * p), (x0 + ux * q, y0 + uy * q)], fill, width)
        p = q + gap

def rect(x0, y0, x1, y1, fill=None, outline=None, width=1):
    d.rectangle([int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)],
                fill=fill, outline=outline, width=max(1, int(width * S)))

def dot(x, y, r, fill, outline=None, width=1):
    d.ellipse([int((x - r) * S), int((y - r) * S), int((x + r) * S), int((y + r) * S)],
              fill=fill, outline=outline, width=max(1, int(width * S)))

# ---------- 读数 ----------
ev = {}
with open(CSVE, encoding="utf-8-sig") as fh:
    for r in csv.DictReader(fh):
        ev.setdefault(r["depvar"], {})[int(r["period"])] = dict(
            b=float(r["b"]), lo=float(r["ci_l"]), hi=float(r["ci_h"]))

beta = {}
with open(CSVB, encoding="utf-8-sig") as fh:
    for r in csv.DictReader(fh):
        beta[(r["depvar"], r["model"])] = dict(
            b=float(r["b"]), se=float(r["se"]), p=float(r["p"]),
            stars=r["stars"], N=int(r["N"]), r2=r["r2"])

PERIODS = [-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5]
PRE_P = {"GI1": 0.2177, "GI2": 0.0478}

def X(p, PL, PR):
    return PL + (p + 5) / 10.0 * (PR - PL)

# ---------- 标题 ----------
txt(48, 28, "平行趋势检验（事件研究法）", 23, bold=True)
txt(48, 66, "跨境电商综合试验区政策对企业绿色投资的动态效应｜点估计与 95% 置信区间｜基准期 = 政策前 1 年", 12.5, fill=C["muted"])
rect(48, 98, W - 48, 99, fill="#e6e9ee")

PANELS = [
    ("GI1", "① 绿色投资1（主结果，平行趋势成立）", 124, 606),
    ("GI2", "② 绿色投资2（平行趋势在 5% 水平未通过）", 634, 1116),
]

for dep, title, top, bot in PANELS:
    E = ev[dep]
    txt(48, top, title, 16, bold=True,
        fill=C["pre"] if dep == "GI1" else C["post"])
    txt(500, top + 2, "资本化绿色投资 / 资产总计" if dep == "GI1" else "费用化绿色投资 / 营业总收入",
        11.5, fill=C["muted"])

    # 图例（标题行右侧）
    lx, ly = W - 470, top + 6
    dot(lx, ly, 4.5, C["pre"])
    txt(lx + 12, ly - 8, "政策前系数", 10.5)
    dot(lx + 130, ly, 4.5, C["post"])
    txt(lx + 142, ly - 8, "政策后系数", 10.5)
    cx = lx + 262
    line([(cx, ly - 8), (cx, ly + 8)], C["muted"], 1.4)
    line([(cx - 5, ly - 8), (cx + 5, ly - 8)], C["muted"], 1.4)
    line([(cx - 5, ly + 8), (cx + 5, ly + 8)], C["muted"], 1.4)
    dot(cx, ly, 3.5, C["muted"])
    txt(lx + 278, ly - 8, "点估计 ± 95% CI", 10.5)

    PL, PR = 100, W - 60
    T, B = top + 46, bot - 52
    vx = X(-0.5, PL, PR)

    # 分区背景
    rect(PL, T, vx, B, fill=C["prebg"])
    rect(vx, T, PR, B, fill=C["postbg"])

    # y 轴范围（含 0 与全部 CI）
    vals = [0.0]
    for p, v in E.items():
        vals += [v["b"], v["lo"], v["hi"]]
    vals += [0.0]  # 基准期系数归一为 0（不要人为压低 y 轴）
    vmin, vmax = min(vals), max(vals)
    pad = (vmax - vmin) * 0.13
    vmin -= pad
    vmax += pad
    def Y(v):
        return B - (v - vmin) / (vmax - vmin) * (B - T)

    # 网格 + y 刻度
    for i in range(5):
        v = vmin + (vmax - vmin) * i / 4
        yy = Y(v)
        line([(PL, yy), (PR, yy)], C["grid"], 1)
        fmt = "%.3f" if abs(vmax - vmin) < 0.1 else "%.2f"
        txt(PL - 12, yy, fmt % v, 10.5, fill=C["muted"], anchor="rm")
    txt(PL - 12, T - 20, "政策效应", 10.5, fill=C["muted"], anchor="rm")

    # y=0 参考线
    dashed([(PL, Y(0)), (PR, Y(0))], C["zero"], 1.5, 7, 5)

    # 政策实施竖线
    dashed([(vx, T), (vx, B)], C["vline"], 2, 7, 5)
    txt(vx + 7, T + 6, "政策实施", 10.5, fill="#b96a1e")

    # 折线（先画，置于下层）
    pts = []
    for p in PERIODS:
        b = 0.0 if p == -1 else E[p]["b"]
        pts.append((X(p, PL, PR), Y(b)))
    line(pts, C["link"], 1.5)

    # 误差棒 + 点估计
    for p in PERIODS:
        x = X(p, PL, PR)
        if p == -1:
            # 基准期：空心点，系数归 0
            dot(x, Y(0), 5, "#ffffff", outline=C["muted"], width=1.5)
            txt(x, Y(0) + 14, "基准", 9, fill=C["muted"], anchor="mm")
            continue
        v = E[p]
        col = C["pre"] if p < 0 else C["post"]
        line([(x, Y(v["lo"])), (x, Y(v["hi"]))], col, 1.6)
        line([(x - 5, Y(v["lo"])), (x + 5, Y(v["lo"]))], col, 1.6)
        line([(x - 5, Y(v["hi"])), (x + 5, Y(v["hi"]))], col, 1.6)
        dot(x, Y(v["b"]), 4.5, col)

    # x 轴标签
    for p in PERIODS:
        lab = ("≤-5" if p == -5 else ("≥5" if p == 5 else str(p)))
        txt(X(p, PL, PR), B + 12, lab, 10.5, fill=C["muted"], anchor="mm")
    txt((PL + PR) / 2, B + 34, "相对政策实施年份（期）", 11, fill=C["muted"], anchor="mm")

    # 判定框
    pv = PRE_P[dep]
    ok = pv >= 0.10
    judge = ("政策前联合检验 p = %.3f ≥ 0.10 → 平行趋势成立，DID 估计可信" % pv) if ok else \
            ("政策前联合检验 p = %.3f < 0.05 → 平行趋势未通过，DID 结果需谨慎" % pv)
    rect(PL + 12, T + 12, PL + 12 + 430, T + 40, fill="#ffffff", outline="#dfe4ea", width=1)
    txt(PL + 22, T + 18, judge, 10.5, bold=True, fill=C["good"] if ok else C["warn"])

    # 政策后效应提示
    post_sig = [p for p in PERIODS if p >= 0 and p != -1 and E[p]["hi"] < 0]
    if post_sig:
        txt(PR - 12, T + 18, "政策后自第 %d 期起显著为负" % post_sig[0],
            10.5, fill=C["post"], anchor="ra")

# ---------- 页脚 ----------
txt(48, H - 30,
    "注：误差棒为 95% 置信区间（企业层面聚类稳健标准误）；模型含企业固定效应、年份固定效应与控制变量；"
    "灰色虚线为 0 参考线，置信区间跨过 0 即不显著；两端为期数分箱（≤-5 / ≥5）；基准期系数归一为 0。样本 N = 53,591。",
    10, fill=C["muted"])

img = img.resize((W, H), Image.LANCZOS)
img.save(DEST, "PNG")
print("saved:", DEST, os.path.getsize(DEST), "bytes", img.size)
print("GI1 beta c2 =", beta[("GI1", "c2")])
print("GI2 beta c2 =", beta[("GI2", "c2")])
