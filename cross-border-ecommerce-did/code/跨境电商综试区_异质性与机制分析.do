* ============================================================
* 跨境电商综合试验区政策：异质性检验 + 机制分析
* 被解释变量 GI1(绿色投资1)；核心变量 DID(多期双重差分交叉项)
* 异质性：SOE(国企/民企)、east(东部/中西部) 分组回归 + 交互项检验组间差异
* 机制：政策 DID 对 4 条渠道(Size FIXED Growth Cashflow)
*        与 GI1 三个资本化分项占比(gi_c1 gi_c2 gi_c3)的影响
* 全部双向固定效应(企业+年份)，标准误按企业聚类；Stata 12 兼容
* 数据 did_hetero_mech.dta 由 Python 合并生成(114 格式)
* ============================================================
version 12
set more off
set linesize 255
* ==== 复现时把下一行的路径改成你本机的 outputs 目录（存放 did_hetero_mech.dta）====
cd "E:\学委工作\课程收集\大数据金融课程\大数据金融\outputs"

use did_hetero_mech.dta, clear
xtset stkcd year

local CTRLALL Size Lev ROA ATO Cashflow Growth TobinQ ListAge Board Indep Top1 SOE Dual FIXED
local CTRLS Size Lev ROA ATO Cashflow Growth TobinQ ListAge Board Indep Top1 Dual FIXED

* 交互项：检验组间系数差异是否显著
gen did_soe  = DID*SOE
gen did_east = DID*east

* ###### 0. 主模型复现（与基准回归严格同口径，核对 beta）######
preserve
foreach v in GI1 DID `CTRLALL' {
    quietly drop if missing(`v')
}
quietly xtreg GI1 DID `CTRLALL' i.year, fe vce(cluster stkcd)
di "MAIN beta = " %9.6f _b[DID] "  se = " %9.6f _se[DID] "  N = " %9.0f e(N)
restore

* ###### 1. 异质性检验 ######
capture file close hm
file open hm using "异质性检验结果.csv", write replace
file write hm "type,group,key,b,se,t,p,ci_l,ci_h,N,r2" _n

* --- SOE 分组（国企 / 民企），控制变量去掉 SOE 本身 ---
quietly xtreg GI1 DID `CTRLS' i.year if SOE==1, fe vce(cluster stkcd)
        local b = _b[DID]
        local se = _se[DID]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local lo = `b' - 1.96*`se'
        local hi = `b' + 1.96*`se'
        capture local rr = e(r2_w)
        if _rc local rr = .
        local row = "group" + ",SOE" + ",soe1" + "," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f")
        file write hm "`row'" _n
quietly xtreg GI1 DID `CTRLS' i.year if SOE==0, fe vce(cluster stkcd)
        local b = _b[DID]
        local se = _se[DID]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local lo = `b' - 1.96*`se'
        local hi = `b' + 1.96*`se'
        capture local rr = e(r2_w)
        if _rc local rr = .
        local row = "group" + ",SOE" + ",soe0" + "," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f")
        file write hm "`row'" _n

* --- east 分组（东部 / 中西部）---
quietly xtreg GI1 DID `CTRLALL' i.year if east==1, fe vce(cluster stkcd)
        local b = _b[DID]
        local se = _se[DID]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local lo = `b' - 1.96*`se'
        local hi = `b' + 1.96*`se'
        capture local rr = e(r2_w)
        if _rc local rr = .
        local row = "group" + ",east" + ",east1" + "," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f")
        file write hm "`row'" _n
quietly xtreg GI1 DID `CTRLALL' i.year if east==0, fe vce(cluster stkcd)
        local b = _b[DID]
        local se = _se[DID]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local lo = `b' - 1.96*`se'
        local hi = `b' + 1.96*`se'
        capture local rr = e(r2_w)
        if _rc local rr = .
        local row = "group" + ",east" + ",east0" + "," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f")
        file write hm "`row'" _n

* --- 交互项模型：组间系数差异（含分组变量主效应）---
quietly xtreg GI1 DID did_soe SOE `CTRLS' i.year, fe vce(cluster stkcd)
        local b = _b[did_soe]
        local se = _se[did_soe]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local lo = `b' - 1.96*`se'
        local hi = `b' + 1.96*`se'
        capture local rr = e(r2_w)
        if _rc local rr = .
        local row = "inter" + ",SOE" + ",diff_soe" + "," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f")
        file write hm "`row'" _n
quietly xtreg GI1 DID did_east east `CTRLALL' i.year, fe vce(cluster stkcd)
        local b = _b[did_east]
        local se = _se[did_east]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local lo = `b' - 1.96*`se'
        local hi = `b' + 1.96*`se'
        capture local rr = e(r2_w)
        if _rc local rr = .
        local row = "inter" + ",east" + ",diff_east" + "," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f")
        file write hm "`row'" _n

file close hm
di _n "===== 异质性检验结果 ====="
type "异质性检验结果.csv"

* ###### 2. 机制分析：政策 DID 对各渠道/分项的影响 ######
capture file close me
file open me using "机制分析结果.csv", write replace
file write me "channel,var,key,b,se,t,p,ci_l,ci_h,N,r2" _n

* 渠道 M 作为被解释变量时，控制变量中须去掉 M 本身（否则自己解释自己）
quietly xtreg Size DID Lev ROA ATO Cashflow Growth TobinQ ListAge Board Indep Top1 SOE Dual FIXED i.year, fe vce(cluster stkcd)
        local b = _b[DID]
        local se = _se[DID]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local lo = `b' - 1.96*`se'
        local hi = `b' + 1.96*`se'
        capture local rr = e(r2_w)
        if _rc local rr = .
        local row = "channel" + ",Size" + ",size" + "," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f")
        file write me "`row'" _n
quietly xtreg FIXED DID Size Lev ROA ATO Cashflow Growth TobinQ ListAge Board Indep Top1 SOE Dual i.year, fe vce(cluster stkcd)
        local b = _b[DID]
        local se = _se[DID]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local lo = `b' - 1.96*`se'
        local hi = `b' + 1.96*`se'
        capture local rr = e(r2_w)
        if _rc local rr = .
        local row = "channel" + ",FIXED" + ",fixed" + "," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f")
        file write me "`row'" _n
quietly xtreg Growth DID Size Lev ROA ATO Cashflow TobinQ ListAge Board Indep Top1 SOE Dual FIXED i.year, fe vce(cluster stkcd)
        local b = _b[DID]
        local se = _se[DID]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local lo = `b' - 1.96*`se'
        local hi = `b' + 1.96*`se'
        capture local rr = e(r2_w)
        if _rc local rr = .
        local row = "channel" + ",Growth" + ",growth" + "," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f")
        file write me "`row'" _n
quietly xtreg Cashflow DID Size Lev ROA ATO Growth TobinQ ListAge Board Indep Top1 SOE Dual FIXED i.year, fe vce(cluster stkcd)
        local b = _b[DID]
        local se = _se[DID]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local lo = `b' - 1.96*`se'
        local hi = `b' + 1.96*`se'
        capture local rr = e(r2_w)
        if _rc local rr = .
        local row = "channel" + ",Cashflow" + ",cashflow" + "," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f")
        file write me "`row'" _n

* 绿色投资分项主口径：广延边际（企业当年是否开展该类投资，0/1 线性概率模型）
* 三分项极稀疏(gfix 99.4%、gdev 97.7% 为 0)，用 是否发生 更稳健，系数=概率变化
quietly xtreg d_c1 DID Size Lev ROA ATO Cashflow Growth TobinQ ListAge Board Indep Top1 SOE Dual FIXED i.year, fe vce(cluster stkcd)
        local b = _b[DID]
        local se = _se[DID]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local lo = `b' - 1.96*`se'
        local hi = `b' + 1.96*`se'
        capture local rr = e(r2_w)
        if _rc local rr = .
        local row = "extensive" + ",d_c1" + ",ext_c1" + "," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f")
        file write me "`row'" _n
quietly xtreg d_c2 DID Size Lev ROA ATO Cashflow Growth TobinQ ListAge Board Indep Top1 SOE Dual FIXED i.year, fe vce(cluster stkcd)
        local b = _b[DID]
        local se = _se[DID]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local lo = `b' - 1.96*`se'
        local hi = `b' + 1.96*`se'
        capture local rr = e(r2_w)
        if _rc local rr = .
        local row = "extensive" + ",d_c2" + ",ext_c2" + "," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f")
        file write me "`row'" _n
quietly xtreg d_c3 DID Size Lev ROA ATO Cashflow Growth TobinQ ListAge Board Indep Top1 SOE Dual FIXED i.year, fe vce(cluster stkcd)
        local b = _b[DID]
        local se = _se[DID]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local lo = `b' - 1.96*`se'
        local hi = `b' + 1.96*`se'
        capture local rr = e(r2_w)
        if _rc local rr = .
        local row = "extensive" + ",d_c3" + ",ext_c3" + "," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f")
        file write me "`row'" _n

* 稳健性对照：连续占比形式的三个分项（系数尺度很小、受极端值影响，仅供核对）
quietly xtreg gi_c1 DID Size Lev ROA ATO Cashflow Growth TobinQ ListAge Board Indep Top1 SOE Dual FIXED i.year, fe vce(cluster stkcd)
        local b = _b[DID]
        local se = _se[DID]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local lo = `b' - 1.96*`se'
        local hi = `b' + 1.96*`se'
        capture local rr = e(r2_w)
        if _rc local rr = .
        local row = "component" + ",gi_c1" + ",c1" + "," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f")
        file write me "`row'" _n
quietly xtreg gi_c2 DID Size Lev ROA ATO Cashflow Growth TobinQ ListAge Board Indep Top1 SOE Dual FIXED i.year, fe vce(cluster stkcd)
        local b = _b[DID]
        local se = _se[DID]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local lo = `b' - 1.96*`se'
        local hi = `b' + 1.96*`se'
        capture local rr = e(r2_w)
        if _rc local rr = .
        local row = "component" + ",gi_c2" + ",c2" + "," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f")
        file write me "`row'" _n
quietly xtreg gi_c3 DID Size Lev ROA ATO Cashflow Growth TobinQ ListAge Board Indep Top1 SOE Dual FIXED i.year, fe vce(cluster stkcd)
        local b = _b[DID]
        local se = _se[DID]
        local t = `b' / `se'
        local pv = 2*ttail(e(df_r), abs(`t'))
        local lo = `b' - 1.96*`se'
        local hi = `b' + 1.96*`se'
        capture local rr = e(r2_w)
        if _rc local rr = .
        local row = "component" + ",gi_c3" + ",c3" + "," + string(`b', "%9.6f") + "," + string(`se', "%9.6f") + "," + string(`t', "%9.4f") + "," + string(`pv', "%9.6f") + "," + string(`lo', "%9.6f") + "," + string(`hi', "%9.6f") + "," + string(e(N), "%9.0f") + "," + string(`rr', "%9.6f")
        file write me "`row'" _n

file close me
di _n "===== 机制分析结果 ====="
type "机制分析结果.csv"

* ###### 3. 旁证：不控制 4 渠道时的 beta 与含全部控制时的 beta ######
quietly xtreg GI1 DID i.year, fe vce(cluster stkcd)
di "beta(仅双向FE,无控制) = " %9.6f _b[DID] "  N = " %9.0f e(N)
quietly xtreg GI1 DID `CTRLALL' i.year, fe vce(cluster stkcd)
di "beta(主模型,含全部控制) = " %9.6f _b[DID] "  N = " %9.0f e(N)

di _n "===== 全部完成：已生成 异质性检验结果.csv 与 机制分析结果.csv ====="
