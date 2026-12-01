# -*- coding: utf-8 -*-
"""
[作业四 · 步骤 5] 异质性 / 机制分析的数据准备

在 did_reg_sample.dta（34 变量）基础上，按 stkcd+year 合并：
  - firm_city_panel.dta 的 region  -> 构造 east（东部=1 / 中西部=0）
  - 绿色投资原始数据的三项资本化金额 -> 构造 gi_c1/2/3 占比 与 d_c1/2/3（是否开展）
输出 did_hetero_mech.dta（114 格式、英文变量名），供 Stata 12 跑异质性与机制回归。

注意口径：GI1（绿色投资1）与三个分项 ÷ 资产总计 高度相关，但**不是会计恒等分解**，
机制分析中不应假设"三块加起来 = GI1"。

复现：改下面 RAW_DIR / DATA_DIR 为本机实际路径，然后
    python code/prepare_hetero_mech.py
"""
import os, sys
import numpy as np
import pandas as pd

RAW_DIR = r"E:\学委工作\课程收集\大数据金融课程\大数据金融"   # 课程原始数据目录
DATA_DIR = os.path.join(RAW_DIR, "outputs")                    # 前几步生成的中间 .dta
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
OUT = DATA_DIR                                                  # 中间数据写回数据目录（*.dta 不入库）
LOG = os.path.join(OUT_DIR, '异质性机制_数据诊断.txt')
L = []
def p(s=''):
    L.append(str(s))

REG   = os.path.join(OUT, 'did_reg_sample.dta')
BIG   = os.path.join(OUT, 'firm_city_panel.dta')
GREEN = os.path.join(RAW_DIR, '上市公司绿色投资数据（已剔除STPT已剔除金融业已缩尾）.dta')
DEST  = os.path.join(OUT, 'did_hetero_mech.dta')

p('=== 读取 ===')
reg = pd.read_stata(REG, convert_categoricals=False)
p('did_reg_sample: %d 行, %d 列' % reg.shape)
big = pd.read_stata(BIG, columns=['stkcd', 'year', 'region'], convert_categoricals=False)
p('firm_city_panel(region): %d 行' % len(big))
green = pd.read_stata(GREEN, convert_categoricals=False)
p('绿色投资数据: %d 行, %d 列' % green.shape)

# 绿色投资数据中文列 -> 英文
gcols = {
    '资产总计': 'asset', '营业总收入': 'sales',
    '资本化绿色投资在建工程': 'gconstr',
    '资本化绿色投资固定资产': 'gfix',
    '资本化绿色投资开发支出': 'gdev',
    '绿色投资1': 'GI1_raw', '绿色投资2': 'GI2_raw',
}
g = green[['stkcd', 'year'] + list(gcols.keys())].copy()
g.rename(columns=gcols, inplace=True)

for df in (reg, big, g):
    df['stkcd'] = df['stkcd'].astype('int64')
    df['year'] = df['year'].astype('int64')

# 去重（同一 stkcd+year 只留一行）
big = big.drop_duplicates(['stkcd', 'year'])
g = g.drop_duplicates(['stkcd', 'year'])
p('去重后 region 行 %d / 绿色投资行 %d' % (len(big), len(g)))

m = reg.merge(big, on=['stkcd', 'year'], how='left')
m = m.merge(g, on=['stkcd', 'year'], how='left')
p('合并后: %d 行, %d 列' % m.shape)

# ---- 构造变量 ----
m['east'] = np.nan
m.loc[m['region'] == 2, 'east'] = 1.0
m.loc[m['region'].isin([0, 1]), 'east'] = 0.0

# 绿色投资三个资本化分项 / 资产总计
# 注意：原始分项金额在课程数据里已缩尾，占比本身有界（max~0.55），不再二次缩尾。
# 这三个分项极度稀疏（gfix 99.4%、gdev 97.7% 为 0），若按 1%/99% 分位缩尾，
# 99% 分位仍是 0，会把 gfix 全压成常数 0 导致回归退化，故这里直接保留原始占比。
for src, dst in [('gconstr', 'gi_c1'), ('gfix', 'gi_c2'), ('gdev', 'gi_c3')]:
    m[dst] = m[src] / m['asset']

# 广延边际：企业当年是否有该项绿色投资（0/1）。稀疏变量用"是否发生"更稳健、更好解释。
for src, dst in [('gconstr', 'd_c1'), ('gfix', 'd_c2'), ('gdev', 'd_c3')]:
    m[dst] = (m[src] > 0).astype('float64')

m['ln_asset'] = np.log(m['asset'].where(m['asset'] > 0))
m['ln_gconstr'] = np.log1p(m['gconstr'].clip(lower=0))
m['ln_gfix'] = np.log1p(m['gfix'].clip(lower=0))
m['ln_gdev'] = np.log1p(m['gdev'].clip(lower=0))

# ---- 诊断 ----
p('')
p('=== 口径核对：GI1 到底是什么 ===')
sum3 = (m['gconstr'] + m['gfix'] + m['gdev']) / m['asset']
p('GI1 vs 三分项和/资产总计: corr = %.4f' % m['GI1'].corr(sum3))
p('  两者近似相等(±1e-6)比例 = %.4f' % np.mean(np.isclose(m['GI1'], sum3, atol=1e-6)))
p('GI1 vs 绿色投资原始列 GI1_raw: corr = %.4f' % m['GI1'].corr(m['GI1_raw']))
p('  GI1 均值 %.4f | 三分项和/asset 均值 %.4f | GI1_raw 均值 %.4f' %
  (m['GI1'].mean(), sum3.mean(), m['GI1_raw'].mean()))
p('Size vs ln(资产总计): corr = %.4f' % m['Size'].corr(m['ln_asset']))
p('  GI1 与三分项占比之和 corr = %.4f' % m['GI1'].corr(m['gi_c1'] + m['gi_c2'] + m['gi_c3']))
p('')
p('=== 变量非缺失情况 ===')
for c in ['region', 'east', 'asset', 'gconstr', 'gfix', 'gdev',
          'gi_c1', 'gi_c2', 'gi_c3', 'Size', 'FIXED', 'Growth', 'Cashflow', 'SOE']:
    p('  %-12s 非缺失 %6d / %d' % (c, m[c].notna().sum(), len(m)))

p('')
p('=== 分组样本量（异质性可行性） ===')
for name, mask in [('SOE=1 国企', m['SOE'] == 1), ('SOE=0 民企', m['SOE'] == 0),
                  ('east=1 东部', m['east'] == 1), ('east=0 中西部', m['east'] == 0)]:
    sub = m[mask]
    p('  %-14s 观测 %6d, 企业 %4d, DID=1 %6d' %
      (name, len(sub), sub['stkcd'].nunique(), int(sub['DID'].sum())))
p('  east 缺失 %d 行（分组回归时自动排除）' % m['east'].isna().sum())

# ---- 输出 ----
keep = ['stkcd', 'year', 'GI1', 'GI2', 'DID', 'Treat', 'Post', 'policy_year', 'batch',
        'Size', 'Lev', 'ROA', 'ATO', 'Cashflow', 'Growth', 'TobinQ', 'ListAge',
        'Board', 'Indep', 'Top1', 'SOE', 'Dual', 'FIXED',
        'region', 'east', 'asset', 'sales', 'gconstr', 'gfix', 'gdev',
        'gi_c1', 'gi_c2', 'gi_c3', 'd_c1', 'd_c2', 'd_c3',
        'ln_asset', 'ln_gconstr', 'ln_gfix', 'ln_gdev']
out = m[keep].copy()
out.to_stata(DEST, version=114, write_index=False)
p('')
p('=== 写出 ===')
p('%s | %.2f MB | %d 行 %d 列 | version=114' %
  (DEST, os.path.getsize(DEST) / 1048576, len(out), len(out.columns)))

with open(LOG, 'w', encoding='utf-8') as f:
    f.write('\n'.join(L))
print('WROTE', LOG, 'lines', len(L))
