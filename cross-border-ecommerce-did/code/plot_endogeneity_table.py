# -*- coding: utf-8 -*-
"""
[作业四 · 附] 「表7 内生性检验结果」版式复刻

说明：这是一张**版式模板**——结构、表头、统计量行按参考论文学术表 1:1 复刻，
数字取自参考论文截图，**不是本作业数据的实证结果**，不可当作本人回归结论提交。
若要生成自己的内生性/稳健性结果表，请另跑 PSM-DID、安慰剂检验等（见 README）。

输出：results/表7_内生性检验结果_版式复刻.png、results/表7_内生性检验结果_可编辑.html
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
F_REG = 'C:/Windows/Fonts/msyh.ttc'
F_BOLD = 'C:/Windows/Fonts/msyhbd.ttc'

S = 2                      # 超采样
W, H = 1500, 900
img = Image.new('RGB', (W * S, H * S), '#ffffff')
d = ImageDraw.Draw(img)

C_INK = '#1f2328'
C_GRID = '#c8cdd4'
C_SUB = '#3d444d'


def font(sz, bold=False):
    return ImageFont.truetype(F_BOLD if bold else F_REG, int(sz * S))


def T(x, y, s, sz, bold=False, fill=C_INK, anchor='lm'):
    d.text((x * S, y * S), s, font=font(sz, bold), fill=fill, anchor=anchor)


def tw(s, sz, bold=False):
    return d.textlength(s, font=font(sz, bold)) / S


def hline(y, color=C_GRID, w=1):
    d.line([(L * S, y * S), (R * S, y * S)], fill=color, width=max(1, int(w * S)))


def vline(x, y0, y1, color=C_GRID, w=1):
    d.line([(x * S, y0 * S), (x * S, y1 * S)], fill=color, width=max(1, int(w * S)))


# ---------------- 版面参数 ----------------
L, C1, C2, R = 90, 450, 930, 1410
TOP = 188
HEAD_H = 60
ROW_H = 60
BOT = TOP + HEAD_H + 10 * ROW_H          # 188 + 60 + 600 = 848

# ---------------- 表外文字 ----------------
_lx = L
T(_lx, 40, 'X', 21, fill=C_SUB); _lx += tw('X', 21)
T(_lx, 47, '1', 13, fill=C_SUB); _lx += tw('1', 13)     # 手写下标，避免 ₁ 被雅黑画成逗号
T(_lx, 40, '对Y仍具有显著的正向促进作用，本文核心结论稳健。', 21, fill=C_SUB)
T((L + R) / 2, 96, '表7  内生性检验结果', 32, bold=True, anchor='mm')
T((L + R) / 2, 139, 'Table 7  Results of endogeneity tests', 28, bold=True, anchor='mm')

# ---------------- 表格骨架 ----------------
hline(TOP, w=1.4)
hline(TOP + HEAD_H, w=1.4)
for i in range(1, 11):
    hline(TOP + HEAD_H + i * ROW_H)
hline(BOT, w=1.4)
for x in (L, C1, C2, R):
    vline(x, TOP, BOT)

# 表头
hy = TOP + HEAD_H / 2
T(L + 20, hy, '变量', 25)
T(C1 + 20, hy, '第一阶段（1）', 25)
T(C2 + 20, hy, '第二阶段（2）', 25)

# ---------------- 单元格内容 ----------------
# coef = (数值, 星号, (t值))  |  普通字符串 = 直接写
rows = [
    ('NQPF',              None,                              ('1.898', '**', '(65.315)')),
    ('L_NQPF',            ('0.391', '**', '(47.419)'),       None),
    ('L_Internet',        ('0.000', '**', '(5.705)'),         None),
    ('时间固定效应',        '是',                               '是'),
    ('个体固定效应',        '是',                               '是'),
    ('样本量',             '2867',                             '2867'),
    ('R²',                '0.473',                            '0.568'),
    ('调整后 R²',          '0.472',                            '0.568'),
    ('F统计量',            'F(2,2864)=1283.878,  P=0.000',     None),
    ('卡方检验（Wald χ²）', None,                              'χ²(7)=4266.088,  P=0.000'),
]

SZ = 24


def draw_cell(x, y, cell):
    if cell is None:
        return
    if isinstance(cell, str):
        T(x, y, cell, SZ)
        return
    val, stars, tv = cell
    cur = x
    T(cur, y, val, SZ)
    cur += tw(val, SZ)
    if stars:
        T(cur, y - 9, stars, 16, bold=True)       # 上标星号
        cur += tw(stars, 16, bold=True)
    T(cur, y, tv, SZ)


for i, (label, c1, c2) in enumerate(rows):
    y = TOP + HEAD_H + i * ROW_H + ROW_H / 2
    T(L + 20, y, label, SZ)
    draw_cell(C1 + 20, y, c1)
    draw_cell(C2 + 20, y, c2)

img = img.resize((W, H), Image.LANCZOS)
png = os.path.join(OUT, '表7_内生性检验结果_版式复刻.png')
img.save(png)
print('PNG 已生成:', png, img.size, os.path.getsize(png), 'B')

# ---------------- 可编辑 HTML ----------------
def cell_html(c):
    if c is None:
        return ''
    if isinstance(c, str):
        return c
    val, stars, tv = c
    return '%s<sup>%s</sup>%s' % (val, stars, tv)


trs = []
for label, c1, c2 in rows:
    trs.append('    <tr><td class="lbl">%s</td><td>%s</td><td>%s</td></tr>'
               % (label, cell_html(c1), cell_html(c2)))

html = '''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>表7 内生性检验结果</title>
<style>
  body { background:#fff; color:#1f2328; font-family:"Microsoft YaHei","微软雅黑",sans-serif;
         margin:36px auto; max-width:940px; }
  .lead { font-size:15px; color:#3d444d; margin:0 0 22px 2px; }
  h2 { text-align:center; font-size:23px; margin:0 0 2px; font-weight:700; }
  h3 { text-align:center; font-size:20px; margin:0 0 20px; font-weight:700; }
  table { width:100%%; border-collapse:collapse; font-size:16px; }
  th, td { border:1px solid #c8cdd4; padding:11px 14px; text-align:left; height:26px; }
  th { font-weight:normal; }
  td.lbl { width:27%%; }
  sup { font-size:11px; }
  .hint { margin-top:16px; font-size:13px; color:#8a9099; }
</style></head><body>
<p class="lead">X₁对Y仍具有显著的正向促进作用，本文核心结论稳健。</p>
<h2>表7&nbsp; 内生性检验结果</h2>
<h3>Table 7&nbsp; Results of endogeneity tests</h3>
<table contenteditable="true">
  <tr><th>变量</th><th>第一阶段（1）</th><th>第二阶段（2）</th></tr>
%s
</table>
<p class="hint">表格可直接点击修改数字；也可全选复制，粘贴进 Word / WPS 会自动保留表格格式。</p>
</body></html>
''' % ('\n'.join(trs))

hp = os.path.join(OUT, '表7_内生性检验结果_可编辑.html')
open(hp, 'w', encoding='utf-8').write(html)
print('HTML 已生成:', hp, os.path.getsize(hp), 'B')
