#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""课程源数据预处理：隐私清洗 + 规范化。

输入：/tmp/share_data.json（ChatGPT 分享数据）或已提取的 lessons_raw.json
输出：data/lessons_raw.json —— 供 dil_render.js / dil_to_md.js 使用的课程源

为什么要这一步：
  1. 原文多处包含作者本机绝对路径（Obsidian 库位置），开源版必须去掉。
  2. 原文含大量"归档/交付"会话噪音，虽然后续清洗脚本会删掉大部分章节，
     但残留在代码块里的路径无法靠章节级规则清除，需要在数据层统一处理。
"""
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, 'data', 'lessons_raw.json')

# 本机绝对路径（可能被换行拆开，先统一成一行再替换）
LOCAL_PATH = re.compile(r'/Users/[^\s`\'")]+(?:[ \t]*\n[ \t]*[^\s`\'")]+)*')
OBSIDIAN = re.compile(r'/Users/[^\s`\'")]*?/Documents/Obsidian Vault/AI-Agent从零到企业实战[^\s`\'")]*')


def extract_from_share(share_path):
    """从 ChatGPT 分享 JSON 提取 84 课正文。"""
    d = json.load(open(share_path, encoding='utf-8'))
    mapping = d.get('mapping', {})
    pat = re.compile(r'^\s*#{1,3}\s*第\s*0?(\d{1,2})\s*课', re.M)
    lessons = {}
    for node in mapping.values():
        msg = node.get('message')
        if not msg:
            continue
        if msg.get('author', {}).get('role') != 'assistant':
            continue
        content = msg.get('content', {})
        parts = content.get('parts', []) if isinstance(content, dict) else []
        txt = ''.join(str(p) for p in parts if isinstance(p, str))
        mm = pat.search(txt[:600])
        if mm:
            num = int(mm.group(1))
            if 1 <= num <= 84:
                if num not in lessons or len(txt) > len(lessons[num]):
                    lessons[num] = txt
    return {str(k): v for k, v in lessons.items()}


def scrub(text):
    """去除本机路径与个人标识。"""
    text = OBSIDIAN.sub('<课程库目录>', text)
    text = LOCAL_PATH.sub('<用户目录>', text)
    # 归档/交付类会话噪音的整块移除（原文这类段落对学习者无意义）
    text = re.sub(
        r'```text\n(?:/Users/[^\n]*\n)+```', '```text\n<本地路径，已脱敏>\n```', text)
    return text


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else None
    if src and os.path.exists(src):
        print(f'从分享数据提取: {src}')
        lessons = extract_from_share(src)
    else:
        raw = '/tmp/lessons_raw.json'
        print(f'从既有源文件提取: {raw}')
        lessons = json.load(open(raw, encoding='utf-8'))

    if len(lessons) != 84:
        print(f'警告：只提取到 {len(lessons)} 课（预期 84）', file=sys.stderr)

    cleaned = {}
    hits = 0
    for k, v in lessons.items():
        nv = scrub(v)
        if nv != v:
            hits += 1
        cleaned[k] = nv

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(cleaned, f, ensure_ascii=False)

    # 复扫：确认没有残留
    allt = '\n'.join(cleaned.values())
    leftover = len(re.findall(r'/Users/', allt))
    print(f'写出 {OUT}（{len(cleaned)} 课, {os.path.getsize(OUT)/1024/1024:.1f} MB）')
    print(f'  脱敏课程数: {hits}；残留 "/Users/" 次数: {leftover}')
    if leftover:
        sys.exit(1)


if __name__ == '__main__':
    main()
