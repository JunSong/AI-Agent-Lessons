#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 84 篇清洗后的 Markdown 渲染为静态 HTML 课页（SEO / GEO 友好）。

要点：
- 正文完整写在服务器返回的 HTML 里，不依赖 JS（AI 爬虫不执行 JS）。
- 每页独立 title / description / canonical / OG / JSON-LD（TechArticle + BreadcrumbList）。
- 从 lessons_raw.json 提取课后自测的问答，渲染成可见的「问题 + 答案」区块。
- 页首「本课速览」：自动从正文提炼，2-4 句 + 关键要点列表。
"""
import html
import json
import math
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = _HERE if os.path.basename(_HERE) == 'tools' else os.path.join(_HERE, 'tools')
BASE = os.path.dirname(_HERE) if os.path.basename(_HERE) == 'tools' else _HERE

SITE = 'https://junsong.github.io/AI-Agent-Lessons'
AUTHOR = '阿熊学AI'
AUTHOR_URL = 'https://github.com/JunSong'
AUTHOR_LINK = (f'<a href="{AUTHOR_URL}" target="_blank" '
              f'rel="noopener noreferrer">{AUTHOR}</a>')
CATALOG = json.load(open(os.path.join(BASE, 'catalog.json'), encoding='utf-8'))
RAW = json.load(open(os.path.join(BASE, 'data', 'lessons_raw.json'), encoding='utf-8'))

WEEK_NAMES = {
    1: '大模型基础', 2: 'Prompt 与工具调用', 3: 'Agent 基础与控制循环',
    4: '工程化 Agent 服务', 5: 'RAG 与知识库', 6: '记忆、规划与人在环路',
    7: '编排、多 Agent 与 MCP', 8: '企业系统集成', 9: 'Agent 安全',
    10: '评测、可观测与成本', 11: '架构、部署与运维', 12: 'Capstone 企业实战',
}
LESSONS = CATALOG['lessons']
BY_N = {l['n']: l for l in LESSONS}

# ---------------------------------------------------------------- Markdown 渲染

def inline(text):
    """行内 Markdown：代码、加粗、斜体、链接、实体。"""
    s = html.unescape(text.strip())  # 源文含 =&gt; 等实体，先解码再统一转义
    # 先保护行内代码，避免其中的 * _ 被误处理
    codes = []
    def _code(m):
        codes.append(m.group(1))
        return f'\x00CODE{len(codes)-1}\x00'
    s = re.sub(r'`([^`]+)`', _code, s)
    # 行内公式 $...$：只认含 LaTeX 特征的，避免把货币符号 $ 误判为公式
    imaths = []
    def _imath2(m):
        tex = m.group(1)
        if re.search(r'[\\^{}_]', tex) and not re.search(r'[\u4e00-\u9fa5]', tex):
            imaths.append(tex)
            return f'\x00IM{len(imaths)-1}\x00'
        return m.group(0)
    s = re.sub(r'(?<!\$)\$([^$\n]+)\$(?!\$)', _imath2, s)
    s = html.escape(s, quote=False)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)',
               lambda m: f'<a href="{html.escape(m.group(2), quote=True)}" '
                         f'target="_blank" rel="noopener">{m.group(1)}</a>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<em>\1</em>', s)
    def _restore(m):
        return '<code>' + html.escape(codes[int(m.group(1))], quote=False) + '</code>'
    s = re.sub(r'\x00CODE(\d+)\x00', _restore, s)
    def _im_restore(m):
        return '<span class="math-inline">' + html.escape(imaths[int(m.group(1))], quote=False) + '</span>'
    s = re.sub(r'\x00IM(\d+)\x00', _im_restore, s)
    return s

# ---------------------------------------------------------------- 数据图表渲染

CHART_COLORS = ('#2563eb', '#d97706', '#7c3aed', '#0a7d33')

def _chart_fmt(v, series):
    """按 series 的 valueFormat / 前缀后缀格式化数据标签与表格。"""
    if isinstance(v, str): return v
    try: x = float(v)
    except (TypeError, ValueError): return str(v)
    fmt = series.get('valueFormat', '')
    if fmt == 'compact':
        for unit, div in (('亿', 1e8), ('万', 1e4)):
            if abs(x) >= div:
                y = x / div
                return f'{y:.1f}'.rstrip('0').rstrip('.') + unit
        return f'{x:g}'
    if fmt == 'integer' or x == int(x):
        body = f'{int(round(x)):,}'
    else:
        body = f'{x:g}'
    return str(series.get('valuePrefix', '')) + body + str(series.get('valueSuffix', ''))

def _chart_tick(v):
    x = float(v)
    if abs(x) >= 1e8: return f'{x/1e8:g}亿'
    if abs(x) >= 1e4: return f'{x/1e4:g}万'
    if abs(x) >= 1 and x == int(x): return f'{int(x):,}'
    return f'{x:g}'

def render_chart(cfg):
    """把 DIL <Chart> 配置渲染为离线 SVG 图表 + 可索引数据表。"""
    try:
        data = cfg.get('data') or []
        series = cfg.get('series') or []
        xkey = cfg.get('xKey') or 'x'
        typ = str(cfg.get('chartType') or 'bar').lower()
        if not data or not series: return ''
        n, m = len(data), len(series)
        cats = [str(row.get(xkey, '')) for row in data]
        W, H = 720, 300
        left, right, top, bottom = 62, 18, 48, 58
        pw, ph = W - left - right, H - top - bottom
        vals = []
        for s in series:
            dk = s.get('dataKey')
            for row in data:
                try: vals.append(float(row.get(dk, 0) or 0))
                except (TypeError, ValueError): pass
        ymin = float(cfg.get('yAxisMin', 0) or 0)
        ymax = cfg.get('yAxisMax')
        if ymax is None:
            target = max(vals + [1]) * 1.02
            raw = max(target - ymin, 1) / 4
            mag = 10 ** math.floor(math.log10(raw))
            step = next((mul * mag for mul in (1, 2, 2.5, 5, 10)
                         if mul * mag >= raw), mag * 10)
            ymax = ymin + step * 4
        else:
            ymax = float(ymax)
        if ymax <= ymin: ymax = ymin + 1
        def ypos(v): return top + ph - (float(v) - ymin) / (ymax - ymin) * ph
        esc = lambda x: html.escape(str(x), quote=True)
        parts = []
        # 网格与刻度
        for i in range(5):
            y = top + ph * i / 4
            val = ymax - (ymax - ymin) * i / 4
            parts.append(f'<line class="chart-grid" x1="{left}" y1="{y:.1f}" x2="{W-right}" y2="{y:.1f}"/>')
            parts.append(f'<text class="chart-label" x="{left-8}" y="{y+4:.1f}" '
                         f'text-anchor="end">{esc(_chart_tick(val))}</text>')
        parts.append(f'<line class="chart-axis" x1="{left}" y1="{top}" x2="{left}" y2="{top+ph}"/>')
        parts.append(f'<line class="chart-axis" x1="{left}" y1="{top+ph}" x2="{W-right}" y2="{top+ph}"/>')
        # 图例
        lx = left
        labels = []
        for j, s in enumerate(series):
            label = str(s.get('label') or s.get('dataKey') or f'系列{j+1}')
            labels.append(label)
            cls = f'chart-s{j % 4}'
            parts.append(f'<rect class="{cls}" x="{lx}" y="12" width="11" height="11" rx="2"/>')
            parts.append(f'<text class="chart-legend-text" x="{lx+16}" y="22">{esc(label)}</text>')
            lx += 16 + len(label) * 12 + 20
        if typ == 'line':
            for j, s in enumerate(series):
                dk = s.get('dataKey')
                pts = []
                for i, row in enumerate(data):
                    x = left + (pw * i / (n-1) if n > 1 else pw/2)
                    try: y = ypos(float(row.get(dk, 0) or 0))
                    except (TypeError, ValueError): y = ypos(0)
                    pts.append((x, y))
                polyline = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
                cls = f'chart-s{j % 4}'
                parts.append(f'<polyline class="{cls}" style="fill:none;stroke-width:2.5" points="{polyline}"/>')
                for i, (x, y) in enumerate(pts):
                    parts.append(f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="3.6" stroke="var(--panel)" stroke-width="1.4"/>')
                    if n <= 6 or i == n-1:
                        val = _chart_fmt(data[i].get(dk, 0), s)
                        anchor = 'end' if i == n-1 and x > W-right-40 else 'middle'
                        parts.append(f'<text class="chart-value" x="{x:.1f}" y="{y-9:.1f}" text-anchor="{anchor}">{esc(val)}</text>')
        else:
            group = pw / n
            slot = min(32, group * 0.68)
            bw = slot / m
            for i, row in enumerate(data):
                cx = left + group * i + group/2
                for j, s in enumerate(series):
                    dk = s.get('dataKey')
                    try: val = float(row.get(dk, 0) or 0)
                    except (TypeError, ValueError): val = 0
                    y = ypos(val)
                    bx = cx - slot/2 + bw*j
                    cls = f'chart-s{j % 4}'
                    parts.append(f'<rect class="{cls}" x="{bx:.1f}" y="{y:.1f}" width="{bw-2:.1f}" height="{max(0, top+ph-y):.1f}" rx="2"/>')
                    if n <= 8:
                        txt = _chart_fmt(row.get(dk, 0), s)
                        parts.append(f'<text class="chart-value" x="{bx+(bw-2)/2:.1f}" y="{y-5:.1f}" text-anchor="middle">{esc(txt)}</text>')
        # X 轴分类标签
        for i, cat in enumerate(cats):
            x = left + (pw * i / (n-1) if typ == 'line' and n > 1 else pw * (i+0.5) / n)
            label = cat if len(cat) <= 10 else cat[:9] + '…'
            parts.append(f'<text class="chart-label" x="{x:.1f}" y="{H-28}" text-anchor="middle">{esc(label)}</text>')
        aria = esc(f'{typ} 图：' + '、'.join(str(s.get('label') or s.get('dataKey') or '') for s in series))
        svg = (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{aria}">'
               f'<title>{aria}</title>' + ''.join(parts) + '</svg>')
        # 可索引的数据表：SEO/GEO 友好，无 JS 也能看到具体数值
        head = ''.join(f'<th>{esc(xkey)}</th>' for _ in [0]) + ''.join(
            f'<th>{esc(s.get("label") or s.get("dataKey"))}</th>' for s in series)
        rows = []
        for row in data:
            cells = f'<td>{esc(row.get(xkey, ""))}</td>'
            cells += ''.join(f'<td>{esc(_chart_fmt(row.get(s.get("dataKey"), 0), s))}</td>' for s in series)
            rows.append('<tr>' + cells + '</tr>')
        table = f'<details class="chart-data"><summary>查看图表数据</summary><div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div></details>'
        return f'<figure class="chart-card">{svg}{table}</figure>'
    except Exception:
        return ''

def render_md(md):
    """一个够用的 Markdown 子集渲染器，覆盖语料中实际出现的块类型。"""
    lines = md.split('\n')
    out, i, n = [], 0, len(lines)
    while i < n:
        raw = lines[i]
        line = raw.strip()
        if not line:
            i += 1; continue
        # 代码块
        if line.startswith('```'):
            lang = line[3:].strip().lower()
            i += 1; buf = []
            while i < n and not lines[i].strip().startswith('```'):
                buf.append(lines[i]); i += 1
            i += 1
            if lang == 'svg':
                out.append('<figure class="diagram">' + '\n'.join(buf) + '</figure>')
                continue
            if lang == 'chart':
                try:
                    out.append(render_chart(json.loads('\n'.join(buf))))
                except Exception:
                    out.append('<pre><code class="language-chart">'
                               + html.escape('\n'.join(buf)) + '</code></pre>')
                continue
            if lang == 'widget':
                # 带状态交互组件的静态快照（由 dil_to_md.js 用渲染器生成），原样输出
                out.append('<div class="widget">' + '\n'.join(buf) + '</div>')
                continue
            # 普通代码块：包一层带「语言标签 + 复制按钮 + 行号栏」的容器。
            # 代码本体仍是 <pre><code class="language-xxx">，不影响高亮与 SEO。
            safe = lang if re.fullmatch(r'[a-z0-9+#._-]{1,24}', lang) else 'text'
            label = html.escape(lang) if lang and lang != 'text' else 'code'
            code_cls = f' class="language-{html.escape(safe)}"'
            out.append(
                f'<div class="codewrap" data-lang="{html.escape(safe)}">'
                f'<div class="codebar"><span class="codelang">{label}</span>'
                f'<button class="copybtn" type="button" title="复制代码">复制</button></div>'
                f'<div class="codebody"><div class="codegutter" aria-hidden="true"></div>'
                f'<pre class="code"><code{code_cls}>{html.escape(chr(10).join(buf))}</code></pre>'
                f'</div></div>')
            continue
        # 标题
        hm = re.match(r'^(#{1,6})\s+(.*)$', line)
        if hm:
            lv = len(hm.group(1)); txt = inline(hm.group(2))
            anchor = f'section-{len([x for x in out if x.startswith("<h")])+1}'
            out.append(f'<h{lv} id="{anchor}">{txt}</h{lv}>')
            i += 1; continue
        # 分隔线
        if re.fullmatch(r'-{3,}|\*{3,}|_{3,}', line):
            out.append('<hr>'); i += 1; continue
        # 表格（需下一行是分隔行）
        if line.startswith('|') and i+1 < n and re.match(r'^\|[\s:|-]+\|$', lines[i+1].strip()):
            head = [inline(c) for c in line.strip('|').split('|')]
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith('|'):
                rows.append([inline(c) for c in lines[i].strip().strip('|').split('|')]); i += 1
            th = ''.join(f'<th>{c}</th>' for c in head)
            body = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
            out.append(f'<div class="table-wrap"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>')
            continue
        # 数学块 / 行内公式（保留 LaTeX 原文，由浏览器端 KaTeX 渲染；无 JS 时仍可读）
        if line.startswith('$$'):
            buf = [line]
            if line.count('$$') < 2:
                i += 1
                while i < n and '$$' not in lines[i]:
                    buf.append(lines[i]); i += 1
                if i < n: buf.append(lines[i])
            i += 1
            tex = '\n'.join(buf).strip('$').strip()
            out.append(f'<div class="math-block"><code>{html.escape(tex)}</code></div>')
            continue
        # 引用
        if line.startswith('>'):
            buf = []
            while i < n and lines[i].strip().startswith('>'):
                buf.append(inline(lines[i].strip()[1:].strip())); i += 1
            out.append('<blockquote>' + '<br>'.join(buf) + '</blockquote>')
            continue
        # 无序列表 / 有序列表
        lm = re.match(r'^([-*]|\d+[.)])\s+(.*)$', line)
        if lm:
            ordered = bool(re.match(r'^\d', lm.group(1)))
            tag = 'ol' if ordered else 'ul'
            items = []
            while i < n:
                m = re.match(r'^([-*]|\d+[.)])\s+(.*)$', lines[i].strip())
                if not m or bool(re.match(r'^\d', m.group(1))) != ordered:
                    break
                items.append(f'<li>{inline(m.group(2))}</li>'); i += 1
            out.append(f'<{tag}>' + ''.join(items) + f'</{tag}>')
            continue
        # 残留的 DIL 标签：剥掉标签名，保留文字
        if line.startswith('<'):
            stripped = re.sub(r'</?[A-Za-z][^>]*>', '', line).strip()
            if stripped:
                out.append(f'<p>{inline(stripped)}</p>')
            i += 1; continue
        # 普通段落：合并到空行 / 下一个块标记为止
        buf = [line]; i += 1
        while i < n:
            nxt = lines[i].strip()
            if not nxt: break
            if (nxt.startswith('#') or nxt.startswith('```') or nxt.startswith('|') or
                nxt.startswith('>') or nxt.startswith('$$') or
                re.fullmatch(r'-{3,}|\*{3,}', nxt) or
                re.match(r'^([-*]|\d+[.)])\s', nxt)):
                break
            buf.append(nxt); i += 1
        out.append('<p>' + inline(' '.join(buf)) + '</p>')
    return '\n'.join(out)

# ---------------------------------------------------------------- 数据提取

def parse_frontmatter(md):
    m = re.match(r'^---\n(.*?)\n---\n', md, re.S)
    meta = {}
    if m:
        for line in m.group(1).split('\n'):
            if ':' in line:
                k, v = line.split(':', 1)
                meta[k.strip()] = v.strip().strip('"')
    return meta, md[m.end():] if m else md

def extract_questions(n):
    """从原始 DIL 源码里提取自测题：{q, o/options, a/answer, e/why}。"""
    src = RAW.get(str(n), '')
    best = []
    # 直接从源码定位 `const <name> = [`，用方括号配平取出整个数组字面量。
    # 不能靠 {@body ...} 的非贪婪匹配——body 里有嵌套花括号会提前截断。
    for vm in re.finditer(r'(?:const|let)\s+(\w+)\s*=\s*\[', src):
        start = vm.end()-1; depth = 0; i = start; instr = False; qch = ''
        while i < len(src):
            c = src[i]
            if instr:
                if c == '\\': i += 2; continue
                if c == qch: instr = False
            else:
                if c in '"\'': instr = True; qch = c
                elif c == '[': depth += 1
                elif c == ']':
                    depth -= 1
                    if depth == 0: break
            i += 1
        arr = src[start:i+1]
        # 只认「问题 + 选项 + 答案」形状的对象，避免把 tasks / docs 等数组误判为题目
        objs = re.findall(r'\{([^{}]*)\}', arr)
        items = []
        for obj in objs:
            fields = {}
            # 键名可能带引号（同一课里 "q"/"o" 与 q/o 混写），统一去掉引号再判字段名
            for fm in re.finditer(r'("?\w+"?)\s*:\s*("(?:[^"\\]|\\.)*"|\[[^\]]*\]|-?[\d.]+)', obj):
                k, v = fm.group(1).strip('"'), fm.group(2)
                if v.startswith('"'):
                    try: val = json.loads(v)
                    except Exception: val = v.strip('"')
                elif v.startswith('['):
                    val = []
                    for ov in re.findall(r'"((?:[^"\\]|\\.)*)"', v):
                        try: val.append(json.loads('"' + ov + '"'))
                        except Exception: val.append(ov)
                else:
                    val = v
                fields[k] = val
            q = fields.get('q')
            options = fields.get('o') or fields.get('options') or fields.get('opts') or []
            a = fields.get('a', fields.get('answer'))
            exp = fields.get('e') or fields.get('why') or fields.get('explanation') or ''
            if isinstance(q, str) and isinstance(options, list) and len(options) >= 2 and a is not None:
                items.append({'q': q, 'options': options, 'answer': a, 'why': exp})
        if len(items) > len(best): best = items
    return best

STOP_PREFIX = ('请注意', '实践局限', '本节', '这一', '上述', '以上', '提示：', '注意：')

def build_summary(md, title):
    """自动提炼本课速览：取正文前几个信息密度高的段落 + 学习目标条目。"""
    _, body = parse_frontmatter(md)
    # 提取学习目标
    goals = []
    gm = re.search(r'##\s*[一二三四五六七八九十]+、学习目标\s*\n(.*?)(?=\n---|\n##\s)', body, re.S)
    if gm:
        goals = [g.strip() for g in re.findall(r'^[-*]\s+(.+)$', gm.group(1), re.M)]
    # 正文候选段落（跳过「学习时间/课程难度/API费用」等元信息碎片）
    paras = []
    for block in re.split(r'\n\s*\n', body):
        t = block.strip()
        if not t or t.startswith(('#', '|', '```', '-', '>', '$$', '<', '---')): continue
        if len(t) < 40 or len(t) > 400: continue
        if t in ('学习时间', '课程难度', 'API 费用') or re.fullmatch(r'\*\*[^*]+\*\*', t): continue
        if t.startswith('基础理论篇') or t.startswith('第 ') and '课' in t[:12]: continue
        clean = re.sub(r'[*`]', '', t).strip()
        if len(clean) > 30 and not any(x in clean for x in ('提交', '下载', '下一课')):
            para = re.sub(r'\s+', ' ', clean)
            # 首句优先，控制长度
            sentences = re.split(r'(?<=[。！？])', para)
            candidates = [x for x in sentences if len(x) >= 20]
            if candidates:
                para = ''.join(candidates[:2])
            if len(para) > 160: para = para[:157] + '…'
            paras.append(para)
        if len(paras) >= 3: break
    # 用目标作为要点兜底
    if not goals:
        gm2 = re.search(r'完成本节课后，你应该能够：\s*\n(.*?)(?=\n---|\n##\s)', body, re.S)
        if gm2: goals = [g.strip() for g in re.findall(r'^[-*]\s+(.+)$', gm2.group(1), re.M)]
    if not goals:
        goals = paras[:3]
    return paras[:3], [g for g in goals if g][:5]

# ---------------------------------------------------------------- 页面模板

CSS = """
:root{--bg:#f7f8fa;--panel:#fff;--t1:#1a1d24;--t2:#414754;--t3:#7c8492;--accent:#2563eb;--accent-bg:rgba(37,99,235,.08);--border:#e2e5ea;--code:#f4f6f9;--ok:#16a34a;--no:#dc2626;--cs0:#2563eb;--cs1:#d97706;--cs2:#7c3aed;--cs3:#0a7d33}
/* DIL widget（滑块 / 分段 / 进度条）的 --d-* 变量，跟随页面明暗主题 */
:root{--d-bg:var(--bg);--d-panel:var(--panel);--d-panel2:#f1f3f6;--d-border:var(--border);--d-t1:var(--t1);--d-t2:var(--t2);--d-t3:var(--t3);--d-accent:var(--accent);--d-accent-bg:rgba(37,99,235,.08);--d-track:#dfe3ea;--d-code-bg:var(--code);--d-unit:6px}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--t1);font:15px/1.75 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",system-ui,sans-serif}
.wrap{max-width:860px;margin:0 auto;padding:28px 24px 80px}
nav.crumb{font-size:12px;color:var(--t3);margin-bottom:22px}
nav.crumb a{color:var(--t3);text-decoration:none}nav a:hover{color:var(--accent)}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
h1{font-size:27px;line-height:1.35;margin:6px 0 14px}
h2{font-size:21px;margin:32px 0 12px;padding-bottom:8px;border-bottom:1px solid var(--border)}
h3{font-size:17px;margin:24px 0 8px}
h4{font-size:15px;margin:18px 0 6px;color:var(--t2)}
p{margin:11px 0;line-height:1.85}
.meta{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 24px;font-size:12px;color:var(--t3)}
.meta span{background:var(--panel);border:1px solid var(--border);border-radius:999px;padding:3px 11px}
.tldr{background:var(--panel);border:1px solid var(--border);border-left:3px solid var(--accent);border-radius:10px;padding:14px 18px;margin:0 0 28px}
.tldr h2{margin:0 0 8px;border:0;padding:0;font-size:16px}
.tldr ul{margin:6px 0 0;padding-left:20px}
pre{background:var(--code);border:1px solid var(--border);border-radius:10px;padding:14px 16px;overflow-x:auto;font-size:12.5px;line-height:1.6}
code{font-family:"SF Mono",Menlo,Consolas,monospace}
/* 代码块容器：顶部工具栏（语言标签 + 复制）+ 左侧行号栏 */
.codewrap{margin:16px 0;border:1px solid var(--border);border-radius:10px;overflow:hidden;background:var(--code)}
.codebar{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:6px 10px 6px 13px;background:var(--panel);border-bottom:1px solid var(--border)}
.codelang{font-size:11px;letter-spacing:.4px;color:var(--t3);text-transform:lowercase;font-family:"SF Mono",Menlo,Consolas,monospace}
.copybtn{background:transparent;border:1px solid var(--border);color:var(--t3);border-radius:6px;padding:3px 10px;font-size:11px;cursor:pointer;font-family:inherit;transition:all .12s}
.copybtn:hover{color:var(--accent);border-color:var(--accent);background:rgba(37,99,235,.08)}
.copybtn.done{color:#16a34a;border-color:rgba(22,163,74,.45)}
.codebody{display:flex;align-items:stretch;overflow-x:auto}
.codegutter{flex:0 0 auto;padding:12px 9px 12px 13px;text-align:right;color:var(--t3);opacity:.5;font-family:"SF Mono",Menlo,Consolas,monospace;font-size:12.5px;line-height:1.6;user-select:none;-webkit-user-select:none;border-right:1px solid var(--border);white-space:pre}
.codegutter span{display:block;font-variant-numeric:tabular-nums}
.codebody pre.code{margin:0;border:0;border-radius:0;background:transparent;padding:12px 16px;overflow:visible;flex:1 1 auto;min-width:0}
p code,li code{background:var(--code);border-radius:4px;padding:1px 5px;font-size:.9em}
.table-wrap{overflow-x:auto;margin:16px 0}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{border:1px solid var(--border);padding:8px 11px;text-align:left;vertical-align:top}
th{background:var(--code);font-weight:600}
blockquote{border-left:3px solid var(--accent);margin:14px 0;padding:6px 16px;color:var(--t2);background:var(--panel)}
.math-block{background:var(--code);border-radius:8px;padding:10px 14px;margin:14px 0;font-family:"SF Mono",Menlo,monospace;font-size:13px;white-space:pre-wrap}
.math-block .katex-display{margin:0}
.math-inline{color:var(--t1)}
.mermaid{background:var(--panel);border:1px solid var(--border);border-radius:10px;padding:14px;margin:16px 0;overflow-x:auto;text-align:center}
.mermaid svg{display:block;max-width:100%;height:auto;margin:0 auto}
.chart-card{background:var(--panel);border:1px solid var(--border);border-radius:10px;padding:12px 14px 6px;margin:16px 0}
.chart-card svg{display:block;width:100%;height:auto}
.chart-grid{stroke:var(--border);stroke-width:1}
.chart-axis{stroke:var(--t3);stroke-width:1}
.chart-label{fill:var(--t2);font-size:11px}
.chart-value{fill:var(--t1);font-size:10px}
.chart-legend-text{fill:var(--t2);font-size:11px}
.chart-s0{fill:var(--cs0);stroke:var(--cs0)}.chart-s1{fill:var(--cs1);stroke:var(--cs1)}.chart-s2{fill:var(--cs2);stroke:var(--cs2)}.chart-s3{fill:var(--cs3);stroke:var(--cs3)}
.chart-data{margin:8px 0 10px;font-size:12px;color:var(--t3)}
.chart-data summary{cursor:pointer;color:var(--accent)}
.chart-data .table-wrap{margin-top:8px}
.diagram{background:var(--panel);border:1px solid var(--border);border-radius:10px;padding:14px;margin:16px 0;overflow-x:auto}
.diagram svg{display:block;width:100%;max-width:680px;height:auto;margin:0 auto}
.quiz.widget{margin:24px 0}
.quiz .d-card{padding:18px 20px}
.quiz h2{margin:0 0 6px;font-size:16px}
.quiz-hint{font-size:12.5px;color:var(--d-t3);margin:0 0 12px}
.quiz-q-title{font-weight:600;color:var(--d-t1);font-size:14px;margin:12px 0 4px}
.quiz .d-radiogroup{gap:5px;margin:8px 0 10px}
.quiz .d-choice{cursor:pointer;font-size:13px}
.quiz .d-choice:hover{border-color:var(--d-accent)}
.quiz .d-divider{margin:14px 0}
.quiz-reveal,.quiz-result{display:none}
.quiz.submitted .quiz-reveal{display:block}
.quiz.submitted .quiz-result{display:block}
.quiz.submitted .quiz-submit{display:none}
.quiz-verdict{display:block;font-size:12.5px;font-weight:600;margin:4px 0 2px}
.quiz-verdict.ok{color:var(--ok)}
.quiz-verdict.no{color:var(--no)}
.quiz .d-caption{text-align:left;margin:4px 0 0;font-size:12px;color:var(--d-t2);line-height:1.7}
.quiz .d-btn{cursor:pointer}
.quiz .d-btn:disabled{cursor:not-allowed}
.quiz-result .d-title{text-align:left}
.quiz-score{color:var(--d-t1);font-weight:700}
.pager{display:flex;justify-content:space-between;gap:12px;margin-top:36px;padding-top:18px;border-top:1px solid var(--border);font-size:13px}
footer{margin-top:36px;padding-top:18px;border-top:1px solid var(--border);font-size:12px;color:var(--t3)}
/* ---- DIL widget 静态快照样式（与阅读器同源，作用范围限 .widget） ---- */
.widget{margin:18px 0}
.widget svg{display:block;max-width:100%;height:auto;margin:6px auto}
.widget .d-box{border-radius:12px;padding:12px;margin:8px 0}
.widget .d-card{background:var(--d-panel);border:1px solid var(--d-border);padding:16px}
.widget .d-box.d-border{border:1px solid var(--d-border)}
.widget .d-box.d-bar{display:flex;flex-direction:row;align-items:stretch;padding:0;margin:0;box-sizing:border-box;overflow:hidden;flex-shrink:0}
.widget .d-box.d-bar>.d-box{padding:0;margin:0;border-radius:0;box-sizing:border-box;flex-shrink:0;align-self:stretch}
.widget .d-box.d-dot{padding:0;margin:0;box-sizing:border-box;flex-shrink:0}
.widget .d-box.d-col{padding:0;margin:0;min-width:0}
.widget .d-box.d-col .d-p{margin:0}
.widget .d-box.d-col .d-caption{text-align:left;margin:2px 0 0}
.widget .d-box.d-center p.d-p{margin:0}
.widget .d-box.d-center .d-icon{display:block;line-height:1}
.widget .d-row{display:flex;gap:10px;align-items:center;margin:8px 0}
.widget .d-grid{display:grid;gap:10px;margin:12px 0}
.widget .d-grid-item{background:var(--d-panel2);border-radius:9px;padding:12px;text-align:center}
.widget .d-caption{font-size:11.5px;color:var(--d-t3);margin:6px 0;text-align:center}
.widget .d-title{font-weight:700;margin:6px 0;text-align:center;color:var(--d-t1)}
.widget .d-badge{display:inline-block;background:var(--d-accent-bg);color:var(--d-accent);border:1px solid rgba(110,168,254,.3);border-radius:999px;padding:2px 10px;font-size:11px;font-weight:600}
.widget .d-label{font-size:12px;color:var(--d-t2);font-weight:600}
.widget .d-divider{border:0;border-top:1px solid var(--d-border);margin:14px 0}
.widget .d-icon{font-size:1.1em}
.widget .d-list{margin:10px 0;padding-left:22px}
.widget .d-list li{margin:5px 0}
.widget .d-chart{background:var(--d-panel2);border:1px solid var(--d-border);border-radius:12px;padding:14px 16px 12px;margin:16px 0;color:var(--d-t2)}
.widget .d-chart svg{max-width:100%;width:100%;height:auto;display:block;margin:0;overflow:visible}
.widget .d-chart-legends{display:flex;flex-wrap:wrap;gap:14px;justify-content:center;margin-top:10px;font-size:11.5px;color:var(--d-t2)}
.widget .d-chart-legend{display:inline-flex;align-items:center;gap:6px}
.widget .d-chart-legend i{width:10px;height:10px;border-radius:3px;display:inline-block}
.widget .d-btn{background:var(--d-accent);color:#0a0e16;border:0;border-radius:8px;padding:8px 18px;font-size:13px;font-weight:650;cursor:default}
.widget .d-btn:disabled{background:var(--d-panel2);color:var(--d-t3)}
.widget .d-btn-outline{background:transparent;color:var(--d-accent);border:1px solid var(--d-accent)}
.widget .d-btn-block{width:100%;display:flex;align-items:center;justify-content:center;gap:7px}
.widget .d-choice{display:flex;gap:10px;align-items:flex-start;padding:7px 10px;border:1px solid var(--d-border);border-radius:8px;margin:5px 0;color:var(--d-t2)}
.widget .d-choice.sel{background:var(--d-accent-bg);border-color:var(--d-accent);color:var(--d-t1)}
.widget .d-radio-dot,.widget .d-check-box{flex:0 0 15px;width:15px;height:15px;border:1.5px solid var(--d-t3);border-radius:50%;margin-top:3px}
.widget .d-check-box{border-radius:4px}
.widget .d-choice.sel .d-radio-dot{background:var(--d-accent);border-color:var(--d-accent);box-shadow:inset 0 0 0 3px var(--d-panel)}
.widget .d-choice.sel .d-check-box{background:var(--d-accent);border-color:var(--d-accent)}
.widget .d-choice.d-check{border-color:transparent;background:transparent;padding:3px 0;margin:4px 0}
.widget .d-choice.d-check.sel{background:transparent;border-color:transparent;color:var(--d-t1)}
.widget .d-seg{display:inline-flex;gap:4px;padding:3px;margin:10px 0;background:var(--d-panel2);border:1px solid var(--d-border);border-radius:9px;flex-wrap:wrap}
.widget .d-seg-btn{background:transparent;border:0;color:var(--d-t3);padding:6px 14px;border-radius:7px;font-size:12.5px;font-family:inherit;font-weight:500;white-space:nowrap}
.widget .d-seg-btn.sel{background:var(--d-panel);color:var(--d-t1);font-weight:650;box-shadow:0 1px 3px rgba(0,0,0,.12)}
.widget .d-check-dot{position:relative}
.widget .d-choice.sel .d-check-dot::after{content:"";position:absolute;left:4px;top:1px;width:4px;height:8px;border:solid var(--d-panel);border-width:0 2px 2px 0;transform:rotate(42deg)}
.widget .d-slider-wrap{position:relative;margin:10px 0 22px;padding-top:2px}
.widget .d-slider-top{display:flex;justify-content:flex-end;margin-bottom:2px}
.widget .d-slider-readout{font-variant-numeric:tabular-nums;font-weight:700;color:var(--d-accent);font-size:14px;background:var(--d-accent-bg);border:1px solid rgba(110,168,254,.3);border-radius:6px;padding:1px 9px;min-width:44px;text-align:center}
.widget .d-slider-input{-webkit-appearance:none;appearance:none;width:100%;height:6px;border-radius:999px;outline:none;
  background:linear-gradient(90deg,var(--d-accent) 0%,var(--d-accent) var(--fill,0%),var(--d-track) var(--fill,0%),var(--d-track) 100%);margin:8px 0 4px}
.widget .d-slider-input::-webkit-slider-thumb{-webkit-appearance:none;appearance:none;width:18px;height:18px;border-radius:50%;background:#fff;border:3px solid var(--d-accent);box-shadow:0 1px 4px rgba(0,0,0,.4)}
.widget .d-slider-input::-moz-range-thumb{width:14px;height:14px;border-radius:50%;background:#fff;border:3px solid var(--d-accent)}
.widget .d-slider-marks{position:relative;height:16px;margin-top:2px}
.widget .d-slider-mark{position:absolute;transform:translateX(-50%);font-size:10.5px;color:var(--d-t3);white-space:nowrap}
.widget .d-slider-mark::before{content:"";position:absolute;left:50%;top:-6px;width:1px;height:4px;background:var(--d-t3)}
.widget .d-p{margin:6px 0;color:var(--d-t1)}
.widget strong{color:var(--d-t1)}
.widget .d-checkbox{cursor:default}
.widget .d-radiogroup{display:flex;flex-direction:column;gap:4px;margin:8px 0}
.widget .d-field,.widget .d-input{width:100%;background:var(--d-panel2);border:1px solid var(--d-border);border-radius:8px;padding:9px 12px;color:var(--d-t1);font-family:inherit;font-size:13.5px;line-height:1.6}
.widget .d-textarea{resize:vertical;min-height:62px;display:block}
.widget .d-select{width:100%;appearance:none;cursor:default;padding:9px 12px;font-size:13.5px;color:var(--d-t1);background:var(--d-panel2);border:1px solid var(--d-border);border-radius:8px}
.widget .d-table{border-collapse:collapse;width:100%;font-size:13.5px;margin:10px 0}
.widget .d-table th,.widget .d-table td{border:1px solid var(--d-border);padding:8px 11px;text-align:left;vertical-align:top}
.widget .d-table th{background:var(--d-panel2);font-weight:600;color:var(--d-t1)}
.widget .d-btn-ghost{background:transparent;color:var(--d-t2);border:1px solid var(--d-border)}
.widget .d-cond{display:block}
.widget .d-cond-t,.widget .d-cond-f{display:block}
.widget .d-box.d-theme-dark{--d-t1:#e6e8ee;--d-t2:#b6bcc9;--d-t3:#8b93a3;--d-accent:#6ea8fe;--d-accent-bg:rgba(110,168,254,.12);--d-panel:#1d2129;--d-panel2:#232833;--d-border:#3b4250;color:var(--d-t1)}
@media(prefers-color-scheme:dark){:root{--bg:#0f1115;--panel:#171a21;--t1:#e6e8ee;--t2:#b6bcc9;--t3:#8b93a3;--accent:#6ea8fe;--accent-bg:rgba(110,168,254,.12);--border:#2a2f3a;--code:#0b0d12;--ok:#4ade80;--no:#f87171;--cs0:#6ea8fe;--cs1:#ffb454;--cs2:#c792ea;--cs3:#7ee0a1;--d-bg:#0f1115;--d-panel:#171a21;--d-panel2:#1d2129;--d-border:#2a2f3a;--d-t1:#e6e8ee;--d-t2:#b6bcc9;--d-t3:#8b93a3;--d-accent:#6ea8fe;--d-accent-bg:rgba(110,168,254,.12);--d-track:#343a46;--d-code-bg:#0b0d12}}
/* 主题切换：与首页 / 阅读器共享 localStorage 的 `dil-theme`。
   body.light / body.dark 特异性高于 :root，能覆盖系统偏好；无 JS 时仍自动跟随系统。 */
body.light{--bg:#f7f8fa;--panel:#fff;--t1:#1a1d24;--t2:#414754;--t3:#7c8492;--accent:#2563eb;--accent-bg:rgba(37,99,235,.08);--border:#e2e5ea;--code:#f4f6f9;--ok:#16a34a;--no:#dc2626;--cs0:#2563eb;--cs1:#d97706;--cs2:#7c3aed;--cs3:#0a7d33;--d-bg:#f7f8fa;--d-panel:#fff;--d-panel2:#f1f3f6;--d-border:#e2e5ea;--d-t1:#1a1d24;--d-t2:#414754;--d-t3:#7c8492;--d-accent:#2563eb;--d-accent-bg:rgba(37,99,235,.08);--d-track:#dfe3ea;--d-code-bg:#f4f6f9}
body.dark{--bg:#0f1115;--panel:#171a21;--t1:#e6e8ee;--t2:#b6bcc9;--t3:#8b93a3;--accent:#6ea8fe;--accent-bg:rgba(110,168,254,.12);--border:#2a2f3a;--code:#0b0d12;--ok:#4ade80;--no:#f87171;--cs0:#6ea8fe;--cs1:#ffb454;--cs2:#c792ea;--cs3:#7ee0a1;--d-bg:#0f1115;--d-panel:#171a21;--d-panel2:#1d2129;--d-border:#2a2f3a;--d-t1:#e6e8ee;--d-t2:#b6bcc9;--d-t3:#8b93a3;--d-accent:#6ea8fe;--d-accent-bg:rgba(110,168,254,.12);--d-track:#343a46;--d-code-bg:#0b0d12}
/* ---- 课程目录侧栏 / 顶栏：与阅读器 #sidebar、#topbar 同一套视觉语言 ---- */
#app{display:flex;min-height:100vh}
#sidebar{position:fixed;top:0;bottom:0;left:0;width:270px;z-index:30;display:flex;flex-direction:column;
  background:var(--panel);border-right:1px solid var(--border);overflow:hidden}
.sb-head{padding:18px 18px 12px;border-bottom:1px solid var(--border)}
.sb-head h1{font-size:15px;margin:0 0 4px;font-weight:700;letter-spacing:.2px}
.sb-head .sub{font-size:11px;color:var(--t3)}
.sb-head h1 a{color:var(--t1)}
.search-wrap{margin:12px 14px 6px;position:relative}
.search-wrap input{width:100%;background:var(--code);border:1px solid var(--border);border-radius:8px;
  color:var(--t1);padding:8px 10px 8px 30px;font-size:13px;outline:none;font-family:inherit}
.search-wrap input:focus{border-color:var(--accent)}
.search-wrap::before{content:"⌕";position:absolute;left:10px;top:6px;color:var(--t3);font-size:16px}
#nav{position:relative;overflow-y:auto;flex:1;padding:6px 8px 20px}
.wk-title{font-size:11px;color:var(--t3);letter-spacing:.6px;margin:16px 10px 6px;font-weight:600}
.nav-item{display:flex;gap:8px;align-items:baseline;padding:6px 10px;border-radius:7px;
  font-size:12.5px;color:var(--t2);text-decoration:none;transition:background .12s}
.nav-item:hover{background:var(--code);color:var(--t1);text-decoration:none}
.nav-item.active{background:var(--accent-bg);color:var(--accent);font-weight:600}
.nav-item .num{font-variant-numeric:tabular-nums;color:var(--t3);min-width:26px;font-size:11px}
.nav-item.active .num{color:var(--accent)}
.nav-item[hidden],.wk-title[hidden]{display:none}
.sb-foot{padding:10px 14px;border-top:1px solid var(--border);font-size:11.5px;color:var(--t3)}
.sb-foot a{color:var(--t2)}
#sb-mask{display:none}
#main{flex:1;min-width:0;margin-left:270px}
#topbar{height:46px;border-bottom:1px solid var(--border);display:flex;align-items:center;gap:10px;
  padding:0 20px;background:var(--bg);position:sticky;top:0;z-index:20}
#topbar .crumb{font-size:12px;color:var(--t3);flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.icon-btn{background:var(--code);border:1px solid var(--border);color:var(--t2);border-radius:7px;
  padding:5px 11px;font-size:12px;cursor:pointer;font-family:inherit;text-decoration:none;white-space:nowrap}
.icon-btn:hover{border-color:var(--accent);color:var(--accent);text-decoration:none}
.icon-btn.disabled{opacity:.35;cursor:default}
.icon-btn.disabled:hover{border-color:var(--border);color:var(--t2)}
.sb-toggle{display:none}
.wrap{max-width:860px;margin:0 auto;padding:28px 40px 80px}
@media(max-width:960px){
  #sidebar{transform:translateX(-100%);transition:transform .2s;box-shadow:8px 0 28px rgba(0,0,0,.18)}
  #app.sb-open #sidebar{transform:none}
  #main{margin-left:0}
  .sb-toggle{display:inline-block}
  #app.sb-open #sb-mask{display:block;position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:25}
  #topbar{padding:0 12px;gap:8px}
  .wrap{padding:24px 20px 70px}
}
"""

PAGE = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}｜{site_name}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<link rel="stylesheet" href="{katex_css}">
<link rel="stylesheet" href="{hljs_css}">
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<style>{css}</style>
<script type="application/ld+json">{ld}</script>
</head>
<body>
<div id="app">
<aside id="sidebar" aria-label="课程目录">
  <div class="sb-head"><h1><a href="{home}">AI Agent 从零到企业实战</a></h1>
    <div class="sub">完整 84 课 · 12 周 · 静态课页</div></div>
  <div class="search-wrap"><input id="search" type="search" placeholder="搜索课程标题 / 编号…" aria-label="搜索课程"></div>
  <nav id="nav">{sidebar}</nav>
  <div class="sb-foot"><a href="{home}">课程首页</a> · <a href="{reader}">交互式阅读器</a> · <a href="../../glossary.html">概念索引</a></div>
</aside>
<div id="sb-mask"></div>
<div id="main">
<div id="topbar">{topbar}</div>
<div id="content">
<div class="wrap">
<nav class="crumb"><a href="{home}">首页</a> / <a href="{home}#week-{w}">第 {w} 周 · {week_name}</a> / 第 {n:02d} 课</nav>
<h1>{h1}</h1>
<div class="meta"><span>第 {n:02d} / 84 课</span><span>难度 {level}</span><span>API 费用 {cost}</span><span>作者 {author_link}</span></div>
{tldr}
<article>{body}</article>
{quiz}
<div class="pager">{prev_link}{next_link}</div>
<p style="margin-top:18px"><a href="{reader}">→ 打开交互式阅读器（滑块、自测、图表完整体验）</a> · <a href="{md_rel}">本课 Markdown 原文</a></p>
<footer>作者：{author_link} · 内容协议 <a href="{license_url}">CC BY-NC-SA 4.0</a> · <a href="{home}">课程首页</a></footer>
</div>
</div>
</div>
</div>
<script defer src="{hljs_js}"></script>
<script src="{katex_js}"></script>
<script>
if (window.katex) {{
  document.querySelectorAll('.math-block code').forEach(function(el) {{
    var tex = el.textContent;
    try {{ katex.render(tex, el.parentElement, {{displayMode:true, throwOnError:false, trust:false}}); }}
    catch (e) {{ el.parentElement.textContent = tex; }}
  }});
  document.querySelectorAll('.math-inline').forEach(function(el) {{
    var tex = el.textContent;
    try {{ katex.render(tex, el, {{displayMode:false, throwOnError:false, trust:false}}); }}
    catch (e) {{ el.textContent = tex; }}
  }});
}}

(function(){{
  // 只高亮 bundle 已注册的语言；mermaid / promql / csv 等留给原样文本，避免误判。
  var supported = {{python:1,bash:1,json:1,sql:1,yaml:1,http:1,dockerfile:1,xml:1}};
  // 行号必须在语法高亮之后生成：hljs 会重建 <code> 的 DOM，先编号会被冲掉。
  function fillGutter(wrap){{
    var code = wrap.querySelector('code');
    var gutter = wrap.querySelector('.codegutter');
    if (!code || !gutter) return;
    var text = code.textContent.replace(/\\n+$/, '');
    var lineCount = Math.max(1, text.split('\\n').length);
    if (gutter.childElementCount === lineCount) return;
    var html = '';
    for (var i = 1; i <= lineCount; i++) html += '<span>' + i + '</span>';
    gutter.innerHTML = html;
  }}
  function highlightCode(){{
    document.querySelectorAll('.codewrap').forEach(function(wrap){{
      var el = wrap.querySelector('code');
      if (!el) return;
      if (el.dataset.highlighted !== 'yes' && window.hljs && window.hljs.highlightElement) {{
        var m = /language-([\\w-]+)/.exec(el.className);
        var lang = m ? m[1].toLowerCase() : '';
        if (supported[lang]) {{
          try {{ window.hljs.highlightElement(el); el.dataset.highlighted = 'yes'; }} catch (e) {{}}
        }}
      }}
      fillGutter(wrap);
    }});
  }}
  // 复制按钮：用 textContent 取原文（高亮只增加 span，不改变文本），
  // 非安全上下文下 clipboard API 不可用时回退到 execCommand。
  function bindCopy(){{
    document.querySelectorAll('.copybtn').forEach(function(btn){{
      if (btn.dataset.bound === '1') return;
      btn.dataset.bound = '1';
      btn.addEventListener('click', function() {{
        var wrap = btn.closest('.codewrap');
        var code = wrap && wrap.querySelector('code');
        if (!code) return;
        var text = code.textContent.replace(/\\n+$/, '');
        var done = function(ok) {{
          btn.textContent = ok ? '已复制' : '复制失败';
          btn.classList.toggle('done', ok);
          clearTimeout(btn.__t);
          btn.__t = setTimeout(function(){{ btn.textContent = '复制'; btn.classList.remove('done'); }}, 1600);
        }};
        if (navigator.clipboard && navigator.clipboard.writeText) {{
          navigator.clipboard.writeText(text).then(function(){{ done(true); }}, function(){{ done(false); }});
        }} else {{
          try {{
            var ta = document.createElement('textarea');
            ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
            document.body.appendChild(ta); ta.select();
            done(document.execCommand('copy')); ta.remove();
          }} catch (e) {{ done(false); }}
        }}
      }});
    }});
  }}
  document.addEventListener('DOMContentLoaded', function(){{ highlightCode(); bindCopy(); }});
  window.addEventListener('load', function(){{ highlightCode(); bindCopy(); }});
}})();

(function(){{
  // 课后自测：与阅读器一致 —— 选完所有题才可提交，提交后才展开答案与解析。
  // 答案文本本身已由服务端直出（.quiz-reveal 仅 CSS 隐藏），不靠 JS 生成内容。
  function initQuiz(){{
    var quiz = document.querySelector('section.quiz[data-quiz]');
    if (!quiz || quiz.dataset.bound === '1') return;
    quiz.dataset.bound = '1';
    var groups = [].slice.call(quiz.querySelectorAll('.d-radiogroup'));
    var submit = quiz.querySelector('.quiz-submit .d-btn');
    var reset = quiz.querySelector('.quiz-result .d-btn');
    var score = quiz.querySelector('.quiz-score');
    function picked(g){{
      var c = g.querySelector('.d-choice.sel');
      return c ? c.dataset.rval : null;
    }}
    function sync(){{
      if (submit) submit.disabled = groups.some(function(g){{ return picked(g) === null; }});
    }}
    groups.forEach(function(g){{
      g.querySelectorAll('.d-choice').forEach(function(ch){{
        ch.addEventListener('click', function(){{
          g.querySelectorAll('.d-choice').forEach(function(x){{ x.classList.remove('sel'); }});
          ch.classList.add('sel');
          sync();
        }});
      }});
    }});
    if (submit) submit.addEventListener('click', function(){{
      if (submit.disabled) return;
      var right = 0;
      quiz.querySelectorAll('.quiz-q').forEach(function(q){{
        var g = q.querySelector('.d-radiogroup');
        var v = g ? picked(g) : null;
        var ok = v !== null && String(v) === String(q.dataset.answer);
        if (ok) right++;
        var el = q.querySelector('.quiz-verdict');
        if (el){{
          el.textContent = ok ? '回答正确' : (el.dataset.fallback || '');
          el.className = 'quiz-verdict ' + (ok ? 'ok' : 'no');
        }}
      }});
      if (score) score.textContent = String(right * 20) + ' 分';
      quiz.classList.add('submitted');
    }});
    if (reset) reset.addEventListener('click', function(){{
      quiz.classList.remove('submitted');
      groups.forEach(function(g){{
        g.querySelectorAll('.d-choice').forEach(function(x){{ x.classList.remove('sel'); }});
      }});
      quiz.querySelectorAll('.quiz-verdict').forEach(function(el){{
        el.textContent = el.dataset.fallback || '';
        el.className = 'quiz-verdict no';
      }});
      if (score) score.textContent = '0 分';
      sync();
    }});
    sync();
  }}
  document.addEventListener('DOMContentLoaded', initQuiz);
  window.addEventListener('load', initQuiz);
}})();

(function(){{
  // 侧栏 / 顶栏：只做增强。84 课导航链接、正文、答案全部由服务端直出。
  var KEY='dil-theme';
  var app=document.getElementById('app');
  var body=document.body;
  var themeBtn=document.getElementById('themeBtn');
  function savedLight(){{
    try{{
      var v=localStorage.getItem(KEY);
      if(v==='light') return true;
      if(v==='dark') return false;
    }}catch(e){{}}
    // 未设置过主题时与首页 / 阅读器一致，默认深色（CSS 的 prefers-color-scheme
    // 只作为无 JS 场景的兜底）。
    return false;
  }}
  function applyTheme(light){{
    body.classList.toggle('light',light);
    body.classList.toggle('dark',!light);
    if(themeBtn) themeBtn.textContent=light?'☾ 深色':'☀ 浅色';
  }}
  applyTheme(savedLight());
  if(themeBtn) themeBtn.addEventListener('click',function(){{
    var light=!body.classList.contains('light');
    applyTheme(light);
    try{{ localStorage.setItem(KEY,light?'light':'dark'); }}catch(e){{}}
  }});
  window.addEventListener('storage',function(e){{ if(e.key===KEY) applyTheme(savedLight()); }});

  var menuBtn=document.getElementById('menuBtn');
  var mask=document.getElementById('sb-mask');
  function setOpen(v){{
    if(app) app.classList.toggle('sb-open',v);
    if(menuBtn) menuBtn.setAttribute('aria-expanded',v?'true':'false');
  }}
  if(menuBtn) menuBtn.addEventListener('click',function(){{
    setOpen(!app.classList.contains('sb-open'));
  }});
  if(mask) mask.addEventListener('click',function(){{ setOpen(false); }});
  document.addEventListener('keydown',function(e){{ if(e.key==='Escape') setOpen(false); }});

  var nav=document.getElementById('nav');
  var search=document.getElementById('search');
  if(nav && search) search.addEventListener('input',function(){{
    var q=search.value.trim().toLowerCase();
    var items=nav.querySelectorAll('.nav-item');
    for(var i=0;i<items.length;i++) items[i].hidden=!!q && items[i].textContent.toLowerCase().indexOf(q)<0;
    var titles=nav.querySelectorAll('.wk-title');
    for(var j=0;j<titles.length;j++){{
      var t=titles[j], el=t.nextElementSibling, any=false;
      while(el && el.classList && el.classList.contains('nav-item')){{
        if(!el.hidden){{ any=true; break; }}
        el=el.nextElementSibling;
      }}
      t.hidden=!any;
    }}
  }});
  // 当前课滚到侧栏视野中间：只滚侧栏，不动页面滚动位置。
  if(nav){{
    var active=nav.querySelector('.nav-item.active');
    if(active) nav.scrollTop=Math.max(0,active.offsetTop-nav.clientHeight/2);
  }}
}})();
</script>
<script type="module">
(function(){{
  var pres = [];
  document.querySelectorAll('code.language-mermaid').forEach(function(el){{
    if (el.parentElement && el.parentElement.tagName === 'PRE') pres.push(el.parentElement);
  }});
  if (!pres.length) return;
  // 2.5 MB 的 Mermaid 只在含图页面按需加载，其他 75 课不受影响。
  import('{mermaid_js}').then(function(){{
    var mermaid = window.mermaid;
    if (!mermaid) return;
    // 跟随页面当前主题（body 的 light/dark 类由主脚本按共享主题值设置）。
    var dark = !document.body.classList.contains('light');
    mermaid.initialize({{
      startOnLoad: false,
      securityLevel: 'strict',
      theme: dark ? 'dark' : 'default',
      themeVariables: {{
        background: dark ? '#171a21' : '#ffffff',
        primaryColor: dark ? '#1d2129' : '#f4f6f9',
        primaryTextColor: dark ? '#e6e8ee' : '#1a1d24',
        primaryBorderColor: dark ? '#3b4250' : '#cbd5e1',
        lineColor: dark ? '#8b93a3' : '#64748b',
        textColor: dark ? '#e6e8ee' : '#1a1d24',
        noteBkgColor: dark ? '#2a2f3a' : '#fff7cc',
        noteTextColor: dark ? '#e6e8ee' : '#4a3b00'
      }},
      flowchart: {{ curve: 'basis', htmlLabels: true }},
      sequence: {{ diagramMarginX: 12, diagramMarginY: 12, actorMargin: 48, noteMargin: 12 }}
    }});
    pres.forEach(function(pre){{
      var code = pre.querySelector('code');
      var div = document.createElement('div');
      div.className = 'mermaid';
      div.textContent = code ? code.textContent : pre.textContent;
      pre.replaceWith(div);
    }});
    mermaid.run({{ querySelector: '.mermaid' }}).catch(function(){{}});
  }}).catch(function(){{}});
}})();
</script>
</body>
</html>
'''

def qa_items(qs):
    """自测题条目：复用阅读器的 d-* 组件 DOM，答案与解析默认隐藏（提交后展开）。

    答案/解析文本仍由服务端直出在 HTML 里（仅 CSS 隐藏），保证 SEO/GEO 可抓取。
    """
    if not qs: return ''
    parts = []
    for idx, q in enumerate(qs, 1):
        a = q['answer']
        opts = q['options']
        try: ai = int(a)
        except Exception: ai = -1
        if 0 <= ai < len(opts):
            fallback = '正确答案：' + chr(65 + ai)
        else:
            fallback = '参考答案：' + html.escape(str(a))
        choices = ''.join(
            f'<label class="d-choice d-radio" data-rval="{j}"><span class="d-radio-dot"></span>'
            f'<span>{chr(65+j)}. {html.escape(str(o))}</span></label>'
            for j, o in enumerate(opts))
        why = html.escape(str(q['why'])).strip() if q['why'] else ''
        parts.append(
            f'<div class="quiz-q" data-answer="{ai}">'
            f'<div class="quiz-q-title">{idx}. {html.escape(str(q["q"]))}</div>'
            f'<div class="d-radiogroup" data-rgid="qz{idx}">{choices}</div>'
            f'<div class="quiz-reveal"><span class="quiz-verdict no"'
            f' data-fallback="{html.escape(fallback, quote=True)}">{html.escape(fallback)}</span>'
            + (f'<div class="d-caption">{why}</div>' if why else '')
            + '</div>'
            + ('<hr class="d-divider">' if idx < len(qs) else '')
            + '</div>')
    return '\n'.join(parts)

def quiz_controls():
    """提交 / 得分 / 重新答题控件，与阅读器 DIL 状态的两个分支一致。"""
    return (
        '<div class="quiz-submit"><button class="d-btn d-btn-block" type="button"'
        ' disabled>提交并查看答案</button></div>'
        '<div class="quiz-result"><div class="d-row" style="align-items:center">'
        '<div class="d-title quiz-score" style="font-size:1.55em;text-align:left">0 分</div>'
        '<div style="flex:1"></div>'
        '<button class="d-btn d-btn-outline" type="button">重新答题</button>'
        '</div></div>')

def qa_html(qs):
    """独立问答区块（找不到正文自测章节时的兜底，保留自己的标题）。"""
    items = qa_items(qs)
    if not items: return ''
    return ('<section class="quiz widget" data-quiz><div class="d-box d-card">'
            '<h2>课后自测 · 问答与解析</h2>'
            '<p class="quiz-hint">先独立完成以下五道题，再查看参考答案。</p>\n'
            + items + '\n' + quiz_controls() + '</div></section>')

def strip_widgets(html_str):
    """去掉 <div class="widget"> 快照（内部可嵌套 div），用于判断章节残片。"""
    out, i = [], 0
    while True:
        j = html_str.find('<div class="widget">', i)
        if j < 0:
            out.append(html_str[i:]); break
        out.append(html_str[i:j])
        k, depth = j, 0
        while k < len(html_str):
            o = html_str.find('<div', k)
            c = html_str.find('</div>', k)
            if o >= 0 and (c < 0 or o < c): depth += 1; k = o + 4
            elif c >= 0: depth -= 1; k = c + 6
            else: k = len(html_str)
            if depth == 0: break
        i = k
    return ''.join(out)

def inject_quiz(body_html, qs):
    """把问答放回正文「课后自测」章节，替换 DIL 组件降级后的残片文字。

    正文标题形如 <h2 ...>十一、课后知识自测</h2>，其后原交互组件被压成
    「提交并查看答案」之类的孤立文字；部分课还残留自测组件的 widget 快照。
    仅当剩余内容不含正文富内容时才替换，避免误伤已有内容。
    """
    # 清掉自测交互按钮降级后残留的孤立文字（少数课正文重复时会出现多处）
    body_html = body_html.replace('<p>提交并查看答案</p>', '')
    if not qs: return body_html, qa_html(qs)
    m = re.search(r'(<h2[^>]*>[^<]*自测[^<]*</h2>)([\s\S]*?)(?=<h2\b|<hr\b|\Z)', body_html)
    if not m: return body_html, qa_html(qs)
    residue = m.group(2)
    rest = strip_widgets(residue)
    rich = ('<figure', '<pre', '<svg', '<table', '<section', '<ul', '<ol',
            '<blockquote', '<codewrap', '<h2', '<h3')
    plain = re.sub(r'<[^>]+>', '', rest).strip()
    if any(t in rest for t in rich) or len(plain) > 120:
        return body_html, qa_html(qs)
    cut = m.start(1) + len(m.group(1))
    block = ('\n<section class="quiz widget" data-quiz><div class="d-box d-card">'
             '<p class="quiz-hint">先独立完成以下五道题，再查看参考答案。</p>\n'
             + qa_items(qs) + '\n' + quiz_controls() + '</div></section>\n')
    return body_html[:cut] + block + body_html[m.end():], ''

def lesson_href(target, cur_w):
    """从 lessons/week-XX/day-NN.html 出发到另一课的相对路径（跨周要带目录）。"""
    fname = f'day-{target["n"]:02d}.html'
    return fname if target['w'] == cur_w else f'../week-{target["w"]:02d}/{fname}'

def sidebar_html(cur):
    """课程目录侧栏：84 课链接全部服务端直出，按周分组，当前课高亮。

    不依赖 JS 生成内容，搜索引擎 / AI 爬虫可直接抓到全站导航；JS 仅负责
    搜索过滤、当前课滚入视野与窄屏抽屉。
    """
    parts, last_w = [], None
    for x in LESSONS:
        if x['w'] != last_w:
            last_w = x['w']
            parts.append(f'<div class="wk-title">第 {last_w} 周 · '
                         f'{html.escape(WEEK_NAMES.get(last_w, ""))}</div>')
        active = x['n'] == cur['n']
        aria = ' aria-current="page"' if active else ''
        parts.append(f'<a class="nav-item{" active" if active else ""}" '
                     f'href="{lesson_href(x, cur["w"])}"{aria}>'
                     f'<span class="num">{x["n"]:02d}</span>'
                     f'<span>{html.escape(x["title"])}</span></a>')
    return '\n'.join(parts)

def topbar_html(cur):
    """顶栏：目录按钮（窄屏）、课名、主题切换、上/下一课，与阅读器 #topbar 对齐。"""
    def nav(x, label):
        if not x: return f'<span class="icon-btn disabled">{label}</span>'
        return f'<a class="icon-btn" href="{lesson_href(x, cur["w"])}">{label}</a>'
    return ('<button class="icon-btn sb-toggle" id="menuBtn" type="button" '
            'aria-label="打开课程目录" aria-expanded="false">☰ 目录</button>'
            f'<div class="crumb">第 {cur["n"]}/84 课 · {html.escape(cur["title"])}</div>'
            '<button class="icon-btn" id="themeBtn" type="button">☀ 浅色</button>'
            + nav(BY_N.get(cur['n'] - 1), '← 上一课')
            + nav(BY_N.get(cur['n'] + 1), '下一课 →'))

def build_one(l, out_dir):
    n = l['n']; w = l['w']; title = l['title']
    md_path = os.path.join(BASE, l['file'])
    md = open(md_path, encoding='utf-8').read()
    meta, body_md = parse_frontmatter(md)
    # 去掉正文开头重复的一级标题与元信息块（页面模板已单独渲染），避免出现两个 h1。
    # 语料固定形态：# 标题 / 篇·日期 / 学习时间 / **60 分钟** / 课程难度 / **入门** / API 费用 / **0 元** / 正文
    blines = body_md.split('\n')
    start = 0
    for idx, ln in enumerate(blines):
        if ln.startswith('#'): continue
        t = ln.strip()
        if (not t or t in ('学习时间', '课程难度', 'API 费用') or
            re.fullmatch(r'\*\*\d+\s*分钟\*\*', t) or
            re.fullmatch(r'\*\*(入门|进阶|高级|中级)\*\*', t) or
            re.fullmatch(r'\*\*\d+\s*元\*\*', t) or
            re.match(r'^.*篇\s*·\s*\d{4}', t)):
            continue
        start = idx; break
    body_md = '\n'.join(blines[start:])
    paras, goals = build_summary(md, title)
    desc = ' '.join(paras)[:155] or f'第 {n} 课：{title}。{WEEK_NAMES.get(w, "")}'
    h1 = f'第 {n:02d} 课：{title}'
    tldr = ('<aside class="tldr"><h2>本课速览</h2><p>' + html.escape(' '.join(paras[:2])) +
            '</p><ul>' + ''.join(f'<li>{inline(g)}</li>' for g in goals[:4]) + '</ul></aside>')
    qs = extract_questions(n)
    prev_l = BY_N.get(n-1); next_l = BY_N.get(n+1)
    def mk(x, label):
        if not x: return ''
        # 跨周时上/下篇在别的 week 目录，必须用带目录的相对路径
        return f'<a href="{lesson_href(x, w)}">{label}</a>'
    prev_link = mk(prev_l, '← 上一篇') or '<span></span>'
    next_link = mk(next_l, '下一篇 →') or '<span></span>'
    url = f'{SITE}/lessons/week-{w:02d}/day-{n:02d}.html'
    ld = {
        '@context': 'https://schema.org', '@type': 'TechArticle',
        'headline': h1, 'description': desc,
        'author': {'@type': 'Organization', 'name': AUTHOR, 'url': AUTHOR_URL},
        'publisher': {'@type': 'Organization', 'name': AUTHOR, 'url': AUTHOR_URL},
        'inLanguage': 'zh-CN', 'url': url,
        'isPartOf': {'@type': 'Course', 'name': 'AI Agent 从零到企业实战',
                     'url': SITE + '/'},
        'license': SITE + '/CONTENT_LICENSE.md',
        'breadcrumb': {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': '首页', 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': f'第 {w} 周 · {WEEK_NAMES.get(w, "")}',
             'item': SITE + '/#week-' + str(w)},
            {'@type': 'ListItem', 'position': 3, 'name': h1, 'item': url}]},
    }
    body_html, quiz_html = inject_quiz(render_md(body_md), qs)
    page = PAGE.format(
        title=html.escape(h1), site_name='AI Agent 从零到企业实战',
        desc=html.escape(desc, quote=True), canonical=url, css=CSS,
        ld=json.dumps(ld, ensure_ascii=False), home=SITE + '/',
        w=w, week_name=html.escape(WEEK_NAMES.get(w, '')), n=n,
        h1=html.escape(h1), level=html.escape(meta.get('level', l.get('level', '入门'))),
        cost=html.escape(meta.get('api_cost', l.get('api_cost', '0 元'))),
        author=AUTHOR, author_link=AUTHOR_LINK, tldr=tldr, body=body_html,
        sidebar=sidebar_html(l), topbar=topbar_html(l),
        quiz=quiz_html, prev_link=prev_link, next_link=next_link,
        reader=SITE + '/reader.html#day-' + str(n),
        md_rel=html.escape(os.path.basename(l['file'])),
        license_url=SITE + '/CONTENT_LICENSE.md',
        katex_css='../../assets/katex_inline.css',
        katex_js='../../assets/katex.min.js',
        hljs_css='../../assets/hljs_inline.css',
        hljs_js='../../assets/hljs_bundle.js',
        mermaid_js='../../assets/mermaid_bundle.js')
    week_dir = os.path.join(out_dir, f'week-{w:02d}')
    os.makedirs(week_dir, exist_ok=True)
    out = os.path.join(week_dir, f'day-{n:02d}.html')
    open(out, 'w', encoding='utf-8').write(page)
    return out

def build_glossary(out_dir):
    """概念索引页：以 84 课核心概念为主体，附中英对照术语，便于实体消歧。"""
    entries = []
    for l in LESSONS:
        path = os.path.join(BASE, l['file'])
        paras, _ = build_summary(open(path, encoding='utf-8').read(), l['title'])
        definition = paras[0] if paras else ''
        if len(definition) > 150: definition = definition[:147] + '…'
        entries.append((l, definition))
    items = []
    last_w = None
    for l, definition in entries:
        if l['w'] != last_w:
            last_w = l['w']
            items.append(f'<h2 id="week-{last_w}">第 {last_w} 周 · {html.escape(WEEK_NAMES.get(last_w, ""))}</h2><ul>')
        href = f'lessons/week-{l["w"]:02d}/day-{l["n"]:02d}.html'
        items.append(f'<li><a href="{href}">{html.escape(l["title"])}</a>'
                     + (f'<div class="def">{html.escape(definition)}</div>' if definition else '') + '</li>')
        if l['n'] == len(LESSONS) or BY_N.get(l['n']+1) is None or BY_N[l['n']+1]['w'] != last_w:
            items.append('</ul>')
    content = '\n'.join(items)
    page = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI Agent 概念索引｜AI Agent 从零到企业实战</title>
<meta name="description" content="按 12 周整理的 84 个 AI Agent 核心概念索引，含大模型、Prompt、RAG、MCP、Agent 安全、评测与部署等术语的中文定义。">
<link rel="canonical" href="{SITE}/glossary.html">
<style>{CSS}</style></head><body><div class="wrap">
<nav class="crumb"><a href="{SITE}/">首页</a> / 概念索引</nav>
<h1>AI Agent 概念索引</h1>
<p class="d-p sub">按课程整理的 84 个核心概念，点击标题查看完整讲解与示例。</p>
{content}
<footer>作者：{AUTHOR_LINK} · <a href="{SITE}/">课程首页</a></footer>
</div></body></html>'''
    out = os.path.join(out_dir, 'glossary.html')
    open(out, 'w', encoding='utf-8').write(page)
    return out

def copy_shared_assets(dist_dir):
    """把 KaTeX / highlight.js 静态资源复制到站点 assets/，供静态课页相对引用。"""
    import shutil
    assets = os.path.join(dist_dir, 'assets')
    os.makedirs(assets, exist_ok=True)
    for name in ('katex_inline.css', 'katex.min.js', 'hljs_inline.css', 'hljs_bundle.js',
                 'mermaid_bundle.js'):
        src = os.path.join(BASE, 'vendor', name)
        dst = os.path.join(assets, name)
        if os.path.exists(src) and (not os.path.exists(dst) or
                                    os.path.getmtime(src) > os.path.getmtime(dst)):
            shutil.copyfile(src, dst)
    return assets

def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, 'dist', 'lessons')
    os.makedirs(out_dir, exist_ok=True)
    dist_dir = os.path.dirname(out_dir)
    copy_shared_assets(dist_dir)
    made = [build_one(l, out_dir) for l in LESSONS]
    total_q = sum(len(extract_questions(l['n'])) for l in LESSONS)
    print(f'生成静态课页: {len(made)} 篇, 自测问答 {total_q} 组 -> {out_dir}')
    print(f'生成概念索引: {build_glossary(dist_dir)}')

if __name__ == '__main__':
    main()
