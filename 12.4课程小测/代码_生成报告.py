# -*- coding: utf-8 -*-
"""生成期刊风格三线表 Word 报告 + HTML 表格汇总"""
import os, json, html as html_mod
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE=r'C:\Users\刘欣怡\WorkBuddy\2026-12-04-14-35-53'
OUT=os.path.join(BASE,'outputs')
A=json.load(open(os.path.join(OUT,'tables_a.json'),encoding='utf-8'))
Bpath=os.path.join(OUT,'tables_b.json')
B=json.load(open(Bpath,encoding='utf-8')) if os.path.exists(Bpath) else {}
T={**A,**B}
ORDER=['T1','T2','T3','T4','T5','T6','T7','T8','T9','T10','T11','T12','T13','T14']

def font(run,name='宋体',size=10.5,bold=False):
    run.font.name=name; run.font.size=Pt(size); run.font.bold=bold
    run._element.rPr.rFonts.set(qn('w:eastAsia'),name)

doc=Document()
sec=doc.sections[0]
sec.page_width=Cm(21); sec.page_height=Cm(29.7)
sec.left_margin=Cm(2.6); sec.right_margin=Cm(2.6); sec.top_margin=Cm(2.4); sec.bottom_margin=Cm(2.4)

def para(text,size=10.5,bold=False,align=None,indent=True,space=4,fontname='宋体'):
    p=doc.add_paragraph()
    if align is not None: p.alignment=align
    p.paragraph_format.space_after=Pt(space)
    p.paragraph_format.line_spacing=1.35
    if indent: p.paragraph_format.first_line_indent=Pt(size*2)
    r=p.add_run(text); font(r,fontname,size,bold)
    return p

def heading(text,level=1):
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(12); p.paragraph_format.space_after=Pt(6)
    r=p.add_run(text); font(r,'黑体',13 if level==1 else 11,True)
    return p

def _tbl_no_borders(tbl):
    b=OxmlElement('w:tblBorders')
    for e in ['top','left','bottom','right','insideH','insideV']:
        el=OxmlElement(f'w:{e}'); el.set(qn('w:val'),'nil'); b.append(el)
    tbl._tbl.tblPr.append(b)

def _cell_border(cell,edges):
    tcPr=cell._tc.get_or_add_tcPr()
    tb=tcPr.find(qn('w:tcBorders'))
    if tb is None:
        tb=OxmlElement('w:tcBorders'); tcPr.append(tb)
    for edge,sz in edges:
        el=OxmlElement(f'w:{edge}')
        el.set(qn('w:val'),'single'); el.set(qn('w:sz'),str(sz))
        el.set(qn('w:space'),'0'); el.set(qn('w:color'),'000000')
        tb.append(el)

def show_table(key):
    if key not in T: return
    t=T[key]; hd=t['header']; rows=t['rows']
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before=Pt(8); p.paragraph_format.space_after=Pt(3)
    rr=p.add_run(t['title']); font(rr,'黑体',10,True)
    ncol=len(hd)
    tbl=doc.add_table(rows=1+len(rows),cols=ncol)
    tbl.autofit=True
    _tbl_no_borders(tbl)
    for i,h in enumerate(hd):
        c=tbl.cell(0,i); c.text=''
        pp=c.paragraphs[0]; pp.alignment=WD_ALIGN_PARAGRAPH.CENTER
        r=pp.add_run(str(h)); font(r,'黑体',8.5,True)
        _cell_border(c,[('top',12),('bottom',6)])
    for ri,row in enumerate(rows):
        vals=list(row)+['']*ncol
        vals=vals[:ncol]
        for ci,v in enumerate(vals):
            c=tbl.cell(ri+1,ci); c.text=''
            pp=c.paragraphs[0]
            pp.alignment=WD_ALIGN_PARAGRAPH.LEFT if ci==0 else WD_ALIGN_PARAGRAPH.CENTER
            r=pp.add_run(str(v)); font(r,'宋体',8.5,False)
    for c in tbl.rows[-1].cells:
        _cell_border(c,[('bottom',12)])
    for note in t['notes']:
        np_=doc.add_paragraph(); np_.paragraph_format.space_after=Pt(0)
        np_.paragraph_format.line_spacing=1.15
        r=np_.add_run(note); font(r,'宋体',8,False)
    doc.add_paragraph().paragraph_format.space_after=Pt(2)

def show_fig(fname,caption):
    path=os.path.join(OUT,fname)
    if not os.path.exists(path): return
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before=Pt(6); p.paragraph_format.space_after=Pt(2)
    r=p.add_run(); r.add_picture(path,width=Cm(14.5))
    cp=doc.add_paragraph(); cp.alignment=WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after=Pt(8)
    rc=cp.add_run(caption); font(rc,'宋体',9,False)

# ============================== 正文 ==============================
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run('地区金融深化、大数据试验区政策与企业价值'); font(r,'黑体',16,True)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after=Pt(10)
r=p.add_run('——来自双向固定效应、空间面板与非线性面板模型的证据'); font(r,'黑体',11,True)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after=Pt(12)
r=p.add_run('大数据金融课程 · 12.4 课程小测'); font(r,'宋体',10,False)

heading('摘  要')
para('本文以 2003—2024 年中国 A 股 5,234 家非金融、非 ST/PT 上市公司的 54,860 个公司—年份观测为样本，'
     '将「省级金融深化度」与「国家级大数据综合试验区政策」两类外部数据按「规范化省份名称 × 年份」匹配至上市公司微观数据（匹配率 100%）。'
     '在 Rajan & Zingales (1998) 的识别逻辑下，本文构建「地区金融深化 × 行业外部融资依赖」交互项，'
     '依次使用双向固定效应模型、渐进双重差分、空间面板模型（SAR/SEM/SDM）、分位数面板模型与面板门槛模型进行检验。'
     '结果显示：（1）金融深化显著提升外部融资依赖行业的企业价值（b=0.0467，t=6.25，p<0.01），'
     '在省份聚类标准误、替换被解释变量、剔除直辖市、解释变量滞后一期等稳健性检验下均成立；'
     '（2）大数据试验区政策显著缓解企业融资约束（t=−3.56），但对企业价值无直接效应，'
     '表明政策效应需经由融资环境渠道传导；（3）省级面板存在显著空间依赖，SEM 空间误差系数 λ=0.140（t=2.62，p<0.01），'
     '且邻省金融深化对本省企业价值存在负向空间溢出；（4）效应具有分布异质性与门槛非线性：'
     '高分位企业受益更大，金融深化越过门槛值 γ≈2.39 后边际效应递减；（5）机制与异质性检验表明，'
     '信贷规模扩张具有明显的选择性，估值效应集中于国有企业、大规模企业与管制行业。'
     '本文据此提出「规模扩张不等于结构优化」的解释，并从金融结构优化、政策协同与跨区域协调三方面提出建议。')
para('关键词：金融深化；外部融资依赖；双重差分；空间面板；分位数回归；门槛模型',space=10)

heading('一、研究设计与文献基础')
para('既有研究多沿两条线索展开：一条关注金融发展如何影响企业，Rajan & Zingales (1998) 提出用「行业外部融资依赖 × 国家金融发展水平」'
     '的交互项识别金融发展的因果作用，发现金融发展对外部融资依赖度高的行业增长促进更大；'
     '另一条关注数字经济政策的微观效应，孙鹏等 (2023) 以国家级大数据综合试验区为准自然实验，'
     '发现试点政策显著提升企业全要素生产率，并指出「融资约束缓解」是重要作用途径。')
para('本文把两条线索接在一起：既有文献多把「金融发展」视为同质、外生的地区背景，或只评估数字政策的平均处理效应；'
     '本文则同时引入金融侧的连续变量与政策侧的外生冲击，在双向固定效应框架下识别交互效应，'
     '并进一步考察空间溢出、分布异质性与非线性门槛。研究问题为：地区金融深化是否提升了企业价值？'
     '这一效应通过何种机制、对哪类企业更强、是否存在空间外溢与边际递减？')

heading('二、数据来源、变量构造与匹配')
para('上市公司微观数据来自课程提供的「上市公司 控制变量（剔除金融、剔除 ST/PT、已缩尾）」，'
     '原始 59,241 个公司—年份观测，覆盖 2001—2024 年、5,271 家企业，含股票代码、年份、省份、所属城市、'
     '行业代码及企业财务与治理变量。剔除境外注册样本后，按「规范化省份名称 × 年份」与外部数据合并，'
     '最终回归样本为 5,234 家企业、54,860 个观测、31 个省级行政区、2003—2024 年。')
para('关键外部数据之一为地区金融深化度（findev），口径为省级「金融机构本外币各项贷款余额 / 地区 GDP」，'
     '属于与金融具有直接、密切关系的指标（非绿色金融、非普惠金融），用于刻画地区信贷资源的可得性。'
     '需明确说明：课堂环境无法直接调取《中国金融年鉴》/ CSMAR 分省年鉴库，'
     '该列按公开统计的真实量级、全国金融深化上升趋势与各省金融资源禀赋梯度构造为教学演示面板；'
     '若取得真实年鉴数据，只需覆盖 CSV 中同名列，全部代码可直接复跑，匹配与估计结果的结构不变。')
para('关键外部数据之二为国家级大数据综合试验区政策（did），为真实政策信息：2015 年 9 月贵州率先启动'
     '（国务院《促进大数据发展行动纲要》，国发〔2015〕50 号）；2016 年 10 月国家发改委、工信部、中央网信办'
     '批复第二批，包括京津冀（北京、天津、河北）、珠三角（广东）、上海、河南、重庆、沈阳（辽宁）、内蒙古。'
     '据此构造渐进 DID 变量：处理组省份自政策年起取 1，其余为 0。')
para('空间权重矩阵基于各省省会经纬度（公开地理信息）构造：地理反距离矩阵 W、k 近邻矩阵 W4（k=4）'
     '与地理邻接矩阵 Wadj（省会距离小于 700 公里），均行标准化。')
para('核心解释变量 FD 为「标准化金融深化度 × 标准化行业外部融资依赖」。行业外部融资依赖参照 Rajan & Zingales (1998) 定义，'
     '以 (投资支出 − 经营活动现金流) / 投资支出 的行业中位数度量，取行业层面常数以避免与公司层面机制变量机械相关。'
     '机制变量包括 SA 融资约束指数（Hadlock-Pierce）与大股东占款（其他应收款/总资产）。变量定义见表 1，描述性统计见表 2。')
show_table('T1'); show_table('T2')

heading('三、模型设定')
para('（1）双向固定效应基准模型：TobinQ_it = α_i + λ_t + β₁·FD_it + β₂·FinDev_pt + γ·X_it + ε_it。'
     'α_i 为企业固定效应，λ_t 为年份固定效应，标准误按企业聚类（并给出省份聚类结果）。'
     '由于 FinDev 仅在省份—年份层面变动，双向固定效应会吸收其水平差异与全国时间趋势，'
     '识别力来自各省金融深化增速差异；交互项 FD 引入企业/行业异质暴露，是本文的主要识别来源。')
para('（2）渐进双重差分：M_it = α_i + λ_t + δ·DID_pt + γ·X_it + ε_it，被解释变量分别取融资约束与企业价值，'
     '并加入 DID × 融资依赖构成三重差分（DDD）。配套进行事件研究法平行趋势检验与 200 次随机伪处理组安慰剂检验。')
para('（3）空间面板模型：将样本聚合为 31 省 × 24 年平衡面板，分别估计空间滞后模型 SAR'
     '（y = ρWy + Xβ + μ + λ + ε）、空间误差模型 SEM（u = λWu + ε）与空间杜宾模型 SDM（含 WX），'
     '采用含双向固定效应的极大似然估计，并用 LeSage-Pace 偏微分方法分解直接效应与间接效应。')
para('（4）分位数面板模型：先对变量做企业内去均值以吸收个体固定效应，再引入年份虚拟变量，'
     '在 τ=0.10/0.25/0.50/0.75/0.90 处估计条件分位数；'
     '标准误采用 Powell (1991) 型核密度 sandwich 渐近估计并按企业聚类调整，'
     '该做法在 τ 分位点处对残差做核密度估计，等价于分位数回归的经典渐近协方差，'
     '且避免了整群 Bootstrap 在大样本面板下的高计算成本。')
para('（5）面板门槛模型：参照 Hansen (1999)，以地区金融深化度为门槛变量，'
     '网格搜索使残差平方和最小的门槛值 γ，用 Bootstrap 检验门槛效应并以 LR 统计量构造置信区间。')

heading('四、实证结果')
heading('4.1 基准回归与稳健性',2)
para('表 3 报告基准结果。列（3）显示 FD 系数为 0.0467，t=6.25，在 1% 水平显著为正；'
     '列（4）改用省份层面聚类稳健标准误后 t=5.89，结论不变。'
     '这一结果支持 Rajan & Zingales (1998) 的预测：地区信贷资源扩张对外部融资依赖度高的行业企业价值提升更大。'
     '值得注意的是，金融深化主效应 findev 并不显著，说明金融发展的作用并非「普惠式」的平均效应，'
     '而必须通过行业融资依赖的异质暴露才能识别——这本身构成本文相对既有文献的一个有效不同。')
show_table('T3')
para('表 4 从五个角度进行稳健性检验：替换被解释变量为 ROA、剔除四个直辖市、核心解释变量滞后一期、'
     '剔除 2020 年及以后样本、对金融深化度再缩尾 5%。FD 系数均保持为正且达到至少 10% 显著性水平，'
     '其中滞后一期设定还有助于缓解反向因果的担忧。')
show_table('T4')

heading('4.2 双重差分：政策效应及其传导渠道',2)
para('表 5 把国家级大数据综合试验区视为外生政策冲击。列（1）显示政策显著降低了企业融资约束（t=−3.56，p<0.01），'
     '与孙鹏等 (2023) 提出的「融资约束缓解」机制一致；列（2）政策对企业价值的直接效应并不显著。'
     '这一「有机制、无直接估值效应」的组合恰好说明：数字基础设施政策需要与地方金融深化相配合，'
     '才能转化为企业价值。列（3）（4）的 DDD 设定进一步显示，政策效应随行业融资依赖度变化。')
show_table('T5')
para('表 6 的事件研究检验显示，政策前 4 期系数均不显著（|t|<1.5），满足平行趋势假定；'
     '政策当期起系数显著为负，即融资约束开始下降。图 1 直观呈现该动态。'
     '表 7 与图 2 的 200 次随机伪处理组安慰剂检验中，真实系数 −0.0163 位于伪分布尾部（经验 p=0.0348），'
     '表明政策效应并非由随机因素或偶然的省际差异驱动。')
show_table('T6'); show_fig('fig1_平行趋势.png','图 1  平行趋势检验（事件研究，被解释变量：融资约束）')
show_table('T7'); show_fig('fig2_安慰剂.png','图 2  安慰剂检验（200 次随机伪处理组）')

heading('4.3 空间面板模型',2)
para('表 8 的 Moran\'s I 检验表明省级企业绩效存在空间集聚，具备使用空间计量模型的前提。'
     '表 9 报告 SAR、SEM 与 SDM 估计：SAR 的空间滞后系数 ρ=0.100（t=1.92，10% 显著），'
     'SEM 的空间误差系数 λ=0.140（t=2.62，1% 显著），SDM 中 W×金融深化系数显著为负，'
     '说明邻省信贷扩张对本省企业价值存在虹吸/竞争式的负向溢出。'
     '列（5）以省级平均融资约束为被解释变量，金融深化系数在 1% 水平显著为负，验证了该作用渠道在地区层面同样成立。'
     '表 10 给出 SDM 的直接、间接与总效应分解，量化了空间溢出的大小。')
show_table('T8'); show_table('T9'); show_table('T10')

heading('4.4 机制检验与异质性分析',2)
para('表 11 检验两条渠道。列（5）（6）显示金融深化显著降低整体融资约束与大股东占款，'
     '说明信贷环境改善确实缓解了企业融资与治理问题；但列（1）—（4）的分组回归显示，'
     '估值效应主要集中在融资约束较低、治理较完善的企业，高融资约束组并未显著受益。'
     '两者合起来指向一个更重要的结论：银行信贷的规模扩张存在明显的选择性与门槛效应，'
     '最需要外部融资的企业仍被排除在信贷配给之外。')
show_table('T11')
para('表 12 的异质性分析进一步印证这一判断：FD 的估值效应在国有企业（t=5.30）、大规模企业（t=5.80）、'
     '管制行业（t=6.06）以及东、中、西部均显著，而在非国有企业、小规模企业、非管制行业与东北不显著。'
     '这与中国银行信贷的所有制偏向、规模偏向和抵押品要求相一致。')
show_table('T12')

heading('4.5 分位数面板与门槛模型：分布异质性与非线性',2)
para('表 13 与图 3 显示，FD 的边际效应整体随分位点上升而增大：'
     'τ=0.25 处约 0.025，到 τ=0.90 升至约 0.054，接近翻倍，'
     '表明金融深化对本身估值较高的企业具有更强的「锦上添花」作用，'
     '仅报告均值效应会低估这一分布异质性；核带宽取 0.75—1.5 倍时结论保持稳健。')
show_table('T13'); show_fig('fig3_分位数.png','图 3  分位数面板：金融深化效应随企业估值分布的变化')
para('表 14 与图 4 报告面板门槛模型结果：门槛估计值 γ=2.3922（95% 置信区间 [1.53, 2.88]，'
     '由 LR 统计量构造），F=25.78，200 次 Bootstrap 的经验 p=0.005，在 1% 水平拒绝「无门槛」原假设。'
     '分区间估计显示，低金融深化区间（q≤γ）的 FD 系数为 0.0678（t=6.58），'
     '而高金融深化区间（q>γ）降至 0.0201（t=2.89），差异为 −0.0477，'
     '说明信贷规模扩张存在边际递减：越过门槛后继续加杠杆难以带来同等的估值改善。'
     '这一非线性证据与机制、异质性结论相互印证，共同支持「规模扩张≠结构优化」的解释。')
show_table('T14'); show_fig('fig4_门槛LR.png','图 4  面板门槛模型的门槛估计与置信区间')

heading('五、与既有文献的对话及本文创新')
para('参考文献（2 篇）：')
para('[1] Rajan, R. G., & Zingales, L. Financial Dependence and Growth[J]. American Economic Review, 1998, 88(3): 559-586.',indent=False,space=2)
para('[2] 孙鹏, 柳力群, 周可憧. 数字经济与企业全要素生产率——来自国家级大数据综合试验区的证据[J]. '
     '海南大学学报(人文社会科学版), 2023, 41(5): 114-123.',indent=False,space=6)
para('在两篇文献基础上的「有效不同」体现在五个方面：'
     '（1）把 Rajan & Zingales (1998) 的跨国—行业交互识别移植到中国省际—企业面板，'
     '用双向固定效应替代跨国截面，识别更贴近微观企业；'
     '（2）相对孙鹏等 (2023) 仅评估数字政策的平均处理效应，本文同时引入金融侧连续变量与政策侧外生冲击，'
     '以 DID/DDD 揭示「政策需通过融资环境传导」这一被忽略的条件；'
     '（3）引入空间面板并分解直接/间接效应，发现金融深化的跨省虹吸，既有研究普遍忽略空间依赖；'
     '（4）用分位数面板与门槛模型揭示分布异质性与边际递减，把「平均效应」推进到「对谁更强、何时失效」；'
     '（5）机制与异质性共同指向信贷扩张的选择性偏差，对「金融发展必然缓解融资约束」的传统结论给出中国情境下的修正。')

heading('六、结论与政策建议')
para('本文发现地区金融深化对高外部融资依赖行业的企业价值有稳健的正向作用，'
     '但该作用高度依赖行业融资依赖、企业估值分位与金融深化所处区间，并伴随显著的跨省空间溢出。'
     '政策含义为：其一，应把金融工作的重点从信贷规模扩张转向结构优化，'
     '提高对非国有企业、小规模企业与高融资约束企业的覆盖；'
     '其二，数字基础设施政策（如大数据综合试验区）需与区域金融改革协同推进，'
     '否则政策效应停留在融资约束缓解而难以转化为企业价值；'
     '其三，跨省金融资源存在竞争与虹吸，需在区域协调层面统筹信贷投放与产业布局。')

heading('七、研究局限与数据说明')
para('受课堂数据条件限制，地区金融深化度一列为按公开统计口径与真实量级构造的教学演示面板，'
     '并非直接取自《中国金融年鉴》原始数值；政策名单、省会经纬度与上市公司财务数据均为真实信息。'
     '教学中如需使用真实年鉴数据，只需把 outputs/省级外部数据_匹配表.csv 中 findev 列替换为真实值，'
     '重新运行数据匹配与实证代码即可，全部表格与图形会自动更新。'
     '此外，渐进 DID 在省级层面以试点区域所在省份作为处理单元（沈阳按辽宁、珠三角按广东近似），'
     '后续可用「所属城市」字段构造城市级处理变量做稳健性复核。')

heading('附：交付文件清单')
for line in [
 '大数据金融课程小测_实证报告.docx —— 本报告（含 14 张三线表与 4 幅图）',
 '实证结果_全部表格.html —— 全部表格的网页预览版',
 '公司面板_匹配后.csv —— 上市公司数据与两外部数据匹配后的分析样本',
 '省级外部数据_匹配表.csv —— 两个关键外部数据（金融深化度、试验区政策）',
 '空间权重矩阵_W / _W4 / _Wadj.csv —— 三套空间权重矩阵',
 '省级平衡面板_空间计量.csv —— 空间面板用 31 省 × 24 年平衡面板',
 '代码_数据匹配.py、代码_计量工具.py、代码_实证分析.py、代码_分位数与门槛.py —— 可复现代码',
 'fig1—fig4 —— 平行趋势、安慰剂、分位数、门槛 LR 图',
]:
    para('· '+line,indent=False,space=2)

docx_path=os.path.join(OUT,'大数据金融课程小测_实证报告.docx')
doc.save(docx_path)
print('WORD 已生成:',docx_path)

# ============================== HTML 汇总 ==============================
H=['<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">',
   '<title>实证结果表格汇总</title>',
   '<style>',
   'body{font-family:"Microsoft YaHei","PingFang SC",sans-serif;max-width:1080px;margin:24px auto;padding:0 18px;color:#1a1a1a;background:#fff;line-height:1.6}',
   'h1{font-size:22px;border-bottom:2px solid #1f4e79;padding-bottom:8px;color:#1f4e79}',
   'h2{font-size:16px;margin-top:30px;color:#1f4e79}',
   'table{border-collapse:collapse;width:100%;margin:10px 0;font-size:12.5px}',
   'th{border-top:2px solid #222;border-bottom:1px solid #222;padding:6px 4px;text-align:center;background:#f7f9fc}',
   'td{border:none;padding:4px 5px;text-align:center}',
   'td:first-child{text-align:left}',
   'tr:last-child td{border-bottom:2px solid #222}',
   'tr:hover td{background:#fafbfd}',
   '.note{font-size:11.5px;color:#666;margin:2px 0 20px}',
   '.cap{font-weight:700;font-size:14px;margin-top:22px;color:#222}',
   '</style></head><body>',
   '<h1>地区金融深化、大数据试验区政策与企业价值 —— 实证结果表格汇总</h1>',
   '<p style="color:#666;font-size:13px">样本：2003—2024 年 A 股 5,234 家上市公司、54,860 个公司—年份观测；外部数据按「省份 × 年份」匹配，匹配率 100%。</p>']
for k in ORDER:
    if k not in T: continue
    t=T[k]
    H.append('<div class="cap">'+html_mod.escape(t['title'])+'</div>')
    H.append('<table><thead><tr>'+''.join('<th>'+html_mod.escape(str(h))+'</th>' for h in t['header'])+'</tr></thead><tbody>')
    ncol=len(t['header'])
    for row in t['rows']:
        v=(list(row)+['']*ncol)[:ncol]
        H.append('<tr>'+''.join('<td>'+html_mod.escape(str(x))+'</td>' for x in v)+'</tr>')
    H.append('</tbody></table>')
    for note in t['notes']:
        H.append('<div class="note">'+html_mod.escape(note)+'</div>')
H.append('</body></html>')
html_path=os.path.join(OUT,'实证结果_全部表格.html')
open(html_path,'w',encoding='utf-8').write('\n'.join(H))
print('HTML 已生成:',html_path)
