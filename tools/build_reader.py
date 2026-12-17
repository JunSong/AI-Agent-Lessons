#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""组装单文件 HTML 阅读器：引擎 + 84课原文 + CSS + 导航JS"""
import json, sys, os, re

# 脚本可能放在仓库根目录或 tools/ 下，两处都能定位到仓库根
_HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = _HERE if os.path.basename(_HERE) == 'tools' else os.path.join(_HERE, 'tools')
BASE = os.path.dirname(_HERE) if os.path.basename(_HERE) == 'tools' else _HERE
ENGINE = open(os.path.join(TOOLS, 'dil_render.js'), encoding='utf-8').read()
LESSONS = json.load(open(os.path.join(BASE, 'data', 'lessons_raw.json'), encoding='utf-8'))

# KaTeX 离线资源（字体已 base64 内嵌到 CSS，见 build 时生成的 /tmp/katex_inline.css）
def _read(p, default=''):
    try: return open(p, encoding='utf-8').read()
    except Exception: return default
VENDOR = os.path.join(BASE, 'vendor')
KATEX_JS = _read(os.path.join(VENDOR, 'katex.min.js'))
KATEX_CSS = _read(os.path.join(VENDOR, 'katex_inline.css'))

# highlight.js 离线资源（esbuild 打包为 IIFE，含 python/bash/json/sql/yaml/http/dockerfile 等）
HLJS_JS = _read(os.path.join(VENDOR, 'hljs_bundle.js'))

# 标题与周次
def week_of(n): return (n-1)//7+1
WEEK_TOPICS = {1:"大模型基础",2:"Prompt与工具调用",3:"Agent基础与控制循环",4:"工程化Agent服务",
5:"RAG与知识库",6:"记忆规划与人在环路",7:"编排多Agent与MCP",8:"企业系统集成",
9:"Agent安全",10:"评测可观测与成本",11:"架构部署与运维",12:"Capstone企业实战"}
def title_of(n):
    t = LESSONS[str(n)]
    m = re.search(r'#{1,3}\s*第\s*0?(\d{1,2})\s*课[：:｜|.、\s]*([^\n]+)', t[:600])
    return m.group(2).strip().rstrip('｜|') if m else f'第{n}课'

# 构造课程数据（编号、标题、周、原文）
# 先做会话噪音清洗——阅读器与 Markdown 课文共用 tools/clean_source.py，
# 否则这里会残留"下一课预告""课程推送进度""归档目录"等内部信息。
sys.path.insert(0, TOOLS)
import clean_source
CLEAN_LESSONS, ANSWERS, CLEAN_STATS = clean_source.clean_all(LESSONS)
print('清洗统计:', CLEAN_STATS)

course_data = []
for n in range(1,85):
    src = CLEAN_LESSONS[str(n)]
    # 自测答案在整节删除时可能被一并删掉，补回文末
    ans = ANSWERS.get(str(n))
    if ans:
        src += '\n\n## 参考答案\n\n' + ans[0] + '\n'
    course_data.append({"n":n,"title":title_of(n),"week":week_of(n),"src":src})
DATA_JSON = json.dumps(course_data, ensure_ascii=False).replace('</','<\\/')

CSS = r"""
:root{
  --d-bg:#0f1115; --d-panel:#171a21; --d-panel2:#1d2129; --d-border:#2a2f3a;
  --d-t1:#e6e8ee; --d-t2:#b6bcc9; --d-t3:#8b93a3; --d-accent:#6ea8fe;
  --d-accent-bg:rgba(110,168,254,.12); --d-code-bg:#0b0d12; --d-track:#343a46; --d-quote:#8b93a3;
  --d-unit:6px; --font: -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",system-ui,sans-serif;
}
*{box-sizing:border-box}
html,body{margin:0;padding:0;height:100%;background:var(--d-bg);color:var(--d-t1);font-family:var(--font);font-size:15px;line-height:1.75}
#app{display:flex;height:100vh;overflow:hidden}
/* 侧栏 */
#sidebar{width:290px;flex:0 0 290px;background:var(--d-panel);border-right:1px solid var(--d-border);display:flex;flex-direction:column}
.sb-head{padding:18px 18px 12px;border-bottom:1px solid var(--d-border)}
.sb-head h1{font-size:15px;margin:0 0 4px;font-weight:700;letter-spacing:.2px}
.sb-head .sub{font-size:11px;color:var(--d-t3)}
.search-wrap{margin:12px 14px 6px;position:relative}
.search-wrap input{width:100%;background:var(--d-panel2);border:1px solid var(--d-border);border-radius:8px;color:var(--d-t1);padding:8px 10px 8px 30px;font-size:13px;outline:none}
.search-wrap input:focus{border-color:var(--d-accent)}
.search-wrap::before{content:"⌕";position:absolute;left:10px;top:6px;color:var(--d-t3);font-size:16px}
#nav{overflow-y:auto;flex:1;padding:6px 8px 20px}
.wk-title{font-size:11px;color:var(--d-t3);text-transform:uppercase;letter-spacing:.6px;margin:16px 10px 6px;font-weight:600}
.nav-item{display:flex;gap:8px;align-items:baseline;padding:6px 10px;border-radius:7px;cursor:pointer;font-size:12.5px;color:var(--d-t2);transition:background .12s}
.nav-item:hover{background:var(--d-panel2)}
.nav-item.active{background:var(--d-accent-bg);color:var(--d-accent);font-weight:600}
.nav-item .num{font-variant-numeric:tabular-nums;color:var(--d-t3);min-width:26px;font-size:11px}
.nav-item.active .num{color:var(--d-accent)}
/* 主区 */
#main{flex:1;display:flex;flex-direction:column;overflow:hidden}
#topbar{height:46px;flex:0 0 46px;border-bottom:1px solid var(--d-border);display:flex;align-items:center;gap:12px;padding:0 20px;background:var(--d-bg)}
#topbar .crumb{font-size:12px;color:var(--d-t3);flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.icon-btn{background:var(--d-panel2);border:1px solid var(--d-border);color:var(--d-t2);border-radius:7px;padding:5px 11px;font-size:12px;cursor:pointer}
.icon-btn:hover{border-color:var(--d-accent);color:var(--d-accent)}
.icon-btn:disabled{opacity:.35;cursor:default}
#content{flex:1;overflow-y:auto;padding:34px 0 120px;scroll-behavior:smooth}
.article{max-width:860px;margin:0 auto;padding:0 40px}
/* 正文排版 */
.d-h1{font-size:26px;font-weight:750;margin:8px 0 18px;line-height:1.35}
.d-h2{font-size:21px;font-weight:700;margin:34px 0 14px;padding-bottom:8px;border-bottom:1px solid var(--d-border)}
.d-h3{font-size:17px;font-weight:650;margin:24px 0 10px}
.d-h4{font-size:15px;font-weight:650;margin:18px 0 8px;color:var(--d-t2)}
.d-p{margin:11px 0;color:var(--d-t1)}
.d-sep{border:0;border-top:1px solid var(--d-border);margin:26px 0}
.il-code,.d-code code{font-family:"SF Mono",Menlo,Consolas,monospace}
.il-code{background:var(--d-panel2);padding:1px 5px;border-radius:4px;font-size:.9em;color:#f0a3c0}
/* 代码块容器：顶部工具栏（语言标签 + 复制）+ 左侧行号栏 */
.d-codewrap{margin:16px 0;border:1px solid var(--d-border);border-radius:10px;overflow:hidden;background:var(--d-code-bg)}
.d-codebar{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:6px 10px 6px 13px;background:var(--d-panel2);border-bottom:1px solid var(--d-border)}
.d-codelang{font-size:11px;letter-spacing:.4px;color:var(--d-t3);text-transform:lowercase;font-family:"SF Mono",Menlo,Consolas,monospace}
.d-copy{background:transparent;border:1px solid var(--d-border);color:var(--d-t3);border-radius:6px;padding:3px 10px;font-size:11px;cursor:pointer;font-family:var(--font);transition:all .12s}
.d-copy:hover{color:var(--d-accent);border-color:var(--d-accent);background:var(--d-accent-bg)}
.d-copy.done{color:#22c55e;border-color:rgba(34,197,94,.45)}
/* 横向可滚动区域：行号栏固定在左侧，代码滚动时行号不动 */
.d-codebody{display:flex;align-items:stretch;overflow-x:auto}
.d-codegutter{flex:0 0 auto;padding:12px 9px 12px 13px;text-align:right;color:var(--d-t3);opacity:.45;
  font-family:"SF Mono",Menlo,Consolas,monospace;font-size:12.5px;line-height:1.6;
  user-select:none;-webkit-user-select:none;border-right:1px solid var(--d-border);background:rgba(255,255,255,.015)}
.d-codegutter span{display:block;font-variant-numeric:tabular-nums}
.d-codebody .d-code{margin:0;border:0;border-radius:0;background:transparent;padding:12px 16px;overflow:visible;flex:1 1 auto;min-width:0}
.d-code{background:var(--d-code-bg);border:1px solid var(--d-border);border-radius:10px;padding:15px 17px;overflow-x:auto;margin:16px 0;line-height:1.6}
.d-code code{font-size:12.5px;color:#c8d3e0;white-space:pre;display:block}
/* ===== highlight.js 配色（深色主题） ===== */
.hljs{color:#c8d3e0;background:transparent}
.hljs-comment,.hljs-quote{color:#5f6b7a;font-style:italic}
.hljs-keyword,.hljs-selector-tag,.hljs-literal,.hljs-doctag,.hljs-name,.hljs-type{color:#c792ea}
.hljs-string,.hljs-regexp,.hljs-addition,.hljs-attribute,.hljs-meta .hljs-string{color:#a5d6a7}
.hljs-number,.hljs-variable,.hljs-template-variable,.hljs-selector-attr,.hljs-selector-pseudo{color:#f78c6c}
.hljs-title,.hljs-section,.hljs-title.class_,hljs-title.function_,hljs-title.class_.inherited__,.hljs-title.function_.inherited__{color:#82aaff}
.hljs-attr,.hljs-selector-class,.hljs-selector-id,.hljs-selector-attr,.hljs-selector-pseudo{color:#ffcb6b}
.hljs-built_in,.hljs-symbol,.hljs-bullet,.hljs-link{color:#89ddff}
.hljs-meta,.hljs-meta .hljs-keyword,.hljs-subst{color:#7fdbca}
.hljs-deletion{color:#ff5370}
.hljs-emphasis{font-style:italic}
.hljs-strong{font-weight:700}
/* ===== highlight.js 配色（浅色主题） ===== */
body.light .hljs{color:#1f2937}
body.light .hljs-comment,.body.light .hljs-quote{color:#8a94a6}
body.light .hljs-keyword,.body.light .hljs-selector-tag,.body.light .hljs-literal,.body.light .hljs-doctag,.body.light .hljs-name,.body.light .hljs-type{color:#8250df}
body.light .hljs-string,.body.light .hljs-regexp,.body.light .hljs-addition,.body.light .hljs-attribute,.body.light .hljs-meta .hljs-string{color:#0a7d33}
body.light .hljs-number,.body.light .hljs-variable,.body.light .hljs-template-variable,.body.light .hljs-selector-attr,.body.light .hljs-selector-pseudo{color:#b35900}
body.light .hljs-title,.body.light .hljs-section,.body.light .hljs-title.class_,body.light .hljs-title.function_,body.light .hljs-title.class_.inherited__,.body.light .hljs-title.function_.inherited__{color:#0550ae}
body.light .hljs-attr,.body.light .hljs-selector-class,.body.light .hljs-selector-id,.body.light .hljs-selector-attr,.body.light .hljs-selector-pseudo{color:#953800}
body.light .hljs-built_in,.body.light .hljs-symbol,.body.light .hljs-bullet,.body.light .hljs-link{color:#1c7c8c}
body.light .hljs-meta,.body.light .hljs-meta .hljs-keyword,.body.light .hljs-subst{color:#116329}
body.light .hljs-deletion{color:#cf222e}
.d-list{margin:10px 0;padding-left:22px}
.d-list li{margin:5px 0}
.d-tablewrap{overflow-x:auto;margin:16px 0}
.d-table{border-collapse:collapse;width:100%;font-size:13.5px}
.d-table th,.d-table td{border:1px solid var(--d-border);padding:8px 11px;text-align:left;vertical-align:top}
.d-table th{background:var(--d-panel2);font-weight:600;color:var(--d-t1)}
.d-table tr:nth-child(even) td{background:rgba(255,255,255,.015)}
a{color:var(--d-accent);text-decoration:none}a:hover{text-decoration:underline}
strong{font-weight:700;color:#fff}
/* DIL 组件 */
.d-box{border-radius:12px;padding:12px;margin:14px 0}
.d-card{background:var(--d-panel);border:1px solid var(--d-border);padding:16px}
.d-box.d-border{border:1px solid var(--d-border)}
/* 进度槽/进度条：内外两条共用同一基线，无默认内外边距；多色段横排 */
.d-box.d-bar{display:flex;flex-direction:row;align-items:stretch;padding:0;margin:0;box-sizing:border-box;overflow:hidden;flex-shrink:0}
/* 色段本身是直角矩形，圆角统一由外层槽的 overflow+border-radius 裁切；
   若色段自带 radius（如胶囊进度条的内芯），内联样式优先级更高，仍然保留。 */
.d-box.d-bar>.d-box{padding:0;margin:0;border-radius:0;box-sizing:border-box;flex-shrink:0;align-self:stretch}
/* 固定尺寸的小色块（图例圆点等）：不参与 .d-box 的默认内边距 */
.d-box.d-dot{padding:0;margin:0;box-sizing:border-box;flex-shrink:0}
/* row 内的 flex 文本列盒：纯布局容器，去掉默认内/外边距避免整行被撑高；
   其中标题与说明文字紧凑左对齐（.d-caption 默认是居中的）。 */
.d-box.d-col{padding:0;margin:0;min-width:0}
.d-box.d-col .d-p{margin:0}
.d-box.d-col .d-caption{text-align:left;margin:2px 0 0}
.d-box.d-center p.d-p{margin:0}
.d-box.d-center .d-icon{display:block;line-height:1}
.d-row{display:flex;gap:10px;align-items:center;margin:8px 0}
.d-grid{display:grid;gap:10px;margin:12px 0}
.d-grid-item{background:var(--d-panel2);border-radius:9px;padding:12px;text-align:center}
.d-caption{font-size:11.5px;color:var(--d-t3);margin:6px 0;text-align:center}
.d-title{font-weight:700;margin:6px 0;text-align:center}
.d-badge{display:inline-block;background:var(--d-accent-bg);color:var(--d-accent);border:1px solid rgba(110,168,254,.3);border-radius:999px;padding:2px 10px;font-size:11px;font-weight:600}
.d-label{font-size:12px;color:var(--d-t2);font-weight:600}
.d-divider{border:0;border-top:1px solid var(--d-border);margin:14px 0}
.d-icon{font-size:1.1em}
.d-btn{background:var(--d-accent);color:#0a0e16;border:0;border-radius:8px;padding:8px 18px;font-size:13px;font-weight:650;cursor:pointer}
.d-btn:hover{filter:brightness(1.08)}
.d-btn:disabled{background:var(--d-panel2);color:var(--d-t3);cursor:default}
.d-btn-outline{background:transparent;color:var(--d-accent);border:1px solid var(--d-accent)}
.d-choice{display:flex;gap:10px;align-items:flex-start;padding:7px 10px;border:1px solid var(--d-border);border-radius:8px;margin:5px 0;cursor:pointer;color:var(--d-t2)}
.d-choice:hover{border-color:var(--d-accent)}
.d-choice.sel{background:var(--d-accent-bg);border-color:var(--d-accent);color:var(--d-t1)}
.d-radio-dot,.d-check-box{flex:0 0 15px;width:15px;height:15px;border:1.5px solid var(--d-t3);border-radius:50%;margin-top:3px}
.d-check-box{border-radius:4px}
.d-choice.sel .d-radio-dot{background:var(--d-accent);border-color:var(--d-accent);box-shadow:inset 0 0 0 3px var(--d-panel)}
.d-choice.sel .d-check-box{background:var(--d-accent);border-color:var(--d-accent)}
.d-select,.d-input,.d-seg{background:var(--d-panel2);border:1px dashed var(--d-border);border-radius:8px;padding:8px 12px;margin:8px 0;font-size:12px;color:var(--d-t3)}
/* ===== 真实表单控件 ===== */
.d-field{width:100%;background:var(--d-panel2);border:1px solid var(--d-border);border-radius:8px;padding:9px 12px;
  color:var(--d-t1);font-family:var(--font);font-size:13.5px;line-height:1.6;outline:none;transition:border-color .12s}
.d-field:focus{border-color:var(--d-accent)}
.d-field::placeholder{color:var(--d-t3)}
.d-textarea{resize:vertical;min-height:62px;display:block}
.d-field-sm{font-size:12.5px;padding:6px 10px}
.d-select{width:100%;appearance:none;cursor:pointer;padding:9px 12px;font-size:13.5px;color:var(--d-t1);
  border-style:solid;background-image:none}
.d-select-block{width:100%}
/* 分段控件：ChatGPT 里是胶囊形标签组 */
.d-seg{display:inline-flex;gap:4px;padding:3px;margin:10px 0;background:var(--d-panel2);border:1px solid var(--d-border);
  border-radius:9px;border-style:solid;flex-wrap:wrap}
.d-seg-btn{background:transparent;border:0;color:var(--d-t3);padding:6px 14px;border-radius:7px;font-size:12.5px;
  cursor:pointer;font-family:var(--font);font-weight:500;transition:all .12s;white-space:nowrap}
.d-seg-btn:hover{color:var(--d-t1)}
.d-seg-btn.sel{background:var(--d-bg);color:var(--d-t1);font-weight:650;box-shadow:0 1px 3px rgba(0,0,0,.28)}
body.light .d-seg-btn.sel{background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.12)}
/* 圆形对勾（ChatGPT 的 checkbox 是圆形，不是方块） */
.d-check-dot{position:relative}
.d-choice.sel .d-check-dot::after{content:"";position:absolute;left:4px;top:1px;width:4px;height:8px;
  border:solid var(--d-bg);border-width:0 2px 2px 0;transform:rotate(42deg)}
body.light .d-choice.sel .d-check-dot::after{border-color:#fff}
/* 独立 checkbox（表单里的）不加边框框，只保留圆点+文字，与 ChatGPT 一致；
   自测题里的选项仍保留边框框 */
.d-choice.d-check{border-color:transparent;background:transparent;padding:3px 0;margin:4px 0}
.d-choice.d-check:hover{border-color:transparent}
.d-choice.d-check.sel{background:transparent;border-color:transparent;color:var(--d-t1)}
.d-btn-block{width:100%;display:flex;align-items:center;justify-content:center;gap:7px}
.d-btn-outline{background:transparent;color:var(--d-accent);border:1px solid var(--d-accent)}
/* 图表 */
.d-chart{background:var(--d-panel2);border:1px solid var(--d-border);border-radius:12px;padding:14px 16px 12px;margin:16px 0;color:var(--d-t2)}
.d-chart svg{max-width:100%;width:100%;height:auto;display:block;margin:0;overflow:visible}
.d-chart-legends{display:flex;flex-wrap:wrap;gap:14px;justify-content:center;margin-top:10px;font-size:11.5px;color:var(--d-t2)}
.d-chart-legend{display:inline-flex;align-items:center;gap:6px}
.d-chart-legend i{width:10px;height:10px;border-radius:3px;display:inline-block}
/* 真实可拖动滑块 */
.d-slider-wrap{position:relative;margin:10px 0 22px;padding-top:2px}
.d-slider-top{display:flex;justify-content:flex-end;margin-bottom:2px}
.d-slider-readout{font-variant-numeric:tabular-nums;font-weight:700;color:var(--d-accent);font-size:14px;background:var(--d-accent-bg);border:1px solid rgba(110,168,254,.3);border-radius:6px;padding:1px 9px;min-width:44px;text-align:center}
.d-slider-input{-webkit-appearance:none;appearance:none;width:100%;height:6px;border-radius:999px;outline:none;cursor:pointer;
  background:linear-gradient(90deg,var(--d-accent) 0%,var(--d-accent) var(--fill,0%),var(--d-border) var(--fill,0%),var(--d-border) 100%);margin:8px 0 4px}
.d-slider-input::-webkit-slider-thumb{-webkit-appearance:none;appearance:none;width:18px;height:18px;border-radius:50%;background:#fff;border:3px solid var(--d-accent);box-shadow:0 1px 4px rgba(0,0,0,.4);cursor:grab;transition:transform .1s}
.d-slider-input::-webkit-slider-thumb:active{cursor:grabbing;transform:scale(1.15)}
.d-slider-input::-moz-range-thumb{width:14px;height:14px;border-radius:50%;background:#fff;border:3px solid var(--d-accent);cursor:grab}
.d-slider-marks{position:relative;height:16px;margin-top:2px}
.d-slider-mark{position:absolute;transform:translateX(-50%);font-size:10.5px;color:var(--d-t3);white-space:nowrap}
.d-slider-mark::before{content:"";position:absolute;left:50%;top:-6px;width:1px;height:4px;background:var(--d-t3)}
.d-checkbox{cursor:pointer}
body.light .d-slider-readout{color:var(--d-accent)}
svg{max-width:100%;height:auto;display:block;margin:14px auto}
.d-code .language-python code,.d-code code[class*="language-"]{color:#c8d3e0}
/* 数学公式 */
.d-math-block{display:block;margin:18px 0;text-align:center;overflow-x:auto;overflow-y:hidden;padding:2px 0}
.d-math-block .katex-display{margin:0}
.d-math-inline{display:inline}
.d-math-fallback{color:#e5a3c0;background:rgba(229,163,192,.08);border-radius:4px;padding:1px 4px;font-size:12.5px}
body.light .d-math-fallback{color:#a31545;background:rgba(163,21,69,.06)}
/* 固定深色盒子（theme="dark"）：背景写死为深色，浅色主题下必须把盒内的
   语义色变量也固定在深色配色，否则文字会随页面变成深色而看不清。
   在盒子级别重定义变量，内联 style="color:var(--d-t2)" 的子元素也会跟着变亮。 */
.d-box.d-theme-dark{
  --d-t1:#e6e8ee; --d-t2:#b6bcc9; --d-t3:#8b93a3;
  --d-accent:#6ea8fe; --d-accent-bg:rgba(110,168,254,.12);
  --d-panel:#1d2129; --d-panel2:#232833; --d-border:#3b4250; --d-code-bg:#0b0d12;
  color:var(--d-t1);
}
.d-box.d-theme-dark strong,body.light .d-box.d-theme-dark strong{color:#fff}
.d-box.d-theme-dark .d-code code,body.light .d-box.d-theme-dark .d-code code{color:#c8d3e0}
/* 主题切换 */
body.light{
  --d-bg:#f7f8fa; --d-panel:#fff; --d-panel2:#f1f3f6; --d-border:#e2e5ea;
  --d-t1:#1a1d24; --d-t2:#414754; --d-t3:#7c8492; --d-accent:#2563eb;
  --d-accent-bg:rgba(37,99,235,.08); --d-code-bg:#f4f6f9; --d-track:#dfe3ea;
}
body.light strong{color:#000}
body.light .d-code code{color:#1f2937}
body.light .d-btn{color:#fff}
body.light .d-choice.sel .d-radio-dot{box-shadow:inset 0 0 0 3px #fff}
::-webkit-scrollbar{width:10px;height:10px}
::-webkit-scrollbar-thumb{background:var(--d-border);border-radius:6px}
::-webkit-scrollbar-track{background:transparent}
"""

JS = r"""
const DATA = __DATA__;
let cur = 0, stateMap = {};
const $ = s=>document.querySelector(s);
const content = $('#content');

function buildNav(filter){
  const nav = $('#nav'); nav.innerHTML='';
  let lastWeek=0;
  DATA.forEach((c,i)=>{
    if(filter && !(String(c.n)+c.title).toLowerCase().includes(filter.toLowerCase())) return;
    if(c.week!==lastWeek){ lastWeek=c.week;
      const t=document.createElement('div'); t.className='wk-title';
      t.textContent=`第 ${c.week} 周 · `+({1:"大模型基础",2:"Prompt与工具调用",3:"Agent基础与控制循环",4:"工程化Agent服务",5:"RAG与知识库",6:"记忆规划与人在环路",7:"编排多Agent与MCP",8:"企业系统集成",9:"Agent安全",10:"评测可观测与成本",11:"架构部署与运维",12:"Capstone企业实战"}[c.week]);
      nav.appendChild(t);
    }
    const el=document.createElement('div'); el.className='nav-item'+(i===cur?' active':'');
    el.dataset.idx=i;
    el.innerHTML=`<span class="num">${String(c.n).padStart(2,'0')}</span><span>${c.title}</span>`;
    el.onclick=()=>go(i);
    nav.appendChild(el);
  });
}

function render(i){
  cur=i;
  const c=DATA[i];
  if(!stateMap[i]) stateMap[i]={};
  const rerender=()=>{ const y=content.scrollTop; renderContentOnly(); content.scrollTop=y; };
  let html='';
  try{ html = DIL.renderLesson(c.src, rerender, stateMap[i]); }
  catch(e){ html='<p>渲染出错：'+e.message+'</p><pre>'+DIL.esc(c.src.slice(0,2000))+'</pre>'; }
  content.innerHTML=`<article class="article">${html}</article>`;
  $('#crumb').textContent=`AI Agent 从零到企业实战 · 第 ${c.n}/84 课 · ${c.title}`;
  $('#prevBtn').disabled=(i===0); $('#nextBtn').disabled=(i===83);
  bindInteractions();
  document.querySelectorAll('.nav-item').forEach(x=>x.classList.toggle('active',+x.dataset.idx===i));
  content.scrollTop=0;
}
function renderContentOnly(){
  const c=DATA[cur];
  const rerender=()=>{ const y=content.scrollTop; renderContentOnly(); content.scrollTop=y; };
  let html='';
  try{ html=DIL.renderLesson(c.src,rerender,stateMap[cur]); }catch(e){ html='<p>渲染出错</p>'; }
  content.innerHTML=`<article class="article">${html}</article>`;
  bindInteractions();
}
function go(i){ if(i<0||i>=DATA.length)return; render(i); syncHash(); }

/* 支持从外部用 #day-N 直达某课（如首页课程名点击跳转） */
function lessonFromHash(){
  const m=/^#day-(\d+)$/.exec(location.hash||'');
  if(!m)return -1;
  const n=parseInt(m[1],10);
  return DATA.findIndex(c=>c.n===n);
}
function syncHash(){
  const c=DATA[cur]; if(!c)return;
  const want='#day-'+c.n;
  if(location.hash!==want) history.replaceState(null,'',want);
}
window.addEventListener('hashchange',()=>{
  const i=lessonFromHash();
  if(i>=0&&i!==cur) render(i);
});

/* ===== 交互控件：静默更新 state 后，用新 HTML 对现有 DOM 打补丁（不替换节点，拖动不中断） =====
 * 对齐策略：交互控件用 data-sid/data-cbid 精确定位；普通节点按同层级索引对齐。
 * 节点结构发生变化时（如 {#if}/{#each} 数量改变），该子树整体替换。 */
function sameAttrs(o,n,skipValue){
  for(const a of Array.from(n.attributes)){
    if(skipValue && a.name==='value') continue;
    if(o.getAttribute(a.name)!==a.value) o.setAttribute(a.name,a.value);
  }
  for(const a of Array.from(o.attributes)){
    if(!n.hasAttribute(a.name)) o.removeAttribute(a.name);
  }
}
/* 对齐同步一棵子树：属性 + 子节点（含文本节点）。
 * 子节点数量或类型不一致时，该节点整体替换innerHTML，保证结构正确。 */
function patchNode(o,n){
  const isRange=o.nodeType===1&&o.matches&&o.matches('input.d-slider-input');
  if(o.nodeType!==n.nodeType){ if(o.parentNode)o.parentNode.replaceChild(n.cloneNode(true),o); return; }
  if(o.nodeType===3){ // 文本节点
    if(o.nodeValue!==n.nodeValue)o.nodeValue=n.nodeValue;
    return;
  }
  if(o.nodeType!==1)return;
  sameAttrs(o,n,isRange);
  if(isRange){
    const mn=parseFloat(n.min),mx=parseFloat(n.max),v=parseFloat(o.value);
    if(isFinite(mn)&&isFinite(mx)&&mx>mn) o.style.setProperty('--fill',(((v-mn)/(mx-mn))*100).toFixed(2)+'%');
    const sid=o.dataset.sid, ro=content.querySelector('[data-readout="'+sid+'"]');
    if(ro) ro.textContent=fmtNum(v);
    return; // input 无子节点
  }
  if(o.classList&&o.classList.contains('d-checkbox')){
    const on=n.dataset.checked==='1';
    o.dataset.checked=on?'1':'0';
    o.classList.toggle('sel',on);
  }
  // d-cond 的"显示哪个分支"由 restoreQuizState 统一恢复，
  // 但分支内部的 DOM 结构与属性仍要正常同步（如按钮的 disabled 态）
  if(o.classList&&o.classList.contains('d-cond')){
    const t=o.querySelector('.d-cond-t'), f=o.querySelector('.d-cond-f');
    const nt=n.querySelector('.d-cond-t'), nf=n.querySelector('.d-cond-f');
    if(t&&nt)patchNode(t,nt);
    if(f&&nf)patchNode(f,nf);
    return;
  }
  // 表单控件的值由用户输入决定，补丁时保留旧值，只同步其他属性
  if(o.classList&&(o.classList.contains('d-field')||o.classList.contains('d-select'))){
    const keep=o.value;
    sameAttrs(o,n,true); // skipValue=true：保留用户已输入的值
    if(o.value!==keep)o.value=keep;
    return;
  }
  const oc=Array.from(o.childNodes), nc=Array.from(n.childNodes);
  if(oc.length!==nc.length){ o.innerHTML=n.innerHTML; return; }
  for(let i=0;i<oc.length;i++) patchNode(oc[i],nc[i]);
}
function patchChildren(oldParent,newParent){
  patchNode(oldParent,newParent);
}
function fmtNum(v){
  const n=Number(v);
  if(!isFinite(n))return String(v);
  return String(parseFloat(n.toFixed(3)));
}
/* ===== 自测题 UI 状态快照 =====
 * 选项选中态(.d-choice.sel)与答案展开态(.d-cond 的 data-on)只存在于 DOM，未进 DIL state。
 * 拖滑块触发 refreshLive() 打补丁时，sameAttrs 会把这些 DOM 改动回写成初始值。
 * 因此打补丁前先快照，打补丁后按文档顺序恢复。 */
function saveQuizState(){
  const groups=[],conds=[];
  content.querySelectorAll('.d-radiogroup').forEach(g=>{
    groups.push(Array.from(g.querySelectorAll('.d-choice')).map(ch=>ch.classList.contains('sel')?1:0));
  });
  // 只快照"纯 DOM 驱动"的 d-cond（无 data-cond 标记）。
  // 有 data-cond 的由 DIL state 驱动（如 submitted），应跟随重渲染的新值。
  content.querySelectorAll('.d-cond:not([data-cond])').forEach(c=>{ conds.push(c.dataset.on==='1'?1:0); });
  return {groups,conds};
}
function restoreQuizState(s){
  if(!s)return;
  let gi=0;
  content.querySelectorAll('.d-radiogroup').forEach(g=>{
    const arr=s.groups[gi++]; if(!arr)return;
    // 有 data-value 的选项组由 DIL state 驱动（如自测题 answers），
    // 以新渲染的 state 值为准；无 data-value 的用 DOM 快照恢复。
    if(g.dataset.value!==undefined&&g.dataset.value!==''){
      const v=g.dataset.value;
      g.querySelectorAll('.d-choice').forEach(ch=>{
        ch.classList.toggle('sel',ch.dataset.rval===v);
      });
      return;
    }
    g.querySelectorAll('.d-choice').forEach((ch,i)=>{ ch.classList.toggle('sel',arr[i]===1); });
  });
  let ci=0;
  content.querySelectorAll('.d-cond:not([data-cond])').forEach(c=>{
    const on=s.conds[ci++]; if(on===undefined)return;
    c.dataset.on=on?'1':'0';
    const t=c.querySelector('.d-cond-t'),f=c.querySelector('.d-cond-f');
    // 真分支在条件成立时显示，假分支在条件不成立时显示，两者必须相反
    if(t)t.style.display=on?'inline':'none';
    if(f)f.style.display=on?'none':'inline';
  });
}
// 重新渲染整课 -> 把新树补丁到现有 article（保留自测题选中态/答案展开态）
function refreshLive(){
  const snap=saveQuizState();
  const c=DATA[cur];
  let html='';
  try{ html=DIL.renderLesson(c.src,function(){},stateMap[cur]); }catch(e){ return; }
  const tmp=document.createElement('div'); tmp.innerHTML=html;
  const art=content.querySelector('.article');
  // html 不含 <article> 包装：tmp 的子节点即新组件列表，逐个子节点对齐补丁
  if(art){
    const oc=Array.from(art.childNodes), nc=Array.from(tmp.childNodes);
    if(oc.length!==nc.length){ art.innerHTML=tmp.innerHTML; }
    else oc.forEach((o,i)=>patchNode(o,nc[i]));
  }
  bindQuiz();              // 结构若被整体替换需重绑事件（onclick 赋值，幂等无副作用）
  restoreQuizState(snap);  // 恢复自测题选中态与答案展开态
  // 补丁会把 code 元素重置为纯文本（高亮后的 span 结构与新树不一致），
  // 因此清掉标记重新高亮，并重绑复制按钮
  content.querySelectorAll('.d-codewrap code[data-hl]').forEach(c=>{ c.removeAttribute('data-hl'); });
  highlightCode();
  bindCopy();
}
function bindLiveControls(){
  // 滑块：input 事件实时更新
  content.querySelectorAll('input.d-slider-input').forEach(inp=>{
    inp.addEventListener('input',()=>{
      const sid=inp.dataset.sid, v=parseFloat(inp.value);
      const mn=parseFloat(inp.min),mx=parseFloat(inp.max);
      if(isFinite(mn)&&isFinite(mx)&&mx>mn) inp.style.setProperty('--fill',(((v-mn)/(mx-mn))*100).toFixed(2)+'%');
      const ro=content.querySelector('[data-readout="'+sid+'"]');
      if(ro) ro.textContent=fmtNum(v);
      if(DIL.fireCtl(sid,v)) refreshLive();
    });
  });
  // 复选框：点击切换并联动
  content.querySelectorAll('.d-checkbox').forEach(ch=>{
    ch.addEventListener('click',()=>{
      const sid=ch.dataset.cbid, nv=ch.dataset.checked!=='1';
      if(DIL.fireCtl(sid,nv)) refreshLive();
    });
  });
}

function bindQuiz(){
  // 选项点击：同一 radio-group 内单选（即时反馈；状态同步见 bindForms）
  content.querySelectorAll('.d-radiogroup').forEach(g=>{
    g.querySelectorAll('.d-choice').forEach(ch=>{
      ch.onclick=()=>{
        const radio=g.querySelector('.d-radio-dot');
        if(radio){ g.querySelectorAll('.d-choice').forEach(x=>x.classList.remove('sel')); ch.classList.add('sel'); }
        else { ch.classList.toggle('sel'); }
      };
    });
  });
  // 提交/重置按钮：走 DIL 状态更新（setSubmitted / setAnswers），
  // 由 {#if submitted} 分支自行重渲染，此处不再手工切换 d-cond。
  content.querySelectorAll('.d-btn[data-bsid]').forEach(btn=>{
    if(btn.dataset.quizBound==='1')return;
    btn.dataset.quizBound='1';
  });
}
function bindInteractions(){
  bindQuiz();
  // 真实交互控件（滑块/复选框）
  bindLiveControls();
  bindForms();
  highlightCode();
  bindCopy();
}

/* ===== 表单控件：输入框 / 下拉 / 分段控件 / 单选组 ===== */
function bindForms(){
  // 文本输入：change 时触发 onChange
  content.querySelectorAll('.d-field[data-sid]').forEach(el=>{
    if(el.dataset.bound==='1')return;
    el.dataset.bound='1';
    el.addEventListener('change',()=>{
      if(DIL.fireCtl(el.dataset.sid,el.value)) refreshLive();
    });
  });
  // 下拉选择
  content.querySelectorAll('select.d-select[data-sid]').forEach(el=>{
    if(el.dataset.bound==='1')return;
    el.dataset.bound='1';
    el.addEventListener('change',()=>{
      if(DIL.fireCtl(el.dataset.sid,el.value)) refreshLive();
    });
  });
  // 分段控件：点击切换选中项并触发 onChange
  content.querySelectorAll('.d-seg[data-sid]').forEach(seg=>{
    if(seg.dataset.bound==='1')return;
    seg.dataset.bound='1';
    seg.querySelectorAll('.d-seg-btn').forEach(b=>{
      b.addEventListener('click',()=>{
        const v=b.dataset.val;
        seg.querySelectorAll('.d-seg-btn').forEach(x=>x.classList.toggle('sel',x===b));
        if(DIL.fireCtl(seg.dataset.sid,v)) refreshLive();
      });
    });
  });
  // 单选组：点击时驱动 DIL 状态（自测题的 answers、表单的 scope 等）
  content.querySelectorAll('.d-radiogroup[data-rgid]').forEach(g=>{
    if(g.dataset.bound==='1')return;
    g.dataset.bound='1';
    g.querySelectorAll('.d-choice').forEach(ch=>{
      ch.addEventListener('click',()=>{
        // 先更新 DOM 选中态（即时反馈），再同步 DIL 状态
        g.querySelectorAll('.d-choice').forEach(x=>x.classList.remove('sel'));
        ch.classList.add('sel');
        const v=ch.dataset.rval;
        if(v!==undefined&&DIL.fireCtl(g.dataset.rgid,v)) refreshLive();
        else if(v!==undefined) refreshLive(); // 状态已更新（如自测题 answers），需重渲染以同步按钮禁用态
      });
    });
  });
  // 按钮：真实 onClick（提交答案等）走 DIL 状态更新
  content.querySelectorAll('.d-btn[data-bsid]').forEach(btn=>{
    if(btn.dataset.bound==='1')return;
    btn.dataset.bound='1';
    btn.addEventListener('click',e=>{
      e.stopPropagation();
      if(btn.disabled)return;
      if(DIL.fireCtlLive(btn.dataset.bsid)) refreshLive();
    });
  });
  // 按钮：ChatGPT 里很多按钮只是占位（onClick 指向 GenUI.copy 等），
  // 这里给带 data-copy-text 的按钮加复制能力
  content.querySelectorAll('.d-btn[data-copy-text]').forEach(btn=>{
    if(btn.dataset.bound==='1')return;
    btn.dataset.bound='1';
    btn.addEventListener('click',async e=>{
      e.stopPropagation();
      const t=btn.dataset.copyText||'';
      let ok=false;
      try{ await navigator.clipboard.writeText(t); ok=true; }
      catch(err){
        try{
          const ta=document.createElement('textarea');
          ta.value=t; ta.style.position='fixed'; ta.style.opacity='0';
          document.body.appendChild(ta); ta.select();
          ok=document.execCommand('copy'); ta.remove();
        }catch(e2){ ok=false; }
      }
      const old=btn.dataset.oldLabel||btn.textContent;
      btn.dataset.oldLabel=old;
      btn.textContent=ok?'已复制':'复制失败';
      clearTimeout(btn.__t);
      btn.__t=setTimeout(()=>{ btn.textContent=old; },1600);
    });
  });
}

/* ===== 代码块：语法高亮 + 行号 + 复制按钮 ===== */
const HLJS_LANGS=['python','bash','json','sql','yaml','http','dockerfile','plaintext','xml'];
function highlightCode(){
  const hasHljs=typeof hljs!=='undefined'&&hljs&&hljs.highlightElement;
  content.querySelectorAll('.d-codewrap').forEach(wrap=>{
    const code=wrap.querySelector('code');
    if(!code||code.dataset.hl==='1')return;
    code.dataset.hl='1';
    const lang=wrap.dataset.lang||'plaintext';
    // 先做语法高亮（hljs 会重建 code.innerHTML），再基于高亮后的行数生成行号栏
    if(hasHljs&&HLJS_LANGS.indexOf(lang)>=0){
      try{ hljs.highlightElement(code); }catch(e){}
    }
    // 行号：按高亮后 code 的实际渲染行数生成，与代码逐行对齐
    const gutter=wrap.querySelector('.d-codegutter');
    if(gutter){
      const lineCount=Math.max(1,code.textContent.replace(/\n$/,'').split('\n').length);
      if(gutter.childElementCount!==lineCount){
        let html='';
        for(let i=1;i<=lineCount;i++)html+=`<span>${i}</span>`;
        gutter.innerHTML=html;
      }
    }
  });
}
function bindCopy(){
  content.querySelectorAll('.d-copy').forEach(btn=>{
    if(btn.dataset.bound==='1')return;
    btn.dataset.bound='1';
    btn.addEventListener('click',async e=>{
      e.stopPropagation();
      const wrap=btn.closest('.d-codewrap');
      const code=wrap?wrap.querySelector('code'):null;
      if(!code)return;
      // 用 textContent 而非 innerText：innerText 在 block 布局下会引入额外换行
      const text=code.textContent.replace(/\n+$/,'');
      let ok=false;
      try{ await navigator.clipboard.writeText(text); ok=true; }
      catch(err){
        // 非安全上下文（file://）下 clipboard API 不可用，回退到 execCommand
        try{
          const ta=document.createElement('textarea');
          ta.value=text; ta.style.position='fixed'; ta.style.opacity='0';
          document.body.appendChild(ta); ta.select();
          ok=document.execCommand('copy'); ta.remove();
        }catch(e2){ ok=false; }
      }
      btn.textContent=ok?'已复制':'复制失败';
      btn.classList.toggle('done',ok);
      clearTimeout(btn.__t);
      btn.__t=setTimeout(()=>{ btn.textContent='复制'; btn.classList.remove('done'); },1600);
    });
  });
}

$('#prevBtn').onclick=()=>go(cur-1);
$('#nextBtn').onclick=()=>go(cur+1);
$('#search').oninput=e=>buildNav(e.target.value.trim());
/* 主题：与首页共享同一个 localStorage key，跨页面、跨标签页保持一致 */
const THEME_KEY='dil-theme';
function applyTheme(light){
  document.body.classList.toggle('light',light);
  const b=$('#themeBtn');
  if(b) b.textContent=light?'☾ 深色':'☀ 浅色';
}
function readTheme(){
  try{ const v=localStorage.getItem(THEME_KEY); return v==='light'; }catch(e){ return false; }
}
function saveTheme(light){
  try{ localStorage.setItem(THEME_KEY,light?'light':'dark'); }catch(e){}
}
applyTheme(readTheme());
$('#themeBtn').onclick=()=>{
  const light=!document.body.classList.contains('light');
  applyTheme(light); saveTheme(light);
};
/* 其他标签页/页面改动主题时同步 */
window.addEventListener('storage',e=>{ if(e.key===THEME_KEY) applyTheme(readTheme()); });
document.onkeydown=e=>{
  if(e.target.tagName==='INPUT')return;
  if(e.key==='ArrowLeft')go(cur-1);
  if(e.key==='ArrowRight')go(cur+1);
};
buildNav('');
{const i=lessonFromHash(); render(i>=0?i:0);}
"""

JS = JS.replace('__DATA__', DATA_JSON)

HTML = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>AI Agent 从零到企业实战 · 84课阅读器</title>
<style>{CSS}</style>
<style>{KATEX_CSS}</style>
</head>
<body>
<div id="app">
  <aside id="sidebar">
    <div class="sb-head">
      <h1>AI Agent 从零到企业实战</h1>
      <div class="sub">完整 84 课 · 12 周 · ChatGPT 原渲染还原</div>
    </div>
    <div class="search-wrap"><input id="search" placeholder="搜索课程标题 / 编号…"/></div>
    <div id="nav"></div>
  </aside>
  <div id="main">
    <div id="topbar">
      <button class="icon-btn" id="prevBtn">← 上一课</button>
      <div class="crumb" id="crumb"></div>
      <button class="icon-btn" id="themeBtn">☀ 浅色</button>
      <button class="icon-btn" id="nextBtn">下一课 →</button>
    </div>
    <div id="content"></div>
  </div>
</div>
<script>{KATEX_JS}</script>
<script>{HLJS_JS}</script>
<script>{ENGINE}</script>
<script>{JS}</script>
</body>
</html>"""

out = sys.argv[1] if len(sys.argv)>1 else os.path.join(BASE,'AI-Agent完整84课-阅读器.html')
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
open(out,'w',encoding='utf-8').write(HTML)
print(f'生成: {out}  ({len(HTML)/1024/1024:.2f} MB)')
