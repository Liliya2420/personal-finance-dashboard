# -*- coding: utf-8 -*-
"""
作业六 · 供应链中断风险 语料词频分析
==========================================
复现 江伟、王楠、曹少鹏(2025)《南开管理评论》的 SCDRisk 文本指标，
并对 2014 / 2022 / 2024 三个年度的年报 MD&A 语料做词频分析与可视化。

运行方式（二选一）：
    python code/01_analysis.py
    python code/02_charts.py     # 必须先跑 01

数据目录默认从本仓库外读取，可用环境变量覆盖：
    set SCD_ROOT=E:\\学委工作\\课程收集\\大数据金融课程\\12.8语料\\文本分析案例
"""
import os, sys, re, json, time, collections
sys.stdout.reconfigure(encoding='utf-8')

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(HERE)                      # 作业目录
OUT = os.path.join(ROOT_DIR, 'results')
TAB = os.path.join(OUT, 'tables')
os.makedirs(TAB, exist_ok=True)
CACHE = os.path.join(OUT, '_tokens_cache.jsonl')
YEARS = ('2014', '2022', '2024')

# 语料根目录（含 2014/ 2022/ 2024/ 三个子文件夹的年报 MD&A txt）
ROOT = os.environ.get(
    'SCD_ROOT',
    r'E:\学委工作\课程收集\大数据金融课程\12.8语料\文本分析案例')

# 文献原式的 20 个种子词（江伟等 2025；与课程脚本完全一致）
SEEDS = ["供应链", "供应商", "供应", "供需", "上游", "下游", "采购", "成本",
         "原材料", "价格上涨", "减产", "紧缺", "囤货", "储备", "故障",
         "经营风险", "中断", "停工", "运费", "运力"]

# 强制 jieba 成词，避免"供应链""供应中断"被切碎导致漏计
FORCE = list(dict.fromkeys(SEEDS + [
    "断供", "停供", "供应中断", "缺货", "短缺", "原料短缺", "停产", "限电",
    "延迟交付", "运输延误", "交货延迟", "库存积压", "存货跌价", "设备故障",
    "产能不足", "生产事故", "质量问题", "召回", "疫情", "关税", "贸易战",
    "地缘政治", "自然灾害", "物流", "交付", "库存", "涨价", "制裁", "冲击",
    "订单", "芯片", "能源", "供应链风险", "断链", "脱钩",
]))

# 轻度停用词：只删虚词/数字量词/年报套话，保留实词（保证分母口径接近文献）
STOP = set("""
的 了 着 过 和 与 及 或 是 在 于 对 为 以 等 中 内 外 之 其 该 将 从 到 由 而 并 且
但 则 若 如 因 所 被 把 使 让 更 最 很 较 均 各 每 一 二 三 四 五 六 七 八 九 十
个 些 种 项 类 次 家 者 后 前 时 上 下 之间 其中 一些 一定 一般
我们 你们 他们 它们 自己 目前 当前 现在 未来 今后 同时 另外 此外 因此 从而 并且
不仅 而且 由于 针对 根据 按照 关于 对于 作为 包括 具有 存在 出现 形成 完成 达到
可以 能够 需要 应该 已经 正在 将会 主要 重要 进一步 积极 有效 继续 加强 保持
通过 进行 实现 提升 推动 促进 带动 面临 处于 相关 有关 分别 合计 共计
万元 亿元 元 人民币 年 月 日 季度 年度 本年度 报告期 期内 本期 上年 同期
同比 环比 左右 约 达 至 为 是 有 无 不 未 也 都 就 还 又 再 更 很
公司 本公司 子公司 分公司 集团 股份 股东 董事 董事会 监事会 管理层 报告 年报
第一节 第二节 第三节 第四节 第五节 第六节 第七节 第八节 第九节 第十节
一方面 另一方面 总体 整体 情况 方面 问题 工作 内容 部分 水平 能力 基础
较为 相对 比较 显著 明显 持续 稳步 逐步 不断 大幅 略有 有所 进一步
""".split())

# 风险主题分组（原文子串计数口径，用于「关注度结构」柱状图）
GROUPS = {
    "供应关系": ["供应链", "供应商", "供应", "供需", "上游", "下游", "断供", "停供", "供应中断"],
    "采购与成本": ["采购", "成本", "原材料", "价格上涨", "涨价", "原料", "存货"],
    "生产与库存": ["减产", "紧缺", "囤货", "储备", "停工", "停产", "故障", "产能不足", "限电"],
    "物流与交付": ["运费", "运力", "物流", "运输", "交付", "延误", "延迟", "交货"],
    "中断与风险直述": ["中断", "经营风险", "缺货", "短缺", "冲击", "制裁", "风险"],
}

# 中断强信号词表（本作业补充口径）：刻意剔除 成本/供应/采购 等中性高频词，
# 只保留真正指向「中断 / 冲击」的词，这样「有多少公司真的在谈中断」才有区分度
STRONG = [
    "断供", "停供", "供应中断", "停产", "停工", "缺货", "短缺", "紧缺", "减产",
    "限电", "延误", "延迟交付", "交货延迟", "运输延误", "召回", "囤货",
    "疫情", "关税", "贸易战", "地缘政治", "制裁", "自然灾害", "断链", "脱钩",
    "价格上涨", "涨价", "库存积压", "产能不足", "设备故障", "生产事故",
    "质量问题", "存货跌价", "爆仓", "积压", "配送失败", "产线停运", "生产中断",
]

import jieba
for _w in FORCE:
    jieba.add_word(_w)
jieba.initialize()


def collect_files():
    out = []
    for r, d, fs in os.walk(ROOT):
        if '__MACOSX' in r:          # macOS 压缩包遗留的元数据目录，必须排除
            continue
        y = os.path.basename(r)
        if y not in YEARS:
            continue
        for f in fs:
            if f.lower().endswith('.txt'):
                out.append({'year': y, 'code': f.split('_')[0],
                            'file': f, 'path': os.path.join(r, f)})
    out.sort(key=lambda x: (x['year'], x['code']))
    return out


def tokenize(text):
    cleaned = re.sub(r'[^\u4e00-\u9fa5]', ' ', text)
    toks = []
    for w in jieba.lcut(cleaned):
        if len(w) < 2 or w in STOP:
            continue
        if not re.fullmatch(r'[\u4e00-\u9fa5]+', w):
            continue
        toks.append(w)
    return toks


def step1(files):
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    global_counter = collections.Counter()
    year_counter = {y: collections.Counter() for y in YEARS}
    meta = []
    with open(CACHE, 'w', encoding='utf-8') as fh:
        for i, m in enumerate(files):
            with open(m['path'], 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
            toks = tokenize(text)
            c = collections.Counter(toks)
            global_counter.update(c)
            year_counter[m['year']].update(c)
            sub = {g: sum(text.count(w) for w in words) for g, words in GROUPS.items()}
            sub['ALL_SEEDS'] = sum(text.count(w) for w in SEEDS)
            sub['ALL_STRONG'] = sum(text.count(w) for w in STRONG)
            m2 = dict(m)
            m2['total_words'] = len(toks)
            m2['chars'] = len(text)
            m2['sub'] = sub
            meta.append(m2)
            fh.write(json.dumps({'y': m['year'], 'c': m['code'], 'f': m['file'],
                                 'w': ' '.join(toks)}, ensure_ascii=False) + '\n')
            if (i + 1) % 200 == 0:
                print(f'  分词进度 {i+1}/{len(files)}  用时 {time.time()-t0:.0f}s', flush=True)
    print(f'分词完成，共 {len(files)} 篇，用时 {time.time()-t0:.0f}s', flush=True)
    return meta, global_counter, year_counter


def load_tokens():
    with open(CACHE, 'r', encoding='utf-8') as f:
        for line in f:
            yield json.loads(line)['w'].split()


def step2_word2vec():
    """CBOW(100维/窗口5/min_count5/5轮)，按 0.5/0.6/0.7 三档余弦相似度扩词"""
    try:
        from gensim.models import Word2Vec
    except Exception as e:
        print('gensim 不可用，降级为种子词直算：', e, flush=True)
        return None

    class Corpus:
        def __iter__(self):
            yield from load_tokens()

    print('开始训练 Word2Vec ...', flush=True)
    t0 = time.time()
    model = Word2Vec(vector_size=100, window=5, min_count=5, sg=0, workers=4, epochs=5)
    model.build_vocab(Corpus())
    model.train(Corpus(), total_examples=model.corpus_count, epochs=model.epochs)
    print(f'词表规模 {len(model.wv)}，训练用时 {time.time()-t0:.0f}s', flush=True)

    sets = {0.5: set(SEEDS), 0.6: set(SEEDS), 0.7: set(SEEDS)}
    for seed in SEEDS:
        if seed not in model.wv:
            continue
        try:
            for w, sim in model.wv.most_similar(seed, topn=100):
                for thr in (0.5, 0.6, 0.7):
                    if sim > thr:
                        sets[thr].add(w)
        except Exception:
            pass
    for thr in (0.5, 0.6, 0.7):
        print(f'  阈值>{thr} 词典规模: {len(sets[thr])}', flush=True)
    return sets


def step3_metrics(meta, sets):
    rows, seed_set = [], set(SEEDS)
    with open(CACHE, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    for m, line in zip(meta, lines):
        words = json.loads(line)['w'].split()
        total = len(words)
        c = collections.Counter(words)
        seed_hits = sum(c[w] for w in seed_set)
        rec = {
            'year': m['year'], 'stock_code': m['code'], 'file_name': m['file'],
            'total_words': total, 'chars': m['chars'],
            'SeedHits': seed_hits,
            'SeedRatio': seed_hits / total if total else 0,
            'SubSeedHits': m['sub']['ALL_SEEDS'],
            'SubSeedPer1kChars': 1000 * m['sub']['ALL_SEEDS'] / m['chars'] if m['chars'] else 0,
            'StrongHits': m['sub']['ALL_STRONG'],
            'StrongPer1kChars': 1000 * m['sub']['ALL_STRONG'] / m['chars'] if m['chars'] else 0,
        }
        if sets:
            for thr, col in ((0.6, 'SCDRisk1'), (0.5, 'SCDRisk2'), (0.7, 'SCDRisk3')):
                hits = sum(c[w] for w in sets[thr])
                rec[col] = hits / total if total else 0
                rec[col + '_hits'] = hits
        else:
            for col in ('SCDRisk1', 'SCDRisk2', 'SCDRisk3'):
                rec[col] = rec['SeedRatio']
                rec[col + '_hits'] = seed_hits
        for g in GROUPS:
            rec['G_' + g] = m['sub'][g]
        rows.append(rec)
    return rows


def step4_summary(rows, sets, vocab_size):
    import statistics
    S = {'years': {}, 'model': 'Word2Vec-CBOW' if sets else '种子词直算(降级)',
         'seed_words': SEEDS, 'strong_words': STRONG, 'n_docs': len(rows),
         'risk_dict_size': {str(k): len(v) for k, v in sets.items()} if sets else {},
         'vocab_size': vocab_size}
    for y in YEARS:
        rs = [r for r in rows if r['year'] == y]
        tot = sum(r['total_words'] for r in rs)
        chars = sum(r['chars'] for r in rs)
        S['years'][y] = {
            'n_firms': len(rs), 'total_words': tot, 'total_chars': chars,
            'seed_hits': sum(r['SeedHits'] for r in rs),
            'sub_seed_hits': sum(r['SubSeedHits'] for r in rs),
            'strong_hits': sum(r['StrongHits'] for r in rs),
            'SCDRisk1_hits': sum(r['SCDRisk1_hits'] for r in rs),
            'SCDRisk2_hits': sum(r['SCDRisk2_hits'] for r in rs),
            'SCDRisk3_hits': sum(r['SCDRisk3_hits'] for r in rs),
            'mean_SCDRisk1': statistics.mean(r['SCDRisk1'] for r in rs),
            'median_SCDRisk1': statistics.median(r['SCDRisk1'] for r in rs),
            'mean_SCDRisk2': statistics.mean(r['SCDRisk2'] for r in rs),
            'mean_SCDRisk3': statistics.mean(r['SCDRisk3'] for r in rs),
            'mean_SeedRatio': statistics.mean(r['SeedRatio'] for r in rs),
            'pooled_SCDRisk1': sum(r['SCDRisk1_hits'] for r in rs) / tot if tot else 0,
            'pooled_SeedRatio': sum(r['SeedHits'] for r in rs) / tot if tot else 0,
            'coverage_seed': sum(1 for r in rs if r['SeedHits'] > 0) / len(rs),
            'coverage_strong': sum(1 for r in rs if r['StrongHits'] > 0) / len(rs),
            'strong_per1k': 1000 * sum(r['StrongHits'] for r in rs) / chars if chars else 0,
            'mean_SubSeedPer1kChars': statistics.mean(r['SubSeedPer1kChars'] for r in rs),
            'groups': {g: sum(r['G_' + g] for r in rs) for g in GROUPS},
            'groups_per1k': {g: 1000 * sum(r['G_' + g] for r in rs) / chars for g in GROUPS},
        }
    return S


def main():
    files = collect_files()
    print(f'有效文本 {len(files)} 篇（来源：{ROOT}）', flush=True)
    meta, gc, yc = step1(files)
    sets = step2_word2vec()
    rows = step3_metrics(meta, sets)
    S = step4_summary(rows, sets, len(gc))

    import pandas as pd
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(TAB, 'SCDRisk_公司层面结果.csv'), index=False, encoding='utf-8-sig')
    df.to_excel(os.path.join(TAB, 'SCDRisk_公司层面结果.xlsx'), index=False)

    pd.DataFrame(gc.most_common(500), columns=['词', '词频']).to_csv(
        os.path.join(TAB, '词频表_全语料TOP500.csv'), index=False, encoding='utf-8-sig')
    freq_rows = [{'年份': y, '词': w, '词频': n}
                 for y in YEARS for w, n in yc[y].most_common(200)]
    pd.DataFrame(freq_rows).to_csv(os.path.join(TAB, '词频表_分年份TOP200.csv'),
                                   index=False, encoding='utf-8-sig')
    with open(os.path.join(TAB, 'summary.json'), 'w', encoding='utf-8') as f:
        json.dump(S, f, ensure_ascii=False, indent=2)
    with open(os.path.join(TAB, 'wordfreq.json'), 'w', encoding='utf-8') as f:
        json.dump({'overall': gc.most_common(2000),
                   'by_year': {y: yc[y].most_common(1000) for y in YEARS}},
                  f, ensure_ascii=False)
    if sets:
        with open(os.path.join(TAB, '风险词典.json'), 'w', encoding='utf-8') as f:
            json.dump({str(k): sorted(v) for k, v in sets.items()}, f,
                      ensure_ascii=False, indent=2)

    print('\n=== 年度汇总 ===', flush=True)
    for y in YEARS:
        d = S['years'][y]
        print(f"{y}: 公司数={d['n_firms']}, 有效词数={d['total_words']:,}, "
              f"种子词占比={d['mean_SeedRatio']*100:.4f}%, "
              f"SCDRisk1={d['mean_SCDRisk1']*100:.4f}%, "
              f"强信号覆盖率={d['coverage_strong']*100:.1f}%", flush=True)
    print('\n输出目录:', OUT, flush=True)


if __name__ == '__main__':
    main()
