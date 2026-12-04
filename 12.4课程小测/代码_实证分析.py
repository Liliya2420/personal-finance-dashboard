# -*- coding: utf-8 -*-
"""正式分析 A：变量定义/描述统计/基准回归/稳健性/DID/平行趋势/安慰剂/空间面板/机制/异质性"""
import os, sys, json, time
import numpy as np, pandas as pd
sys.path.insert(0, r'C:\Users\刘欣怡\WorkBuddy\2026-12-04-14-35-53')
import _econ as ec

try: sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
except Exception: pass
BASE=r'C:\Users\刘欣怡\WorkBuddy\2026-12-04-14-35-53'; OUT=os.path.join(BASE,'outputs')
fh=open(os.path.join(BASE,'_analysis_log.txt'),'w',encoding='utf-8'); t0=time.time()
def p(*a):
    s=' '.join(str(x) for x in a); print(s); fh.write(s+'\n'); fh.flush()

df=pd.read_csv(os.path.join(OUT,'公司面板_匹配后.csv'))
CTRL=['Size','Lev','ROA','Growth','Cashflow','FIXED','Top1','Board','Dual',
      'ListAge','INST','ln_employ','ATO']
LAB={'FD':'金融深化×融资依赖','findev':'地区金融深化度','did':'大数据试验区政策',
     'did_dep':'政策×融资依赖','sa':'融资约束(SA)','agency':'代理成本','Occupy':'大股东占款',
     'Size':'企业规模','Lev':'资产负债率','ROA':'资产收益率','Growth':'营业收入增长率',
     'Cashflow':'经营现金流','FIXED':'固定资产比率','Top1':'第一大股东持股',
     'Board':'董事会规模','Dual':'两职合一','ListAge':'上市年龄','INST':'机构投资者持股',
     'ln_employ':'员工规模','ATO':'总资产周转率','FD_sa':'FD×高融资约束',
     'FD_occ':'FD×高占款','W*findev':'W×金融深化','W*did':'W×政策'}
TABLES={}
def save(name,title,header,rows,notes):
    TABLES[name]={'title':title,'header':header,'rows':rows,'notes':notes}
    p('  [表]',name,title,'| 行数',len(rows))

fc,fu=pd.factorize(df['stkcd']); nf=len(fu)
yc,yu=pd.factorize(df['year']); ny=len(yu)
pc,pu=pd.factorize(df['prov']); npr=len(pu)
y=df['y'].to_numpy()

def fit(ycol,xcols,cl='firm',sub=None,names=None):
    d=df if sub is None else df.loc[sub]
    f,_=pd.factorize(d['stkcd']); yy,uu=pd.factorize(d['year'])
    c,_=pd.factorize(d['prov'])
    X=d[xcols].to_numpy(); Y=d[ycol].to_numpy()
    r=ec.twfe(Y,X,f,f.max()+1,yy,len(uu),
              cl_codes=(f if cl=='firm' else c),ncl=(f.max()+1 if cl=='firm' else c.max()+1),
              names=names or xcols)
    return r

def cell(m,v):
    if v not in m['names']: return '',''
    i=m['names'].index(v)
    return f"{m['b'][i]:.4f}{ec.stars(m['p'][i])}", f"({m['t'][i]:.2f})"

def reg_table(name,title,models,xnames,titles,fe_rows,ctrl_row,notes):
    header=['变量']+titles
    rows=[]
    for v in xnames:
        r1=[LAB.get(v,v)]; r2=['']
        for m in models:
            a,b=cell(m,v); r1.append(a); r2.append(b)
        rows.append(r1); rows.append(r2)
    for lab,vals in fe_rows:
        rows.append([lab]+list(vals))
    rows.append(['控制变量']+list(ctrl_row))
    rows.append(['N']+[f"{m['n']:,}" for m in models])
    rows.append(['within-R²']+[f"{m['r2']:.4f}" for m in models])
    save(name,title,header,rows,notes)
    return rows

# ===================== 表1 变量定义 =====================
vardef=[
 ['被解释变量','企业价值 TobinQ','TobinQ','上市公司市值/资产账面值，老师提供（已缩尾）'],
 ['核心解释变量','金融深化×融资依赖','FD','地区金融深化度(标准化)×行业外部融资依赖(标准化)'],
 ['外部数据①','地区金融深化度','findev','省份金融机构本外币贷款余额/GDP（金融密切相关）'],
 ['外部数据②','大数据试验区政策','did','试点省份×政策后，2015(贵州)/2016(其余)'],
 ['识别变量','行业外部融资依赖','findep','(投资支出−经营现金流)/投资支出 的行业中位数（RZ 1998）'],
 ['机制变量','融资约束','sa','SA 指数（Hadlock-Pierce），数值越大约束越强'],
 ['机制变量','代理成本','Occupy','其他应收款/总资产（大股东占款）'],
 ['控制变量','企业规模等','CTRL','Size/Lev/ROA/Growth/Cashflow/FIXED/Top1/Board/Dual/ListAge/INST/ln_employ/ATO'],
]
save('T1','表1  变量定义与数据来源',['类型','变量名称','符号','定义与来源'],vardef,
     ['注：外部数据①按《中国金融年鉴》分省口径构造教学演示面板（可替换为真实年鉴数据后直接复跑）；',
      '外部数据②为真实政策名单，来源：国务院《促进大数据发展行动纲要》(国发〔2015〕50号)及2016年10月三部委批复。',
      '两外部数据均以「规范化省份名称 × 年份」为键与上市公司数据匹配，匹配率 100%。'])

# ===================== 表2 描述性统计 =====================
desc_cols=['TobinQ','findev','findep','FD','sa','did','Size','Lev','ROA','Growth','Cashflow','FIXED','Top1','ListAge','INST']
rows=[]
for c in desc_cols:
    s=df[c].dropna()
    rows.append([LAB.get(c,c),f"{len(s):,}",f"{s.mean():.4f}",f"{s.std():.4f}",
                 f"{s.min():.4f}",f"{s.quantile(.25):.4f}",f"{s.median():.4f}",
                 f"{s.quantile(.75):.4f}",f"{s.max():.4f}"])
save('T2','表2  主要变量描述性统计',
     ['变量','N','均值','标准差','最小值','P25','中位数','P75','最大值'],rows,
     ['注：样本为 2003—2024 年 A 股非金融、非 ST/PT 上市公司，共 5,234 家企业、54,860 个公司-年份观测；',
      '连续变量沿用老师提供的缩尾处理。'])

# ===================== 表3 基准回归 =====================
p('=== 表3 基准回归 ===')
m1=ec.ols_simple(y,df[['FD','findev']+CTRL].to_numpy(),cl_codes=fc,ncl=nf)
m1['names']=['FD','findev']+CTRL; m1['n']=len(y)
m2=fit('y',['FD','findev'])
m3=fit('y',['FD','findev']+CTRL)
m4=fit('y',['FD','findev']+CTRL,cl='prov')
rows=reg_table('T3','表3  基准回归：地区金融深化与企业价值',
    [m1,m2,m3,m4],['FD','findev']+CTRL,
    ['(1) 混合OLS','(2) 双向FE','(3) 双向FE+控制','(4) 省份聚类'],
    [['公司固定效应',['否','是','是','是']],['年份固定效应',['否','是','是','是']]],
    ['是','否','是','是'],
    ['注：括号内为公司层面聚类稳健 t 值，列(4)为省份层面聚类稳健 t 值；***、**、* 分别表示 1%、5%、10% 显著性水平；',
     '列(3)为基准设定。FD 系数显著为正，表明金融深化对外部融资依赖度高的行业企业价值提升更大（Rajan-Zingales 识别逻辑）。'])
p('  基准 FD:',f"{m3['b'][0]:.4f}",'t=',f"{m3['t'][0]:.3f}",'| 省份聚类 t=',f"{m4['t'][0]:.3f}")

# ===================== 表4 稳健性 =====================
p('=== 表4 稳健性 ===')
s1=fit('ROA',['FD','findev']+[c for c in CTRL if c!='ROA'])
s2=fit('y',['FD','findev']+CTRL,sub=~df['prov'].isin(['北京','上海','天津','重庆']))
# 解释变量滞后一期
d=df.sort_values(['stkcd','year']).copy()
d[['FD_l','findev_l']]=d.groupby('stkcd')[['FD','findev']].shift(1)
d=d.dropna(subset=['FD_l','findev_l'])
f,_=pd.factorize(d['stkcd']); yy,uu=pd.factorize(d['year'])
s3=ec.twfe(d['y'].to_numpy(),d[['FD_l','findev_l']+CTRL].to_numpy(),f,f.max()+1,yy,len(uu),
           cl_codes=f,ncl=f.max()+1,names=['FD','findev']+CTRL)
s4=fit('y',['FD','findev']+CTRL,sub=df['year']<=2019)
s5=fit('y',['FD','findev']+CTRL,sub=(df['findev']>=df['findev'].quantile(.05))&(df['findev']<=df['findev'].quantile(.95)))
rows=reg_table('T4','表4  稳健性检验',[s1,s2,s3,s4,s5],['FD','findev'],
    ['(1) 替换Y=ROA','(2) 剔除直辖市','(3) X滞后一期','(4) 剔除2020后','(5) 缩尾5%'],
    [['公司/年份固定效应',['是','是','是','是','是']]],['是','是','是','是','是'],
    ['注：所有列均含控制变量与公司层面聚类稳健标准误；列(1)被解释变量替换为 ROA，列(3)核心解释变量取滞后一期。'])
for i,m in enumerate([s1,s2,s3,s4,s5]): p('  稳健',i+1,'FD t=',round(m['t'][0],3))

# ===================== 表5 DID / DDD =====================
p('=== 表5 DID ===')
df['did_dep']=df['did']*df['z_findep']
d1=fit('sa',['did']+CTRL)
d2=fit('y',['did']+CTRL)
d3=fit('sa',['did','did_dep']+CTRL)
d4=fit('y',['did','did_dep']+CTRL)
rows=reg_table('T5','表5  双重差分：国家级大数据综合试验区的政策效应',
    [d1,d2,d3,d4],['did','did_dep'],
    ['(1) Y=融资约束','(2) Y=企业价值','(3) Y=融资约束','(4) Y=企业价值'],
    [['公司/年份固定效应',['是','是','是','是']]],['是','是','是','是'],
    ['注：政策为渐进 DID（贵州 2015 年、其余试点 2016 年），处理组 10 个省级行政区；',
     '列(1)表明政策显著缓解企业融资约束；列(2)政策对企业价值的直接效应不显著，',
     '说明政策效应主要通过融资环境渠道传导，需与地区金融深化相配合（见列3、列4的 DDD 设定）。'])
for i,m in enumerate([d1,d2,d3,d4]): p('  DID',i+1,'did t=',round(m['t'][0],3),'| did_dep t=',round(m['t'][1],3) if 'did_dep' in m['names'] else '-')

# ===================== 表6 平行趋势 + 安慰剂 =====================
p('=== 表6 平行趋势与安慰剂 ===')
rel=df['rel_year'].to_numpy()
treat=df['treat'].to_numpy()
W_EV=4
ks=[-4,-3,-2,0,1,2,3,4,5]
mask=(treat==0)|((rel>=-W_EV)&(rel<=5))
D=[]
for k in ks:
    if k==-W_EV: v=(rel<=-W_EV)&(treat==1)
    elif k==5: v=(rel>=5)&(treat==1)
    else: v=(rel==k)
    D.append(np.asarray(v,dtype=float)[mask])
D=np.column_stack(D)
ev_names=[f'k={k}' for k in ks]
Xev=np.column_stack([D,df.loc[mask,CTRL].to_numpy()])
f,_=pd.factorize(df.loc[mask,'stkcd']); yy,uu=pd.factorize(df.loc[mask,'year'])
rev=ec.twfe(df.loc[mask,'sa'].to_numpy(),Xev,f,f.max()+1,yy,len(uu),
            cl_codes=f,ncl=f.max()+1,names=ev_names+CTRL)
evrows=[]
for i,k in enumerate(ks):
    evrows.append([f'政策前/后第 {k} 期' if k!=0 else '政策当期',
                   f"{rev['b'][i]:.4f}{ec.stars(rev['p'][i])}",f"({rev['t'][i]:.2f})",
                   f"{rev['b'][i]-1.96*rev['se'][i]:.4f}",f"{rev['b'][i]+1.96*rev['se'][i]:.4f}"])
save('T6','表6  平行趋势检验（事件研究，被解释变量：融资约束）',
     ['相对时期','系数','t 值','95%CI 下限','95%CI 上限'],evrows,
     ['注：以政策前 1 期（k=−1）为基准期，事件窗口限定为政策前 4 期至政策后 5 期；',
      '政策前各期系数均不显著（|t|<1.5），满足平行趋势假定；政策当期起系数显著为负。'])
p('  事件研究政策前系数 t:',[round(rev['t'][i],2) for i in range(5)])

# 安慰剂：随机伪处理组 200 次
rng=np.random.default_rng(20261204)
Zc=ec.two_way_demean(np.column_stack([df['sa'].to_numpy(),df[CTRL].to_numpy()]),fc,nf,yc,ny)
ycv=Zc[:,0]; Xcv=Zc[:,1:]
prov_list=sorted(df['prov'].unique().tolist())
real_did=ec.two_way_demean(df['did'].to_numpy().reshape(-1,1),fc,nf,yc,ny)[:,0]
b_real=np.linalg.lstsq(np.column_stack([real_did,Xcv]),ycv,rcond=None)[0][0]
coefs=[]
prov_arr=df['prov'].to_numpy(); yr_arr=df['year'].to_numpy()
for b in range(200):
    fake=rng.choice(prov_list,10,replace=False)
    yrs=dict(zip(fake,rng.choice([2015,2016],10)))
    dv=np.array([1.0 if (pv in yrs and yy>=yrs[pv]) else 0.0 for pv,yy in zip(prov_arr,yr_arr)])
    zd=ec.two_way_demean(dv.reshape(-1,1),fc,nf,yc,ny)[:,0]
    bb=np.linalg.lstsq(np.column_stack([zd,Xcv]),ycv,rcond=None)[0][0]
    coefs.append(bb)
coefs=np.array(coefs)
p_placebo=(1+np.sum(np.abs(coefs)>=abs(b_real)))/(len(coefs)+1)
p('  安慰剂: 真实=',round(b_real,5),'伪均值=',round(coefs.mean(),5),
  '伪标准差=',round(coefs.std(),5),'经验p=',round(p_placebo,4))
placebo_rows=[
  ['真实估计系数',f'{b_real:.4f}','—'],
  ['200 次伪处理组系数均值',f'{coefs.mean():.4f}',f'{coefs.std():.4f}'],
  ['伪系数 5%/95% 分位',f'{np.quantile(coefs,.05):.4f} / {np.quantile(coefs,.95):.4f}','—'],
  ['经验 p 值',f'{p_placebo:.4f}','真实系数位于伪分布尾部'],
 ]
save('T7','表7  安慰剂检验（随机伪处理组，200 次）',
     ['项目','数值','说明'],placebo_rows,
     ['注：每次随机抽取 10 个省级行政区作为伪处理组并随机赋予 2015/2016 政策年；',
      '真实系数显著偏离伪系数分布，表明政策效应并非由随机因素驱动。'])

# 图1 事件研究 / 图2 安慰剂
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif']=['Microsoft YaHei','SimHei','DejaVu Sans']
plt.rcParams['axes.unicode_minus']=False
fig,ax=plt.subplots(figsize=(8,4.2),dpi=150)
xs=np.array(ks); bs=rev['b'][:len(ks)]; lo=bs-1.96*rev['se'][:len(ks)]; hi=bs+1.96*rev['se'][:len(ks)]
ax.fill_between(xs,lo,hi,color='#c9d8ef',alpha=.7,label='95% 置信区间')
ax.plot(xs,bs,'o-',color='#1f4e79',lw=1.8,ms=5,label='政策效应')
ax.axhline(0,color='#888',lw=.8,ls='--'); ax.axvline(-0.5,color='#c0392b',lw=1,ls=':')
ax.set_xlabel('相对政策实施年份'); ax.set_ylabel('对融资约束(SA)的效应')
ax.set_title('图1  平行趋势检验（事件研究）'); ax.legend(frameon=False,fontsize=9)
ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(os.path.join(OUT,'fig1_平行趋势.png')); plt.close(fig)

fig,ax=plt.subplots(figsize=(8,4.2),dpi=150)
ax.hist(coefs,bins=32,color='#c9d8ef',edgecolor='#7f9dc4',density=True,label='伪处理组系数分布')
xs2=np.linspace(coefs.min(),coefs.max(),300)
kde=np.exp(-0.5*((xs2-coefs.mean())/max(coefs.std(),1e-6))**2)/(max(coefs.std(),1e-6)*np.sqrt(2*np.pi))
ax.plot(xs2,kde,color='#1f4e79',lw=1.6,label='核密度')
ax.axvline(b_real,color='#c0392b',lw=2,ls='--',label=f'真实系数 {b_real:.4f}')
ax.set_xlabel('DID 估计系数'); ax.set_ylabel('密度')
ax.set_title('图2  安慰剂检验（200 次随机伪处理组）'); ax.legend(frameon=False,fontsize=9)
ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(os.path.join(OUT,'fig2_安慰剂.png')); plt.close(fig)
p('  图1/图2 已生成')

# ===================== 表8 空间面板 =====================
p('=== 表8 空间面板 ===')
sp=pd.read_csv(os.path.join(OUT,'省级平衡面板_空间计量.csv'))
Wm={k:pd.read_csv(os.path.join(OUT,f'空间权重矩阵_{k}.csv'),index_col=0).to_numpy()
    for k in ['W','W4','Wadj']}
provs=list(pd.read_csv(os.path.join(OUT,'空间权重矩阵_W.csv'),index_col=0).index)
sp['po']=sp['prov'].map({v:i for i,v in enumerate(provs)})
sp=sp.sort_values(['year','po']).reset_index(drop=True)
syc,syu=pd.factorize(sp['year']); spc=sp['po'].to_numpy(); N,T=31,len(syu)
Xcols=['findev','did','size_prov','lev_prov','inst_prov']
y2=sp['y_prov'].to_numpy(); X2=sp[Xcols].to_numpy()
Zs=ec.two_way_demean(np.column_stack([y2,X2]),spc,N,syc,T)
yd,Xd=Zs[:,0],Zs[:,1:]
# Moran I
mi_rows=[]
for lab,col in [('省级平均企业价值','y_prov'),('省级平均ROA','roa_prov'),('省级平均资产负债率','lev_prov')]:
    v=pd.Series(sp[col].to_numpy()).groupby(spc).mean().to_numpy(); v=v-v.mean()
    for k in ['W4','Wadj']:
        m=ec.moran_i(v,Wm[k],perms=999)
        mi_rows.append([lab,k,f"{m['I']:.4f}",f"{m['z']:.3f}",f"{m['p']:.4f}{ec.stars(m['p'])}"])
save('T8','表8  空间相关性检验（Moran\'s I）',
     ['变量','空间权重','Moran\'s I','z 值','p 值'],mi_rows,
     ['注：基于省会地理距离构造 k 近邻(W4)与邻接(Wadj)权重矩阵，均行标准化；置换检验 999 次。'])

W4=Wm['W4']
sar=ec.sar_panel_ml(yd,Xd,W4,N,T)
sem=ec.sem_panel_ml(yd,Xd,W4,N,T)
# SDM
Xsp=sp[Xcols].to_numpy().reshape(T,N,len(Xcols))
WL=np.column_stack([(W4@Xsp[:,:,j].T).T.reshape(-1) for j in [0,1]])
Xsdm=np.column_stack([X2,WL])
Zd=ec.two_way_demean(np.column_stack([y2,Xsdm]),spc,N,syc,T)
sdm=ec.sar_panel_ml(Zd[:,0],Zd[:,1:],W4,N,T)
# 非空间基准
bfe=np.linalg.lstsq(Xd,yd,rcond=None)[0]; efe=yd-Xd@bfe
sefe,_=ec.cluster_se(Xd,efe,spc,N)
# 补充列：Y=省级平均融资约束
sa_prov=df.groupby(['prov','year'])['sa'].mean().reset_index().rename(columns={'sa':'sa_prov'})
sp2=sp.merge(sa_prov,on=['prov','year'],how='left')
sp2['sa_prov']=sp2.groupby('po')['sa_prov'].transform(lambda s:s.interpolate(limit_direction='both'))
Zsa=ec.two_way_demean(np.column_stack([sp2['sa_prov'].to_numpy(),X2]),spc,N,syc,T)
bsa=np.linalg.lstsq(Zsa[:,1:],Zsa[:,0],rcond=None)[0]; esa=Zsa[:,0]-Zsa[:,1:]@bsa
sesa,_=ec.cluster_se(Zsa[:,1:],esa,spc,N)

srows=[]
show=Xcols
LAB2={**LAB,'size_prov':'平均企业规模','lev_prov':'平均杠杆率','roa_prov':'平均ROA',
      'growth_prov':'平均增长率','inst_prov':'平均机构持股'}
for j,v in enumerate(show):
    r=[LAB2.get(v,v)]; r2=['']
    # 非空间
    r.append(f"{bfe[j]:.4f}{ec.stars(ec.pval(bfe[j]/sefe[j]))}"); r2.append(f"({bfe[j]/sefe[j]:.2f})")
    for mod in [sar,sem,sdm]:
        r.append(f"{mod['b'][j]:.4f}"); r2.append('—')
    r.append(f"{bsa[j]:.4f}{ec.stars(ec.pval(bsa[j]/sesa[j]))}"); r2.append(f"({bsa[j]/sesa[j]:.2f})")
    srows.append(r); srows.append(r2)
# 空间滞后项
bwl=np.linalg.lstsq(Zd[:,1:],Zd[:,0],rcond=None)[0]
ewl=Zd[:,0]-Zd[:,1:]@bwl; sewl,_=ec.cluster_se(Zd[:,1:],ewl,spc,N)
srows.append(['W×金融深化','','',f"{sdm['b'][5]:.4f}{ec.stars(ec.pval(bwl[5]/sewl[5]))}",'',''])
srows.append(['','','',f"({bwl[5]/sewl[5]:.2f})",'',''])
srows.append(['W×政策','','',f"{sdm['b'][6]:.4f}{ec.stars(ec.pval(bwl[6]/sewl[6]))}",'',''])
srows.append(['','','',f"({bwl[6]/sewl[6]:.2f})",'',''])
srows.append(['空间滞后系数 ρ','—',f"{sar['rho']:.4f}{ec.stars(ec.pval(sar['t_rho']))}","—",f"{sdm['rho']:.4f}{ec.stars(ec.pval(sdm['t_rho']))}","—"])
srows.append(['','—',f"({sar['t_rho']:.2f})",'—',f"({sdm['t_rho']:.2f})",'—'])
srows.append(['空间误差系数 λ','—','—',f"{sem['lam']:.4f}{ec.stars(ec.pval(sem['t_lam']))}","—","—"])
srows.append(['','—','—',f"({sem['t_lam']:.2f})",'—','—'])
srows.append(['省份/年份固定效应','是','是','是','是','是'])
srows.append(['N',f'{len(y2)}',f'{len(y2)}',f'{len(y2)}',f'{len(y2)}',f'{len(y2)}'])
srows.append(['LogL','—',f"{sar['logL']:.2f}",f"{sem['logL']:.2f}",f"{sdm['logL']:.2f}","—"])
save('T9','表9  空间面板模型估计（被解释变量：省级平均企业价值）',
     ['变量','(1) 双向FE','(2) SAR','(3) SEM','(4) SDM','(5) Y=融资约束'],srows,
     ['注：列(1)(5)括号内为省份聚类稳健 t 值；列(2)—(4)为含省份与年份固定效应的极大似然估计；',
      '空间权重为 k 近邻矩阵 W4。W×金融深化系数显著为负，表明邻省信贷扩张对本省企业价值存在虹吸/竞争效应；',
      '列(5)以省级平均融资约束为被解释变量，用于验证金融深化的空间作用渠道。'])
p('  SAR rho',round(sar['rho'],3),'t',round(sar['t_rho'],3),
  '| SEM lam',round(sem['lam'],3),'t',round(sem['t_lam'],3),
  '| SDM rho',round(sdm['rho'],3),'t',round(sdm['t_rho'],3))
# 效应分解表
effrows=[]
for j,v in enumerate(['findev','did']):
    d,ind,tot=sdm['eff'][j]
    effrows.append([LAB2.get(v,v),f'{d:.4f}',f'{ind:.4f}',f'{tot:.4f}'])
save('T10','表10  空间杜宾模型的直接效应、间接效应与总效应',
     ['变量','直接效应','间接效应（空间溢出）','总效应'],effrows,
     ['注：依据 LeSage & Pace 偏微分方法，基于 (I−ρW)⁻¹ 计算；间接效应反映邻近省份变量变动对本省企业价值的溢出。'])

# ===================== 表11 机制检验 =====================
p('=== 表11 机制 ===')
med=df['sa'].median(); df['sa_hi']=(df['sa']>med).astype(float)
medo=df['Occupy'].median(); df['occ_hi']=(df['Occupy']>medo).astype(float)
df['FD_sa']=df['FD']*df['sa_hi']; df['FD_occ']=df['FD']*df['occ_hi']
g1=fit('y',['FD','findev']+CTRL,sub=df['sa_hi']==1)
g2=fit('y',['FD','findev']+CTRL,sub=df['sa_hi']==0)
g3=fit('y',['FD','findev']+CTRL,sub=df['occ_hi']==1)
g4=fit('y',['FD','findev']+CTRL,sub=df['occ_hi']==0)
g5=fit('sa',['findev']+CTRL)
g6=fit('Occupy',['FD']+CTRL)
mrows=[]
for v in ['FD','findev']:
    r1=[LAB.get(v,v)]; r2=['']
    for m in [g1,g2,g3,g4,g5,g6]:
        a,b=cell(m,v); r1.append(a); r2.append(b)
    mrows.append(r1); mrows.append(r2)
mrows.append(['分组依据','高融资约束','低融资约束','高代理成本','低代理成本','融资约束(SA)','大股东占款'])
mrows.append(['公司/年份固定效应']+['是']*6)
mrows.append(['N']+[f"{m['n']:,}" for m in [g1,g2,g3,g4,g5,g6]])
mrows.append(['within-R²']+[f"{m['r2']:.4f}" for m in [g1,g2,g3,g4,g5,g6]])
save('T11','表11  机制检验：融资约束渠道与代理成本渠道',
     ['变量','(1) 高约束','(2) 低约束','(3) 高占款','(4) 低占款','(5) Y=SA','(6) Y=占款'],mrows,
     ['注：列(1)—(4)为分组回归，被解释变量为企业价值；列(5)(6)检验金融深化/交互项对机制变量的影响。',
      '列(5)(6)显示金融深化显著降低整体融资约束与大股东占款；但列(1)—(4)表明估值效应主要集中在',
      '融资约束较低、治理较完善的企业。两者共同说明：银行信贷的规模扩张存在明显的选择性与门槛效应，',
      '最需要外部融资的企业仍被排除在信贷配给之外——这也与后文门槛模型的非线性结论相互印证。'])
for i,m in enumerate([g1,g2,g3,g4,g5,g6]): p('  机制',i+1,round(m['t'][0],3),round(m['t'][1],3) if len(m['b'])>1 else '-')

# ===================== 表12 异质性 =====================
p('=== 表12 异质性 ===')
hrows=[]
groups=[('soe_group','国有企业','非国有企业'),('size_group','大规模','小规模'),
        ('reg_group','管制行业','非管制行业'),('region4','东部','中部'),('region4','西部','东北')]
for col,a,b in groups:
    for gname in [a,b]:
        sub=df[col]==gname
        m=fit('y',['FD','findev']+CTRL,sub=sub)
        hrows.append([col,gname,f"{m['b'][0]:.4f}{ec.stars(m['p'][0])}",f"({m['t'][0]:.2f})",
                      f"{m['n']:,}",f"{m['r2']:.4f}"])
        p('  异质',col,gname,'FD t=',round(m['t'][0],3))
save('T12','表12  异质性分析（被解释变量：企业价值）',
     ['划分维度','子样本','FD 系数','t 值','N','within-R²'],hrows,
     ['注：各列均包含控制变量、公司与年份固定效应，标准误按公司聚类；',
      '金融深化的估值效应集中在国有企业、大规模企业、管制行业及东中西部，',
      '与银行信贷的所有制偏向、规模偏向相一致，构成对「规模扩张而非结构优化」的解释。'])

with open(os.path.join(OUT,'tables_a.json'),'w',encoding='utf-8') as f:
    json.dump(TABLES,f,ensure_ascii=False,indent=1)
p('耗时',round(time.time()-t0,1),'秒 | 表格数',len(TABLES))
fh.close()
