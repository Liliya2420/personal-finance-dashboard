*=============================================================
* 双向固定效应回归：股权集中度(Top1)对企业绩效(ROA)的影响
* Stata 12 兼容 | 面板：stkcd-year | 标准误按企业聚类
*=============================================================
version 12
set more off

cd "D:\Projects\personal-finance-dashboard\stata-two-way-fixed-effects\results"

* panel_data.dta 由原始 dta 转换而来（原始文件是 Stata 13+ 格式，Stata 12 读不了）
use "E:\学委工作\大数据金融课程\大数据金融\outputs\panel_data.dta", clear

* --- 数据处理 ---
drop if missing(stkcd, year, ROA, Top1, Size, Lev, ListAge)
duplicates drop stkcd year, force
xtset stkcd year

di "===== 样本量与年份范围 ====="
count
summarize ROA Top1 Size Lev ListAge

* --- 四列回归设计（对照论文表格） ---
* (1) 仅年份固定效应，无控制变量
* (2) 年份固定效应 + 控制变量
* (3) 双向固定效应，无控制变量
* (4) 双向固定效应 + 控制变量

estimates clear

quietly reg ROA Top1 i.year, vce(cluster stkcd)
est store c1

quietly reg ROA Top1 Size Lev ListAge i.year, vce(cluster stkcd)
est store c2

* 双向：xtreg fe 吸收企业固定效应，i.year 加入年份固定效应
quietly xtreg ROA Top1 i.year, fe vce(cluster stkcd)
est store c3

quietly xtreg ROA Top1 Size Lev ListAge i.year, fe vce(cluster stkcd)
est store c4

* --- 手动输出结果到 CSV ---
capture file close res
file open res using reg_results.csv, write replace
file write res "row,c1,c2,c3,c4" _n

foreach v in Top1 Size Lev ListAge _cons {
    local row "`v'"
    foreach e in c1 c2 c3 c4 {
        est restore `e'
        capture local bchk = _b[`v']
        if _rc {
            local row = "`row'" + ",--,(--)"
        }
        else {
            local se = _se[`v']
            local t = _b[`v']/`se'
            local p = 2*ttail(e(df_r), abs(`t'))
            local s ""
            if `p' < 0.01 {
                local s "***"
            }
            else if `p' < 0.05 {
                local s "**"
            }
            else if `p' < 0.1 {
                local s "*"
            }
            local row = "`row'" + "," + string(_b[`v'], "%9.4f") + "`s'" + ",(" + string(`se', "%9.4f") + ")"
        }
    }
    file write res "`row'" _n
}

* 样本量、R2、固定效应行
foreach e in c1 c2 c3 c4 {
    est restore `e'
    local n`e' = e(N)
    local r2`e' = e(r2)
    if "`e'"=="c3" | "`e'"=="c4" {
        local r2`e' = e(r2_w)
    }
}
file write res "N,`nc1',`nc2',`nc3',`nc4'" _n
file write res "R2,`r2c1',`r2c2',`r2c3',`r2c4'" _n
file write res "YearFE,是,是,是,是" _n
file write res "FirmFE,否,否,是,是" _n
file close res

di "===== 完成，结果如下 ====="
type reg_results.csv

di "===== 列(4) 双向固定效应完整回归结果 ====="
est restore c4
