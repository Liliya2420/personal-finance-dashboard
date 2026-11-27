# -*- coding: utf-8 -*-
"""[作业四] 表1 基准回归结果（多期 DID）：浅色主题 PNG，可直接贴作业"""
import os, csv
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")  # 仓库内 results/ 目录（相对路径，克隆后可复现）
SRC = os.path.join(OUT, "基准回归_核心系数beta.csv")
DEST = os.path.join(OUT, "表1_基准回归结果_核心系数beta.png")

S = 2
W, H = 1500, 730
img = Image.new("RGB", (W * S, H * S), "#ffffff")
d = ImageDraw.Draw(img)
FT, FB = "C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/msyhbd.ttc"
def f(sz, bold=False):
    return ImageFont.truetype(FB if bold else FT, sz * S)

C = dict(text="#2b3038", muted="#7a828f", line="#dfe4ea", head="#eef2f7",
         hi="#fdf3e7", hi_edge="#e8b877", accent="#c0562f", blue="#3d6fa5",
         good="#2e7d5b", star="#c0392b")

def txt(x, y, s, sz=12, fill=None, bold=False, anchor=None):
    d.text((int(x * S), int(y * S)), s, font=f(sz, bold),
           fill=fill or C["text"], anchor=anchor)
def rect(x0, y0, x1, y1, fill=None, outline=None, width=1):
    d.rectangle([int(x0*S), int(y0*S), int(x1*S), int(y1*S)], fill=fill,
                outline=outline, width=max(1, int(width*S)))
def hline(y, x0=48, x1=None, fill=None, width=1):
    d.line([(int(x0*S), int(y*S)), (int((x1 or W-48)*S), int(y*S))],
           fill=fill or C["line"], width=max(1, int(width*S)))

# ---- 数据 ----
B = {}
with open(SRC, encoding="utf-8-sig") as fh:
    for r in csv.DictReader(fh):
        B[(r["depvar"], r["model"])] = r
COLS = [("GI1", "c1"), ("GI1", "c2"), ("GI2", "c1"), ("GI2", "c2")]
def g(k, dep, m):
    v = B[(dep, m)][k]
    try: return float(v)
    except: return v

# ---- 标题 ----
txt(48, 26, "表 1  基准回归结果：跨境电商综试区政策对企业绿色投资的影响", 21, bold=True)
txt(48, 64, "多期双重差分（DID）｜被解释变量：绿色投资1 / 绿色投资2｜列 (2) 为主模型", 12.5, fill=C["muted"])
hline(98, fill="#cfd6df", width=1.5)

# ---- 列布局 ----
L, R = 48, W - 48
c0 = 430                       # 首列右边界
cw = (R - c0) / 4.0
centers = [c0 + cw * (i + 0.5) for i in range(4)]
colx = [c0 + cw * i for i in range(5)]

# 主模型列 (2) 高亮底
rect(colx[1], 118, colx[2], 430, fill=C["hi"])  # 430 = 表格底线

# ---- 表头 ----
rect(L, 118, R, 166, fill=C["head"])
txt(L + 14, 132, "变量 / 设定", 12.5, bold=True)
for i, (dep, m) in enumerate(COLS):
    txt(centers[i], 128, "(%d)" % (i+1), 13, bold=True, anchor="mm")
    txt(centers[i], 150, "绿色投资1" if dep == "GI1" else "绿色投资2",
        11.5, fill=C["muted"], anchor="mm")
# 主模型标记
txt(centers[1], 172, "[ 主模型 ]", 10.5, fill=C["accent"], bold=True, anchor="mm")
hline(166, fill="#cfd6df")

# ---- 系数行 ----
y = 186
txt(L + 14, y + 8, "DID（Treat × Post）", 13, bold=True)
for i, (dep, m) in enumerate(COLS):
    b, st = g("b", dep, m), g("stars", dep, m)
    col = C["accent"] if (dep == "GI1" and st) else C["text"]
    txt(centers[i], y + 6, "%.4f%s" % (b, st), 15, bold=True, fill=col, anchor="mm")
hline(y + 34, fill="#e9edf2")

# ---- 标准误行 ----
y2 = 226
txt(L + 14, y2 + 4, "聚类稳健标准误", 11.5, fill=C["muted"])
for i, (dep, m) in enumerate(COLS):
    txt(centers[i], y2 + 4, "(%.4f)" % g("se", dep, m), 12, fill=C["muted"], anchor="mm")
hline(y2 + 30, fill="#e9edf2")

# ---- 设定行 ----
rows = [
    ("控制变量", ["ctrl", "NO", "YES"]),
    ("企业固定效应", ["fe_firm", "YES", "YES"]),
    ("年份固定效应", ["fe_year", "YES", "YES"]),
]
ry = 262
for label, (key, _, _) in rows:
    txt(L + 14, ry + 6, label, 11.5)
    for i, (dep, m) in enumerate(COLS):
        v = B[(dep, m)][key]
        txt(centers[i], ry + 6, "是" if v == "YES" else "否", 11.5, anchor="mm")
    hline(ry + 32, fill="#f0f3f6")
    ry += 34

# ---- N / R2 ----
txt(L + 14, ry + 6, "观测值 N", 11.5)
for i, (dep, m) in enumerate(COLS):
    txt(centers[i], ry + 6, "%s" % format(int(g("N", dep, m)), ","), 11.5, anchor="mm")
ry += 34
txt(L + 14, ry + 6, "R²", 11.5)
for i, (dep, m) in enumerate(COLS):
    txt(centers[i], ry + 6, "%.4f" % g("r2", dep, m), 11.5, anchor="mm")
hline(ry + 32, fill="#cfd6df", width=1.5)

# ---- 注释 ----
ny = ry + 44
txt(L + 14, ny, "注：括号内为企业层面聚类稳健标准误；*** p<0.01，** p<0.05，* p<0.1。", 10.5, fill=C["muted"])
txt(L + 14, ny + 18, "四列均含企业与年份双向固定效应；列 (2)/(4) 进一步加入 14 个企业层面控制变量：", 10.5, fill=C["muted"])
txt(L + 14, ny + 36, "Size、Lev、ROA、ATO、Cashflow、Growth、TobinQ、ListAge、Board、Indep、Top1、SOE、Dual、FIXED。", 10.5, fill=C["muted"])
txt(L + 14, ny + 54, "稳健性：去掉企业固定效应后 GI1 的 DID 仍为负且高度显著（β = −0.1301 / −0.1049，p < 0.001）。", 10.5, fill=C["muted"])

# ---- 结论框 ----
by = ny + 78
rect(L, by, R, H - 44, fill="#f5f9fc", outline="#d6e2ee", width=1.2)
rect(L, by, L + 5, H - 44, fill=C["blue"])
txt(L + 20, by + 12, "核心结论（看这一句就够）", 12.5, bold=True, fill=C["blue"])
txt(L + 20, by + 36,
    "β = −0.0674，且在 1% 水平显著（***）：跨境电商综试区政策使试点城市企业的「绿色投资1」显著下降。", 12, bold=True)
txt(L + 20, by + 60,
    "换成绿色投资2 后系数为正且不显著（p = 0.388），说明政策影响主要体现在资本化绿色投资，而非费用化绿色投资。", 11.5, fill=C["muted"])

txt(W - 48, H - 30, "样本 N = 53,591｜上市公司 2001–2024｜Stata 12 实跑", 10, fill=C["muted"], anchor="ra")

img = img.resize((W, H), Image.LANCZOS)
img.save(DEST, "PNG")
print("saved:", DEST, os.path.getsize(DEST), "bytes", img.size)
