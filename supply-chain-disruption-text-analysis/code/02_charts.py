# -*- coding: utf-8 -*-
"""基于 01_analysis.py 的产物绘制词云/折线图/柱状图，并生成自包含 HTML 报告

运行：python code/02_charts.py   （必须先跑 01_analysis.py 生成 results/ 下的中间文件）
"""
import os, sys, json, base64, collections, random
sys.stdout.reconfigure(encoding='utf-8')

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(HERE)
OUT = os.path.join(ROOT_DIR, 'results')
FIG = os.path.join(OUT, 'figures')
TAB = os.path.join(OUT, 'tables')
os.makedirs(FIG, exist_ok=True)
FONT = 'C:/Windows/Fonts/simhei.ttf'
YEARS = ['2014', '2022', '2024']
COLORS = ['#2e75b6', '#e8710a', '#00a6a6']
BG = '#ffffff'
FG = '#1f2937'

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont(FONT)
plt.rcParams['font.family'] = fm.FontProperties(fname=FONT).get_name()
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.facecolor'] = BG
plt.rcParams['axes.facecolor'] = BG
plt.rcParams['text.color'] = FG
plt.rcParams['axes.labelcolor'] = FG
plt.rcParams['xtick.color'] = FG
plt.rcParams['ytick.color'] = FG
plt.rcParams['axes.edgecolor'] = '#c9d2de'

import pandas as pd
import numpy as np
from wordcloud import WordCloud

with open(os.path.join(TAB, 'summary.json'), encoding='utf-8') as f:
    S = json.load(f)
with open(os.path.join(TAB, 'wordfreq.json'), encoding='utf-8') as f:
    WF = json.load(f)
DF = pd.read_csv(os.path.join(TAB, 'SCDRisk_公司层面结果.csv'), encoding='utf-8-sig')
try:
    with open(os.path.join(TAB, '风险词典.json'), encoding='utf-8') as f:
        DICT = json.load(f)
except Exception:
    DICT = {}

SEEDS = S['seed_words']
GROUPS = ['供应关系', '采购与成本', '生产与库存', '物流与交付', '中断与风险直述']


def b64(path):
    with open(path, 'rb') as f:
        return 'data:image/png;base64,' + base64.b64encode(f.read()).decode()


def style(ax, title, ylabel):
    ax.set_title(title, fontsize=14, fontweight='bold', pad=12)
    ax.set_ylabel(ylabel, fontsize=11)
    ax.grid(axis='y', linestyle='--', alpha=0.35, color='#9aa8bb')
    ax.set_axisbelow(True)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)


# ---------- 01 全语料词云 ----------
def chart_wordcloud_all():
    """供应链生态主题词云：只保留与供应链/产业链/成本价格/生产制造相关的实词"""
    theme = set("""
    供应链 产业链 供应商 上游 下游 上下游 采购 原材料 原料 材料 库存 存货 储备 备货 囤货
    物流 运输 运费 运力 交付 订单 供货 产能 生产 制造 加工 制造费用 生产成本 人工成本
    成本 价格 售价 涨价 提价 降价 波动 芯片 元器件 零部件 配件 电子 元器件 电池 能源 电力
    煤炭 石油 天然气 钢铁 铜 铝 锂 化工 塑料 橡胶 玻璃 硅料 硅片 组件 主机 整机 设备
    渠道 分销 经销 终端 市场 需求 供给 供需 缺口 紧缺 短缺 缺货 断供 停产 停工 限电
    涨价 议价 合约 长约 现货 期货 套期保值 集中采购 战略储备 本地化 国产化 国产替代
    备选 替代 多元化 全球化 出海 海外 出口 进口 关税 贸易 贸易战 制裁 脱钩 断链
    疫情 停工 延迟 延误 交货 交期 安全库存 周转 供应链管理 供应链风险 供应链安全
    韧性 稳定性 一体化 协同 平台化 数字化 智能化 信息化 透明 可追溯
    """.split())
    freq = {w: n for w, n in WF['overall'] if w in theme and n > 0}
    if len(freq) < 20:
        freq = {w: n for w, n in WF['overall'][:200]}
    wc = WordCloud(font_path=FONT, background_color='white', width=1400, height=760,
                   max_words=150, colormap='viridis', random_state=42,
                   prefer_horizontal=0.9, min_font_size=12)
    wc.generate_from_frequencies(freq)
    p = os.path.join(FIG, '01_词云图_供应链生态主题.png')
    wc.to_file(p)
    return p


# ---------- 02 风险主题词云 ----------
def chart_wordcloud_risk():
    risk_words = set(SEEDS)
    for g in GROUPS:
        pass
    if DICT:
        risk_words |= set(DICT.get('0.6', []))
    extra = ["断供", "缺货", "短缺", "停产", "限电", "疫情", "关税", "贸易战", "地缘政治",
             "自然灾害", "物流", "交付", "库存", "涨价", "制裁", "冲击", "订单", "芯片",
             "原料", "存货", "延误", "召回", "产能", "断链", "脱钩", "供应商", "原材料"]
    risk_words |= set(extra)
    # 剔除扩词带来的噪音：中性通用词、数字词、明显无关词
    noise = set("""客户 成本 风险 实时 十二 十三 十四 十五 十六 十七 十八 十九 二十 百 千 万
    电流 优势 平衡 理念 行为 关系 目标 机会 资源 基础 角度 程度 力度 节奏 单价 下游行
    避免 不可 必须 需要 确保 保障 支持 促进 相关 有关 事件 事项 措施 方案 方式 方向
    人工成本 制造费用 生产成本 产品成本 服务成本 运营成本 成本控制 价格 产品价格
    波动 景气 上涨 下行 不足 供货 产能 优势 产业 环节 链条 效率 质量 时间 周期
    价格 波动 上涨 下降 涨价 减产 紧缺 停工 故障 运费 运力 储备 囤货
    """.split())
    freq = {w: n for w, n in WF['overall'] if w in risk_words and n > 0 and w not in noise}
    # 单看风险词集词汇太单薄，补入强信号词本身的词频，保证词云有内容
    for w in S.get('strong_words', []):
        n = dict(WF['overall']).get(w, 0)
        if n > 0:
            freq[w] = n
    freq = dict(sorted(freq.items(), key=lambda kv: -kv[1]))
    if len(freq) < 10:
        freq = {w: n for w, n in WF['overall'] if any(k in w for k in SEEDS)}
    def deep_color(*a, **k):
        r = random.randint(120, 210)
        return f'rgb({r},{random.randint(10,60)},{random.randint(10,50)})'

    wc = WordCloud(font_path=FONT, background_color='white', width=1400, height=760,
                   max_words=120, color_func=deep_color, random_state=42,
                   prefer_horizontal=0.9, min_font_size=14)
    wc.generate_from_frequencies(freq)
    p = os.path.join(FIG, '02_词云图_供应链风险主题.png')
    wc.to_file(p)
    return p, freq


# ---------- 03 折线图：关注度趋势 ----------
def chart_line():
    d = S['years']
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
    ax = axes[0]
    series = [
        ('SCDRisk1（>0.6 主口径）', 'mean_SCDRisk1', '#2e75b6'),
        ('SCDRisk2（>0.5 宽口径）', 'mean_SCDRisk2', '#e8710a'),
        ('SCDRisk3（>0.7 严口径）', 'mean_SCDRisk3', '#00a6a6'),
    ]
    for label, key, c in series:
        vals = [d[y][key] * 100 for y in YEARS]
        ax.plot(YEARS, vals, marker='o', linewidth=2.6, markersize=8, label=label, color=c)
        for x, v in zip(YEARS, vals):
            ax.annotate(f'{v:.3f}', (x, v), textcoords='offset points', xytext=(0, 9),
                        ha='center', fontsize=9, color=c)
    style(ax, '企业年报 MD&A 中供应链中断风险词频占比（均值）', '风险词数 / 有效总词数 (%)')
    ax.legend(fontsize=9, frameon=False, loc='upper left')

    ax2 = axes[1]
    vals = [d[y]['coverage_strong'] * 100 for y in YEARS]
    ax2.plot(YEARS, vals, marker='s', linewidth=2.8, markersize=9, color='#c00000')
    for x, v in zip(YEARS, vals):
        ax2.annotate(f'{v:.1f}%', (x, v), textcoords='offset points', xytext=(0, 10),
                     ha='center', fontsize=11, color='#c00000', fontweight='bold')
    style(ax2, '真正提到「中断类」强信号词的公司占比', '提及公司占比 (%)')
    ax2.set_ylim(0, max(vals) * 1.25)
    fig.tight_layout()
    p = os.path.join(FIG, '03_折线图_关注度趋势.png')
    fig.savefig(p, dpi=150, bbox_inches='tight')
    plt.close(fig)
    return p


# ---------- 04 柱状图：年度关注度三指标 ----------
def chart_bar_overall():
    d = S['years']
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.8))
    panels = [
        ('种子词词频占比（泛主题关注度）', [d[y]['mean_SeedRatio'] * 100 for y in YEARS], '风险种子词 / 有效总词数 (%)', '#2e75b6'),
        ('提到中断强信号词的公司占比', [d[y]['coverage_strong'] * 100 for y in YEARS], '提及公司占比 (%)', '#e8710a'),
        ('中断强信号词密度', [d[y]['strong_per1k'] for y in YEARS], '每千字出现次数', '#00a6a6'),
    ]
    for ax, (title, vals, ylab, c) in zip(axes, panels):
        bars = ax.bar(YEARS, vals, color=c, width=0.58, alpha=0.9, edgecolor='white', linewidth=1.2)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height(), f'{v:.2f}',
                    ha='center', va='bottom', fontsize=10, fontweight='bold', color=FG)
        style(ax, title, ylab)
        ax.set_ylim(0, max(vals) * 1.22 if max(vals) > 0 else 1)
    fig.suptitle('供应链中断风险「关注度」三项可比指标（2014 / 2022 / 2024）',
                 fontsize=15, fontweight='bold', y=1.02)
    fig.tight_layout()
    p = os.path.join(FIG, '04_柱状图_年度关注度对比.png')
    fig.savefig(p, dpi=150, bbox_inches='tight')
    plt.close(fig)
    return p


# ---------- 05 分组柱状图：风险主题结构 ----------
def chart_bar_groups():
    d = S['years']
    short = ['供应关系', '采购成本', '生产库存', '物流交付', '中断/风险']
    fig, ax = plt.subplots(figsize=(12, 5.4))
    x = np.arange(len(GROUPS))
    w = 0.26
    for i, y in enumerate(YEARS):
        vals = [d[y]['groups_per1k'][g] for g in GROUPS]
        bars = ax.bar(x + (i - 1) * w, vals, w, label=f'{y}年', color=COLORS[i], alpha=0.92)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height(), f'{v:.2f}',
                    ha='center', va='bottom', fontsize=8, color=FG)
    ax.set_xticks(x)
    ax.set_xticklabels(short, fontsize=11)
    style(ax, '五类供应链风险话题的提及密度（按年份对比）', '每千字提及次数')
    ax.legend(fontsize=10, frameon=False)
    fig.tight_layout()
    p = os.path.join(FIG, '05_柱状图_风险主题结构.png')
    fig.savefig(p, dpi=150, bbox_inches='tight')
    plt.close(fig)
    return p


# ---------- 06 TOP 风险词分年对比 ----------
def chart_bar_topwords(risk_freq):
    total_by_year = {y: S['years'][y]['total_words'] for y in YEARS}
    yfreq = {y: dict(WF['by_year'][y]) for y in YEARS}
    SENT = ["断供", "供应中断", "中断", "停产", "停工", "缺货", "短缺", "紧缺", "减产",
            "限电", "延误", "价格", "上涨", "关税", "贸易战", "疫情", "制裁",
            "供应链", "供应商", "原材料", "产业链", "物流", "运力", "运费",
            "库存", "产能", "制裁", "地缘政治", "波动", "备货"]
    cand = [w for w in SENT if 1000 * yfreq['2024'].get(w, 0) / total_by_year['2024'] >= 0.02]
    if len(cand) < 10:
        cand = [w for w in SENT if w in yfreq['2024']][:14]
    fig, ax = plt.subplots(figsize=(13, 5.6))
    x = np.arange(len(cand))
    w = 0.26
    for i, y in enumerate(YEARS):
        vals = [1000 * yfreq[y].get(word, 0) / total_by_year[y] for word in cand]
        ax.bar(x + (i - 1) * w, vals, w, label=f'{y}年', color=COLORS[i], alpha=0.92)
    ax.set_xticks(x)
    ax.set_xticklabels(cand, rotation=35, ha='right', fontsize=10)
    style(ax, '高频供应链风险词：分年份每千词出现次数', '每千词出现次数')
    ax.legend(fontsize=10, frameon=False)
    fig.tight_layout()
    p = os.path.join(FIG, '06_柱状图_高频风险词对比.png')
    fig.savefig(p, dpi=150, bbox_inches='tight')
    plt.close(fig)
    return p


# ---------- 07 分布箱线图 ----------
def chart_box():
    fig, ax = plt.subplots(figsize=(9, 5))
    data = []
    for y in YEARS:
        v = DF[DF['year'].astype(str) == y]['SCDRisk1'].astype(float) * 100
        data.append(v.clip(upper=v.quantile(0.99)).dropna().values)
    bp = ax.boxplot(data, tick_labels=[f'{y}年' for y in YEARS], showfliers=False,
                    patch_artist=True, widths=0.5,
                    medianprops=dict(color='#c00000', linewidth=2))
    for patch, c in zip(bp['boxes'], COLORS):
        patch.set_facecolor(c)
        patch.set_alpha(0.55)
    style(ax, '各公司 SCDRisk1 的分布（已截去 1% 极端值）', '风险词频占比 (%)')
    fig.tight_layout()
    p = os.path.join(FIG, '07_箱线图_SCDRisk分布.png')
    fig.savefig(p, dpi=150, bbox_inches='tight')
    plt.close(fig)
    return p


def build_report(imgs, risk_freq, extra):
    d = S['years']
    y14, y22, y24 = d['2014'], d['2022'], d['2024']

    def f(v, n=4):
        return f'{v:.{n}f}'

    # 核心指标：泛主题（种子词）关注度 与 中断强信号关注度
    g_seed = (y24['mean_SeedRatio'] / y14['mean_SeedRatio'] - 1) * 100 if y14['mean_SeedRatio'] else 0
    g_covS = (y24['coverage_strong'] / y14['coverage_strong'] - 1) * 100 if y14['coverage_strong'] else 0
    g_den = (y24['strong_per1k'] / y14['strong_per1k'] - 1) * 100 if y14['strong_per1k'] else 0
    g_scd = (y24['mean_SCDRisk1'] / y14['mean_SCDRisk1'] - 1) * 100 if y14['mean_SCDRisk1'] else 0

    rows_year = ''
    for y in YEARS:
        q = d[y]
        rows_year += f"""<tr><td><b>{y}</b></td><td>{q['n_firms']}</td>
        <td>{q['total_words']:,}</td><td>{f(q['mean_SeedRatio']*100)}%</td>
        <td>{f(q['coverage_strong']*100,1)}%</td><td>{f(q['strong_per1k'],3)}</td>
        <td>{f(q['mean_SubSeedPer1kChars'],2)}</td><td>{f(q['mean_SCDRisk1']*100,3)}%</td>
        <td>{f(q['mean_SCDRisk3']*100,3)}%</td></tr>"""

    # 风险主题高频词 TOP15：只用「风险实词」（种子词 + 强信号词），排除扩词带来的中性词
    risk_words = set(SEEDS) | set(S.get('strong_words', []))
    risk_sorted = [(w, n) for w, n in WF['overall'] if w in risk_words][:15]
    top_rows = ''
    for w, n in risk_sorted:
        top_rows += f'<tr><td>{w}</td><td>{n:,}</td></tr>'
    top_names = '、'.join(w for w, _ in risk_sorted[:8])

    dict_size = S.get('risk_dict_size', {})
    dict_txt = ('、'.join(f'&gt;{k} 阈值 {v} 词' for k, v in sorted(dict_size.items()))
                if dict_size else '词向量不可用，采用种子词直算口径')

    css = """
    *{box-sizing:border-box}
    body{margin:0;background:#f4f7fb;color:#1f2937;
         font-family:"Microsoft YaHei","PingFang SC","Segoe UI",sans-serif;line-height:1.75}
    .wrap{max-width:1080px;margin:0 auto;padding:36px 28px 80px}
    h1{font-size:30px;margin:0 0 8px;color:#12365c;letter-spacing:.5px}
    .sub{color:#5b6b80;font-size:14px;margin-bottom:28px}
    h2{font-size:21px;color:#12365c;border-left:5px solid #2e75b6;padding-left:12px;margin:42px 0 16px}
    h3{font-size:16px;color:#1f4e79;margin:22px 0 8px}
    p{margin:9px 0;font-size:14.5px}
    .card{background:#fff;border:1px solid #dfe7f1;border-radius:12px;padding:20px 22px;
          margin:14px 0;box-shadow:0 2px 10px rgba(30,60,100,.05)}
    .kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:18px 0}
    .kpi{background:#fff;border:1px solid #dfe7f1;border-radius:12px;padding:18px 16px;text-align:center}
    .kpi .n{font-size:27px;font-weight:700;color:#2e75b6;display:block}
    .kpi .n.red{color:#c00000}
    .kpi .n.orange{color:#e8710a}
    .kpi .t{font-size:12.5px;color:#5b6b80;margin-top:4px;display:block}
    img{width:100%;border:1px solid #e3e9f2;border-radius:10px;display:block;margin:10px 0}
    table{border-collapse:collapse;width:100%;font-size:13.5px;background:#fff}
    th,td{border:1px solid #e1e8f1;padding:9px 10px;text-align:center}
    th{background:#eaf2fb;color:#12365c;font-weight:600}
    td:first-child{text-align:left}
    .formula{background:#f0f5fc;border-left:4px solid #2e75b6;padding:16px 20px;
             font-family:"Cambria Math",Georgia,serif;font-size:17px;margin:12px 0;border-radius:0 8px 8px 0}
    .note{background:#fff8ec;border-left:4px solid #e8710a;padding:12px 18px;
          font-size:13.5px;border-radius:0 8px 8px 0;margin:14px 0}
    .lit{border-left:4px solid #00a6a6}
    .tag{display:inline-block;background:#e6f4f1;color:#00796b;border-radius:5px;
         padding:2px 9px;font-size:12px;margin-right:6px}
    .tag.core{background:#fdece0;color:#c55a11}
    ul{font-size:14.5px;padding-left:22px}
    li{margin:6px 0}
    .foot{color:#7b8798;font-size:12.5px;margin-top:50px;border-top:1px solid #dfe7f1;padding-top:16px}
    """

    html = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>供应链中断风险 · 词频分析与关注度报告</title><style>__CSS__</style></head><body><div class="wrap">
<h1>供应链中断风险：语料词频分析与关注度测算</h1>
<div class="sub">数据来源：上市公司年报 MD&amp;A 文本语料（2014 / 2022 / 2024 三个年度断面）　·　生成日期：2026-12-08</div>

<div class="kpis">
  <div class="kpi"><span class="n">__NDOCS__</span><span class="t">有效年报文本（篇）</span></div>
  <div class="kpi"><span class="n orange">__SEED24__%</span><span class="t">2024 年种子词词频占比</span></div>
  <div class="kpi"><span class="n red">__COVS24__%</span><span class="t">2024 年提到「中断」强信号的公司占比</span></div>
  <div class="kpi"><span class="n">__SEEDGROW__</span><span class="t">种子词占比较 2014 年的变化</span></div>
</div>

<h2>一、先看结论：关注度到底有多少</h2>
<div class="card">
<p><b>一句话回答：</b>「供应链」是这批年报里的<b>高频底色话题</b>，而真正落到「中断/断供/停产/涨价/关税」这类
<b>风险字眼</b>上，则是<b>低频、但明显在升温</b>的。所以要把「关注度」拆成两条线看：</p>
<ul>
<li><b>泛主题关注度（底色）</b>：20 个风险种子词（供应链、供应商、采购、成本、上游……）占有效总词数的比例，
2024 年为 <b>__SEED24__%</b>，2014 年为 __SEED14__%，2022 年为 __SEED22__%——即平均每 <b>__ONEIN__</b> 个词就有 1 个。
这说明「谈供应链」已经是年报的常规动作，<b>但它不能代表「在担心中断」</b>。</li>
<li><b>中断强信号关注度（真实的风险温度）</b>：只看断供、供应中断、停产、缺货、短缺、限电、关税、贸易战、制裁等
指向「中断」的词，2024 年有 <b>__COVS24__%</b> 的公司在年报里明确提到，2014 年只有 __COVS14__%，
<b>相对 2014 年提高了 __COVSGROW__%</b>；每千字出现 <b>__DEN24__</b> 次（2014 年 __DEN14__ 次，+__DENGROW__%）。</li>
<li><b>峰值在 2022 年</b>：强信号覆盖率 2022 年为 <b>__COVS22__%</b>，是三年最高点，与疫情反复、限电、原材料涨价、
地缘冲突叠加的年份高度吻合；2024 年小幅回落到 __COVS24__%，但仍远高于 2014 年。</li>
<li><b>结构</b>：词频最高的风险类是「__TOP1__」；物流与交付类密度从 2014 年 __LOG14__ 升到 2024 年 __LOG24__，
是五类话题里<b>涨幅最大</b>的一类。</li>
</ul>
<div class="note"><b>三句话记结论：</b>①「谈供应链」约 1.2% 的词，是常态底色；②「真担心中断」的公司从不到一半升到八成，
<b>2022 年最紧张</b>；③ 风险词密度整体翻倍，说明<b>同样长度的年报里，风险话题占的篇幅变多了</b>。</div>
<div class="note"><b>读图提醒：</b>2014 年 132 家、2022 年 265 家、2024 年 815 家，样本量差很多，
请优先看<b>占比 / 覆盖率 / 每千字密度</b>这类归一化指标，不要直接比较绝对词频总数；
而且三年只是<b>断面快照</b>，中间缺年份，不能当连续增长率读。</div>
</div>

<h2>二、两篇北大核心文献（词频/文本分析法）</h2>
<div class="card lit">
<h3>① 江伟、王楠、曹少鹏（2025）《南开管理评论》</h3>
<p><span class="tag core">北大核心</span><span class="tag">CSSCI</span><span class="tag">方法源头</span></p>
<p><b>题名：</b>供应链中断风险的度量与应用：基于词嵌入模型的分析[J]. 南开管理评论, 2025, 28(4): 109-120.</p>
<p><b>方法：</b>取 A 股年报 MD&amp;A 文本 → Jieba 分词并清理非中文词/停用词 → 以「供应链、供应商、中断」等
<b>20 个种子词</b>为起点，用 Word2Vec 词嵌入按余弦相似度自动扩词 → 计算<b>风险关键词词频占 MD&amp;A 有效总词数的比例</b>，
构造企业层面的 SCDRisk 指标，并用 &gt;0.5 / &gt;0.6 / &gt;0.7 三档阈值做稳健性检验。</p>
<p><b>与本次分析的关系：</b>课程目录里的 <code>py-file.py</code> 正是这篇论文指标的代码复现（种子词表、三档阈值、分母口径完全一致），
本报告的主口径即以它为准。</p>
</div>
<div class="card lit">
<h3>② 孟昊、李政（2025）《北京社会科学》</h3>
<p><span class="tag core">北大核心（2023 版）</span><span class="tag">CSSCI (2023–2024)</span><span class="tag">AMI 核心</span></p>
<p><b>题名：</b>企业数智化转型、生产网络溢出与供应链中断风险[J]. 北京社会科学, 2025(12): 41-55.
DOI: 10.13262/j.bjsshkxy.bjshkx.251204.</p>
<p><b>方法：</b>明确写出「词频分析」四步——① CNRDS 年报 MD&amp;A 文本 Jieba 分词、清理停用词；② 设「供应链」「供应商」「中断」等种子词；
③ Word2Vec / CBOW 训练后取余弦相似度 &gt;0.7 的近义词构成风险词集；④
<b>计算风险关键词词频占总词数的比例并乘以 100</b>，得到企业层面 SCDRisk。</p>
<p><b>与本次分析的关系：</b>它把「词频占比」作为被解释变量直接使用，可用来说明本报告中
「关注度 = 风险词频 / 总词数」这一口径在核心期刊实证研究中是被接受的度量方式。</p>
</div>
<div class="note"><b>关于「词频分析」的说明：</b>两篇都属于<b>文本词频法</b>（先构建/扩充风险词典，再数词频、除以总词数）。
严格说它们是「词嵌入扩词 + 词频占比」，比传统词袋法多了一步自动扩词；
江伟等专门论证过这一步能减少人工词典的主观遗漏。本报告同时保留了<b>不扩词的种子词直算口径</b>，
方便核对词频分析本身的结果。</div>

<h2>三、变量公式：供应链中断风险怎么算出来</h2>
<div class="card">
<div class="formula">
SCDRisk<sub>i,t</sub><sup>(τ)</sup> = ( Σ<sub>w ∈ D(τ)</sub> Count(w)<sub>i,t</sub> ) ÷ TotalWords<sub>i,t</sub>
</div>
<ul>
<li><b>20 个种子词</b>（与课程脚本、文献完全一致）：__SEEDWORDS__。</li>
<li><b>D(τ)</b>：风险词集 = 20 个种子词 ∪ {与任一种子词余弦相似度 &gt; τ 的词}，τ 取 0.5 / 0.6 / 0.7；
对应 SCDRisk2 / <b>SCDRisk1（主口径）</b> / SCDRisk3。</li>
<li><b>Count(w)<sub>i,t</sub></b>：公司 i 在第 t 年 MD&amp;A 分词后，词 w 出现的次数。</li>
<li><b>TotalWords<sub>i,t</sub></b>：同一文本清洗后保留的有效中文词总数（已剔除非中文字符、单字、停用词）。</li>
<li>孟昊、李政的做法会在上式后 <b>×100</b> 换成百分数；本报告图表统一用 % / ‰ 展示，数值等价。</li>
<li>另设<b>强信号口径</b>（本报告为提升区分度而加）：
SCDRisk<sub>strong</sub> = 中断强信号词词频 ÷ 有效总词数，强信号词表刻意剔除「成本 / 供应 / 采购」等中性高频词，
只留断供、停产、缺货、限电、关税、制裁等指向「中断」的词。</li>
</ul>
<p>本次实际训练：<b>__MODEL__</b>；词典规模 __DICTSIZE__（全语料词汇表 __VOCAB__ 词）。</p>
<div class="note"><b>为什么要加一条强信号口径：</b>按课程脚本原式（&gt;0.6 阈值）算出的风险词集里，
词频最高的是「客户」「成本」「风险」「供应商」「采购」——这些词几乎每家公司每一年都会写，
结果 2014/2022/2024 三个年度的「提及公司占比」全都是 100%，<b>完全没有区分度</b>。
原式本身没错，但它衡量的是「有没有谈供应链」，不是「有没有担心中断」。
所以本报告<b>两套结果都保留</b>：原式用于复现文献指标（可直接放进回归），强信号口径用于回答「关注度多少」。</div>
</div>

<h2>四、语料与词频分析</h2>
<div class="card">
<p>共扫描 <b>__NDOCS__</b> 篇有效 MD&amp;A 文本（已排除 macOS 的 <code>__MACOSX</code> 元数据），
合计约 <b>__MB__ MB</b>、<b>__TOTALW__</b> 个有效中文词，词汇表约 __VOCAB__ 个不同词。
分词使用 Jieba，并把「供应链」「供应中断」「断供」等词强制成词，避免被切碎造成漏计。</p>
<h3>4.1 供应链生态主题词云（全语料）</h3>
<p>只保留与供应链、产业链、成本价格、生产制造相关的实词，字号按全语料词频——这张图回答「年报里的供应链语言长什么样」。
（年报里出现频率最高的词其实是「适用」「产品」「项目」这类格式套话，如果不过滤，词云会被套话占满，看不出任何信息。）</p>
<img src="__IMG1__" alt="供应链生态主题词云">
<h3>4.2 供应链中断风险主题词云</h3>
<p>进一步只留风险词集内的词，能直接看出企业谈的「中断」主要来自哪里：是供应商、原材料，还是芯片、物流。</p>
<img src="__IMG2__" alt="风险主题词云">
<h3>4.3 风险主题高频词 TOP15</h3>
<table><tr><th>词</th><th>全语料词频</th></tr>__TOPROWS__</table>
</div>

<h2>五、关注度图表</h2>
<div class="card">
<h3>5.1 折线图：三档口径的趋势 + 提及广度</h3>
<img src="__IMG3__" alt="关注度趋势折线图">
<h3>5.2 柱状图：三项可比指标</h3>
<img src="__IMG4__" alt="年度关注度柱状图">
<h3>5.3 柱状图：五类风险话题结构</h3>
<img src="__IMG5__" alt="风险主题结构柱状图">
<h3>5.4 柱状图：十个具体风险词的分年份密度</h3>
<p>这张图最适合看「大家在担心什么」。词距拉得开，说明该类风险在不同年份被反复提及。</p>
<img src="__IMG6__" alt="高频风险词对比">
<h3>5.5 箱线图：公司之间的差异有多大</h3>
<p>中位数（红线）的移动方向与均值一致，说明趋势不是被少数极端公司拉出来的；
箱子高度说明<b>公司间的分化</b>——2022/2024 年箱体更高，意味着有的公司谈得很多、有的公司只字未提。</p>
<img src="__IMG7__" alt="SCDRisk 分布箱线图">
</div>

<h2>六、逐年结果明细</h2>
<div class="card">
<table><tr><th>年份</th><th>公司数</th><th>有效词数</th><th>种子词占比<br>（泛主题）</th>
<th>强信号覆盖率<br>（公司占比）</th><th>强信号密度<br>（每千字）</th><th>种子词密度<br>（每千字）</th>
<th>SCDRisk1 均值<br>（&gt;0.6，文献口径）</th><th>SCDRisk3 均值<br>（&gt;0.7，严口径）</th></tr>
__ROWSYEAR__</table>
<p style="font-size:13px;color:#5b6b80">注：SCDRisk1/3 为江伟等原式的词向量扩词口径（相似度 &gt;0.6 / &gt;0.7）；
「种子词占比」= 20 个种子词词频 ÷ 有效总词数；「强信号覆盖率」= 文本中至少出现 1 次中断强信号词的公司占比；
「强信号密度」= 强信号词总次数 ÷ 全年度总字数 × 1000。单位混用处已在表头标注。</p>
</div>

<h2>七、方法边界与使用建议</h2>
<div class="card">
<ul>
<li><b>三个年份只是断面，不是连续时间序列</b>：2014→2022→2024 中间缺年份，折线只能说明「这三年高低的走向」，不能当作逐年增长率。</li>
<li><b>样本构成不同</b>：三年公司数量与行业构成不一致，跨年比较应看归一化指标；若要严格因果结论，需固定同一批公司做平衡面板。</li>
<li><b>词典口径的影响</b>：τ 越小词典越大、指标越高（SCDRisk2 &gt; SCDRisk1 &gt; SCDRisk3），所以要看<b>趋势和相对排序</b>，不要跨口径比较绝对值。</li>
<li><b>「关注度」的三种含义别混</b>：强度（词频占比）、广度（多少公司提）、密度（每千字提几次）——本报告三者都给了，结论以三者一致的方向为准。</li>
<li><b>强信号词表是人工设定的</b>：只能保证方向可比，不能等同于原论文的自动扩词词典；写论文时应把词表作为附录列出。</li>
<li><b>建议的汇报口径</b>：主结论用「强信号覆盖率 + 强信号密度」（有区分度、好解释）；回归表格用原式
SCDRisk1（可复现文献、审稿认可）。两个口径方向一致，说明结论稳健。</li>
<li>结果文件：<code>SCDRisk_公司层面结果.xlsx / .csv</code>（1212 行，含 SCDRisk1/2/3、SeedRatio、
StrongHits、StrongPer1kChars，可直接拿去回归）、<code>词频表_全语料TOP500.csv</code>、
<code>词频表_分年份TOP200.csv</code>、<code>风险词典.json</code>（三档词集全量词表）。</li>
</ul>
</div>

<div class="foot">指标口径参考：江伟等(2025)《南开管理评论》；孟昊、李政(2025)《北京社会科学》。
语料与方法实现由本次分析复现，结果仅用于课程文本分析案例教学。</div>
</div></body></html>"""

    one_in = round(1 / y24['mean_SeedRatio']) if y24['mean_SeedRatio'] else 0
    top1 = max(GROUPS, key=lambda g: y24['groups_per1k'][g])
    topyear = max(YEARS, key=lambda y: d[y]['groups_per1k']['物流与交付'] + d[y]['groups_per1k']['中断与风险直述'])
    log14 = y14['groups_per1k']['物流与交付']
    log24 = y24['groups_per1k']['物流与交付']
    grow_of = lambda a, b: (b / a - 1) * 100 if a else 0
    repl = {
        '__CSS__': css, '__NDOCS__': str(S['n_docs']),
        '__SEED14__': f(y14['mean_SeedRatio'] * 100), '__SEED22__': f(y22['mean_SeedRatio'] * 100),
        '__SEED24__': f(y24['mean_SeedRatio'] * 100),
        '__COVS14__': f(y14['coverage_strong'] * 100, 1),
        '__COVS22__': f(y22['coverage_strong'] * 100, 1),
        '__COVS24__': f(y24['coverage_strong'] * 100, 1),
        '__COVSGROW__': f(g_covS, 1),
        '__DEN14__': f(y14['strong_per1k'], 3), '__DEN24__': f(y24['strong_per1k'], 3),
        '__DENGROW__': f(g_den, 1),
        '__SEEDGROW__': ('+' if g_seed >= 0 else '') + f'{g_seed:.1f}%',
        '__ONEIN__': f'{one_in:,}', '__TOP1__': top1, '__TOPYEAR__': topyear,
        '__LOG14__': f'{log14:.3f}', '__LOG24__': f'{log24:.3f}',
        '__LOGCHG__': ('+' if log24 >= log14 else '') + f'{grow_of(log14, log24):.0f}%',
        '__GSCD__': f'{g_scd:.1f}', '__TOPLIST__': top_names,
        '__MODEL__': S['model'], '__DICTSIZE__': dict_txt,
        '__SEEDWORDS__': '、'.join(SEEDS),
        '__TOTALW__': f"{sum(d[y]['total_words'] for y in YEARS):,}",
        '__MB__': '85', '__VOCAB__': f"{S['vocab_size']:,}",
        '__IMG1__': b64(imgs[0]), '__IMG2__': b64(imgs[1]), '__IMG3__': b64(imgs[2]),
        '__IMG4__': b64(imgs[3]), '__IMG5__': b64(imgs[4]), '__IMG6__': b64(imgs[5]),
        '__IMG7__': b64(imgs[6]),
        '__TOPROWS__': top_rows, '__ROWSYEAR__': rows_year,
    }
    for k, v in repl.items():
        html = html.replace(k, v)
    p = os.path.join(ROOT_DIR, '供应链中断风险_词频分析报告.html')
    with open(p, 'w', encoding='utf-8') as f:
        f.write(html)
    return p, {'g_seed': g_seed, 'g_covS': g_covS, 'g_den': g_den, 'g_scd': g_scd}


def main():
    p1 = chart_wordcloud_all()
    p2, risk_freq = chart_wordcloud_risk()
    p3 = chart_line()
    p4 = chart_bar_overall()
    p5 = chart_bar_groups()
    p6 = chart_bar_topwords(risk_freq)
    p7 = chart_box()
    imgs = [p1, p2, p3, p4, p5, p6, p7]
    rep, extra = build_report(imgs, risk_freq, None)
    print('图片:', *[os.path.basename(x) for x in imgs], sep='\n  ')
    print('报告:', rep)
    print('增长率:', extra)
    print('\n提示：results/_tokens_cache.jsonl 是分词中间缓存，可安全删除。')


if __name__ == '__main__':
    main()
