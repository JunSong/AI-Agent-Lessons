#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成站点首页（dist/index.html）。

首页与阅读器共用同一套视觉语言（CSS 变量、顶栏、按钮样式），并通过
localStorage 的 `dil-theme` 键共享主题值：在一处切换浅色/深色，另一处
（以及其它标签页）会同步。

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

COURSE_DESC = ('84 课、12 周的中文 AI Agent 系统课程：从大模型基础、Prompt 与工具调用，'
               '到 Agent 控制循环、RAG、MCP、企业集成、安全、评测与部署，最后完成 Capstone 企业实战。')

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

# 与 tools/build_reader.py 的 CSS 变量、顶栏、按钮样式完全一致
CSS = """
:root{
  --d-bg:#0f1115; --d-panel:#171a21; --d-panel2:#1d2129; --d-border:#2a2f3a;
  --d-t1:#e6e8ee; --d-t2:#b6bcc9; --d-t3:#8b93a3; --d-accent:#6ea8fe;
  --d-accent-bg:rgba(110,168,254,.12); --d-code-bg:#0b0d12; --d-track:#343a46; --d-quote:#8b93a3;
  --d-unit:6px; --font: -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",system-ui,sans-serif;
}
body.light{
  --d-bg:#f7f8fa; --d-panel:#fff; --d-panel2:#f1f3f6; --d-border:#e2e5ea;
  --d-t1:#1a1d24; --d-t2:#414754; --d-t3:#7c8492; --d-accent:#2563eb;
  --d-accent-bg:rgba(37,99,235,.08); --d-code-bg:#f4f6f9; --d-track:#dfe3ea;
}
*{box-sizing:border-box}
html,body{margin:0;padding:0;min-height:100%;background:var(--d-bg);color:var(--d-t1);
          font-family:var(--font);font-size:15px;line-height:1.75;
          transition:background .18s,color .18s}
body.light strong{color:#000}
::-webkit-scrollbar{width:10px;height:10px}
::-webkit-scrollbar-thumb{background:var(--d-track);border-radius:5px}
::-webkit-scrollbar-thumb:hover{background:var(--d-t3)}

/* 顶栏：与阅读器 #topbar 一致 */
#topbar{height:46px;border-bottom:1px solid var(--d-border);display:flex;align-items:center;
        gap:12px;padding:0 20px;background:var(--d-bg);position:sticky;top:0;z-index:10}
#topbar .crumb{font-size:12px;color:var(--d-t3);flex:1;overflow:hidden;
               text-overflow:ellipsis;white-space:nowrap}
.icon-btn{background:var(--d-panel2);border:1px solid var(--d-border);color:var(--d-t2);
          border-radius:7px;padding:5px 11px;font-size:12px;cursor:pointer;font-family:inherit}
.icon-btn:hover{border-color:var(--d-accent);color:var(--d-accent)}

/* 正文：与阅读器 .article / .d-h1 / .d-p / .d-h2 一致 */
.wrap{max-width:860px;margin:0 auto;padding:34px 40px 80px}
.d-h1{font-size:26px;font-weight:750;margin:8px 0 8px;line-height:1.35}
.d-p{margin:11px 0;color:var(--d-t1)}
.d-p.sub{color:var(--d-t3);font-size:13px;margin:0 0 30px}
.d-h2{font-size:21px;font-weight:700;margin:34px 0 14px;padding-bottom:8px;
      border-bottom:1px solid var(--d-border)}

/* 课程介绍：整门课的定位、路径、门槛与学习形式 */
.intro{background:var(--d-panel);border:1px solid var(--d-border);border-radius:12px;
       padding:22px 24px;margin:0 0 26px}
.intro h2{font-size:17px;font-weight:700;margin:0 0 10px;color:var(--d-t1)}
.intro p{margin:10px 0;color:var(--d-t2);font-size:14px;line-height:1.8}
.intro strong{color:var(--d-t1)}
.intro-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:18px 0}
.intro-stats div{background:var(--d-panel2);border:1px solid var(--d-border);border-radius:9px;padding:10px 12px}
.intro-stats b{display:block;font-size:19px;line-height:1.5;color:var(--d-accent)}
.intro-stats span{font-size:11.5px;color:var(--d-t3)}
.intro-sub{font-size:13.5px;font-weight:700;color:var(--d-t1);margin:20px 0 8px}
.intro .path{list-style:none;margin:0;padding:0;display:grid;
             grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:10px}
.intro .path li{background:var(--d-panel2);border:1px solid var(--d-border);border-radius:9px;
                padding:10px 12px;font-size:12.5px}
.intro .path li b{display:block;color:var(--d-t1);margin-bottom:3px}
.intro .path li span{color:var(--d-t3);line-height:1.65}
.intro-note{font-size:13px}
@media(max-width:600px){.intro{padding:16px 16px}.intro-stats{grid-template-columns:repeat(2,1fr)}}

/* 课程目录：与阅读器侧栏 .wk-title / .nav-item 一致 */
.wk{margin:0 0 20px}
.wk-t{font-size:11px;color:var(--d-t3);text-transform:uppercase;letter-spacing:.6px;
      margin:16px 10px 6px;font-weight:600}
.wk-t b{color:var(--d-t2)}
ol{margin:0;padding:0;list-style:none;
   display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:2px}
li a{display:flex;gap:8px;align-items:baseline;padding:6px 10px;border-radius:7px;
      text-decoration:none;color:var(--d-t2);font-size:12.5px;transition:background .12s}
li a:hover{background:var(--d-panel2);color:var(--d-t1)}
li .num{font-variant-numeric:tabular-nums;color:var(--d-t3);min-width:26px;font-size:11px}
li a:hover .num{color:var(--d-accent)}

footer{margin-top:44px;padding-top:18px;border-top:1px solid var(--d-border);
       color:var(--d-t3);font-size:12.5px}
footer a{color:var(--d-t2)}
footer a:hover{color:var(--d-accent)}
"""

# 与 tools/build_reader.py 共用同一个 localStorage key
JS = """
/* 主题：与阅读器共享 localStorage 的 `dil-theme` 键 */
const THEME_KEY='dil-theme';
function applyTheme(light){
  document.body.classList.toggle('light',light);
  const b=document.getElementById('themeBtn');
  if(b) b.textContent=light?'☾ 深色':'☀ 浅色';
}
function readTheme(){
  try{ return localStorage.getItem(THEME_KEY)==='light'; }catch(e){ return false; }
}
function saveTheme(light){
  try{ localStorage.setItem(THEME_KEY,light?'light':'dark'); }catch(e){}
}
applyTheme(readTheme());
document.getElementById('themeBtn').onclick=()=>{
  const light=!document.body.classList.contains('light');
  applyTheme(light); saveTheme(light);
};
window.addEventListener('storage',e=>{ if(e.key===THEME_KEY) applyTheme(readTheme()); });
"""

PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI Agent 从零到企业实战</title>
<meta name="description" content="__DESC__">
<link rel="canonical" href="https://junsong.github.io/AI-Agent-Lessons/">
<meta property="og:type" content="website">
<meta property="og:title" content="AI Agent 从零到企业实战">
<meta property="og:description" content="__DESC__">
<meta property="og:url" content="https://junsong.github.io/AI-Agent-Lessons/">
<meta name="twitter:card" content="summary">
<script type="application/ld+json">__LD__</script>
<style>__CSS__</style>
</head>
<body>
<div id="topbar">
  <span class="crumb">AI Agent 从零到企业实战 · 84 课 / 12 周</span>
  <a class="icon-btn" href="reader.html">交互式阅读器</a>
  <button class="icon-btn" id="themeBtn">☀ 浅色</button>
</div>

<div class="wrap">
  <h1 class="d-h1">AI Agent 从零到企业实战</h1>
  <p class="d-p sub">84 课 · 12 周 · 中文 AI Agent 系统课程</p>

  <section class="intro" aria-labelledby="intro-title">
    <h2 id="intro-title">关于这套课程</h2>
    <p>这是一套 84 课、12 周、约 111 万字的中文 AI Agent 系统课程。从 Token、上下文窗口与 Prompt 讲起，
       一路走到 Agent 控制循环、RAG 与知识库、MCP、企业系统集成、安全、评测与成本、部署运维，
       最后以 Capstone 企业实战收尾。</p>
    <p>内容取向是<strong>工程化</strong>而非「调包演示」：控制权边界、状态与持久化、结构化输出、
       上下文预算、失败重试与幂等、评测与成本、灰度与回滚——这些真正决定企业项目能否上线的部分，
       都有专门篇幅。</p>
    <div class="intro-stats">
      <div><b>84 课</b><span>12 周 · 每周 7 课</span></div>
      <div><b>111 万字</b><span>纯中文课文</span></div>
      <div><b>0 元起</b><span>多数课可无密钥运行</span></div>
      <div><b>5 题 / 课</b><span>课后自测含答案解析</span></div>
    </div>
    <h3 class="intro-sub">四段式学习路径</h3>
    <ol class="path">
      <li><b>打基础 · 第 1–2 周</b><span>大模型原理、Token 与上下文、Prompt 设计、工具调用、流式响应与错误处理</span></li>
      <li><b>造 Agent · 第 3–7 周</b><span>控制循环、工程化服务、RAG 与知识库、记忆与规划、编排、多 Agent 与 MCP</span></li>
      <li><b>上生产 · 第 8–11 周</b><span>企业系统集成、Agent 安全、评测可观测与成本、架构部署与运维</span></li>
      <li><b>做实战 · 第 12 周</b><span>Capstone 企业实战，把前面的模块串成完整系统</span></li>
    </ol>
    <h3 class="intro-sub">适合谁 / 学习门槛</h3>
    <p class="intro-note">会写 Python 3.11+ 的函数、类与基础异步，了解 HTTP / JSON / 命令行即可；
       不要求机器学习或数学推导背景，也不需要 GPU。每课标注难度、实践环境与 API 费用，
       典型结构为：学习目标 → 原理讲解 → 图解与示例 → 编程实践 → 课后自测 → 延伸阅读。
       课文可在线逐课阅读，也可用交互式阅读器体验滑块、自测与图表，或直接下载 Markdown 原文。</p>
  </section>

  <p class="d-p" style="margin:0 0 8px"><a href="glossary.html">按概念浏览 84 个核心术语 →</a></p>

  <h2 class="d-h2">课程目录</h2>
__TOC__

  <footer>
    作者 <a href="https://github.com/JunSong" target="_blank" rel="noopener noreferrer">阿熊学AI</a> ·
    内容协议 <a href="CONTENT_LICENSE.md">CC BY-NC-SA 4.0</a> ·
    代码协议 <a href="LICENSE">MIT</a> ·
    <a href="README.md">项目说明</a>
  </footer>
</div>

<script>__JS__</script>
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
            href = f'lessons/week-{l["w"]:02d}/day-{l["n"]:02d}.html'
            out.append(f'<li><a href="{href}">'
                       f'<span class="num">{l["n"]:02d}</span><span>{t}</span></a></li>')
        out.append('</ol></div>')
    return '\n'.join(out)


def build_structured_data(catalog):
    """首页结构化数据：Course + Organization + ItemList（课程目录）。"""
    site = 'https://junsong.github.io/AI-Agent-Lessons'
    items = [{'@type': 'ListItem', 'position': l['n'],
              'name': f'第 {l["n"]:02d} 课：{l["title"]}',
              'url': f'{site}/lessons/week-{l["w"]:02d}/day-{l["n"]:02d}.html'}
             for l in catalog['lessons']]
    return json.dumps({
        '@context': 'https://schema.org', '@graph': [
            {'@type': 'Organization', '@id': site + '/#org', 'name': '阿熊学AI',
             'url': site + '/', 'sameAs': ['https://github.com/JunSong']},
            {'@type': 'Course', '@id': site + '/#course', 'name': 'AI Agent 从零到企业实战',
             'description': COURSE_DESC,
             'coursePrerequisites': 'Python 3.11+ 基础，了解 HTTP / JSON / 命令行；无需机器学习背景或 GPU',
             'inLanguage': 'zh-CN', 'url': site + '/',
             'author': {'@id': site + '/#org'},
             'provider': {'@id': site + '/#org'},
             'hasCourseInstance': {'@type': 'CourseInstance', 'courseMode': 'online',
                                   'inLanguage': 'zh-CN'}},
            {'@type': 'ItemList', 'name': '课程目录', 'numberOfItems': len(items),
             'itemListElement': items},
        ]}, ensure_ascii=False)


def main():
    catalog = json.load(open(os.path.join(BASE, 'catalog.json'), encoding='utf-8'))
    out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, 'dist', 'index.html')
    page = (PAGE.replace('__CSS__', CSS)
                .replace('__DESC__', COURSE_DESC)
                .replace('__JS__', JS)
                .replace('__LD__', build_structured_data(catalog))
                .replace('__TOC__', build_toc(catalog)))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(page)
    print(f'生成首页: {out_path}  ({len(page)/1024:.1f} KB, '
          f'{len(catalog["lessons"])} 课)')

    # robots.txt / sitemap.xml 与首页一起生成，保证目录变更后立即同步
    out_dir = os.path.dirname(os.path.abspath(out_path))
    robots = """# 允许所有搜索引擎与 AI 搜索爬虫抓取（包括 OAI-SearchBot、ClaudeBot、PerplexityBot）
User-agent: *
Allow: /

Sitemap: https://junsong.github.io/AI-Agent-Lessons/sitemap.xml
"""
    open(os.path.join(out_dir, 'robots.txt'), 'w', encoding='utf-8').write(robots)
    urls = [('https://junsong.github.io/AI-Agent-Lessons/', None),
            ('https://junsong.github.io/AI-Agent-Lessons/reader.html', None),
            ('https://junsong.github.io/AI-Agent-Lessons/glossary.html', None)]
    for l in catalog['lessons']:
        urls.append((f'https://junsong.github.io/AI-Agent-Lessons/lessons/'
                     f'week-{l["w"]:02d}/day-{l["n"]:02d}.html', None))
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, _ in urls:
        sm.append(f'  <url><loc>{u}</loc></url>')
    sm.append('</urlset>')
    open(os.path.join(out_dir, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(sm) + '\n')
    print(f'生成 robots.txt / sitemap.xml（{len(urls)} 条 URL）')


if __name__ == '__main__':
    main()
