# -*- coding: utf-8 -*-
"""
[作业四 · 步骤 3] 合并绿色投资数据 -> 构造回归样本 + 事件研究虚拟变量

前置：
  步骤 1 python code/prepare_panel.py           -> firm_city_panel.dta
  步骤 2 Stata 跑 code/跨境电商综试区_政策变量生成.do -> firm_panel_policy.dta
本脚本再把它与绿色投资数据按 stkcd + year 合并，生成 did_reg_sample.dta，
供 code/跨境电商综试区_基准回归与平行趋势.do 使用。

复现：改好下面的 RAW_DIR，运行
    python code/build_reg_sample.py

需要：pip install pandas numpy
"""

import os
import numpy as np
import pandas as pd

# ==== 路径配置（复现时按本机实际情况修改）====
RAW_DIR = r"E:\学委工作\课程收集\大数据金融课程\大数据金融"
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")

PANEL = os.path.join(OUT_DIR, "firm_panel_policy.dta")
GREEN = os.path.join(RAW_DIR, "上市公司绿色投资数据（已剔除STPT已剔除金融业已缩尾）.dta")

panel = pd.read_stata(PANEL, convert_categoricals=False)
green = pd.read_stata(GREEN, convert_categoricals=False)

# 绿色投资数据只有 stkcd + year，没有城市；政策变量按 stkcd+year 合并过来
g = (green[["stkcd", "year", "绿色投资1", "绿色投资2"]]
     .rename(columns={"绿色投资1": "GI1", "绿色投资2": "GI2"})
     .drop_duplicates(["stkcd", "year"]))
df = panel.merge(g, on=["stkcd", "year"], how="inner")

# 事件时间 = 当年 - 该城市政策生效年；对照组没有 policy_year，结果为缺失
df["rel"] = df["year"] - df["policy_year"]

# 两端分箱：<= -5 归入 -5，>= 5 归入 5（保证每期都有足够样本）
LO, HI = -5, 5
def relbin(x):
    if pd.isna(x):
        return np.nan
    x = int(x)
    return LO if x <= LO else (HI if x >= HI else x)
df["relb"] = df["rel"].map(relbin)

# 事件期虚拟变量；基准期 rel = -1 省略（作为参照组，系数归一为 0）
NAME = {-5: "pre5", -4: "pre4", -3: "pre3", -2: "pre2",
        0: "current", 1: "post1", 2: "post2", 3: "post3",
        4: "post4", 5: "post5"}
for k, nm in NAME.items():
    df[nm] = (df["relb"] == k).astype("int8")

CTRL = ["Size", "Lev", "ROA", "ATO", "Cashflow", "Growth", "TobinQ",
        "ListAge", "Board", "Indep", "Top1", "SOE", "Dual", "FIXED"]
KEEP = (["stkcd", "year", "GI1", "GI2", "DID", "Treat", "Post",
         "policy_year", "batch", "rel"] + list(NAME.values()) + CTRL)
d = df[KEEP].copy()

print("=== 各事件期样本量（含分箱端点）===")
for k, v in df["relb"].value_counts().sort_index().items():
    print("  rel=%3d : %6d" % (int(k), v))
print("  对照组(rel 缺失):", int(df["rel"].isna().sum()))

sub = d.dropna(subset=["GI1", "GI2", "DID"] + CTRL)
print("=== 统一删失后样本 ===")
print("  N = %d | DID=1: %d | 企业数: %d | 年份: %d-%d" % (
    len(sub), int(sub["DID"].sum()), sub["stkcd"].nunique(),
    int(sub["year"].min()), int(sub["year"].max())))
print("  stkcd+year 重复:", int(d.duplicated(["stkcd", "year"]).sum()))

dest = os.path.join(OUT_DIR, "did_reg_sample.dta")
d.to_stata(dest, version=114, write_index=False)
print("完成 ->", dest, os.path.getsize(dest), "bytes")
