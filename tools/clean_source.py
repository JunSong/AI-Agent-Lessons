#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""课程源文本的共用清洗规则。

为什么要共享：
  课程有两条产物路径，都从同一份 DIL 源出发——
    1. Markdown 课文  build_opensource.py  → lessons/*.md
    2. 交互式阅读器  build_reader.py       → reader.html
  清洗规则若只写在一条路径上，另一条就会残留"下一课预告""课程推送进度"
  这类会话噪音。两边共用本模块才能保证一致。

处理原则：
  · 整节删除只针对**确认整节都是噪音**的标题（归档/交付/预告类），
    删前先把节内的"今日自测参考答案"抢救出来。
  · 组件级删除针对用 <row>/<card>/<box> 包裹的进度信息，
    删整个组件块而不是删其中的文字行——否则会留下破碎的界面。
  · 含重要交互组件（slider / CodeBlock / chart / svg / onClick…）的容器
    不整块删除，只删其内部的噪音子组件。
  · 代码块（``` 围栏与 <CodeBlock>）内的内容一律不动。
"""
import re

# ---- 整节删除：确认整节为噪音的标题 ------------------------------------
NOISE_SECTION_TITLES = [
    '下一课预告',
    '归档',
    '交付记录',
    '交付状态',
    '交付报告',
    '交付情况',
    '下载与归档',
    '交付与归档',
    '归档与交付',
    'Markdown 交付',
    'Obsidian',
    '课程进度记录',
    '源码下载与归档',
    '归档目录',
    '文件归档',
    '本次交付',
]

# ---- 组件级删除：进度类组件块 ------------------------------------------
COMPACT_NOISE_KEYS = [
    '课程推送进度',
    '正文推送进度',
    '当前课程进度',
    '课程内容推送进度',
    '周课程推送进度',
    '课程进度与归档',
    '学习状态：未开始',
    '不代表实际学习',
    '推送进度',
    '已推送',
    '下一课预告',
]

# 含这些标记的容器视为"含重要内容"，删除时只动内部子组件
PROTECTED_MARKERS = [
    '<slider', '<CodeBlock', '<chart', '<Chart', '<svg',
    'onChange', 'onClick', '{@body', '<select', '<checkbox',
    '<radio', '<textarea', '<input', '**',
]

# ---- 行级删除：散落的会话噪音行（DIL 形态）-----------------------------
NOISE_LINE_PATTERNS = [
    r'^\s*\*\*课程进度记录[:：].*',
    r'^\s*本次已检查执行环境.*',
    r'^\s*另外，本次未成功完成.*',
    r'^\s*待归档文件[:：].*',
    r'^\s*本次未.*未达到约定的完整交付标准.*',
    r'^\s*\*\*本次(课程)?推进至第\d+课.*',
    r'^\s*\*\*.*(?:归档|交付|下载).*(?:未完成|待完成|尚未完成).*\*\*',
    r'^\s*\*\*第\s*\d+\s*课(?:已)?推送(?:完成)?.*\*\*',
    r'^\s*\*\*当前课程进度：第\d+课已推送.*\*\*',
    r'^\s*\*\*当前课程(?:推送)?进度[：:].*\*\*',
    r'^\s*\*\*当前课程推送进度[：:].*\*\*',
    r'^\s*\*\*课程推送进度[：:].*\*\*',
    r'^\s*\*\*第[一二三四五六七八九十\d]+周课程推送(?:结束)?[，,].*\*\*',
    r'^\s*\*\*(?:当前课程进度[：:])?\d+/84.*\*\*$',
    r'^\s*(?:当前)?课程(?:内容)?推送进度[：:].*',
    r'^\s*(?:累计)?推送\s*\d+.*',
    r'^\s*已推送\d+.*',
    r'^\s*正文推送进度.*',
    r'^\s*推送进度.*',
    r'^\s*剩余\d+节课程.*',
    r'^\s*第[一二三四五六七八九十\d]+周课程推送(?:结束)?[，,].*',
    r'^\s*课程(?:占比|覆盖进度).*',
    r'^\s*\d+(?:\.\d+)?%\s*[，,]\s*不代表实际学习完成[率度]。.*',
    r'^\s*以上为课程内容推送进度.*',
    r'^\s*第一周课程内容推送进度.*',
    r'^\s*[^\n]*?不代表实际学习(?:及作业)?完成(?:进度|情况)。*',
    r'^\s*待归档(?:根目录|路径|目标)[：:].*',
    r'^\s*归档根目录[：:].*',
    r'^\s*目标根目录[：:].*',
    r'^\s*归档目录[：:].*',
    r'^\s*\*\*待归档.*\*\*',
    r'^\s*本次归档.*',
    r'^\s*归档结果[：:].*',
    r'^\s*没有覆盖或修改已有的 Obsidian 文件.*',
    r'^\s*本次未能使用文件生成.*',
    r'^\s*已推送[\d.]+%的?课程[，,].*$',
    r'^\s*已推送[\d.]+%，.*$',
    r'^\s*[\d.]+%，实际学习.*$',
]

# 数值进度行（单独成行）
NOISE_VALUE_LINE = re.compile(
    r'^\s*\*?\*?(?:\d+\s*/\s*84(?:\s*[（(][^）)]*[）)])?'
    r'|\d{1,3}(?:\.\d+)?%|W(?:1[0-2]|[1-9]))\*?\*?\s*$')

# "预计学习时间：70 分钟｜学习状态：未开始" —— 学习时间已进 frontmatter
LEARN_STATE_TAIL = re.compile(r'\s*[｜|]\s*学习状态[：:]\s*未开始')

SANDBOX_LINK = re.compile(r'\]\(sandbox:/mnt/data/[^)]*\)')
SANDBOX_ONLY_LINE = re.compile(
    r'^\s*(?:[-*]\s*)?(?:\*\*)?(?:普通|完整|直接)?'
    r'(?:下载|源码|Python 实践源码)?(?:链接|文件)?\s*[：:]?\s*'
    r'(?:\*\*)?\[[^\]]*\]\(sandbox:/mnt/data/[^)]*\)'
    r'(?:\*\*)?\s*[。·]?\s*$')


# --------------------------------------------------------------------------
# 工具函数
# --------------------------------------------------------------------------

def _code_spans(text):
    """返回代码区间 [(start, end)]：``` 围栏与 <CodeBlock> 标签。"""
    spans = []
    for m in re.finditer(r'```[\s\S]*?```', text):
        spans.append((m.start(), m.end()))
    for m in re.finditer(r'<CodeBlock\b[\s\S]*?</CodeBlock>', text):
        spans.append((m.start(), m.end()))
    return spans


def _in_spans(pos, spans):
    return any(a <= pos < b for a, b in spans)


def _tag_blocks(text, tag):
    """返回 [(start, end)]：指定标签的完整块（含嵌套同名标签）。"""
    spans = []
    pattern = re.compile(r'<' + tag + r'\b[^>]*>')
    for m in pattern.finditer(text):
        depth = 1
        pos = m.end()
        open_re = re.compile(r'<' + tag + r'\b[^>]*>')
        close_re = re.compile(r'</' + tag + r'>')
        while depth > 0:
            no = open_re.search(text, pos)
            nc = close_re.search(text, pos)
            if nc is None:
                break
            if no and no.start() < nc.start():
                depth += 1
                pos = no.end()
            else:
                depth -= 1
                pos = nc.end()
        spans.append((m.start(), pos))
    return spans


def _has_protected(block):
    return any(m in block for m in PROTECTED_MARKERS)


# --------------------------------------------------------------------------
# 清洗步骤
# --------------------------------------------------------------------------

def strip_noise_sections(text):
    """删除整节噪音（归档/交付/预告类），并抢救节内自测答案。"""
    lines = text.split('\n')
    spans = _code_spans(text)

    heads = []
    offset = 0
    for i, l in enumerate(lines):
        m = re.match(r'^(#{2,4})\s+(.+?)\s*$', l)
        if m and not _in_spans(offset, spans):
            heads.append((i, len(m.group(1)), m.group(2)))
        offset += len(l) + 1

    if not heads:
        return text, []

    drop = set()
    answers = []
    for idx, (line_no, level, title) in enumerate(heads):
        if not any(k in title for k in NOISE_SECTION_TITLES):
            continue
        end = len(lines)
        for j in range(idx + 1, len(heads)):
            if heads[j][1] <= level:
                end = heads[j][0]
                break
        body = '\n'.join(lines[line_no:end])
        for m in re.finditer(r'\*\*今日自测参考答案[：:]\*\*\s*(.+)', body):
            answers.append(m.group(1).strip())
        for k in range(line_no, end):
            drop.add(k)

    if not drop:
        return text, answers
    return '\n'.join(l for i, l in enumerate(lines) if i not in drop), answers


def strip_component_noise(text):
    """删除用组件包裹的进度信息。

    策略：从最内层组件开始匹配。命中噪音的 <row>/<card> 整块删除；
    含重要交互组件的容器不整块删除，只删其内部匹配的子组件。
    """
    spans = _code_spans(text)
    drop = []

    for tag in ('row', 'card'):
        for a, b in _tag_blocks(text, tag):
            if _in_spans(a, spans):
                continue
            if any(x <= a and b <= y for x, y in drop):
                continue
            block = text[a:b]
            if not any(k in block for k in COMPACT_NOISE_KEYS):
                continue
            if _has_protected(block):
                subs = []
                for sub_tag in ('row', 'card'):
                    for x, y in _tag_blocks(block, sub_tag):
                        if x == 0 and y == len(block):
                            continue
                        subs.append((a + x, a + y))
                hit = [s for s in subs
                       if any(k in text[s[0]:s[1]] for k in COMPACT_NOISE_KEYS)]
                if hit:
                    drop.extend(hit)
                continue
            drop.append((a, b))

    for a, b in _tag_blocks(text, 'box'):
        if _in_spans(a, spans):
            continue
        inner = text[a:b]
        if not any(k in inner for k in COMPACT_NOISE_KEYS):
            continue
        subs = []
        for tag in ('row', 'card'):
            for x, y in _tag_blocks(inner, tag):
                subs.append((a + x, a + y))
        matched = [s for s in subs
                   if any(k in text[s[0]:s[1]] for k in COMPACT_NOISE_KEYS)]
        if matched:
            drop.extend(matched)
        else:
            if _has_protected(inner):
                continue
            drop.append((a, b))

    if not drop:
        return text

    drop.sort()
    merged = []
    for a, b in drop:
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))

    out, last = [], 0
    for a, b in merged:
        out.append(text[last:a])
        last = b
    out.append(text[last:])
    return ''.join(out)


def strip_noise_lines(text):
    """删除散落的会话噪音行。"""
    pats = [re.compile(p) for p in NOISE_LINE_PATTERNS]
    spans = _code_spans(text)
    lines = text.split('\n')

    offset = 0
    out = []
    for line in lines:
        start = offset
        offset += len(line) + 1
        if _in_spans(start, spans):
            out.append(line)
            continue
        if any(p.match(line) for p in pats):
            continue
        if NOISE_VALUE_LINE.match(line):
            continue
        out.append(LEARN_STATE_TAIL.sub('', line))
    return '\n'.join(out)


def strip_sandbox_refs(text):
    """移除失效的沙箱下载链接与相关表述。"""
    text = SANDBOX_ONLY_LINE.sub('', text)
    text = SANDBOX_LINK.sub('本课源码（见上文代码块）', text)
    text = text.replace('完整下载文件中已经包含以下测试代码。',
                        '以下测试代码与上文实现配套使用。')
    text = text.replace('完整下载源码已经包含以下测试：',
                        '以下测试与上文实现配套使用：')
    text = text.replace('完整测试文件可以在下方下载。', '完整测试代码见上文。')
    text = text.replace('下载源码后', '按上文步骤创建代码文件后')
    text = text.replace('下载完整源码后', '按上文步骤创建代码文件后')
    text = text.replace('下载并解压实践工程包，进入工程目录：',
                        '按上文步骤创建工程目录：')
    text = text.replace('下载的主程序已经包含', '上文给出的主程序已经包含')
    text = text.replace('将下载的两个 Python 文件放到同一目录。',
                        '将两个 Python 文件放到同一目录。')
    text = text.replace('你也可以直接下载本课源码。', '')
    return text


def clean_source(text):
    """清洗单课 DIL 原文。返回 (清洗后文本, 自测答案列表, 统计)。"""
    stats = {'sections': 0, 'lines': 0, 'sandbox': 0, 'components': 0}

    before = text
    text, answers = strip_noise_sections(text)
    if text != before:
        stats['sections'] += 1

    before = text
    text = strip_component_noise(text)
    if text != before:
        stats['components'] += 1

    before = text
    text = strip_noise_lines(text)
    if text != before:
        stats['lines'] += 1

    before = text
    text = strip_sandbox_refs(text)
    if text != before:
        stats['sandbox'] += 1

    return text, answers, stats


def clean_all(lessons):
    """清洗整本课程。lessons: {编号字符串: 原文} -> (清洗后, 答案表, 统计)"""
    out = {}
    answers = {}
    total = {'sections': 0, 'lines': 0, 'sandbox': 0, 'components': 0}
    for k, v in lessons.items():
        cleaned, ans, st = clean_source(v)
        out[k] = cleaned
        if ans:
            answers[k] = ans
        for key in total:
            total[key] += st[key]
    return out, answers, total


# --------------------------------------------------------------------------
# Markdown 形态的行级规则
# --------------------------------------------------------------------------
# build_opensource.py 处理的是 dil_to_md.js 转换后的 Markdown，组件已经
# 降级成纯文本，噪音形态与 DIL 不同（例如 `**课程进度记录：**`）。
# 这部分规则同样放在本模块，保证两条路径的规则同源。

MD_NOISE_LINE_PATTERNS = [
    r'^\s*\*\*课程进度记录[:：].*',
    r'^\s*\*\*本次(课程)?推进至第\d+课.*',
    r'^\s*\*\*.*(?:归档|交付|下载).*(?:未完成|待完成|尚未完成).*\*\*',
    r'^\s*本次已检查执行环境.*',
    r'^\s*另外，本次未成功完成.*',
    r'^\s*待归档文件[:：].*',
    r'^\s*本次未.*未达到约定的完整交付标准.*',
    r'^\s*\*\*第\s*\d+\s*课(?:已)?推送(?:完成)?.*\*\*',
    r'^\s*\*\*当前课程进度：第\d+课已推送.*\*\*',
    r'^\s*\*\*当前课程(?:推送)?进度[：:].*\*\*',
    r'^\s*\*\*当前课程推送进度[：:].*\*\*',
    r'^\s*\*\*课程推送进度[：:].*\*\*',
    r'^\s*\*\*第[一二三四五六七八九十\d]+周课程推送(?:结束)?[，,].*\*\*',
    r'^\s*\*\*(?:当前课程进度[：:])?\d+/84.*\*\*$',
    r'^\s*(?:当前)?课程(?:内容)?推送进度[：:].*',
    r'^\s*(?:累计)?推送\s*\d+.*',
    r'^\s*已推送\d+.*',
    r'^\s*正文推送进度.*',
    r'^\s*推送进度.*',
    r'^\s*剩余\d+节课程.*',
    r'^\s*第[一二三四五六七八九十\d]+周课程推送(?:结束)?[，,].*',
    r'^\s*课程(?:占比|覆盖进度).*',
    r'^\s*\d+(?:\.\d+)?%\s*[，,]\s*不代表实际学习完成[率度]。.*',
    r'^\s*以上为课程内容推送进度.*',
    r'^\s*第一周课程内容推送进度.*',
    r'^\s*[^\n]*?不代表实际学习(?:及作业)?完成(?:进度|情况)。*',
    r'^\s*待归档(?:根目录|路径|目标)[：:].*',
    r'^\s*归档根目录[：:].*',
    r'^\s*目标根目录[：:].*',
    r'^\s*归档目录[：:].*',
    r'^\s*\*\*待归档.*\*\*',
    r'^\s*本次归档.*',
    r'^\s*归档结果[：:].*',
    r'^\s*没有覆盖或修改已有的 Obsidian 文件.*',
    r'^\s*本次未能使用文件生成.*',
    r'^\s*已推送[\d.]+%的?课程[，,].*$',
    r'^\s*已推送[\d.]+%，.*$',
    r'^\s*[\d.]+%，实际学习.*$',
]

MD_NOISE_VALUE_LINE = re.compile(
    r'^\s*\*?\*?(?:\d+\s*/\s*84(?:\s*[（(][^）)]*[）)])?'
    r'|\d{1,3}(?:\.\d+)?%|W(?:1[0-2]|[1-9]))\*?\*?\s*$')


def md_noise_line_re():
    """返回适用于 Markdown 形态的行级噪音正则（build_opensource.py 使用）。"""
    return [re.compile(p) for p in MD_NOISE_LINE_PATTERNS]
