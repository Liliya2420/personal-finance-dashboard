# -*- coding: utf-8 -*-
"""[作业四] 用 PIL 生成可直接贴进作业的静态折线图 PNG（浅色主题，中文）"""
import os, csv
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")  # 仓库内 results/ 目录（相对路径，克隆后可复现）
CSV = os.path.join(OUT, "漂绿年度均值_处理组对照组.csv")
DEST = os.path.join(OUT, "跨境电商政策对漂绿影响_趋势图.png")

S = 2  # 超采样倍数
W, H = 1500, 1120
img = Image.new("RGB", (W * S, H * S), "#ffffff")
d = ImageDraw.Draw(img)

FT = "C:/Windows/Fonts/msyh.ttc"
FB = "C:/Windows/Fonts/msyhbd.ttc"
def f(sz, bold=False):
    return ImageFont.truetype(FB if bold else FT, sz * S)

C = dict(
    treat="#d1495b", ctrl="#3d6fa5", gap="#7c6aa8",
    pre="#f2f4f7", post="#fdf2e6",
    vline="#e08a3c", grid="#e6e9ee", text="#2b3038",
    muted="#7a828f", axis="#c9ced6",
)

def txt(x, y, s, sz=12, fill=None, bold=False, anchor=None):
    d.text((x * S, y * S), s, font=f(sz, bold), fill=fill or C["text"], anchor=anchor)

def line(pts, fill, width=2):
    d.line([(int(x * S), int(y * S)) for x, y in pts], fill=fill, width=max(1, int(width * S)), joint="curve")

def dashed(pts, fill, width=1, dash=6, gap=5):
    (x0, y0), (x1, y1) = pts
    import math
    L = math.hypot(x1 - x0, y1 - y0)
    if L == 0: return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    p = 0.0
    while p < L:
        q = min(p + dash, L)
        line([(x0 + ux * p, y0 + uy * p), (x0 + ux * q, y0 + uy * q)], fill, width)
        p = q + gap

def rect(x0, y0, x1, y1, fill=None, outline=None, width=1):
    d.rectangle([int(x0*S), int(y0*S), int(x1*S), int(y1*S)],
                fill=fill, outline=outline, width=max(1, int(width*S)))

# ---------- 数据 ----------
df = pd.read_csv(CSV, encoding="utf-8-sig")
years = sorted(df["年份"].unique().tolist())
y0, y1 = years[0], years[-1]

def X(year, x0, x1):
    return x0 + (year - y0) / (y1 - y0) * (x1 - x0)

# ---------- 标题 ----------
txt(48, 30, "跨境电商综合试验区政策，对企业漂绿有没有影响？", 23, bold=True)
txt(48, 68, "试点城市 vs 非试点城市的年度平均漂绿水平｜竖线右侧为政策陆续实施期（2015 年起分 8 批）", 12.5, fill=C["muted"])
rect(48, 100, W - 48, 101, fill="#e6e9ee")

PANELS = [
    ("绿色投资1", "资本化绿色投资 / 资产总计", 128, 590),
    ("绿色投资2", "费用化绿色投资 / 营业总收入", 610, 1072),
]

for label, sub, top, bot in PANELS:
    g = df[df["指标"] == label]
    tr = g["试点城市均值"].tolist()
    ct = g["非试点城市均值"].tolist()
    gp = g["差值(试点-非试点)"].tolist()
    pre = [v for v, yr in zip(gp, years) if yr <= 2014]
    post = [v for v, yr in zip(gp, years) if yr > 2014]
    base = sum(pre) / len(pre)
    preM, postM = sum(pre) / len(pre), sum(post) / len(post)

    # 面板标题 + 指标说明；图例放在本行右侧（主图之外，避免压到折线和分区标签）
    txt(48, top, "① " + label, 16, bold=True, fill=C["treat"] if label == "绿色投资1" else C["ctrl"])
    txt(160, top + 2, sub, 12, fill=C["muted"])
    lgx, lgy = W - 370, top + 10
    line([(lgx, lgy), (lgx + 26, lgy)], C["treat"], 3)
    txt(lgx + 32, lgy - 11, "试点城市（处理组）", 10.5)
    line([(lgx + 170, lgy), (lgx + 196, lgy)], C["ctrl"], 3)
    txt(lgx + 202, lgy - 11, "非试点城市（对照组）", 10.5)

    PL, PR = 92, W - 46
    MAIN_T, MAIN_B = top + 46, top + 288
    GAP_T, GAP_B = top + 302, top + 402

    # 背景分区
    rect(PL, MAIN_T, X(2014, PL, PR), GAP_B, fill=C["pre"])
    rect(X(2015, PL, PR), MAIN_T, PR, GAP_B, fill=C["post"])
    txt(X(2007, PL, PR), MAIN_T + 8, "政策前", 11, fill=C["muted"], anchor="mm")
    txt(X(2020, PL, PR), MAIN_T + 8, "政策实施期（分批推开）", 11, fill="#c07a2c", anchor="mm")

    # 主图 y 轴范围
    vals = [v for v in tr + ct if pd.notna(v)]
    vmin, vmax = min(vals + [0]), max(vals)
    span = (vmax - vmin) or 1
    vmin -= span * 0.08; vmax += span * 0.10
    def Y(v): return MAIN_B - (v - vmin) / (vmax - vmin) * (MAIN_B - MAIN_T)

    # 网格 + y 刻度
    for i in range(5):
        v = vmin + (vmax - vmin) * i / 4
        yy = Y(v)
        line([(PL, yy), (PR, yy)], C["grid"], 1)
        txt(PL - 10, yy, "%.2f" % v, 10.5, fill=C["muted"], anchor="rm")

    # 2015 竖线（贯穿两个区）
    vx = X(2015, PL, PR)
    dashed([(vx, MAIN_T), (vx, GAP_B)], C["vline"], 2, 7, 5)
    txt(vx + 6, MAIN_T + 26, "2015 首批试点", 10.5, fill="#b96a1e")

    # 主折线
    line([(X(yr, PL, PR), Y(v)) for yr, v in zip(years, tr) if pd.notna(v)], C["treat"], 3)
    line([(X(yr, PL, PR), Y(v)) for yr, v in zip(years, ct) if pd.notna(v)], C["ctrl"], 3)
    for yr, v in zip(years, tr):
        if pd.notna(v): d.ellipse([int(X(yr,PL,PR)*S)-3*S, int(Y(v)*S)-3*S,
                                   int(X(yr,PL,PR)*S)+3*S, int(Y(v)*S)+3*S], fill=C["treat"])
    for yr, v in zip(years, ct):
        if pd.notna(v): d.ellipse([int(X(yr,PL,PR)*S)-3*S, int(Y(v)*S)-3*S,
                                   int(X(yr,PL,PR)*S)+3*S, int(Y(v)*S)+3*S], fill=C["ctrl"])

    # ---- 差值小图 ----
    gvals = [v for v in gp if pd.notna(v)] + [0, base]
    gmin, gmax = min(gvals), max(gvals)
    gs = (gmax - gmin) or 1
    gmin -= gs * 0.15; gmax += gs * 0.15
    def GY(v): return GAP_B - (v - gmin) / (gmax - gmin) * (GAP_B - GAP_T)

    line([(PL, GY(0)), (PR, GY(0))], "#c9ced6", 1)
    dashed([(PL, GY(base)), (PR, GY(base))], C["gap"], 1.5, 6, 5)
    txt(PR - 6, GY(base) - 11, "政策前平均差 %.3f（虚线）" % base, 9.5, fill=C["gap"], anchor="rb")

    line([(X(yr, PL, PR), GY(v)) for yr, v in zip(years, gp) if pd.notna(v)], C["gap"], 2.2)
    txt(PL - 10, (GAP_T + GAP_B)/2, "组间差值", 10, fill=C["muted"], anchor="rm")

    # x 年份（隔年）
    for yr in years:
        if yr % 2 == 1 or yr == 2024:
            txt(X(yr, PL, PR), GAP_B + 8, str(yr), 9.5, fill=C["muted"], anchor="mm")

    # 政策前后均值差数字
    box_x = PL + 8
    txt(box_x, MAIN_T + 30, "政策前平均差 %.3f  →  政策后平均差 %.3f" % (preM, postM),
        11, bold=True, fill="#3c4250")

# ---------- 页脚 ----------
txt(48, H - 26, "注：描述性对比，仅看趋势不能证明因果；正式结论需做多期 DID 回归。数据：上市公司 2001–2024 年，剔除金融/ST/PT、已缩尾。",
    10.5, fill=C["muted"])

img = img.resize((W, H), Image.LANCZOS)
img.save(DEST, "PNG")
print("saved:", DEST, os.path.getsize(DEST), "bytes", img.size)
