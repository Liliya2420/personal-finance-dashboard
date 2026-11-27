*=============================================================
* 跨境电商综合试验区政策 对企业漂绿/绿色投资的影响
* (1) 基准回归：多期双重差分 DID + 双向固定效应，估计核心系数 beta
* (2) 平行趋势检验：事件研究法，输出各期系数与 95% CI
* Stata 12 兼容 | 面板 stkcd-year | 标准误按企业聚类
*=============================================================
version 12
set more off
set linesize 255

cd "E:\学委工作\课程收集\大数据金融课程\大数据金融\outputs"

* did_reg_sample.dta 由 Python 合并生成：
*   被解释变量 GI1 / GI2（绿色投资1 / 绿色投资2，漂绿代理指标）
*   核心解释变量 DID（=Treat*Post，按用户口径已生成）
*   事件虚拟变量 pre5..post5（当年减政策生效年，两端分箱，基准期 -1 省略）
use did_reg_sample.dta, clear
xtset stkcd year

* --- 控制变量与事件期列表 ---
local CTRL Size Lev ROA ATO Cashflow Growth TobinQ ListAge Board Indep Top1 SOE Dual FIXED
local EV pre5 pre4 pre3 pre2 current post1 post2 post3 post4 post5
local PERLIST -5 -4 -3 -2 0 1 2 3 4 5

* --- 统一样本：删去相关变量的缺失 ---
foreach v in GI1 GI2 DID `CTRL' {
    quietly drop if missing(`v')
}

di _n "===== 样本概况 ====="
count
summarize GI1 GI2 DID Size Lev ROA

*#############################################################
* 第一部分：基准回归（4 列递进），核心系数 beta = DID 的系数
*   列1 双向FE无控制  列2 双向FE+控制(主模型)  列3 仅年份FE  列4 仅年份FE+控制
*#############################################################
estimates clear

* ---------- GI1 ----------
quietly xtreg GI1 DID i.year, fe vce(cluster stkcd)
est store g1_c1
quietly xtreg GI1 DID `CTRL' i.year, fe vce(cluster stkcd)
est store g1_c2
quietly reg GI1 DID i.year, vce(cluster stkcd)
est store g1_c3
quietly reg GI1 DID `CTRL' i.year, vce(cluster stkcd)
est store g1_c4

* ---------- GI2 ----------
quietly xtreg GI2 DID i.year, fe vce(cluster stkcd)
est store g2_c1
quietly xtreg GI2 DID `CTRL' i.year, fe vce(cluster stkcd)
est store g2_c2
quietly reg GI2 DID i.year, vce(cluster stkcd)
est store g2_c3
quietly reg GI2 DID `CTRL' i.year, vce(cluster stkcd)
est store g2_c4

* --- 输出基准回归结果 CSV（纯 ASCII，便于 Python 读取）---
capture file close res
file open res using "基准回归_核心系数beta.csv", write replace
file write res "depvar,model,term,b,se,t,p,stars,N,r2,fe_firm,fe_year,ctrl" _n

foreach d in 1 2 {
    foreach c in 1 2 3 4 {
        est restore g`d'_c`c'
        local b = _b[DID]
        local se = _se[DID]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local star = cond(`pv'<0.01,"***",cond(`pv'<0.05,"**",cond(`pv'<0.1,"*","")))
        capture local rr = e(r2)
        if _rc local rr = .
        if `c' == 1 | `c' == 2 {
            capture local rw = e(r2_w)
            if !_rc local rr = `rw'
        }
        local ff "YES"
        if `c' == 3 | `c' == 4 local ff "NO"
        local cc "NO"
        if `c' == 2 | `c' == 4 local cc "YES"
        local row = "GI`d'" + ",c`c'" + ",DID," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + "`star'" + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f") + ",`ff',YES,`cc'"
        file write res "`row'" _n
    }
}
file close res

di _n "===== 基准回归：核心系数 beta（DID）====="
foreach d in 1 2 {
    foreach c in 1 2 3 4 {
        est restore g`d'_c`c'
        di "GI`d' col `c' : beta = " %9.6f _b[DID] "  se = " %9.6f _se[DID] "  N = " %9.0f e(N)
    }
}

*#############################################################
* 第二部分：平行趋势检验（事件研究法）
*   基准期 = 政策前 1 年(rel=-1)，该期虚拟变量不放入回归
*   政策前各期系数若不显著异于 0，则平行趋势假设成立
*#############################################################
estimates clear
quietly xtreg GI1 `EV' `CTRL' i.year, fe vce(cluster stkcd)
est store ev1
quietly xtreg GI2 `EV' `CTRL' i.year, fe vce(cluster stkcd)
est store ev2

capture file close ev
file open ev using "平行趋势_事件研究系数.csv", write replace
file write ev "depvar,period,term,b,se,ci_l,ci_h,N" _n

local nw : word count `EV'
local crit = 1.96
foreach d in 1 2 {
    est restore ev`d'
    forvalues j = 1/`nw' {
        local nm : word `j' of `EV'
        local pp : word `j' of `PERLIST'
        capture local bb = _b[`nm']
        if _rc {
            local row = "GI`d'" + ",`pp'" + ",`nm'" + ",.,.,.,.," + string(e(N), "%9.0f")
            file write ev "`row'" _n
        }
        else {
            local ss = _se[`nm']
            local lo = `bb' - `crit' * `ss'
            local hi = `bb' + `crit' * `ss'
            local row = "GI`d'" + ",`pp'" + ",`nm'" + "," + string(`bb', "%9.6f") + "," + string(`ss', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f")
            file write ev "`row'" _n
        }
    }
}
file close ev

di _n "===== 平行趋势：各期系数（含 95% CI）====="
type "平行趋势_事件研究系数.csv"

* --- 基准期检验：政策前各期联合显著？ ---
est restore ev1
capture test pre5 pre4 pre3 pre2
if !_rc di "GI1 pre-trend joint test p = " %9.4f r(p)
est restore ev2
capture test pre5 pre4 pre3 pre2
if !_rc di "GI2 pre-trend joint test p = " %9.4f r(p)

di _n "===== 全部完成：已生成两个 CSV 结果文件 ====="
