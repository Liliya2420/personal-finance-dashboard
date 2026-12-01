# -*- coding: utf-8 -*-
"""
[作业四 · 步骤 6] 异质性森林图 + 机制系数图（浅色中文，PIL 绘制）

输入：results/异质性检验结果.csv、results/机制分析结果.csv（Stata 实跑输出）
输出：results/图2_异质性检验_分组系数森林图.png
      results/图3_机制分析_渠道与分项系数.png
配色与画法复用平行趋势图（plot_parallel_trend.py）同一套超采样逻辑。
"""
import os, csv, math
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
CSV1 = os.path.join(OUT, "异质性检验结果.csv")
CSV2 = os.path.join(OUT, "机制分析结果.csv")
DEST1 = os.path.join(OUT, "图2_异质性检验_分组系数森林图.png")
DEST2 = os.path.join(OUT, "图3_机制分析_渠道与分项系数.png")

S = 2
FT = "C:/Windows/Fonts/msyh.ttc"
FB = "C:/Windows/Fonts/msyhbd.ttc"
C = dict(
    soe="#6b5ca5", east="#2e8b6b",
    chan="#3d6fa5", ext="#d1495b",
    zero="#9aa2ad", vline="#e08a3c", grid="#e9edf2",
    text="#2b3038", muted="#7a828f", axis="#c9ced6",
    soe_bg="#f7f4fc", east_bg="#f1f8f4",
    chan_bg="#f3f7fc", ext_bg="#fdf4f4",
    good="#2e7d5b", warn="#b5651d", sig="#c0392b",
    box="#eef1f5", boxline="#d7dde5",
)
BETA = -0.067362  # 主模型核心系数（复现值）


def read(path):
    for enc in ("utf-8-sig", "gbk"):
        try:
            with open(path, encoding=enc) as f:
                return list(csv.DictReader(f))
        except UnicodeDecodeError:
            continue
    with open(path, encoding="gbk", errors="replace") as f:
        return list(csv.DictReader(f))


def num(s):
    try:
        return float(s)
    except Exception:
        return None


def stars(p):
    if p is None:
        return ""
    return "***" if p < 0.01 else ("**" if p < 0.05 else ("*" if p < 0.1 else ""))


def pstr(p):
    if p is None:
        return "n.a."
    return "p<0.001" if p < 0.001 else ("p=%.3f" % p)


class Canvas:
    def __init__(self, W, H, bg="#ffffff"):
        self.W, self.H = W, H
        self.img = Image.new("RGB", (W * S, H * S), bg)
        self.d = ImageDraw.Draw(self.img)

    def f(self, sz, bold=False):
        return ImageFont.truetype(FB if bold else FT, int(sz * S))

    def txt(self, x, y, s, sz=12, fill=None, bold=False, anchor=None):
        self.d.text((x * S, y * S), str(s), font=self.f(sz, bold),
                    fill=fill or C["text"], anchor=anchor)

    def line(self, pts, fill, width=2):
        self.d.line([(int(x * S), int(y * S)) for x, y in pts], fill=fill,
                    width=max(1, int(width * S)), joint="curve")

    def dashed(self, pts, fill, width=1, dash=7, gap=5):
        (x0, y0), (x1, y1) = pts
        L = math.hypot(x1 - x0, y1 - y0)
        if L == 0:
            return
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        p = 0.0
        while p < L:
            q = min(p + dash, L)
            self.line([(x0 + ux * p, y0 + uy * p), (x0 + ux * q, y0 + uy * q)], fill, width)
            p = q + gap

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=1):
        self.d.rectangle([int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)],
                         fill=fill, outline=outline, width=max(1, int(width * S)))

    def dot(self, x, y, r, fill, outline=None, width=1):
        self.d.ellipse([int((x - r) * S), int((y - r) * S), int((x + r) * S), int((y + r) * S)],
                       fill=fill, outline=outline, width=max(1, int(width * S)))

    def save(self, path):
        img = self.img.resize((self.W, self.H), Image.LANCZOS)
        img.save(path, "PNG")
        print("saved", path, os.path.getsize(path), "bytes", img.size)


def ci_row(c, y, label, b, lo, hi, p, col, X, label_col=None,
           sub=None, emph=False):
    """一条森林图行：左侧标签、CI 误差棒、点估计、右侧数值。"""
    if label_col:
        c.rect(60, y - 22, 64, y + 22, fill=label_col)
    c.txt(78, y, label, 13, bold=emph, anchor="lm")
    if sub:
        c.txt(78, y + 20, sub, 10.5, fill=C["muted"], anchor="lm")
    # CI
    xb, xl, xh = X(b), X(lo), X(hi)
    c.line([(xl, y), (xh, y)], col, 2.4)
    c.line([(xl, y - 6), (xl, y + 6)], col, 2.0)
    c.line([(xh, y - 6), (xh, y + 6)], col, 2.0)
    c.dot(xb, y, 6 if emph else 5, col)
    # 右侧数值
    st = stars(p)
    txt = "%+.4f%s   %s" % (b, (" " + st) if st else "", pstr(p))
    c.txt(1100, y, txt, 12, bold=emph,
          fill=(C["sig"] if (p is not None and p < 0.05) else C["text"]), anchor="lm")


# =====================================================================
# 图 1：异质性森林图
# =====================================================================
def draw_hetero():
    rows = read(CSV1)
    g = {r["key"]: r for r in rows if r["type"] == "group"}
    it = {r["key"]: r for r in rows if r["type"] == "inter"}
    W, H = 1500, 960
    c = Canvas(W, H)
    c.txt(48, 28, "异质性检验：分组回归的政策效应 β", 23, bold=True)
    c.txt(48, 66, "跨境电商综试区政策对企业绿色投资1（GI1）｜点估计与 95% 置信区间｜双向固定效应 + 企业聚类稳健标准误",
          12.5, fill=C["muted"])
    c.rect(48, 98, W - 48, 99, fill="#e6e9ee")

    # 图例
    lx = W - 470
    c.dot(lx, 128, 5, C["soe"]); c.txt(lx + 12, 128, "产权性质分组", 10.5, anchor="lm")
    c.dot(lx + 150, 128, 5, C["east"]); c.txt(lx + 162, 128, "地区分组", 10.5, anchor="lm")
    c.line([(lx + 262, 120), (lx + 262, 136)], C["muted"], 1.6)
    c.dot(lx + 262, 128, 3.5, C["muted"])
    c.txt(lx + 274, 128, "点估计 ± 95% CI", 10.5, anchor="lm")

    PL, PR = 430, 1070
    vmin, vmax = -0.21, 0.035

    def X(v):
        return PL + (v - vmin) / (vmax - vmin) * (PR - PL)

    T, B = 175, 585
    # 分区底色
    c.rect(56, T, W - 56, 350, fill=C["soe_bg"])
    c.rect(56, 365, W - 56, B, fill=C["east_bg"])
    # 网格 + x 刻度
    for v in [-0.20, -0.15, -0.10, -0.05, 0.0]:
        x = X(v)
        c.line([(x, T), (x, B)], C["grid"], 1)
        c.txt(x, B + 10, "%.2f" % v, 10.5, fill=C["muted"], anchor="mm")
    c.txt((PL + PR) / 2, B + 34, "DID 系数 β（政策对绿色投资1的影响）", 11, fill=C["muted"], anchor="mm")
    # 0 参考线
    c.dashed([(X(0), T), (X(0), B)], C["zero"], 1.6, 7, 5)
    c.txt(X(0) + 6, T + 8, "0", 10, fill=C["muted"], anchor="lm")
    # 基准 β 竖线
    c.dashed([(X(BETA), T), (X(BETA), B)], C["vline"], 2, 7, 5)
    c.txt(X(BETA) - 8, T + 8, "全样本 β = −0.067", 10.5, fill="#b96a1e", anchor="rm")

    # 分组标题
    c.txt(70, 192, "① 按产权性质分组（SOE）", 14, bold=True, fill=C["soe"])
    c.txt(70, 382, "② 按地区分组（东部 / 中西部）", 14, bold=True, fill=C["east"])

    items = [
        ("soe1", "国企  SOE=1", C["soe"], 250),
        ("soe0", "民企  SOE=0", C["soe"], 320),
        ("east1", "东部  east=1", C["east"], 440),
        ("east0", "中西部  east=0", C["east"], 510),
    ]
    for key, lab, col, y in items:
        r = g[key]
        b, lo, hi, p = num(r["b"]), num(r["ci_l"]), num(r["ci_h"]), num(r["p"])
        n = int(float(r["N"]))
        ci_row(c, y, lab, b, lo, hi, p, col, X, label_col=col,
               sub="N = %d" % n, emph=(p is not None and p < 0.05))

    # 结论框
    y0 = 640
    c.rect(56, y0, W - 56, y0 + 176, fill=C["box"], outline=C["boxline"], width=1)
    c.txt(74, y0 + 16, "组间差异检验（交互项模型）与判定", 14, bold=True)
    p_soe = num(it["diff_soe"]["p"]); p_east = num(it["diff_east"]["p"])
    b_soe = num(it["diff_soe"]["b"]); b_east = num(it["diff_east"]["b"])
    c.txt(74, y0 + 44, "产权 DID×SOE：差值 = %+.4f，p = %.3f     ｜     地区 DID×east：差值 = %+.4f，p = %.3f"
          % (b_soe, p_soe, b_east, p_east), 12)
    c.txt(74, y0 + 72, "两组 β 数值虽不同，但组间差异均不显著（p > 0.10）→ 严格说：未发现统计上显著的异质性。",
          12.5, bold=True, fill=C["warn"])
    c.txt(74, y0 + 100, "方向性提示：负向效应在中西部（−0.089）、民企（−0.067）数值上更明显；", 11.5)
    c.txt(74, y0 + 124, "但差异不显著，作业里不能写成「政策对国企 / 某地区影响更大」。四组 β 的置信区间大多跨过 0。", 11.5)
    c.txt(74, y0 + 150, "唯一在 5% 水平显著的是民企组（β = −0.067，p = 0.023），其余三组只在 10% 水平边缘显著。",
          11.5, fill=C["muted"])

    c.txt(48, H - 30,
          "注：误差棒为 95% 置信区间（企业层面聚类稳健标准误）；四列均含企业固定效应、年份固定效应与 14 个控制变量；"
          "橙色虚线为全样本基准 β，灰色虚线为 0，置信区间跨过 0 即不显著。",
          10, fill=C["muted"])
    c.save(DEST1)


# =====================================================================
# 图 2：机制系数图
# =====================================================================
def draw_mech():
    rows = read(CSV2)
    sel = [r for r in rows if r["channel"] in ("channel", "extensive")]
    W, H = 1500, 1080
    c = Canvas(W, H)
    c.txt(48, 28, "机制分析：政策对各渠道与绿色投资分项的影响", 23, bold=True)
    c.txt(48, 66, "以各渠道 M 为被解释变量重新跑 DID｜点估计与 95% 置信区间｜双向固定效应 + 企业聚类稳健标准误",
          12.5, fill=C["muted"])
    c.rect(48, 98, W - 48, 99, fill="#e6e9ee")

    lx = W - 500
    c.dot(lx, 128, 5, C["chan"]); c.txt(lx + 12, 128, "经营 / 融资渠道（连续）", 10.5, anchor="lm")
    c.dot(lx + 205, 128, 5, C["ext"]); c.txt(lx + 217, 128, "绿色投资分项（是否开展，0/1）", 10.5, anchor="lm")

    PL, PR = 400, 1010
    vmin, vmax = -0.065, 0.070

    def X(v):
        return PL + (v - vmin) / (vmax - vmin) * (PR - PL)

    T, B = 175, 760
    # 两块分区底色
    c.rect(56, T, W - 56, 495, fill=C["chan_bg"])
    c.rect(56, 510, W - 56, B, fill=C["ext_bg"])
    for v in [-0.06, -0.04, -0.02, 0.0, 0.02, 0.04, 0.06]:
        x = X(v)
        c.line([(x, T), (x, B)], C["grid"], 1)
        c.txt(x, B + 10, "%.2f" % v, 10.5, fill=C["muted"], anchor="mm")
    c.txt((PL + PR) / 2, B + 34, "政策 DID 对渠道 M 的系数", 11, fill=C["muted"], anchor="mm")
    c.dashed([(X(0), T), (X(0), B)], C["zero"], 1.6, 7, 5)
    c.txt(X(0) + 6, T + 8, "0", 10, fill=C["muted"], anchor="lm")

    c.txt(70, 192, "① 经营 / 融资渠道（连续变量）：政策有没有动到企业的钱和扩张？", 14, bold=True, fill=C["chan"])
    c.txt(70, 527, "② 绿色投资分项：企业还做不做各类绿色投资？（广延边际 0/1，系数 = 概率变化）", 14, bold=True, fill=C["ext"])

    LABEL = {
        "size": ("企业规模  Size", "ln(资产总计)"),
        "fixed": ("固定资产占比  FIXED", "固定资产 / 资产总计"),
        "growth": ("营收增长率  Growth", "营业收入增速"),
        "cashflow": ("经营现金流  Cashflow", "经营活动现金流 / 资产总计"),
        "ext_c1": ("是否开展绿色在建工程投资  d_c1", "在建工程里的绿色投资 > 0"),
        "ext_c2": ("是否开展绿色固定资产投资  d_c2", "固定资产里的绿色投资 > 0（样本中 99.4% 为 0）"),
        "ext_c3": ("是否开展绿色开发支出  d_c3", "开发支出里的绿色投资 > 0"),
    }
    ys = [250, 320, 390, 460, 585, 655, 725]
    for r, y in zip(sel, ys):
        key = r["key"]
        lab, sub = LABEL.get(key, (r["var"], ""))
        col = C["chan"] if r["channel"] == "channel" else C["ext"]
        b, lo, hi, p = num(r["b"]), num(r["ci_l"]), num(r["ci_h"]), num(r["p"])
        emph = (p is not None and p < 0.05)
        ci_row(c, y, lab, b, lo, hi, p, col, X, label_col=col, sub=sub, emph=emph)

    # 结论框
    y0 = 810
    c.rect(56, y0, W - 56, y0 + 178, fill=C["box"], outline=C["boxline"], width=1)
    c.txt(74, y0 + 14, "机制判定", 14, bold=True)
    c.txt(74, y0 + 42, "4 条经营 / 融资渠道政策后均无显著变化（p = 0.13~0.32），且把它们放进主回归后 β 未缩小", 12)
    c.txt(74, y0 + 66, "（−0.060 → −0.067）→ 数据不支持「政策把资源引去扩经营、从而挤占绿色投资」这条机制。", 12)
    c.txt(74, y0 + 96, "唯一显著：企业开展绿色在建工程投资的概率下降约 3.5 个百分点（β = −0.0350，p < 0.001）。",
          12.5, bold=True, fill=C["sig"])
    c.txt(74, y0 + 124, "即政策的负向影响集中在「新建绿色项目」这一决策上；固定资产、开发支出两类分项在样本里几乎为 0，", 11.5)
    c.txt(74, y0 + 148, "无可识别变动。连续占比口径下三个分项也都不显著（见 CSV 中 component 行，方向一致）。", 11.5, fill=C["muted"])

    c.txt(48, H - 30,
          "注：误差棒为 95% 置信区间（企业层面聚类稳健标准误）；灰色虚线为 0，置信区间跨过 0 即不显著。"
          "机制属探索性证据，正式中介效应需另行检验（如 Bootstrap 间接效应）；N = 53,591。",
          10, fill=C["muted"])
    c.save(DEST2)


if __name__ == "__main__":
    draw_hetero()
    draw_mech()
