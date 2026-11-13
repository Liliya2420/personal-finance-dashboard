# -*- coding: utf-8 -*-
"""
数据准备脚本：把课程提供的上市公司面板数据（Stata 13+ 的 .dta 新格式）
转换为 Stata 12 可读的 114 格式，并只保留本作业用到的变量。

背景：本机安装的是 Stata 12 SE（2011 年），打不开 Stata 13 及以后保存的
.dta 文件（会报 "not Stata format"）。pandas 可以读新版格式，
再以 format 114 写出即可兼容 Stata 10-12。

用法：
    python convert_dta_to_v114.py
运行后在 outputs 目录下生成 panel_data.dta。

需要：pip install pandas
"""

import pandas as pd

RAW = r"E:\学委工作\大数据金融课程\大数据金融\上市公司 控制变量_剔除金融剔除ST或PT已缩尾.dta"
OUT = r"E:\学委工作\大数据金融课程\大数据金融\outputs\panel_data.dta"

# 本作业选定的 5 个核心变量 + 面板标识
COLS = ["stkcd", "year", "ROA", "Top1", "Size", "Lev", "ListAge"]

df = pd.read_stata(RAW, columns=COLS)
df.to_stata(OUT, version=114, write_index=False)

print(f"完成：{len(df)} 行，{df['stkcd'].nunique()} 家公司，"
      f"{df['year'].min()}-{df['year'].max()} 年 -> {OUT}")
