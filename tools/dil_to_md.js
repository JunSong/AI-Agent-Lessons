#!/usr/bin/env node
/* DIL 课程源 -> GitHub 友好的纯 Markdown。
   复用 dil_render.js 的 parse()/evalExpr()，在 AST 层把交互组件降级，
   避免旧版「删标签留残片」造成的 ,{t:"等",v:6}... 之类噪音。 */
const fs = require('fs');
const path = require('path');
const DIL = require('./dil_render.js');

const REPO = path.basename(__dirname) === 'tools' ? path.join(__dirname, '..') : __dirname;
const OUT = process.argv[2] || path.join(REPO, 'data', 'lessons_md');
fs.mkdirSync(OUT, { recursive: true });
const lessons = JSON.parse(fs.readFileSync(path.join(REPO, 'data', 'lessons_raw.json'), 'utf8'));

// 纯视觉/交互组件：GitHub Markdown 无法承载，直接丢弃
const IGNORE = new Set(['svg', 'Chart', 'Cite', 'icon', 'spacer', 'slider',
  'favicon', 'entity', 'marker', 'threshold', 'space', 'CodeBlock']);

// 带状态的交互组件（滑块 / 分段选择 / 动态进度条）若直接丢弃，
// "采样参数实验室"这类核心教学内容在静态页里只剩一堆孤立标签文字。
// 处理办法：把整个 <card> 连同紧邻其前的 {@body} 状态定义一起，
// 用渲染器以默认状态渲染成静态 HTML 快照，落到 ```widget 代码块。
// 静态课页据此原样输出；真正的鼠标交互仍由 reader.html 提供。
const INTERACTIVE = /<slider\b|<segmented-control\b|width=\{`\$\{/;
// 会话过程噪音（课程推送进度 / 下一课预告等）：早先已按用户要求清除，
// 但组件化后这些状态以 widget 形式进入课文，重建时会回归。
// 与 tools/clean_source.py 的 COMPACT_NOISE_KEYS 保持一致。
const WIDGET_NOISE = /课程推送进度|正文推送进度|当前课程进度|课程内容推送进度|周课程推送进度|课程进度与归档|学习状态：未开始|不代表实际学习|推送进度|已推送|下一课预告/;
// 含真正教学内容/交互的容器不整块删除，避免误伤。
const WIDGET_PROTECTED = /<slider\b|<segmented-control\b|<CodeBlock\b|<chart\b|<Chart\b|<svg\b|onChange|onClick|\{\@body|<select\b|<checkbox\b|<radio\b|<textarea\b|<input\b/;
function findCardEnd(src, from) {
  let depth = 0;
  const re = /<\/?card(?:\s[^>]*)?>/g;
  re.lastIndex = from;
  let m;
  while ((m = re.exec(src))) {
    depth += m[0].startsWith('</') ? -1 : 1;
    if (depth === 0) return m.index + m[0].length;
  }
  return -1;
}
function findTagEnd(src, from, tag) {
  let depth = 0;
  const re = new RegExp('<\\/?' + tag + '(?:\\s[^>]*)?>', 'g');
  re.lastIndex = from;
  let m;
  while ((m = re.exec(src))) {
    depth += m[0].startsWith('</') ? -1 : 1;
    if (depth === 0) return m.index + m[0].length;
  }
  return -1;
}
// 与 findTagEnd 相同，但自闭合 <tag .../> 不计入层级。
// DIL 里进度条常写成 <box ... width={`${d.v}%`} .../>，旧配对会把它
// 当成开标签，depth 永远回不到 0，导致整个外层容器无法被提取。
function findTagEndStrict(src, from, tag) {
  let depth = 0;
  const re = new RegExp('<\\/?' + tag + '(?:\\s[^>]*)?>', 'g');
  re.lastIndex = from;
  let m;
  while ((m = re.exec(src))) {
    if (m[0].endsWith('/>')) continue;
    depth += m[0].startsWith('</') ? -1 : 1;
    if (depth === 0) return m.index + m[0].length;
  }
  return -1;
}
// 向前吞并紧邻的 {@body ...} 单行状态定义（中间只允许空白）
function absorbBody(src, s) {
  while (true) {
    let p = s;
    while (p > 0 && /\s/.test(src[p - 1])) p--;
    if (p > 0 && src[p - 1] === '}') {
      const ls = src.lastIndexOf('\n', p - 1) + 1;
      if (/^\s*\{\@body\b/.test(src.slice(ls, p))) { s = ls; continue; }
    }
    break;
  }
  return s;
}
function extractWidgets(src) {
  let spans = [];
  // 1) 带状态的交互 <card>
  const re = /<card(?:\s[^>]*)?>/g;
  let m;
  while ((m = re.exec(src))) {
    const start = m.index;
    const end = findCardEnd(src, start);
    if (end < 0) continue;
    const block = src.slice(start, end);
    if (!INTERACTIVE.test(block)) { re.lastIndex = end; continue; }
    spans.push([start, end]);
    re.lastIndex = end; // 跳过嵌套 card，避免重复提取
  }
  // 2) 顶层 <row>/<grid> 布局块。
  //    DIL 里大量示意图、流程条、卡片组由 row/box/icon/text 搭成，
  //    AST 降级后只剩「新数据 / 模型 / 预测结果」这类孤立文字，视觉结构全丢。
  //    这些容器不含 Markdown 块级内容，可整块交给渲染器生成静态快照。
  for (const tag of ['row', 'grid']) {
    const r = new RegExp('<' + tag + '(?:\\s[^>]*)?>', 'g');
    let x;
    while ((x = r.exec(src))) {
      const e = findTagEnd(src, x.index, tag);
      if (e < 0) continue;
      spans.push([x.index, e]);
      r.lastIndex = e; // 跳过内嵌的同名容器
    }
  }
  // 2b) 顶层「示意图型」<box>：带 <title>/<icon>/<divider> 的卡片容器。
  //     这类框降级后只剩一串孤立文字（如「用户输入问题 / LLM 生成回答 / 返回文本」），
  //     边框、背景、居中、箭头全丢。只取不含 Markdown 块级内容的，避免吞掉正文段落。
  {
    const r = /<box(?:\s[^>]*)?>/g;
    let x;
    while ((x = r.exec(src))) {
      const e = findTagEnd(src, x.index, 'box');
      if (e < 0) continue;
      r.lastIndex = e;
      const blk = src.slice(x.index, e);
      if (!/<title\b|<icon\b|<divider\b/.test(blk)) continue;
      if (/```|^\s*\|.+\|\s*$|^#{1,6}\s/m.test(blk)) continue;
      spans.push([x.index, e]);
    }
  }
  // 2c) 含 {#each} 的复合示意图 <box>。
  //     循环体内的 <row>/<caption>/进度条都依赖 each 变量，若只把内部 row
  //     单独抽成 widget，渲染器拿不到循环 scope，**{d.t}** 会变成 "****"、
  //     <text color={d.c}> 会变成空 <span>，卡片结构与风险条全丢。
  //     这里用 strict 配对整块提取，让 each 在自带 scope 内完整展开。
  {
    const r = /<box(?:\s[^>]*)?>/g;
    let x;
    while ((x = r.exec(src))) {
      if (x[0].endsWith('/>')) continue;
      const e = findTagEndStrict(src, x.index, 'box');
      // 源里存在不配对的 </box>（部分课文正文重复），配对会一路吞到很远的
      // 闭合标签。限制跨度，避免把整段正文误判成一个示意图容器。
      if (e < 0 || e - x.index > 4000) continue;
      r.lastIndex = e; // 跳过内嵌 box，只取最外层
      const blk = src.slice(x.index, e);
      if (!/\{#each\b/.test(blk)) continue;
      if (!/<row\b|<caption\b|width=\{`\$\{/.test(blk)) continue;
      if (/```|^\s*\|.+\|\s*$|^#{1,6}\s/m.test(blk)) continue;
      spans.push([x.index, e]);
    }
  }
  // 3) 只保留最外层：被别的 span 完全包含的丢弃（如 card 内的 row）
  spans.sort((a, b) => a[0] - b[0] || b[1] - a[1]);
  const outer = [];
  for (const sp of spans) {
    if (outer.some(o => o[0] <= sp[0] && o[1] >= sp[1])) continue;
    outer.push(sp);
  }
  // 4) 吞并前置状态定义，并再次去掉可能的重叠
  const final = [];
  for (const sp of outer.map(([s, e]) => [absorbBody(src, s), e])
                        .sort((a, b) => a[0] - b[0] || b[1] - a[1])) {
    if (final.length && final[final.length - 1][1] > sp[0]) continue;
    final.push(sp);
  }
  return final;
}
// 提取"无条件可见的静态中文"，用于 widget 渲染完整性校验。
// 带状态的交互 card 里，条件分支（{#if}/{#each}）、三元表达式引号串、
// {@body} 状态定义里的文字，在默认状态渲染时本就不会出现，不能算作"被吞"。
// 若把这些动态文字计入校验，会误伤第17课 Agent Runtime 模拟器这类核心教学卡片。
function staticVisibleText(seg) {
  let s = seg.split('\n').filter(l => !/^\s*\{\@body\b/.test(l)).join('\n');
  // 整段去掉条件块（含其 body）
  const re = /\{#(?:each|if)\b|\{\/(?:each|if)\}|\{:else\b[^}]*\}/g;
  let out = '', last = 0, depth = 0, m;
  while ((m = re.exec(s))) {
    if (m[0].startsWith('{#')) { if (depth === 0) out += s.slice(last, m.index); depth++; }
    else if (m[0].startsWith('{/')) { depth--; if (depth <= 0) { depth = 0; last = re.lastIndex; } }
  }
  if (depth === 0) out += s.slice(last);
  return out.replace(/"[^"]*"|'[^']*'/g, ' ')   // 引号字符串（三元分支文字、数组字面量）
            .replace(/`[^`]*`/g, ' ')            // 反引号
            .replace(/<[^>]*>/g, ' ')            // 标签（含属性 URL）
            .replace(/\{[^}]*\}/g, ' ')          // 残留简单表达式
            .replace(/\s+/g, ' ');
}
function renderWidget(seg) {
  try {
    const html = DIL.renderLesson(seg).trim();
    // 引用了块外状态/循环变量的容器会渲染出残留表达式，宁可退回原降级路径
    // "****" 是 **{d.t}** 这类加粗表达式求值失败后的 Markdown 残片，
    // 出现即说明该片段引用了块外循环变量，不能当作完整快照落地。
    if (html.length <= 50 || /\$\{|\{\@body|\{\#each|undefined|NaN|\*\*\*\*/.test(html)) return '';
    // 完整性兜底：无条件可见的静态中文若未在渲染结果里出现，说明该块
    // 有正文被吞，宁可退回 AST 降级路径，也不要凭空丢正文。
    // 只校验静态文字；条件分支/三元表达式文字在默认状态本就不渲染，不计入。
    const outText = html.replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ');
    for (const s of staticVisibleText(seg).match(/[\u4e00-\u9fa5]{6,}/g) || []) {
      if (!outText.includes(s)) return '';
    }
    return html;
  } catch (e) {}
  return '';
}
// 选项类组件降级为无序列表
const AS_ITEM = new Set(['radio', 'checkbox', 'list-item']);

// Entity 组件承载真实内容（如 ReAct 论文标题、pgvector、LangGraph 等专有名词），
// 不能像纯装饰组件那样丢弃：表格单元格内的标签不会被 AST 解析，需要在文本层还原。
// 隐私清洗：原文多处包含作者本机绝对路径（Obsidian 库位置）。
// 开源版必须去掉，否则会泄露作者用户名与目录结构。
function scrubLocalPaths(s) {
  return String(s)
    .replace(/\/Users\/[^\s`'")]*?\/Documents\/Obsidian Vault\/AI-Agent从零到企业实战[^\s`'")]*/g, '<课程库目录>')
    .replace(/\/Users\/[^\s`'")]*?\/Documents[^\s`'")]*/g, '<文档目录>')
    .replace(/\/Users\/[^\s`'")]+/g, '<用户目录>');
}

function restoreEntity(s) {
  return scrubLocalPaths(String(s)
    .replace(/<Entity\s+value="([^"]*)"[^>]*\/>\s*/g, '$1 ')
    .replace(/<Entity\s+value="([^"]*)"[^>]*>\s*<\/Entity>\s*/g, '$1 ')
    .replace(/<Entity\s+value="([^"]*)"[^>]*>/g, '$1 ')
    .replace(/<\/Entity>\s*/g, '')
    // 其他纯引用型标签：保留可见文字
    .replace(/<Cite[^>]*>\s*<\/Cite>/g, '')
    .replace(/<MemoryCite[^>]*>\s*<\/MemoryCite>/g, ''));
}

function normText(s) {
  return restoreEntity(s).split('\n').map(l => l.replace(/^[ \t]+/, '')).join('\n');
}

// 顶层 <svg> 片段：先单独渲染成 HTML，再用占位符穿过 DIL AST，
// 最终以 ```svg 代码块落到 Markdown，供静态页原样输出。
function extractTopLevelSvgs(src) {
  const out = [];
  let i = 0;
  while ((i = src.indexOf('<svg', i)) >= 0) {
    let depth = 0, j = i;
    while (j < src.length) {
      if (src.startsWith('<svg', j)) { depth++; j += 4; continue; }
      if (src.startsWith('</svg>', j)) {
        depth--; j += 6;
        if (depth === 0) { out.push(src.slice(i, j)); i = j; break; }
        continue;
      }
      j++;
    }
    if (j >= src.length) break;
  }
  return out;
}

function render(list, scope) {
  let out = '';
  for (const n of list) {
    switch (n.t) {
      case 'text':
        out += normText(n.v);
        break;
      case 'expr': {
        let v = '';
        try { const r = DIL.evalExpr(n.code, scope); v = r == null ? '' : String(r); } catch (e) {}
        out += v;
        break;
      }
      case 'body':
        break; // 状态管理代码，非课程内容
      case 'code':
      case 'codeblock': {
        const lang = String(n.lang || '').replace(/[^a-zA-Z0-9+#-]/g, '');
        out += '\n\n```' + lang + '\n' + String(n.code).replace(/\n+$/, '') + '\n```\n\n';
        break;
      }
      case 'math':
        out += n.display ? '\n\n$$\n' + n.tex + '\n$$\n\n' : '$' + n.tex + '$';
        break;
      case 'mdtable': {
        const cell = x => restoreEntity(x).replace(/\n/g, ' ');
        out += '\n\n| ' + n.head.map(cell).join(' | ') + ' |\n';
        out += '|' + n.head.map(() => '---').join('|') + '|\n';
        n.rows.forEach(r => { out += '| ' + r.map(cell).join(' | ') + ' |\n'; });
        out += '\n';
        break;
      }
      case 'each': {
        const m = /^([\s\S]+?)\s+as\s+(\w+)(?:\s*,\s*(\w+))?$/.exec(n.expr || '');
        let arr = [];
        try { arr = DIL.evalExpr(m ? m[1] : n.expr, scope); } catch (e) {}
        if (!Array.isArray(arr)) arr = [];
        arr.forEach((it, k) => {
          const child = Object.create(scope);
          if (m) { child[m[2]] = it; if (m[3]) child[m[3]] = k; }
          out += render(n.ch || [], child);
        });
        break;
      }
      case 'if':
      case 'cond': {
        let take = n.ch || [];
        try { if (n.expr && !DIL.evalExpr(n.expr, scope)) take = n.alt || []; } catch (e) {}
        out += render(take, scope);
        break;
      }
      case 'comp': {
        const name = n.name;
        // Entity 承载真实专有名词（论文标题、组件名等），需还原成可读文本
        if (name === 'Entity') {
          const m = /value="([^"]*)"/.exec(n.raw || '');
          if (m) out += m[1];
          break;
        }
        // DIL 数据图表：降级为 ```chart 代码块，保留配置供静态页还原成 SVG 图表。
        // GitHub 上会显示为 JSON 代码；课程阅读器和静态页都可据此重建图形。
        if (name === 'Chart') {
          const m = /content=\{\{([\s\S]*)\}\}/.exec(n.raw || '');
          if (m) {
            try {
              const cfg = JSON.parse('{' + m[1] + '}');
              out += '\n\n```chart\n' + JSON.stringify(cfg) + '\n```\n\n';
            } catch (e) {}
          }
          break;
        }
        // 下载按钮：指向 ChatGPT 沙箱临时文件（sandbox:/mnt/data/...），
        // 在 GitHub 上必然失效，且降级后只剩一个孤立的"下载"字样。
        // 整块丢弃，由文案层改写为"源码见上文代码块"。
        if (name === 'button' && /sandbox:\/mnt\/data/.test(n.raw || '')) break;
        if (IGNORE.has(name)) break;
        if (name === 'divider') { out += '\n\n---\n\n'; break; }
        const inner = render(n.ch || [], scope);
        if (AS_ITEM.has(name) && inner.trim()) {
          out += '\n- ' + inner.trim().replace(/\s*\n\s*/g, ' ') + '\n';
        } else out += inner;
        break;
      }
    }
  }
  return out;
}

let total = 0, widgetTotal = 0;
for (const k of Object.keys(lessons)) {
  const src = lessons[k];
  // 1) 先把交互 card 切出并渲染成静态 HTML，用占位符穿过 SVG 提取与 AST。
  // 试渲染并过滤：渲染失败的块不切走，让原文继续走 AST 降级，避免内容凭空消失。
  const widgets = [];
  const drops = [];
  for (const [s, e] of extractWidgets(src)) {
    const block = src.slice(s, e);
    // 进度/预告类噪音 widget 整块剔除，不留快照也不留 AST 降级残片
    if (WIDGET_NOISE.test(block) && !WIDGET_PROTECTED.test(block)) {
      drops.push([s, e]);
      continue;
    }
    const html = renderWidget(block);
    if (html) widgets.push([s, e, html]);
  }
  const segments = [...widgets.map(([s, e, html]) => [s, e, '\n\n@@DILWIDGET' + widgets.findIndex(w => w[0] === s) + '@@\n\n']),
                    ...drops.map(([s, e]) => [s, e, ''])].sort((a, b) => a[0] - b[0]);
  const parts = [];
  let last = 0;
  for (const [s, e, rep] of segments) {
    if (s < last) continue;
    parts.push(src.slice(last, s));
    parts.push(rep);
    last = e;
  }
  parts.push(src.slice(last));
  const masked = parts.join('');

  // 2) 顶层 SVG 提取（widget 已占位，其内部 svg 随 widget 一起渲染）
  const svgs = extractTopLevelSvgs(masked);
  const parts2 = [];
  last = 0;
  svgs.forEach((svg, idx) => {
    const at = masked.indexOf(svg, last);
    if (at < 0) return;
    parts2.push(masked.slice(last, at));
    parts2.push('\n\n@@DILSVG' + idx + '@@\n\n');
    last = at + svg.length;
  });
  parts2.push(masked.slice(last));

  const ast = DIL.parse(parts2.join(''));
  let md = render(ast, Object.create(null));
  md = md.replace(/\r/g, '')
         .replace(/[ \t]+\n/g, '\n')
         .replace(/\n{3,}/g, '\n\n')
         .trim() + '\n';
  svgs.forEach((svg, idx) => {
    let html = '';
    try { html = DIL.renderLesson(svg).trim(); } catch (e) {}
    // 占位符可能位于 {#each} 内而被重复，必须全局替换（split/join 避免 $ 被当作替换语法）
    const marker = '@@DILSVG' + idx + '@@';
    const block = html ? '\n\n```svg\n' + html + '\n```\n\n' : '';
    md = md.split(marker).join(block);
  });
  widgets.forEach((sp, idx) => {
    const marker = '@@DILWIDGET' + idx + '@@';
    const html = sp[2];
    const block = html ? '\n\n```widget\n' + html + '\n```\n\n' : '';
    md = md.split(marker).join(block);
    if (html) widgetTotal++;
  });
  fs.writeFileSync(path.join(OUT, k + '.md'), md);
  total += md.length;
}
console.log('生成 ' + Object.keys(lessons).length + ' 篇，共 ' + total + ' 字符 -> ' + OUT + '（widget 快照 ' + widgetTotal + ' 个）');
