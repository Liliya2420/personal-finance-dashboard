# -*- coding: utf-8 -*-
"""
[作业四 · 步骤 1] 原始数据 -> Stata 12 可读面板

背景：课程给的两份 .dta 是 Stata 14+ 格式（release 118），且含中文变量名，
本机 Stata 12 SE 打不开（报 "not Stata format"）。pandas 能读新版格式，
转成 114 格式后 Stata 10-12 都可读。

复现：把下面的 RAW_DIR 改成你本机存放课程原始数据的目录，运行
    python code/prepare_panel.py
生成 firm_city_panel.dta（约 12 MB），供下一步的 Stata do 文件使用。

需要：pip install pandas
"""

import os
import pandas as pd

# ==== 路径配置（复现时按本机实际情况修改）====
RAW_DIR = r"E:\学委工作\课程收集\大数据金融课程\大数据金融"
SRC = os.path.join(RAW_DIR, "上市公司 控制变量_剔除金融剔除ST或PT已缩尾.dta")
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")

# 中文列名 -> 英文（Stata 12 + 114 格式对中文变量名兼容差）
RENAME = {
    "证券代码": "stkcode", "行业代码": "sic", "省份": "province",
    "所属城市": "city", "企业区域": "region", "管制行业": "regulated",
    "是否发生ST或ST或PT": "STPT",
}

df = pd.read_stata(SRC, convert_categoricals=False)
df = df.rename(columns=RENAME)

# 这一列是纯广告长文本，114 格式的字符串上限放不下，直接丢弃
if "知行数据分析" in df.columns:
    df = df.drop(columns=["知行数据分析"])

# 中文字符串值：按 GBK 编码后伪装成 latin-1，写出 114 格式不乱码；
# Stata 读入后仍是同一串字节，显示与匹配都正常（本机已实测中文城市名匹配通过）
def gbk_mask(s):
    return s.encode("gbk").decode("latin-1") if isinstance(s, str) else s

for c in df.columns:
    if df[c].dtype == object or str(df[c].dtype) in ("str", "string"):
        df[c] = df[c].map(gbk_mask)

os.makedirs(OUT_DIR, exist_ok=True)
dest = os.path.join(OUT_DIR, "firm_city_panel.dta")
df.to_stata(dest, version=114, write_index=False)
print("完成：%d 行，%d 家公司 -> %s" % (len(df), df["stkcd"].nunique(), dest))

# 回读验证中文城市名没有损坏
back = pd.read_stata(dest, convert_categoricals=False)
if "city" in back.columns:
    sample = back["city"].dropna().unique()[:5]
    print("回读城市名样本:", [s.encode("latin-1").decode("gbk", "replace")
                              if isinstance(s, str) else s for s in sample])
