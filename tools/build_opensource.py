#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成开源版课程仓库（全新目录，不改动原课程）。

输入：dil_to_md.js 产出的 /tmp/opensrc_md/{1..84}.md
输出：AI-Agent-Lessons/  —— README、curriculum.yaml、84 篇课文、
      docs/LICENSE-CHOICES.md、assets/sponsor 说明。
      根目录 LICENSE / CONTENT_LICENSE.md / COMMERCIAL-LICENSE.md 与赞赏码图片为独立文件。
"""
import os, re, json, shutil, sys

# 本脚本位于 tools/ 下；BASE 必须是**仓库根**，否则会把自己的源码目录
# 当成输出目录清理掉。TOOLS 指向脚本所在目录。
_HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = _HERE if os.path.basename(_HERE) == 'tools' else os.path.join(_HERE, 'tools')
BASE = os.path.dirname(_HERE) if os.path.basename(_HERE) == 'tools' else _HERE
SRC = '/tmp/opensrc_md'
ROOT = BASE                        # 仓库根

WEEKS = {
    1: '大模型基础', 2: 'Prompt 与工具调用', 3: 'Agent 基础与控制循环',
    4: '工程化 Agent 服务', 5: 'RAG 与知识库', 6: '记忆、规划与人在环路',
    7: '编排、多 Agent 与 MCP', 8: '企业系统集成', 9: 'Agent 安全',
    10: '评测、可观测与成本', 11: '架构、部署与运维', 12: 'Capstone 企业实战',
}

# 会话过程噪音：整节删除（按 ## 标题切块）
NOISE_SECTION = re.compile(
    r'下一课预告|归档|交付记录|交付状态|交付报告|交付情况|'
    r'下载与归档|交付与归档|归档与交付|Markdown 交付|Obsidian|'
    r'课程进度记录|源码下载与归档')
# 其它零散会话噪音行
NOISE_LINE = re.compile(
    r'^\s*(\*\*课程进度记录[:：].*|本次已检查执行环境.*|另外，本次未成功完成.*|'
    r'待归档文件[:：].*|本次未.*未达到约定的完整交付标准.*|'
    r'\*\*本次(课程)?推进至第\d+课.*|'
    r'\*\*.*(?:归档|交付|下载).*(?:未完成|待完成|尚未完成).*\*\*)\s*$')
# 无 ## 标题、以「下一课预告 · ...」开头的纯文本预告段落
NOISE_PARA = re.compile(r'^下一课预告[^\n]*\n(?:[^\n]+\n)*', re.M)

# ChatGPT 沙箱产物链接：sandbox:/mnt/data/... 在 GitHub 上必然失效。
# 这些链接指向的是生成环境里的临时文件（讲义副本、.py 源码、zip 工程包），
# 开源版里既无对应文件、也无法让读者访问，必须清理。
SANDBOX_LINK = re.compile(r'\]\(sandbox:/mnt/data/[^)]*\)')
# 仅指向"本课讲义副本"的链接（自我指代，无意义）
SELF_MD_LINK = re.compile(r'\[([^\]]*?(?:Markdown|课程文档|讲义|课程资料)[^\]]*?)\]\(sandbox:/mnt/data/[^)]*\)')


def strip_sandbox_links(text):
    """移除失效的沙箱下载链接，并改写为仓库内的正确表述。"""
    # 1) 讲义副本链接：整行删除（当前这篇课文本身就是讲义）
    text = re.sub(r'^\s*(?:[-*]\s*)?\[[^\]]*Markdown[^\]]*\]\(sandbox:/mnt/data/[^)]*\)\s*$\n?',
                  '', text, flags=re.M)
    text = re.sub(r'^\s*(?:[-*]\s*)?\[[^\]]*(?:课程文档|课程资料|完整 Markdown 课程文档)[^\]]*\]\(sandbox:/mnt/data/[^)]*\)\s*$\n?',
                  '', text, flags=re.M)
    # 2) 只由链接构成的行（"下载源码：[xxx](...)" / "**[xxx](...)**"）——整行删除，
    #    避免行内替换留下 "[audit55.py本课源码（见上文代码块）" 这种破碎句子
    text = re.sub(
        r'^\s*(?:[-*]\s*)?(?:\*\*)?(?:普通|完整|直接)?(?:下载|源码|Python 实践源码)?'
        r'(?:链接|文件|源码)?\s*[：:]?\s*(?:\*\*)?\[[^\]]*\]\(sandbox:/mnt/data/[^)]*\)'
        r'(?:\*\*)?\s*[。·]?\s*$\n?',
        '', text, flags=re.M)
    # 3) 行内链接：替换为可读表述
    text = re.sub(
        r'\[(?:下载[^\]]*?|完整 Python 源码[^\]]*?|Python 实践源码[^\]]*?'
        r'|完整实践源码[^\]]*?|完整源码[^\]]*?|源码[^\]]*?)\]\(sandbox:/mnt/data/[^)]*\)',
        '本课源码（见上文代码块）', text)
    # 4) 兜底：任何残留的沙箱链接
    text = SANDBOX_LINK.sub('本课源码（见上文代码块）', text)
    return text


# 指向"仓库外文件"的悬空表述：开源版没有这些下载物
DEAD_PHRASE = re.compile(
    r'(?:下载源码后|下载完整源码后|下载并解压实践工程包|直接下载本课源码|'
    r'你也可以直接下载本课源码|下载源码，或者|可以直接下载完整的|'
    r'或者直接下载本课提供的源码文件|下载并解压)')


def rewrite_dead_download_phrases(text):
    """把"下载后运行"这类悬空表述改为"按上文步骤创建文件后运行"。"""
    text = DEAD_PHRASE.sub('按上文步骤创建代码文件后', text)
    text = text.replace('完整下载文件中已经包含以下测试代码。',
                        '以下测试代码与上文实现配套使用。')
    text = text.replace('完整下载源码已经包含以下测试：',
                        '以下测试与上文实现配套使用：')
    text = text.replace('完整测试文件可以在下方下载。',
                        '完整测试代码见上文。')
    text = text.replace('本次确实执行了下载文件中的五项断言测试，并全部通过。',
                        '配套测试共五项断言，按上文步骤创建文件后可自行执行验证。')
    text = text.replace('今天的实践代码已经实际运行验证，课程 Markdown 和源码也已生成，可以直接下载。',
                        '今天的实践代码已实际运行验证，源码以代码块形式给出，请按上文步骤创建文件。')
    text = text.replace('下载的主程序已经包含 OpenAI Responses API 适配器。',
                        '上文给出的主程序已经包含 OpenAI Responses API 适配器。')
    text = text.replace('将下载的两个 Python 文件放到同一目录。',
                        '将两个 Python 文件放到同一目录。')
    # 组件降级后残留的孤立"下载"字样（原本是沙箱下载按钮）
    text = re.sub(r'^\s*下载\s*$\n?', '', text, flags=re.M)
    text = re.sub(r'^\s*普通下载链接[：:].*$\n?', '', text, flags=re.M)
    # 标题里的"下载真实源码"改为中性说法
    text = re.sub(r'^#+\s*(\d+(?:\.\d+)*\s*)?下载真实源码\s*$',
                  lambda m: f'### {m.group(1)}实践源码说明'.strip(),
                  text, flags=re.M)
    text = re.sub(r'^#+\s*(\d+(?:\.\d+)*\s*)?下载与运行\s*$',
                  lambda m: f'### {m.group(1)}运行方式'.strip(),
                  text, flags=re.M)
    return text


def strip_progress_noise(text):
    """清除课文头部的会话过程信息。

    原文头部有大量"课程推送进度 52 / 84（61.9%）""正文推送进度92.86%，
    剩余6节课程，不代表实际学习完成进度""学习状态：未开始"之类的推送状态，
    它们对学习者没有意义，且学习时间/难度/费用已收录进 frontmatter。
    """
    # 行级规则按行匹配，若命中 widget 代码块里恰好承载 </div> 的 HTML 行，
    # 会截掉闭合标签导致整页布局崩坏（第78课曾因此吞掉后面全部正文）。
    # 清洗前先把所有 fenced 代码块暂存为占位符，结束后原样还原。
    blocks = []
    def _stash(m):
        blocks.append(m.group(0))
        return '\n@@DILBLOCK%d@@\n' % (len(blocks) - 1)
    text = re.sub(r'```[^\n]*\n.*?\n```', _stash, text, flags=re.S)

    # 整行型
    text = re.sub(r'^\s*(?:\*\*)?(?:课程推送进度|总课程进度|正文推送进度)(?:\*\*)?\s*$\n?',
                  '', text, flags=re.M)
    # 数字进度行："52 / 84（61.9%）"
    text = re.sub(r'^\s*\d+\s*/\s*84(?:\s*[（(][^）)]*[）)])?\s*$\n?', '', text, flags=re.M)
    # 周次网格：单独成行的 W1..W12
    text = re.sub(r'^\s*W(?:1[0-2]|[1-9])\s*$\n?', '', text, flags=re.M)
    # 一行式状态："累计推送 23.8% · 剩余64课 · 不代表实际学习完成进度"
    text = re.sub(r'^\s*(?:累计)?推送进度[^\n]*?\n?', '', text, flags=re.M)
    text = re.sub(r'^\s*正文推送进度[^\n]*?\n?', '', text, flags=re.M)
    text = re.sub(r'^\s*第\d+周\s*·\s*剩余\d+节课程[^\n]*\n?', '', text, flags=re.M)
    text = re.sub(r'^\s*已推送[^\n]*?\n?', '', text, flags=re.M)
    # 学习状态尾巴："预计学习时间：65 分钟 · 学习状态：未开始"
    text = re.sub(r'\s*·\s*学习状态[：:]\s*未开始', '', text)
    text = re.sub(r'^\s*学习状态[：:].*$\n?', '', text, flags=re.M)
    # 推送进度汇总句
    text = re.sub(r'^\s*[^\n]*?不代表实际学习(?:及作业)?完成(?:度|率|进度|情况)[^\n]*\n?',
                  '', text, flags=re.M)
    # 一行式复合状态："课程推送进度：66.7%｜预计学习时间：75分钟｜学习状态：未开始"
    text = re.sub(r'^\s*课程推送进度[：:][^\n]*\n?', '', text, flags=re.M)
    # 带括注的标题："课程推送进度（非学习完成进度）"
    text = re.sub(r'^\s*(?:\*\*)?课程推送进度(?:（[^）]*）|\([^)]*\))?(?:\*\*)?\s*$\n?',
                  '', text, flags=re.M)
    # 进度数值独立成行："**3 / 84**" / "8.33%"
    text = re.sub(r'^\s*\*?\*?\d+(?:\.\d+)?\s*/\s*84\*?\*?\s*$\n?', '', text, flags=re.M)
    text = re.sub(r'^\s*\*?\*?\d{1,3}(?:\.\d+)?%\*?\*?\s*$\n?', '', text, flags=re.M)
    # "N / 84 课" 行
    text = re.sub(r'^\s*\d+\s*/\s*84\s*课\s*$\n?', '', text, flags=re.M)
    # 周小结里的进度小节："**12 周课程推送进度**"
    text = re.sub(r'^\s*(?:\*\*)?\d*\s*周?课程(?:内容)?推送进度(?:\*\*)?\s*$\n?',
                  '', text, flags=re.M)
    text = re.sub(r'^\s*第一周课程内容推送进度[：:][^\n]*\n?', '', text, flags=re.M)
    text = re.sub(r'^\s*以上为课程内容推送进度[^\n]*\n?', '', text, flags=re.M)
    text = re.sub(r'^\s*已推送[^\n]*?\n?', '', text, flags=re.M)
    # 结课语："**第38课已推送。下一课继续第39课《会话状态》。**" —— 会话噪音
    text = re.sub(
        r'^\s*\*{0,2}第\s*\d+\s*课(?:已)?推送(?:完成)?[^\n]*\*{0,2}\s*$\n?',
        '', text, flags=re.M)
    text = re.sub(r'^\s*剩余\d+节课程[^\n]*\n?', '', text, flags=re.M)
    text = re.sub(r'^\s*[^\n]*?推送进度[^\n]*不代表学习完成进度[^\n]*\n?',
                  '', text, flags=re.M)
    # "课程占比 21.43%，不代表实际学习完成率。" / "55.95%，不代表实际学习完成率。"
    text = re.sub(r'^\s*(?:课程占比|课程覆盖进度)?\s*\d+(?:\.\d+)?%[，,]\s*不代表实际学习完成[率度]。\s*$\n?',
                  '', text, flags=re.M)
    # "**当前课程进度：第19课已推送，...**" / "**第四周课程推送结束，...**"
    text = re.sub(
        r'^\s*\*{0,2}(?:当前课程进度[：:]|第[一二三四五六七八九十\d]+周课程推送(?:结束)?[，,])[^\n]*\*{0,2}\s*$\n?',
        '', text, flags=re.M)
    # "**课程推送进度：22/84。下一课从 W4 Day2...**" / "**当前课程推送进度：26/84。...**"
    text = re.sub(
        r'^\s*\*{0,2}(?:当前)?课程推送进度[：:][^\n]*\*{0,2}\s*$\n?',
        '', text, flags=re.M)
    # "预计学习时间：70 分钟｜学习状态：未开始" —— 学习时间已在 frontmatter
    text = re.sub(r'\s*｜\s*学习状态[：:]\s*未开始', '', text)
    for i, b in enumerate(blocks):
        text = text.replace('@@DILBLOCK%d@@' % i, b)
    return text


def fix_code_block_langs(text):
    """修正代码块的语言标注。

    原文里 SQL 语句被标成 ```python（会触发 Python 语法高亮出错），
    另有少量教学示意片段（函数签名、只有注释的 with 块）同样标成 python，
    读者复制后无法运行。这里按内容重新判定：SQL 用 sql，解析不了的
    片段改标 text。
    """
    import ast

    def repl(m):
        code = m.group(2)
        s = code.strip()
        if not s:
            return m.group(0)
        # SQL 语句
        if re.match(r'^(INSERT|UPDATE|DELETE|SELECT|WHERE|CREATE\s+TABLE|ALTER|PRAGMA)\b',
                    s, re.I):
            return '```sql\n' + code + '```'
        # 伪代码签名 / 省略号
        if re.match(r'^[a-z_]+\([^)]*\)\s*->\s*[\w\[\]]+\s*$', s) or s.endswith('...'):
            return '```text\n' + code + '```'
        # 语法不成立的片段 -> text
        try:
            ast.parse(code)
        except SyntaxError:
            return '```text\n' + code + '```'
        return m.group(0)

    return re.sub(r'```(python|py)\n(.*?)```', repl, text, flags=re.S)


def week_of(n):
    return (n - 1) // 7 + 1


TITLE_RE = re.compile(r'^#{1,3}\s*第\s*0?(\d{1,2})\s*课\s*[：:｜|.、\s]*(.+)$')


def extract_meta(text):
    """从头部元信息块提取时长/环境/费用/难度（兼容多种排版）。"""
    head = text[:1400]
    meta = {}
    pats = {
        'duration': [r'预计学习时间\s*\n\s*\*\*([^*]+)\*\*',
                     r'预计学习时间[：:]\s*([0-9]+\s*分钟)',
                     r'预计\s*([0-9]+\s*分钟)'],
        'environment': [r'实践环境\s*\n\s*\*\*([^*]+)\*\*',
                        r'实践环境[：:]\s*([^\n·|]+)'],
        'api_cost': [r'(?:必需\s*)?API 费用\s*\n\s*\*\*([^*]+)\*\*',
                     r'(?:必需\s*)?API 费用[：:]\s*([^\n·|]+)'],
        'level': [r'课程难度\s*\n\s*\*\*([^*]+)\*\*',
                  r'课程难度[：:]\s*([^\n·|]+)'],
    }
    for k, ps in pats.items():
        for p in ps:
            m = re.search(p, head)
            if m:
                meta[k] = m.group(1).strip()
                break
    return meta


def is_meta_line(s):
    """头部元信息块的行（进度徽章、时长、环境、费用、难度等）。"""
    if not s:
        return True
    if s == '---':
        return True
    if re.match(r'^(W\d+|第\s*\d+\s*周)\s*·\s*Day', s):
        return True
    if '预计学习时间' in s or ('预计' in s and '分钟' in s):
        return True
    if '推送进度' in s or '进度不代表' in s or '课程推送' in s:
        return True
    if re.match(r'^\**\s*\d+\s*/\s*84', s):
        return True
    if re.match(r'^\**\s*\d+(\.\d+)?%', s):
        return True
    if s in ('课程难度', '实践环境', '必需 API 费用', 'API 费用'):
        return True
    if re.fullmatch(r'\*\*[^*]{1,40}\*\*', s):
        return True
    if re.fullmatch(r'(\d+\s*分钟|Python\s*3[^\s]*|0\s*元|入门|进阶|中级)', s):
        return True
    return False


def normalize_lesson_head(text, n, title):
    """统一 H1 课标题，并删掉课标题之后直到正文开始前的元信息块。"""
    lines = text.split('\n')
    ti = None
    for i, l in enumerate(lines[:12]):
        if TITLE_RE.match(l.strip()):
            ti = i
            break
    if ti is None:
        return text
    rest = lines[ti + 1:]
    cut = 0
    for l in rest[:30]:
        if is_meta_line(l.strip()):
            cut += 1
        else:
            break
    return '\n'.join([f'# 第 {n:02d} 课：{title}'] + rest[cut:])


def split_sections(text):
    """按 ## 标题切块，返回 (标题, 正文) 列表；标题前的部分标题为 None。"""
    parts = []
    cur_title, cur = None, []
    for line in text.split('\n'):
        if re.match(r'^##\s+', line):
            parts.append((cur_title, '\n'.join(cur)))
            cur_title, cur = line.strip(), []
        else:
            cur.append(line)
    parts.append((cur_title, '\n'.join(cur)))
    return parts


def clean_lesson(text, n):
    meta = extract_meta(text)
    tm = None
    for l in text.split('\n')[:12]:
        tm = TITLE_RE.match(l.strip())
        if tm:
            break
    title = tm.group(2).strip().rstrip('｜|') if tm else f'第 {n} 课'
    # 自测答案常落在文末「下一课预告」节里，删节前先抢救出来
    am = re.search(r'^\*\*今日自测参考答案[：:]\*\*\s*(.+)$', text, re.M)
    answer = am.group(1).strip() if am else ''
    text = normalize_lesson_head(text, n, title)
    kept = []
    for sec_title, body in split_sections(text):
        if sec_title and NOISE_SECTION.search(sec_title):
            continue
        lines = [l for l in body.split('\n') if not NOISE_LINE.match(l)]
        body = '\n'.join(lines)
        # 「今日自测参考答案」规范成独立小节
        body = re.sub(r'^\*\*今日自测参考答案[:：]\*\*\s*',
                      '## 参考答案\n\n', body, flags=re.M)
        # 参考答案章节统一命名（去掉原文编号前缀）
        if sec_title and ('自测题参考答案' in sec_title or '自测参考答案' in sec_title):
            sec_title = '## 参考答案'
        kept.append((sec_title, body))
    out = '\n'.join((t + '\n' + b if t else b) for t, b in kept)
    out = strip_sandbox_links(out)
    out = rewrite_dead_download_phrases(out)
    out = strip_progress_noise(out)
    out = fix_code_block_langs(out)
    out = re.sub(r'\n{3,}', '\n\n', out)
    out = re.sub(r'[ \t]+\n', '\n', out)
    # 标题前后留空行，GitHub 渲染更稳
    out = NOISE_PARA.sub('', out)
    out = re.sub(r'([^\n])\n(#{1,4}\s)', r'\1\n\n\2', out)
    out = fix_heading_levels(out)
    out = re.sub(r'\n{3,}', '\n\n', out)
    out = out.strip() + '\n'
    if answer and '## 参考答案' not in out:
        out += '\n## 参考答案\n\n' + answer + '\n'
    return out, meta, title


def yaml_str(s):
    return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"') + '"'


def fix_heading_levels(text):
    """统一标题层级。

    原文的层级约定是：中文序号（一、二、三…）= 章节（h2），
    数字编号（6.3、11.4…）= 小节（h3）。但个别课文把章节写成了 h3
    （如「### 一、学习目标」），造成目录树层级不一致。这里按编号类型
    重新归位，而不是按原始 # 个数。
    """
    lines = text.split('\n')
    out = []
    for line in lines:
        m = re.match(r'^(#{1,6})\s+(.+)$', line)
        if m:
            title = m.group(2)
            if re.match(r'^[一二三四五六七八九十]+、', title):
                lv = 2                      # 章节
            elif re.match(r'^\d+\.\d+', title):
                lv = 3                      # 小节
            else:
                lv = len(m.group(1))        # 其余保持原样
            out.append('#' * lv + ' ' + title)
        else:
            out.append(line)
    return '\n'.join(out)


KEEP_ON_REBUILD = {'.git', '.gitignore', 'LICENSE', 'CONTENT_LICENSE.md',
                   'COMMERCIAL-LICENSE.md', 'assets',
                   # 构建工具链与离线资源：由人工维护，重建时不能删
                   'tools', 'data', 'vendor', 'package.json',
                   '.github', 'docs'}


def main():
    # 重建时只清理生成物，保留 .git 与独立维护的协议文件、赞赏码图片
    if os.path.isdir(ROOT):
        for name in os.listdir(ROOT):
            if name in KEEP_ON_REBUILD:
                continue
            p = os.path.join(ROOT, name)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    # 安全护栏：ROOT 必须是仓库根且包含 tools/，否则说明路径解析错了
    if os.path.basename(ROOT) == 'tools' or not os.path.isdir(os.path.join(ROOT, 'tools')):
        raise SystemExit(f'路径解析错误：ROOT={ROOT} 不是仓库根，已中止以免误删源码')

    for w in range(1, 13):
        os.makedirs(os.path.join(ROOT, 'lessons', f'week-{w:02d}'), exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'assets', 'sponsor'), exist_ok=True)

    catalog = []
    total_chars = 0
    for n in range(1, 85):
        raw = open(os.path.join(SRC, f'{n}.md'), encoding='utf-8').read()
        body, meta, title = clean_lesson(raw, n)
        # 字数口径：只数正文可见文本。`widget`/`svg` 块是用 HTML 快照承载的
        # 交互组件与示意图，其中的标签/属性字符不代表课文内容，统计时剔除，
        # 保持 README / catalog 的「万字」与历史口径一致。
        nchars = len(re.sub(r'```(?:widget|svg)\n.*?\n```', '', body, flags=re.S))
        w = week_of(n)
        rel = f'lessons/week-{w:02d}/day-{n:02d}.md'
        fm = ['---', f'lesson: {n}', f'week: {w}', f'day: {(n-1)%7+1}',
              f'title: {yaml_str(title)}']
        for k in ('duration', 'environment', 'api_cost', 'level'):
            if k in meta:
                fm.append(f'{k}: {yaml_str(meta[k])}')
        fm += ['license: CC-BY-NC-SA-4.0', '---', '']
        content = '\n'.join(fm) + body
        open(os.path.join(ROOT, rel), 'w', encoding='utf-8').write(content)
        total_chars += nchars
        catalog.append({'n': n, 'w': w, 'title': title, 'file': rel,
                        'chars': nchars, **meta})
        print(f'[{n:2d}/84] {rel}  {title[:34]}  ({nchars}字)')

    write_curriculum(catalog)
    write_readme(catalog, total_chars)
    write_license_choices()
    write_sponsor_readme()
    json.dump({'total': 84, 'total_chars': total_chars, 'lessons': catalog},
              open(os.path.join(ROOT, 'catalog.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2)
    print(f'\n完成 -> {ROOT}  总字数 {total_chars}')


def write_curriculum(c):
    L = ['# 课程配置：改这里就能生成自己的学习路径',
         '', '# 本文件描述 84 课的全部元数据，供脚本/阅读器/进度表消费。',
         '# 字段：id 课号 / title 标题 / file 路径 / duration 预计时长 /',
         '#       environment 实践环境 / api_cost 必需 API 费用 / level 难度',
         '', 'name: "AI Agent 从零到企业实战"', 'total_lessons: 84', 'weeks: 12',
         'lessons_per_week: 7', 'language: zh-CN',
         'code_license: MIT',
         'content_license: "CC BY-NC-SA 4.0"',
         'commercial_license: "Commercial use requires separate authorization (see COMMERCIAL-LICENSE.md)"',
         '']
    L.append('weeks:')
    for w in range(1, 13):
        L.append(f'  - id: {w}')
        L.append(f'    topic: {yaml_str(WEEKS[w])}')
        L.append('    lessons:')
        for x in c:
            if x['w'] != w:
                continue
            L.append(f'      - id: {x["n"]}')
            L.append(f'        title: {yaml_str(x["title"])}')
            L.append(f'        file: {x["file"]}')
            for k in ('duration', 'environment', 'api_cost', 'level'):
                if k in x:
                    L.append(f'        {k}: {yaml_str(x[k])}')
    open(os.path.join(ROOT, 'curriculum.yaml'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')


def write_readme(c, total_chars):
    by_week = {w: [x for x in c if x['w'] == w] for w in range(1, 13)}
    L = [
        '# AI Agent 从零到企业实战',
        '',
        '[![Code: MIT](https://img.shields.io/badge/Code-MIT-green.svg)](LICENSE)',
        '[![Content: CC BY-NC-SA 4.0](https://img.shields.io/badge/Content-CC%20BY--NC--SA%204.0-blue.svg)](CONTENT_LICENSE.md)',
        '[![Commercial: by request](https://img.shields.io/badge/Commercial%20license-on%20request-orange.svg)](COMMERCIAL-LICENSE.md)',
        '',
        '> 一套 84 课、12 周的中文 AI Agent 系统课程：从大模型基础原理，',
        '> 一路走到企业级 Agent 的架构、安全、评测、部署与 Capstone 实战。',
        '',
        f'> 全部课文约 {total_chars/10000:.1f} 万字，纯 Markdown，可直接用 GitHub / Obsidian / VS Code 阅读。',
        '',
        '## 这套课程讲什么',
        '',
        '课程按「每周 7 课、共 12 周」组织，每一课都是一份独立文档，',
        '典型结构为：学习目标 → 原理讲解 → 图解与示例 → 编程实践 → 课后自测 → 延伸阅读。',
        '',
        '十二周主线：',
        '',
    ]
    for w in range(1, 13):
        L.append(f'- **第 {w} 周 · {WEEKS[w]}**')
    L += [
        '',
        '内容取向是「工程化」而非「调包演示」：强调控制权边界、状态与持久化、',
        '结构化输出、上下文预算、失败重试、幂等、评测与成本、灰度与回滚等',
        '真正决定企业项目能否上线的部分。',
        '',
        '## 学习门槛',
        '',
        '| 项目 | 要求 |',
        '|---|---|',
        '| 编程语言 | Python 3.11+（会写函数、类、异步基础即可） |',
        '| 前置知识 | 了解 HTTP / JSON / 命令行；不需要机器学习或数学推导背景 |',
        '| 大模型经验 | 不要求。第 1–2 周从 Token、上下文窗口、Prompt 讲起 |',
        '| 环境与费用 | 每课 frontmatter 标注了 `environment` 与 `api_cost`；多数课程为 0 元，Mock 模式可无密钥运行 |',
        '| 硬件 | 普通笔记本即可，无需 GPU |',
        '',
        '课程中的概念图解与交互演示（进度条、概率分布、自测题等）在本仓库',
        '降级为纯文本与表格；需要交互体验时可配合配套的离线阅读器使用。',
        '',
        '## 课程大纲',
        '',
    ]
    for w in range(1, 13):
        L.append(f'### 第 {w} 周 · {WEEKS[w]}')
        L.append('')
        L.append('| 课号 | 标题 |')
        L.append('|---|---|')
        for x in by_week[w]:
            L.append(f'| Day {x["n"]:02d} | [{x["title"]}]({x["file"]}) |')
        L.append('')
    L += [
        '## 目录结构',
        '',
        '```text',
        'AI-Agent-Lessons/',
        '├── README.md              本文件',
        '├── LICENSE                代码协议（MIT）',
        '├── CONTENT_LICENSE.md     内容协议（CC BY-NC-SA 4.0）',
        '├── COMMERCIAL-LICENSE.md  商业授权说明（双许可中的商业线）',
        '├── curriculum.yaml        84 课元数据配置（可改造成自己的学习路径）',
        '├── catalog.json           机器可读的课程清单',
        '├── lessons/               84 篇课文，按周分目录',
        '│   ├── week-01/day-01.md … day-07.md',
        '│   └── …',
        '├── docs/LICENSE-CHOICES.md 开源协议选型对比与决策记录',
        '├── assets/sponsor/         赞赏码图片',
        '│',
        '├── tools/                  构建工具链',
        '│   ├── build_reader.py     构建单文件交互式阅读器',
        '│   ├── dil_render.js       DIL 渲染引擎（ChatGPT 组件 → HTML）',
        '│   ├── dil_to_md.js        DIL → Markdown 转换',
        '│   ├── build_opensource.py 课文清洗与仓库生成',
        '│   ├── prepare_data.py     课程源数据预处理（隐私脱敏）',
        '│   ├── build_vendor.py     生成 vendor/ 离线资源',
        '│   └── site_index.html     站点首页模板',
        '├── data/lessons_raw.json   课程源数据（84 课 DIL 原文，已脱敏）',
        '├── vendor/                 离线第三方资源（KaTeX / highlight.js）',
        '├── package.json            构建依赖声明',
        '└── .github/workflows/      Pages 自动部署流水线',
        '```',
        '',
        '每篇课文的 frontmatter 含 `lesson` / `week` / `day` / `title`，',
        '以及可用时标注的 `duration` / `environment` / `api_cost` / `level`，',
        '并统一标注 `license: CC-BY-NC-SA-4.0`。',
        '',
        '## 在线阅读',
        '',
        '**https://junsong.github.io/AI-Agent-Lessons/**',
        '',
        '交互式阅读器由本仓库的构建链自动生成并部署（GitHub Actions → Pages）。',
        '它是**单文件、零外部请求**的 HTML，可直接下载到本地离线使用：',
        '滑块可拖动、自测题可作答、图表与公式完整渲染、代码块带行号与语法高亮。',
        '',
        '## 怎么开始',
        '',
        '1. 打开 [在线阅读器](https://junsong.github.io/AI-Agent-Lessons/reader.html)，',
        '   或从 [Day 01](lessons/week-01/day-01.md) 开始顺序阅读。',
        '2. 用 Obsidian 打开 `lessons/` 作为库，或用任意 Markdown 阅读器打开单篇。',
        '3. 想自定义学习路径，改 `curriculum.yaml`（删减课次、调整周次、改写标题）。',
        '',
        '## 本地构建',
        '',
        '```bash',
        'npm install                 # 安装构建依赖（KaTeX / highlight.js / esbuild）',
        'python3 tools/build_reader.py dist/reader.html   # 生成交互式阅读器',
        'node tools/dil_to_md.js && python3 tools/build_opensource.py   # 重新生成 Markdown 课文',
        '```',
        '',
        '`vendor/` 下的离线资源已随仓库提交，因此构建无需联网。',
        '需要升级第三方资源时，执行 `python3 tools/build_vendor.py` 重新生成。',
        '',
        '## 赞赏',
        '',
        '如果这套课程帮你省下了时间，欢迎请我喝杯咖啡，支持后续更新与维护。',
        '',
        '<p align="center">',
        '  <img src="assets/sponsor/wechat-sponsor.jpg" alt="微信赞赏码" width="300" />',
        '</p>',
        '',
        '## 开源协议',
        '',
        '本项目采用**双许可**：',
        '',
        '- **代码与配置**（构建脚本、`curriculum.yaml` / `catalog.json` 的数据结构、示例代码）：[MIT](LICENSE)，可自由使用（含商用）。',
        '- **课程内容**（84 篇课文、大纲、讲解、图表文字、自测题）：[CC BY-NC-SA 4.0](CONTENT_LICENSE.md)，可署名转载、翻译、演绎与非商业教学，**禁止商业使用**，衍生作品须以相同协议开放。',
        '- **商业授权**：企业内训、付费课程、付费专栏、商业产品集成等商业场景需另行取得授权，见 [COMMERCIAL-LICENSE.md](COMMERCIAL-LICENSE.md)。',
        '',
        '完整选型对比与决策记录见 [docs/LICENSE-CHOICES.md](docs/LICENSE-CHOICES.md)。',
        '',
        '## 贡献',
        '',
        '欢迎提 Issue 反馈错字、失效链接、代码问题与内容勘误；',
        '也欢迎提交 PR 补充示例代码或改进讲解。',
        '提交 PR 即表示同意贡献内容按上述内容协议（CC BY-NC-SA 4.0）发布。',
        '',
        '## 说明',
        '',
        '课程内容为教学用途，其中的模型行为、Token 统计与成本数字多为教学假设或估算，',
        '不构成生产环境的性能或费用承诺。',
        '',
    ]
    open(os.path.join(ROOT, 'README.md'), 'w', encoding='utf-8').write('\n'.join(L))


def write_license_choices():
    L = [
        '# 开源协议候选方案',
        '',
        '> 本文用于记录选型对比，不代替法律意见。',
        '> 最终选定：**方案 F（双许可）**——代码 MIT，内容 CC BY-NC-SA 4.0，商业使用另行授权。',
        '',
        '## 为什么不能只用一个协议',
        '',
        '这个仓库里有两种性质不同的资产：',
        '',
        '- **代码/脚本/配置**：`curriculum.yaml`、构建脚本、未来可能加入的示例代码。',
        '- **课程内容**：84 篇课文、大纲、讲解、图表文字、自测题。',
        '',
        'Creative Commons 官方明确不建议用 CC 协议授权软件；反过来，',
        'MIT/GPL 这类软件许可也不保护「文字作品」不被搬去售卖。',
        '所以标准做法是**分层许可**：代码用软件许可，内容用 CC 许可。',
        '',
        '## 对比矩阵',
        '',
        '| 方案 | 允许商用 | 允许修改/衍生 | 必须署名 | 衍生须同协议 | 能防止被打包转卖 | 适合场景 |',
        '|---|---|---|---|---|---|---|',
        '| A. MIT（全仓库） | 是 | 是 | 是 | 否 | 否 | 只想要最大传播、不在意商业化 |',
        '| B. CC BY 4.0 | 是 | 是 | 是 | 否 | 否 | 教材式开放，允许任何人再出版 |',
        '| C. CC BY-SA 4.0 | 是 | 是 | 是 | 是 | 部分（别人可合法卖，但须同协议开放） | 希望衍生内容持续开放 |',
        '| D. CC BY-NC-SA 4.0（内容）+ MIT（代码） | 否 | 是 | 是 | 是 | 是 | 防转卖、允许社区共建 |',
        '| E. CC BY-NC-ND 4.0 | 否 | 否 | 是 | 不适用 | 是 | 只做只读发布，不接受改版/翻译/勘误 PR |',
        '| F. 双许可（CC BY-NC-SA + 商业授权另行洽谈） | 需单独授权 | 是 | 是 | 是 | 是 | **已选定**：防转卖 + 保留企业内训/商用授权收费的通道 |',
        '',
        '## 关键差异怎么读',
        '',
        '- **NC（NonCommercial）**：禁止商业使用，是「防止别人把你的 84 课打包成付费课」的核心条款。',
        '  代价是「非商业」边界在各国法律里并非绝对清晰，企业培训场景容易踩线。',
        '- **SA（ShareAlike）**：衍生作品必须用同一协议开放，保证社区改进回流，',
        '  也意味着别人不能把改版闭源。',
        '- **ND（NoDerivatives）**：禁止演绎，看似最保护，实则**伤害开源项目**——',
        '  翻译、勘误、适配新版本、剪裁成企业内训材料都不被允许，',
        '  GitHub 上的 PR 机制基本失去意义。除非你只想做只读发布，否则不建议。',
        '- **MIT / CC BY 用在内容上**：等于允许任何人合法地把课程搬到小鹅通、',
        '  看云或其他平台售卖并署名即可，只保留署名权。',
        '',
        '## 已选定：方案 F（双许可）',
        '',
        '在方案 D（内容 CC BY-NC-SA + 代码 MIT）的基础上，增加「商业授权另行洽谈」通道：',
        '非商业使用直接依 CC BY-NC-SA 4.0 放行，商业使用则需单独取得授权。',
        '',
        '```text',
        'LICENSE              -> MIT（覆盖脚本、配置、未来示例代码）',
        'CONTENT_LICENSE.md   -> CC BY-NC-SA 4.0（覆盖 lessons/ 与 README 中的课程内容）',
        'COMMERCIAL-LICENSE.md-> 商业授权范围、联系渠道与授权方式',
        'README.md            -> 顶部加协议徽章 + 一段分层说明',
        '每篇课文 frontmatter  -> license: CC-BY-NC-SA-4.0',
        '```',
        '',
        '这样得到的效果：',
        '',
        '- 个人学习、转载、翻译、勘误 PR、二次创作都被允许；',
        '- 任何把这些内容做成付费课程/付费专栏的行为都缺少授权依据；',
        '- 工具链与配置保持 MIT，方便别人复用和集成；',
        '- 与上一轮讨论的「开源骨架 + 付费服务」分层不冲突：',
        '  你自己的商业化权利不受影响（著作权人不受 NC 约束），',
        '  后续若要给企业做内训授权，可平滑升级为方案 F。',
        '',
        '## 落地清单（已完成）',
        '',
        '1. [x] 根目录 `LICENSE`（MIT 全文）与 `CONTENT_LICENSE.md`（CC BY-NC-SA 4.0 摘要 + 官方链接）。',
        '2. [x] README 顶部加协议徽章，并明确声明分层协议。',
        '3. [x] `curriculum.yaml` 增加 `code_license` / `content_license` / `commercial_license` 字段。',
        '4. [x] 方案 F 已补 `COMMERCIAL-LICENSE.md` 说明商业授权联系渠道。',
        '5. [x] 每篇课文 frontmatter 标注 `license: CC-BY-NC-SA-4.0`。',
        '',
        '## 决策速查',
        '',
        '- 想最大化传播、完全不在意被商用 → A 或 B',
        '- 想让所有衍生版本也保持开放 → C',
        '- 想防转卖但保留社区协作 → D',
        '- 只想发布、不想要任何改动 → E',
        '- 想做企业授权/商业许可 → **F（已选定）**',
        '',
    ]
    open(os.path.join(ROOT, 'docs', 'LICENSE-CHOICES.md'), 'w', encoding='utf-8').write('\n'.join(L))


def write_sponsor_readme():
    open(os.path.join(ROOT, 'assets', 'sponsor', 'README.md'), 'w', encoding='utf-8').write(
        '# 赞赏码\n\n'
        '`wechat-sponsor.jpg` 为微信赞赏码，README 的「赞赏」一节已引用。\n\n'
        '更换时直接覆盖同名文件即可（建议 1:1 方图，README 中按 300px 宽显示）。\n')


if __name__ == '__main__':
    main()
