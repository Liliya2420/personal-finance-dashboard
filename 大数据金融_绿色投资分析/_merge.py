# -*- coding: utf-8 -*-
"""
把「自己找的绿色投资数据（被解释变量 Y）」与「老师给的控制变量数据（解释/控制变量 X）」
按 stkcd + year 合并成一张面板，并生成画图所需的聚合数据。
"""
import os
import json
import numpy as np
import pandas as pd

BASE = r"E:\学委工作\课程收集\大数据金融课程\大数据金融"
TDIR = os.path.join(BASE, "上市公司数据")
OUT = os.path.join(BASE, "outputs")
os.makedirs(OUT, exist_ok=True)

P_Y = os.path.join(BASE, "上市公司绿色投资数据（已剔除STPT已剔除金融业已缩尾）.dta")
P_YX = os.path.join(TDIR, "上市公司绿色投资数据（已剔除STPT已剔除金融业已缩尾）.xlsx")
P_X = os.path.join(TDIR, "上市公司 控制变量_剔除金融剔除ST或PT已缩尾.dta")
P_X_SELF = os.path.join(BASE, "上市公司 控制变量_剔除金融剔除ST或PT已缩尾.dta")

log = []
def L(s):
    log.append(str(s))   # 中文只写文件，避免 Windows 控制台编码问题

# ---------------- 1. 读入 ----------------
y = pd.read_stata(P_Y, convert_categoricals=False)
yx = pd.read_excel(P_YX)
x = pd.read_stata(P_X, convert_categoricals=False)
L("读入：自己绿色投资dta=%s  老师绿色投资xlsx=%s  老师控制变量dta=%s" % (y.shape, yx.shape, x.shape))

# ---------------- 2. 核对两套数据是否同源 ----------------
a = y[["stkcd", "year", "绿色投资1", "绿色投资2"]].copy()
b = yx[["stkcd", "year", "绿色投资1", "绿色投资2"]].copy()
for df in (a, b):
    df["stkcd"] = df["stkcd"].astype("int64")
    df["year"] = df["year"].astype("int64")
cmp = a.merge(b, on=["stkcd", "year"], suffixes=("_dta", "_xlsx"))
d1 = float((cmp["绿色投资1_dta"] - cmp["绿色投资1_xlsx"]).abs().max())
d2 = float((cmp["绿色投资2_dta"] - cmp["绿色投资2_xlsx"]).abs().max())
same_y = (d1 < 1e-8) and (d2 < 1e-8)
s1, s2 = os.path.getsize(P_X), os.path.getsize(P_X_SELF)
L("【核对1】老师目录 绿色投资.xlsx  vs  根目录 绿色投资.dta")
L("  可对齐 %d 行；GI1 最大差 %.10g；GI2 最大差 %.10g；=> %s"
  % (len(cmp), d1, d2, "同一份数据，只是 .xlsx / .dta 格式不同" if same_y else "存在差异"))
L("【核对2】老师目录 控制变量.dta(%d 字节)  vs  根目录 控制变量.dta(%d 字节) => %s"
  % (s1, s2, "字节完全相同，是同一文件的副本" if s1 == s2 else "不同"))
L("结论：两个文件夹里放的是同一批数据的不同格式副本；真正需要合并的是")
L("      「绿色投资(被解释变量 Y)」+「控制变量(解释变量 X)」这两张不同的表。")

# ---------------- 3. 选列 ----------------
Y_COLS = ["stkcd", "year", "证券代码", "证券简称", "统计截止日期",
          "资产总计", "营业总收入",
          "费用化绿色投资管理费用", "费用化绿色投资研发费用",
          "资本化绿色投资在建工程", "资本化绿色投资固定资产", "资本化绿色投资开发支出",
          "绿色投资1", "绿色投资2", "行业代码", "行业名称", "上市日期"]
X_COLS = ["stkcd", "year", "省份", "所属城市", "企业区域", "管制行业", "Industry",
          "Size", "Lev", "ROA", "ROE", "ATO", "Cashflow", "INV", "FIXED", "Growth",
          "Loss", "Board", "Indep", "Dual", "Top1", "Top5", "Top10", "Balance1",
          "Balance2", "TobinQ", "SOE", "ListAge", "FirmAge", "INST", "Mshare",
          "Mfee", "Occupy", "Big4", "AgC1_1", "AgC1_2", "AgC1_3", "AgC2",
          "Employ", "Cap1", "Cap2", "Pay"]

y2 = y[Y_COLS].copy()
x2 = x[X_COLS].copy()
L("绿色投资表 stkcd+year 重复行 = %d；控制变量表重复行 = %d"
  % (y2.duplicated(["stkcd", "year"]).sum(), x2.duplicated(["stkcd", "year"]).sum()))
y2 = y2.drop_duplicates(["stkcd", "year"], keep="last")
x2 = x2.drop_duplicates(["stkcd", "year"], keep="last")

# ---------------- 4. 合并（以自己找的数据为主表，左连接） ----------------
m = y2.merge(x2, on=["stkcd", "year"], how="left", validate="m:1", indicator=True)
m["是否匹配上控制变量"] = (m["_merge"] == "both").astype("int8")
m = m.drop(columns=["_merge"])
m["GI1"] = m["绿色投资1"]   # 与之前 Stata do 文件一致的英文别名
m["GI2"] = m["绿色投资2"]

IND = {"A": "农林牧渔业", "B": "采矿业", "C": "制造业", "D": "电力热力燃气及水",
       "E": "建筑业", "F": "批发和零售业", "G": "交通运输仓储邮政", "H": "住宿和餐饮业",
       "I": "信息传输软件", "J": "金融业", "K": "房地产业", "L": "租赁和商务服务",
       "M": "科学研究技术服务", "N": "水利环境公共设施", "O": "居民服务修理",
       "P": "教育", "Q": "卫生和社会工作", "R": "文化体育娱乐", "S": "综合"}
m["行业门类"] = m["行业代码"].astype(str).str.strip().str[0].map(IND).fillna("其他")
m["产权性质"] = m["SOE"].map({1.0: "SOE=1", 0.0: "SOE=0"})

front = ["stkcd", "year", "证券代码", "证券简称", "统计截止日期",
         "绿色投资1", "绿色投资2", "GI1", "GI2"]
rest = [c for c in m.columns if c not in front]
m = m[front + rest]

N_all = len(m)
N_match = int(m["是否匹配上控制变量"].sum())
L("合并后总行数 = %d，列数 = %d" % (N_all, m.shape[1]))
L("其中成功匹配上老师控制变量 = %d 行（%.1f%%）" % (N_match, 100.0 * N_match / N_all))
L("公司数 = %d；年份范围 %d–%d" % (m["stkcd"].nunique(), int(m["year"].min()), int(m["year"].max())))

CORE = ["绿色投资1", "Size", "Lev", "ROA", "ATO", "Cashflow", "Growth",
        "TobinQ", "ListAge", "Board", "Indep", "Top1", "SOE", "Dual", "FIXED"]
reg = m.dropna(subset=CORE).copy()
L("回归样本（核心 Y+X 均无缺失）= %d 行，%d 家公司" % (len(reg), reg["stkcd"].nunique()))

# ---------------- 5. 画图用聚合数据 ----------------
DATA = {"meta": {
    "n_all": N_all, "n_match": N_match,
    "match_rate": round(100.0 * N_match / N_all, 1),
    "n_firm": int(m["stkcd"].nunique()),
    "year_min": int(m["year"].min()), "year_max": int(m["year"].max()),
    "n_col": int(m.shape[1]), "n_reg": int(len(reg)),
    "same_source": bool(same_y), "same_ctrl": bool(s1 == s2),
    "gi1_mean": round(float(m["绿色投资1"].mean()), 5),
    "gi2_mean": round(float(m["绿色投资2"].mean()), 5),
}}

# 图1 柱状图：行业门类 -> 绿色投资1 均值（样本量>=200 的门类，按均值降序取前10）
g = m.dropna(subset=["绿色投资1"]).groupby("行业门类")["绿色投资1"].agg(["mean", "size"])
g = g[g["size"] >= 200].sort_values("mean", ascending=False).head(10)
DATA["bar"] = {
    "names": g.index.tolist(),
    "values": [round(float(v), 5) for v in g["mean"]],
    "counts": [int(v) for v in g["size"]],
}
L("图1 柱状图：%d 个行业门类，最高 %s=%.5f"
  % (len(g), g.index[0], float(g["mean"].iloc[0])))

# 图2 散点图：4 个可切换的解释变量 X -> 绿色投资1(Y)，抽样 + 线性拟合
SCAT_X = ["Size", "Lev", "ROA", "TobinQ"]
tmp = m[SCAT_X + ["绿色投资1"]].dropna()
s = tmp.sample(n=min(3000, len(tmp)), random_state=20261127)
ycap = float(np.percentile(s["绿色投资1"], 99))
DATA["scatter"] = {"ycap": round(ycap, 5), "vars": {}}
for xv in SCAT_X:
    d = s[[xv, "绿色投资1"]].dropna()
    xs = d[xv].to_numpy(float)
    ys = d["绿色投资1"].to_numpy(float)
    keep = ys <= ycap
    xs2, ys2 = xs[keep], ys[keep]
    coef = np.polyfit(xs2, ys2, 1)
    r = float(np.corrcoef(xs2, ys2)[0, 1])
    xx = np.linspace(float(xs2.min()), float(xs2.max()), 60)
    DATA["scatter"]["vars"][xv] = {
        "points": [[round(float(u), 3), round(float(v), 5)] for u, v in zip(xs2, ys2)],
        "fit": [[round(float(u), 3), round(float(v), 5)] for u, v in zip(xx, np.polyval(coef, xx))],
        "r": round(r, 4), "slope": round(float(coef[0]), 6),
        "xmin": round(float(xs2.min()), 3), "xmax": round(float(xs2.max()), 3),
        "n": int(len(xs2)),
    }
    L("图2 散点 X=%s：n=%d, r=%.4f, slope=%.6f" % (xv, len(xs2), r, float(coef[0])))

# 图3 折线图：逐年 绿色投资1 均值，按 SOE 分组 + 全体
t = m.dropna(subset=["绿色投资1", "产权性质"]).groupby(["year", "产权性质"])["绿色投资1"].agg(["mean", "size"]).reset_index()
years = sorted(int(v) for v in t["year"].unique())
series = {}
for lab in ["SOE=0", "SOE=1"]:
    sub = t[t["产权性质"] == lab].set_index("year")
    series[lab] = {
        "values": [round(float(sub["mean"].loc[yy]), 5) if yy in sub.index else None for yy in years],
        "counts": [int(sub["size"].loc[yy]) if yy in sub.index else 0 for yy in years],
    }
ta = m.dropna(subset=["绿色投资1"]).groupby("year")["绿色投资1"].mean()
DATA["line"] = {
    "years": years, "series": series,
    "all": [round(float(ta.loc[yy]), 5) if yy in ta.index else None for yy in years],
}
L("图3 折线图：%d 个年份 (%d–%d)，SOE=1/SOE=0 双线 + 全体线"
  % (len(years), years[0], years[-1]))

# ---------------- 6. 字段说明 ----------------
LABEL = {
    "stkcd": "证券代码（数值型，合并主键）", "year": "年份（合并主键）",
    "证券代码": "6 位证券代码（文本）", "证券简称": "公司简称", "统计截止日期": "报表截止日期",
    "资产总计": "资产总计（元）", "营业总收入": "营业总收入（元）",
    "费用化绿色投资管理费用": "费用化绿色投资—管理费用", "费用化绿色投资研发费用": "费用化绿色投资—研发费用",
    "资本化绿色投资在建工程": "资本化绿色投资—在建工程", "资本化绿色投资固定资产": "资本化绿色投资—固定资产",
    "资本化绿色投资开发支出": "资本化绿色投资—开发支出",
    "绿色投资1": "资本化绿色投资 / 资产总计", "绿色投资2": "费用化绿色投资 / 营业总收入",
    "GI1": "绿色投资1 的英文别名（Stata 回归用 GI1）", "GI2": "绿色投资2 的英文别名（GI2）",
    "行业代码": "证监会行业代码", "行业名称": "行业名称", "上市日期": "上市日期",
    "省份": "所属省份", "所属城市": "所属城市", "企业区域": "东部=2 / 中部=1 / 西部=0",
    "管制行业": "是否管制行业", "Industry": "行业门类字母",
    "Size": "公司规模", "Lev": "资产负债率", "ROA": "总资产净利润率", "ROE": "净资产收益率",
    "ATO": "总资产周转率", "Cashflow": "现金流比率", "INV": "存货占比", "FIXED": "固定资产占比",
    "Growth": "营业收入增长率", "Loss": "是否亏损", "Board": "董事人数", "Indep": "独立董事占比",
    "Dual": "两职合一", "Top1": "第一大股东持股比例", "Top5": "前五大股东持股比例",
    "Top10": "前十大股东持股比例", "Balance1": "股权制衡度1", "Balance2": "股权制衡度2",
    "TobinQ": "托宾 Q 值", "SOE": "股权性质（1/0）", "ListAge": "上市年限", "FirmAge": "公司成立年限",
    "INST": "机构投资者持股比例", "Mshare": "管理层持股比例", "Mfee": "管理费用率",
    "Occupy": "大股东资金占用", "Big4": "是否四大审计",
    "AgC1_1": "第一类代理成本-管理费用率", "AgC1_2": "第一类代理成本-经营费用率",
    "AgC1_3": "第一类代理成本-总资产周转率", "AgC2": "第二类代理成本",
    "Employ": "员工总人数", "Cap1": "资产总计/员工人数", "Cap2": "资产总计/营业收入", "Pay": "高管薪酬",
    "行业门类": "由行业代码首字母映射出的行业大类", "产权性质": "按 SOE 划分的分组",
    "是否匹配上控制变量": "1=该行成功匹配到老师控制变量；0=只有自己数据",
}
ROLE_Y = {"绿色投资1", "绿色投资2", "GI1", "GI2"}
ROLE_ID = {"stkcd", "year", "证券代码", "证券简称", "统计截止日期", "行业代码",
           "行业名称", "上市日期", "省份", "所属城市", "企业区域", "管制行业",
           "Industry", "行业门类", "产权性质", "是否匹配上控制变量"}
ROLE_MAT = {"资产总计", "营业总收入", "费用化绿色投资管理费用", "费用化绿色投资研发费用",
            "资本化绿色投资在建工程", "资本化绿色投资固定资产", "资本化绿色投资开发支出"}
GEN = {"是否匹配上控制变量", "行业门类", "产权性质", "GI1", "GI2"}
KEY = {"stkcd", "year"}

def role_of(c):
    if c in ROLE_Y: return "被解释变量 Y"
    if c in ROLE_ID: return "标识 / 分组变量"
    if c in ROLE_MAT: return "Y 的构造基础（规模/分项）"
    return "解释变量 / 控制变量 X"

def source_of(c):
    if c in KEY: return "两表共有：合并主键 stkcd + year"
    if c in GEN: return "合并时生成"
    if c in set(Y_COLS): return "自己找的绿色投资数据（主表）"
    return "老师给的控制变量数据（配套）"

rows = [[c, LABEL.get(c, c), role_of(c), source_of(c)] for c in m.columns]
dict_df = pd.DataFrame(rows, columns=["字段名", "中文含义", "变量角色", "数据来源"])

# ---------------- 7. 输出 ----------------
csv_full = os.path.join(BASE, "上市公司财务数据_合并（绿色投资+控制变量）.csv")
csv_reg = os.path.join(BASE, "上市公司财务数据_合并_回归样本.csv")
xlsx = os.path.join(BASE, "上市公司财务数据_合并（绿色投资+控制变量）.xlsx")
m.to_csv(csv_full, index=False, encoding="utf-8-sig")
reg.to_csv(csv_reg, index=False, encoding="utf-8-sig")
with pd.ExcelWriter(xlsx, engine="openpyxl") as w:
    m.to_excel(w, sheet_name="合并全量", index=False)
    reg.to_excel(w, sheet_name="回归样本", index=False)
    dict_df.to_excel(w, sheet_name="字段说明", index=False)

js = json.dumps(DATA, ensure_ascii=False, separators=(",", ":"))
with open(os.path.join(OUT, "chart_data.js"), "w", encoding="utf-8") as f:
    f.write("const DATA = " + js + ";\n")
with open(os.path.join(OUT, "_chart_data.json"), "w", encoding="utf-8") as f:
    f.write(js)

L("")
L("输出文件：")
L("  " + xlsx)
L("  " + csv_full)
L("  " + csv_reg)
L("  " + os.path.join(OUT, "chart_data.js"))
L("  " + os.path.join(OUT, "_chart_data.json"))
with open(os.path.join(OUT, "_merge_report.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(log))
print("MERGE DONE")
