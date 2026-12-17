#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成站点首页（dist/index.html）。

课程名称从 catalog.json 读取，与课文自动保持同步——改课程标题只需
重跑 build_opensource.py，首页会自动更新，不用手改 HTML。
"""
import html
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = _HERE if os.path.basename(_HERE) == 'tools' else os.path.join(_HERE, 'tools')
BASE = os.path.dirname(_HERE) if os.path.basename(_HERE) == 'tools' else _HERE

WEEK_NAMES = {
    1: '大模型基础',
    2: 'Prompt 与工具调用',
    3: 'Agent 基础与控制循环',
    4: '工程化 Agent 服务',
    5: 'RAG 与知识库',
    6: '记忆、规划与人在环路',
    7: '编排、多 Agent 与 MCP',
    8: '企业系统集成',
    9: 'Agent 安全',
    10: '评测、可观测与成本',
    11: '架构、部署与运维',
    12: 'Capstone 企业实战',
}

PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI Agent 从零到企业实战</title>
<meta name="description" content="84 课、12 周的中文 AI Agent 系统课程：从大模型基础到企业级架构、安全、评测与部署实战。">
<style>
  *{box-sizing:border-box}
  body{font-family:system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;
       max-width:880px;margin:0 auto;padding:48px 24px 64px;line-height:1.7;color:#1f2937}
  h1{font-size:2rem;margin:0 0 8px;letter-spacing:-.02em}
  .sub{color:#6b7280;margin:0 0 32px;font-size:1rem}
  .hero{display:block;border:1px solid #2563eb;background:#eff6ff;border-radius:14px;
        padding:20px 22px;margin:0 0 40px;text-decoration:none;color:inherit;transition:.15s}
  .hero:hover{background:#dbeafe;border-color:#1d4ed8}
  .hero b{display:block;font-size:1.15rem;color:#1d4ed8;margin-bottom:6px}
  .hero span{color:#475569;font-size:.93rem}
  h2{font-size:1.05rem;margin:36px 0 12px;color:#374151;
     padding-bottom:8px;border-bottom:1px solid #e5e7eb}
  .wk{margin:0 0 26px}
  .wk-t{font-size:.82rem;color:#6b7280;font-weight:600;letter-spacing:.04em;margin:0 0 8px}
  .wk-t b{color:#374151}
  ol{margin:0;padding:0;list-style:none;
     display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:2px}
  li a{display:flex;gap:9px;align-items:baseline;padding:7px 10px;border-radius:8px;
        text-decoration:none;color:#374151;font-size:.92rem;transition:.12s}
  li a:hover{background:#f3f4f6;color:#111827}
  li .n{color:#9ca3af;font-variant-numeric:tabular-nums;font-size:.82rem;min-width:1.6em}
  li a:hover .n{color:#2563eb}
  footer{margin-top:48px;padding-top:20px;border-top:1px solid #e5e7eb;
         color:#9ca3af;font-size:.85rem}
  footer a{color:#4b5563}
</style>
</head>
<body>
<h1>AI Agent 从零到企业实战</h1>
<p class="sub">84 课 · 12 周 · 中文 AI Agent 系统课程</p>

<a class="hero" href="reader.html">
  <b>打开交互式阅读器 →</b>
  <span>单文件离线可用：滑块可拖动、自测题可作答、图表与公式完整渲染、代码块带语法高亮、进度自动保存</span>
</a>

<h2>课程目录</h2>
__TOC__

<footer>
  内容协议 <a href="CONTENT_LICENSE.md">CC BY-NC-SA 4.0</a> ·
  代码协议 <a href="LICENSE">MIT</a> ·
  <a href="README.md">项目说明</a> ·
  <a href="docs/REVIEW.md">内容审核报告</a>
</footer>
</body>
</html>
"""


def build_toc(catalog):
    """按周分组生成课程列表。"""
    out = []
    by_week = {}
    for l in catalog['lessons']:
        by_week.setdefault(l['w'], []).append(l)
    for w in sorted(by_week):
        out.append(f'<div class="wk"><p class="wk-t">第 {w} 周 · '
                   f'<b>{html.escape(WEEK_NAMES.get(w, ""))}</b></p><ol>')
        for l in by_week[w]:
            t = html.escape(l['title'])
            out.append(f'<li><a href="reader.html#day-{l["n"]}">'
                       f'<span class="n">{l["n"]:02d}</span><span>{t}</span></a></li>')
        out.append('</ol></div>')
    return '\n'.join(out)


def main():
    catalog = json.load(open(os.path.join(BASE, 'catalog.json'), encoding='utf-8'))
    out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, 'dist', 'index.html')
    page = PAGE.replace('__TOC__', build_toc(catalog))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(page)
    print(f'生成首页: {out_path}  ({len(page)/1024:.1f} KB, '
          f'{len(catalog["lessons"])} 课)')


if __name__ == '__main__':
    main()
