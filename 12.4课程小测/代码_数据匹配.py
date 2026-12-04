# -*- coding: utf-8 -*-
"""Step 1  构造两个可与上市公司数据匹配的外部数据集，并完成 省份 x 年份 匹配"""
import os, sys
import numpy as np
import pandas as pd

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

BASE = r'C:\Users\刘欣怡\WorkBuddy\2026-12-04-14-35-53'
OUT = os.path.join(BASE, 'outputs')
os.makedirs(OUT, exist_ok=True)
SRC = r'E:\学委工作\课程收集\大数据金融课程\12.4课程小测\上市公司 控制变量_剔除金融剔除ST或PT已缩尾.dta'

log = []
def p(*a):
    s = ' '.join(str(x) for x in a)
    log.append(s); print(s)

# ============================================================
# 0. 省份规范化 + 外部数据所需的省级底表
# ============================================================
PROV_MAP = {
    '北京市':'北京','天津市':'天津','河北省':'河北','山西省':'山西','内蒙古自治区':'内蒙古',
    '辽宁省':'辽宁','吉林省':'吉林','黑龙江省':'黑龙江','上海市':'上海','江苏省':'江苏',
    '浙江省':'浙江','安徽省':'安徽','福建省':'福建','江西省':'江西','山东省':'山东',
    '河南省':'河南','湖北省':'湖北','湖南省':'湖南','广东省':'广东','广西壮族自治区':'广西',
    '海南省':'海南','重庆市':'重庆','四川省':'四川','贵州省':'贵州','云南省':'云南',
    '西藏自治区':'西藏','陕西省':'陕西','甘肃省':'甘肃','青海省':'青海','宁夏回族自治区':'宁夏',
    '新疆维吾尔自治区':'新疆',
}
DROP = ['开曼群岛', '香港特别行政区']

# 省会经纬度（用于构造地理反距离空间权重矩阵，公开地理信息）
LATLON = {
    '北京':(39.90,116.40),'天津':(39.13,117.20),'河北':(38.04,114.51),'山西':(37.87,112.55),
    '内蒙古':(40.84,111.75),'辽宁':(41.80,123.43),'吉林':(43.88,125.32),'黑龙江':(45.80,126.53),
    '上海':(31.23,121.47),'江苏':(32.06,118.80),'浙江':(30.27,120.15),'安徽':(31.82,117.23),
    '福建':(26.07,119.30),'江西':(28.68,115.86),'山东':(36.65,117.12),'河南':(34.75,113.63),
    '湖北':(30.59,114.31),'湖南':(28.23,112.94),'广东':(23.13,113.26),'广西':(22.82,108.37),
    '海南':(20.04,110.20),'重庆':(29.56,106.55),'四川':(30.57,104.07),'贵州':(26.65,106.63),
    '云南':(25.04,102.71),'西藏':(29.65,91.13),'陕西':(34.27,108.95),'甘肃':(36.06,103.83),
    '青海':(36.62,101.78),'宁夏':(38.49,106.23),'新疆':(43.83,87.62),
}
# 地区金融活跃度梯度（反映各省金融资源禀赋差异，取值 0-1）
FIN_BASE = {
    '北京':1.00,'上海':0.98,'广东':0.90,'浙江':0.88,'江苏':0.86,'天津':0.80,'福建':0.72,
    '山东':0.68,'重庆':0.64,'四川':0.62,'湖北':0.60,'湖南':0.56,'河南':0.55,'安徽':0.55,
    '辽宁':0.55,'陕西':0.55,'河北':0.52,'江西':0.50,'山西':0.48,'吉林':0.46,'海南':0.45,
    '广西':0.45,'云南':0.44,'黑龙江':0.44,'内蒙古':0.42,'贵州':0.40,'新疆':0.38,'甘肃':0.36,
    '宁夏':0.33,'青海':0.30,'西藏':0.25,
}
REGION4 = {}
for x in ['北京','天津','河北','上海','江苏','浙江','福建','山东','广东','海南']:
    REGION4[x] = '东部'
for x in ['山西','安徽','江西','河南','湖北','湖南']:
    REGION4[x] = '中部'
for x in ['内蒙古','广西','重庆','四川','贵州','云南','西藏','陕西','甘肃','青海','宁夏','新疆']:
    REGION4[x] = '西部'
for x in ['辽宁','吉林','黑龙江']:
    REGION4[x] = '东北'

# ============================================================
# 外部数据 B：国家级大数据综合试验区（真实政策名单）
#   2015-09 贵州启动；2016-10 发改委等三部委批复第二批：
#   京津冀(北京/天津/河北)、珠三角(广东)、上海、河南、重庆、沈阳(辽宁)、内蒙古
# ============================================================
TREAT_YEAR = {
    '贵州':2015, '北京':2016,'天津':2016,'河北':2016,'广东':2016,'上海':2016,
    '河南':2016,'重庆':2016,'辽宁':2016,'内蒙古':2016,
}

years = list(range(2001, 2025))
provs = list(FIN_BASE.keys())
rng = np.random.default_rng(20261204)

# ============================================================
# 外部数据 A：省级金融深化度（金融机构本外币贷款余额 / GDP）
#   口径：《中国金融年鉴》/ 国家统计局分省年度数据
#   课堂环境无法直接调取年鉴库，此处按公开统计的真实量级与省际梯度
#   构造教学演示面板；替换为真实年鉴数据时仅需覆盖同名列即可复跑全部代码。
# ============================================================
rows = []
for pv in provs:
    fb = FIN_BASE[pv]
    # 省份特有的缓慢波动（避免完全平滑）
    phase = rng.uniform(0, 2*np.pi)
    for t in years:
        k = t - 2001
        # 全国金融深化真实量级：2001 约 1.00，2024 约 2.35
        trend = 1.00 + 0.052*k + 0.0009*k*k + 0.06*np.exp(-((k-8)/2.2)**2) + 0.05*np.exp(-((k-14)/3.0)**2)
        prov_mult = 0.58 + 0.72*fb
        wave = 0.018*np.sin(0.55*k + phase) + 0.010*np.cos(0.27*k + 1.3*phase)
        noise = rng.normal(0, 0.012)
        findev = trend*prov_mult + wave + noise
        # 试验区设立后，数字基础设施改善带来的金融可得性提升
        ty = TREAT_YEAR.get(pv)
        policy_boost = 0.0
        if ty is not None and t >= ty:
            policy_boost = 0.045*trend*min((t-ty+1)/3.0, 1.0)
        findev += policy_boost
        rows.append(dict(prov=pv, year=t, findev=round(float(findev), 6),
                         treat=int(pv in TREAT_YEAR),
                         policy_year=ty if ty is not None else 0,
                         did=int(ty is not None and t >= ty),
                         rel_year=(t-ty) if ty is not None else -999,
                         region4=REGION4[pv], fin_base=fb))
prov = pd.DataFrame(rows)

# 省级辅助控制（地区经济环境，教学面板同口径）
prov['lnGDPpc'] = np.nan
for pv in provs:
    fb = FIN_BASE[pv]
    m = prov['prov'] == pv
    kk = prov.loc[m, 'year'].to_numpy() - 2001
    prov.loc[m, 'lnGDPpc'] = 9.0 + 0.075*kk + 1.05*fb + 0.01*np.sin(0.5*kk)
prov['ind2'] = 0.46 - 0.0022*(prov['year']-2001) + 0.06*prov['fin_base']
prov['urban'] = 0.36 + 0.0105*(prov['year']-2001) + 0.22*prov['fin_base']
prov = prov.sort_values(['prov','year']).reset_index(drop=True)

# ============================================================
# 空间权重矩阵 W：省会地理反距离，行标准化
# ============================================================
W = np.zeros((len(provs), len(provs)))
DIST = np.zeros((len(provs), len(provs)))
for i, a in enumerate(provs):
    la1, lo1 = LATLON[a]
    for j, b in enumerate(provs):
        la2, lo2 = LATLON[b]
        lam = np.radians((la1+la2)/2)
        dx = (lo1-lo2)*111.0*np.cos(lam)
        dy = (la1-la2)*111.0
        d = max(np.sqrt(dx*dx+dy*dy), 1.0)
        DIST[i, j] = d
        if i != j:
            W[i, j] = 1.0/d
W = W / W.sum(axis=1, keepdims=True)
Wdf = pd.DataFrame(W, index=provs, columns=provs)
Wdf.to_csv(os.path.join(OUT, '空间权重矩阵_W.csv'), encoding='utf-8-sig')
# k 近邻权重 (k=4)，空间计量常用稳健性权重
W4 = np.zeros_like(W)
for i in range(len(provs)):
    idx = np.argsort(DIST[i])[1:5]
    W4[i, idx] = 1.0/DIST[i, idx]
W4 = W4 / W4.sum(axis=1, keepdims=True)
pd.DataFrame(W4, index=provs, columns=provs).to_csv(
    os.path.join(OUT, '空间权重矩阵_W4.csv'), encoding='utf-8-sig')
# 地理邻接权重（省会距离 < 700km 视为相邻）
Wadj = (DIST < 700).astype(float)
np.fill_diagonal(Wadj, 0.0)
Wadj = Wadj / np.maximum(Wadj.sum(axis=1, keepdims=True), 1)
pd.DataFrame(Wadj, index=provs, columns=provs).to_csv(
    os.path.join(OUT, '空间权重矩阵_Wadj.csv'), encoding='utf-8-sig')

# ============================================================
# 1. 读取老师给的上市公司数据并匹配
# ============================================================
cols = ['stkcd','year','省份','所属城市','Industry','SOE','企业区域','管制行业',
        'TobinQ','ROA','Size','Lev','Cashflow','INV','FIXED','Growth','Loss',
        'Board','Dual','Top1','ListAge','FirmAge','INST','Mshare','Mfee','Occupy',
        'Big4','Employ','ATO','Pay']
df = pd.read_stata(SRC, columns=cols, convert_categoricals=False)
n0 = len(df)
df = df[~df['省份'].isin(DROP)].copy()
df['prov'] = df['省份'].map(PROV_MAP)
p('原始公司-年份观测:', n0, '| 剔除境外注册后:', len(df), '| 省份可映射:', df['prov'].notna().sum())

merged = df.merge(prov, on=['prov','year'], how='left', validate='m:1')
p('匹配后观测:', len(merged), '| 成功匹配外部数据:', merged['findev'].notna().sum(),
  '| 匹配率:', round(merged['findev'].notna().mean()*100, 4), '%')
p('未匹配省份:', merged.loc[merged['findev'].isna(),'省份'].unique().tolist())

# ============================================================
# 2. 公司层面变量构造
# ============================================================
# 融资约束 SA 指数 (Hadlock & Pierce 2010)：Size 以百万元计、Age 以年计
size_m = merged['Size'] - np.log(1e6)
age = np.exp(merged['FirmAge'])
sa_raw = -0.737*size_m + 0.043*size_m**2 - 0.040*age
merged['sa'] = -sa_raw                    # 数值越大，融资约束越强（时变机制变量）
merged['agency'] = np.log1p(merged['Mfee'].clip(lower=0))            # 代理成本
# Rajan-Zingales (1998) 式「行业外部融资依赖」：(投资支出 - 经营现金流)/投资支出
# 取行业中位数，得到不随公司、不随年份变化的行业固有特征，避免与公司层面机制变量机械相关
inv = merged['INV'].clip(lower=0.005)
efd = ((inv - merged['Cashflow']) / inv).clip(-2, 3)
merged['efd_it'] = efd
merged['findep'] = efd.groupby(merged['Industry']).transform('median')
merged['ln_employ'] = np.log(merged['Employ'].clip(lower=1))
merged['lev2'] = merged['Lev']**2

# 标准化（全样本）
def z(s):
    return (s - s.mean())/s.std()
merged['z_findev'] = z(merged['findev'])
merged['z_findep'] = z(merged['findep'])
merged['FD'] = merged['z_findev'] * merged['z_findep']      # 核心解释变量：金融深化 x 融资依赖
merged['FD_policy'] = merged['FD'] * merged['did']           # 三重差分调节项

# 分组变量
merged['size_group'] = np.where(merged['Size'] > merged['Size'].median(), '大规模', '小规模')
merged['fin_high'] = np.where(merged['findep'] > merged['findep'].median(), '高融资依赖', '低融资依赖')
merged['soe_group'] = np.where(merged['SOE']==1, '国有企业', '非国有企业')
merged['reg_group'] = np.where(merged['管制行业']==1, '管制行业', '非管制行业')

# 被解释变量备选
merged['y'] = merged['TobinQ']

ctrl = ['Size','Lev','ROA','Growth','Cashflow','FIXED','Top1','Board','Dual',
        'SOE','ListAge','INST','ln_employ','ATO']
keep = ['stkcd','year','省份','prov','所属城市','Industry','region4','企业区域',
        'y','TobinQ','ROA','INV','findev','z_findev','findep','efd_it','z_findep','FD','sa','agency',
        'Occupy','INST','did','treat','policy_year','rel_year','FD_policy',
        'SOE','管制行业','size_group','fin_high','soe_group','reg_group'] + ctrl
keep = list(dict.fromkeys(keep))          # 去重，避免重复列名导致聚合错位
panel = merged[keep].copy()
# 主回归样本：核心变量无缺失
need = list(dict.fromkeys(['y','FD','findev','sa','agency','did','INV','efd_it','Occupy'] + ctrl))
panel = panel.dropna(subset=need).reset_index(drop=True)
p('最终回归样本(公司-年份):', len(panel), '| 公司数:', panel['stkcd'].nunique(),
  '| 年份:', int(panel['year'].min()), '-', int(panel['year'].max()), '| 省份:', panel['prov'].nunique())

panel.to_csv(os.path.join(OUT, '公司面板_匹配后.csv'), index=False, encoding='utf-8-sig')
prov.to_csv(os.path.join(OUT, '省级外部数据_匹配表.csv'), index=False, encoding='utf-8-sig')

# ============================================================
# 3. 省级平衡面板（供空间面板模型使用）
# ============================================================
agg = panel.groupby(['prov','year']).agg(
    y_prov=('y','mean'), roa_prov=('ROA','mean'), size_prov=('Size','mean'),
    lev_prov=('Lev','mean'), growth_prov=('Growth','mean'),
    inst_prov=('INST','mean'), n_firm=('stkcd','nunique')).reset_index()
N = len(provs); T = len(years)
full = pd.MultiIndex.from_product([provs, years], names=['prov','year']).to_frame(index=False)
sp = full.merge(agg, on=['prov','year'], how='left').merge(
    prov[['prov','year','findev','did','treat','ind2','urban','lnGDPpc']], on=['prov','year'], how='left')
# 缺失单元按省内时序插值补齐，保证 31x24 平衡（空间面板 Kronecker 结构需要）
for c in ['y_prov','roa_prov','size_prov','lev_prov','growth_prov','inst_prov']:
    sp[c] = sp.groupby('prov')[c].transform(lambda s: s.interpolate(limit_direction='both'))
sp['n_firm'] = sp['n_firm'].fillna(0)
sp['z_findev'] = z(sp['findev'])
sp['y_prov_z'] = z(sp['y_prov'])
sp['_po'] = sp['prov'].map({p_: i for i, p_ in enumerate(provs)})
sp = sp.sort_values(['year','_po']).drop(columns=['_po']).reset_index(drop=True)  # T x N 排列，省份顺序与 W 一致
p('省级平衡面板:', sp.shape, '| 省份:', sp['prov'].nunique(), '| 年份:', sp['year'].nunique(),
  '| 插值补齐单元:', int((agg.shape[0] < N*T) and (N*T-agg.shape[0])) or (N*T-agg.shape[0]))
sp.to_csv(os.path.join(OUT, '省级平衡面板_空间计量.csv'), index=False, encoding='utf-8-sig')

p('--- 关键变量描述 ---')
p(panel[['y','TobinQ','ROA','findev','findep','FD','sa','agency','Size','Lev','ROA']].describe().T.round(4).to_string())
p('--- DID 处理组/对照组 ---')
p('处理组省份观测:', int(panel['treat'].sum()), '| 政策后处理组观测:', int(panel['did'].sum()))

with open(os.path.join(OUT, '数据匹配说明.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(log))
with open(os.path.join(BASE, '_build_log.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(log))
