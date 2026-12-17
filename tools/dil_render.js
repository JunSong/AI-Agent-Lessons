/* ============================================================
 * DIL Renderer —— 把 ChatGPT 课程原文（Markdown + DIL 组件）
 * 渲染为可读性高的 HTML。纯前端，表达式用原生 JS 求值。
 * ============================================================ */
(function (global) {
'use strict';

const SVG_TAGS = new Set(['svg','rect','path','text','circle','line','ellipse','g','defs',
  'polygon','polyline','marker','textPath','use','image','clipPath','linearGradient',
  'radialGradient','stop','tspan','foreignObject']);
const SELF_TAGS = new Set(['divider','spacer','icon','br','Cite','MemoryCite','Entity',
  'favicon','BOS','EOS','UUID','access_token','scoped_token','hr']);

// ChatGPT 原文用 lucide 图标名；离线渲染器用相近的 Unicode/Emoji 表达语义。
// 覆盖全部 84 课出现的静态与动态图标名，避免退化成无意义的圆点。
const ICON_MAP = {
  'activity':'📈','alert-circle':'⚠️','alert-triangle':'⚠️',
  'arrow-down':'↓','arrow-down-up':'↕️','arrow-left':'←','arrow-right':'→',
  'arrow-right-circle':'➡️','arrow-up':'↑',
  'ban':'🚫','binary':'🔢','blocks':'🧱','book-open':'📖','bot':'🤖',
  'brain':'🧠','brain-circuit':'🧠','briefcase':'💼','building-2':'🏢',
  'calculator':'🧮','calendar':'📅','chart-bar':'📊','chart-no-axes-combined':'📊',
  'check':'✓','check-circle':'✅','check-circle-filled':'✅',
  'circle':'○','circle-alert':'⚠️','circle-dashed':'◌','circle-dot':'⊙',
  'circle-play':'▶️','circle-plus':'➕','circle-stop':'⏹️','circle-x':'❌',
  'clipboard-check':'📋','clipboard-list':'📋','clock':'⏱️','cloud':'☁️',
  'cloud-sun':'🌤️','code':'💻','code-2':'💻','code-xml':'📄',
  'contact-round':'👤','container':'📦','copy':'⧉','cpu':'🖥️','database':'🗄️',
  'download':'⬇️','file':'📄','file-archive':'🗂️','file-check':'📄',
  'file-clock':'📄','file-code':'📜','file-json':'📄','file-pen':'✏️',
  'file-search':'🔍','file-spreadsheet':'📊','file-text':'📄','file-warning':'⚠️',
  'fingerprint':'🔐','flask-conical':'🧪','folder':'📁',
  'git-branch':'🌿','git-compare':'↔️','git-pull-request':'🔀','globe':'🌐',
  'headphones':'🎧','headset':'🎧','heart-pulse':'💓','history':'🕰️',
  'key-round':'🔑','laptop':'💻','layers':'📚','layout-dashboard':'📊',
  'list-checks':'📋','loader':'⏳','lock':'🔒','lock-keyhole':'🔒','mail':'✉️',
  'map-pin':'📍','message-square':'💬','message-square-text':'💬','messages-square':'💬',
  'minus-circle':'➖','monitor':'🖥️','network':'🔗','package':'📦',
  'pause-circle':'⏸️','play-circle':'▶️','plug':'🔌','power':'⏻',
  'refresh-cw':'🔄','rotate-ccw':'🔄','rocket':'🚀','route':'🗺️','save':'💾',
  'search':'🔍','search-x':'🔍','send':'📤','server':'🖥️','settings':'⚙️',
  'shield':'🛡️','shield-alert':'⚠️','shield-check':'🛡️','shield-off':'🛡️',
  'shield-x':'🛡️','table':'📋','terminal':'⌨️','ticket':'🎫','undo-2':'↩️',
  'user':'👤','user-check':'👤','user-round':'👤','user-round-check':'👤',
  'user-round-search':'👤','user-x':'👤','users':'👥','wallet':'👛',
  'workflow':'🔀','wrench':'🔧','x':'✕','x-circle':'❌','zap':'⚡',
  // 兼容旧名 / 动态表达式里的状态值
  'sparkles':'✨','book':'📖','lightbulb':'💡','info':'ℹ️','warning':'⚠️',
  'circle-check':'✅','chart':'📊','play':'▶️','chevron-right':'›',
  'chevron-down':'⌄','chevron-up':'⌃','ok':'✅','success':'✅','error':'❌',
  'yes':'✅','unknown':'❓','auth':'🔐','refund':'💰','before':'○','during':'◐',
  'middle':'◐','modify':'✎','individual':'👤','id':'🪪','v2':'◆'
};
function iconGlyph(name){
  if(ICON_MAP[name])return ICON_MAP[name];
  const n=String(name||'');
  if(!n.trim())return '○';
  if(/check|ok|success|pass|done/i.test(n))return '✅';
  if(/alert|warn|error|danger/i.test(n))return '⚠️';
  if(/x|ban|off|fail|stop|close/i.test(n))return '❌';
  if(/arrow|chevron|right|left/i.test(n))return '→';
  if(/file|doc/i.test(n))return '📄';
  if(/shield|lock|key|auth|secure/i.test(n))return '🔒';
  if(/user|people|person/i.test(n))return '👤';
  if(/data|server|db/i.test(n))return '🗄️';
  if(/code|terminal|dev/i.test(n))return '💻';
  if(/circle|dot/i.test(n))return '○';
  return '◆';
}

// SVG 专有驼峰属性：内联 HTML 时必须保持驼峰，不能转 kebab-case
const SVG_CAMEL_KEEP = new Set(['viewBox','preserveAspectRatio','attributeName','attributeType',
  'baseFrequency','baseProfile','calcMode','clipPathUnits','diffuseConstant','edgeMode',
  'filterUnits','glyphRef','gradientTransform','gradientUnits','kernelMatrix','kernelUnitLength',
  'keyPoints','keySplines','keyTimes','lengthAdjust','limitingConeAngle','markerHeight',
  'markerUnits','markerWidth','maskContentUnits','maskUnits','numOctaves','pathLength',
  'patternContentUnits','patternTransform','patternUnits','pointsAtX','pointsAtY','pointsAtZ',
  'preserveAlpha','primitiveUnits','refX','refY','repeatCount','repeatDur','requiredExtensions',
  'requiredFeatures','specularConstant','specularExponent','spreadMethod','startOffset',
  'stdDeviation','stitchTiles','surfaceScale','systemLanguage','tableValues','targetX','targetY',
  'textLength','viewTarget','xChannelSelector','yChannelSelector','zoomAndPan']);
// camelCase -> kebab-case（只转小写开头+含大写的表现属性）
function svgAttrName(k){
  if(SVG_CAMEL_KEEP.has(k))return k;
  if(/^[a-z][a-zA-Z0-9]*[A-Z]/.test(k))return k.replace(/([a-z0-9])([A-Z])/g,'$1-$2').toLowerCase();
  return k;
}

/* ---------- 工具 ---------- */
// DIL 原文里自带 HTML 实体（如 `你&gt; VPN`、`=&gt;`、`Token Counter &amp; Budget`）。
// 若直接 esc，`&` 会被再转义一次，页面显示成字面 `&gt;` / `&amp;`。
// 先做一轮（仅一轮）已知实体解码再转义：对普通文本幂等，且不会把
// `&amp;gt;` 连锁解成 `>`——它仍会正确显示为字面 `&gt;`。
const ENTITIES={amp:'&',lt:'<',gt:'>',quot:'"',apos:"'",nbsp:'\u00a0'};
function decodeEntities(s){
  return String(s).replace(/&(#x[0-9a-fA-F]+|#\d+|amp|lt|gt|quot|apos|nbsp);/g,(m,e)=>{
    if(e[0]==='#'){
      const n=(e[1]==='x'||e[1]==='X')?parseInt(e.slice(2),16):parseInt(e.slice(1),10);
      return (isFinite(n)&&n>0&&n<=0x10FFFF)?String.fromCodePoint(n):m;
    }
    return ENTITIES[e]||m;
  });
}
function esc(s){const t=decodeEntities(s);return t.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
function escAttr(s){return esc(s).replace(/"/g,'&quot;');}
function val2str(v){return v==null?'':(typeof v==='object'?JSON.stringify(v):String(v));}
function fmtNum(v){
  const n=Number(v);
  if(!isFinite(n))return val2str(v);
  // 保留最多 3 位小数，去掉多余的 0
  return String(parseFloat(n.toFixed(3)));
}

/* ---------- 交互控件注册（滑块 / 复选框） ----------
 * 渲染时把每个交互控件的 onChange 以稳定 sid 注册；
 * 浏览器拖动时调用 fire(sid,value)，在静默模式下只更新 state、不触发重建，
 * 再由阅读器重新渲染整课并把新值以 DOM 补丁方式打回，避免中断拖动。 */
let _ctlHandlers = Object.create(null);
let _silent = false;
function setSilent(v){ _silent = !!v; }
function isSilent(){ return _silent; }
function registerCtl(sid, fn){ if(typeof fn === 'function') _ctlHandlers[sid] = fn; }
function fireCtl(sid, value){
  const fn = _ctlHandlers[sid];
  if(!fn) return false;
  _silent = true;
  try { fn(value); } finally { _silent = false; }
  return true;
}
/* 触发会立即改变状态并需要重渲染的回调（如按钮 onClick） */
function fireCtlLive(sid, value){
  const fn = _ctlHandlers[sid];
  if(!fn) return false;
  try { fn(value); } catch(e){ return false; }
  return true;
}

/* 滑块回调注册表：sid -> {fn,ctx}（fn 为 onChange 求值得到的 setter） */
const _sliderHandlers={};
let _inRecompute=false;

/* 表达式求值：用 with(scope) 让表达式里的变量可见 */
function evalExpr(code, scope){
  try{
    const keys=Object.keys(scope), vals=keys.map(k=>scope[k]);
    const fn=new Function(...keys,'"use strict";with(this){return ('+code+');}');
    return fn.apply(scope,vals);
  }catch(e){
    try{ const keys=Object.keys(scope),vals=keys.map(k=>scope[k]);
      const fn=new Function(...keys,'with(this){return ('+code+');}');
      return fn.apply(scope,vals);
    }catch(e2){ return ''; }
  }
}

/* ---------- 查找辅助 ---------- */
function findTagEnd(s,i){
  let q=null,brace=0;
  for(let k=i;k<s.length;k++){
    const c=s[k];
    if(q){ if(c==='\\'){k++;continue;} if(c===q)q=null; continue; }
    if(c==='"'||c==="'"){q=c;continue;}
    if(c==='{')brace++; else if(c==='}')brace--;
    else if(c==='>'&&brace===0)return k;
  }
  return -1;
}
function findExprEnd(s,i){ // i 指向 {，找匹配的 }
  let brace=0,q=null;
  for(let k=i;k<s.length;k++){
    const c=s[k];
    if(q){ if(c==='\\'){k++;continue;} if(c===q)q=null; continue; }
    if(c==='"'||c==="'"||c==='`'){q=c;continue;}
    if(c==='{')brace++; else if(c==='}'){brace--; if(brace===0)return k;}
  }
  return -1;
}

/* ---------- 属性解析（稳健，支持 {expr} 含 ${、嵌套） ---------- */
function parseAttrs(raw,scope){
  const attrs={}; let i=0;
  const isName=c=>/[A-Za-z]/.test(c);
  while(i<raw.length){
    while(i<raw.length&&/\s/.test(raw[i]))i++;
    if(!isName(raw[i])){i++;continue;}
    let nm=i;
    while(i<raw.length&&/[\w-]/.test(raw[i]))i++;
    const name=raw.slice(nm,i);
    while(i<raw.length&&/\s/.test(raw[i]))i++;
    if(raw[i]==='='){
      i++; while(i<raw.length&&/\s/.test(raw[i]))i++;
      if(raw[i]==='{'){
        const end=findExprEnd(raw,i);
        const code=raw.slice(i+1,end);
        attrs[name]=evalExpr(code,scope); i=end+1;
      } else if(raw[i]==='"'||raw[i]==="'"){
        const q=raw[i++]; let v='';
        while(i<raw.length&&raw[i]!==q){ if(raw[i]==='\\'&&i+1<raw.length){v+=raw[i+1];i+=2;}else v+=raw[i++]; }
        i++; attrs[name]=v;
      } else {
        let v=''; while(i<raw.length&&!/[\s>]/.test(raw[i]))v+=raw[i++];
        attrs[name]=v;
      }
    } else attrs[name]=true;
  }
  return attrs;
}
function tagName(raw){const m=/^<\/?\s*([\w-]+)/.exec(raw);return m?m[1]:'';}

/* ---------- 解析为 AST ---------- */
function parse(src){
  let pos=0;
  function isStop(c){
    if(!c)return false;
    return c(pos);
  }
  // Markdown 表格整块识别。单元格里常嵌 <text color="..."> 等组件，
  // 若按普通文本逐行解析，组件节点会把表格行切断，表格就退化成散乱的 "|" 文本。
  function tableAt(p){
    if(p>0&&src[p-1]!=='\n')return null;
    const e1=src.indexOf('\n',p), l1=e1<0?src.slice(p):src.slice(p,e1);
    if(!/^\s*\|/.test(l1))return null;
    if(e1<0)return null;
    const p2=e1+1, e2=src.indexOf('\n',p2), l2=e2<0?src.slice(p2):src.slice(p2,e2);
    if(!/^\s*\|[\s:|-]+\|\s*$/.test(l2))return null;
    const split=l=>l.trim().replace(/^\|/,'').replace(/\|$/,'').split('|').map(x=>x.trim());
    const head=split(l1), rows=[];
    let q=e2<0?src.length:e2+1;
    while(q<src.length){
      const e=src.indexOf('\n',q), ln=e<0?src.slice(q):src.slice(q,e);
      if(!/^\s*\|/.test(ln))break;
      rows.push(split(ln));
      q=e<0?src.length:e+1;
    }
    return {head,rows,end:q};
  }
  function nodes(stop){
    const out=[];
    while(pos<src.length && !(stop&&stop(pos))){
      // Markdown 表格：整块吞掉，交给 mdtable 节点渲染
      const tbl=tableAt(pos);
      if(tbl){out.push({t:'mdtable',head:tbl.head,rows:tbl.rows});pos=tbl.end;continue;}
      // 代码块 ```
      if(src.startsWith('```',pos)){
        const end=src.indexOf('```',pos+3);
        if(end>pos){
          let raw=src.slice(pos+3,end);
          const nl=raw.indexOf('\n');
          let lang='',code=raw;
          if(nl>=0){lang=raw.slice(0,nl).trim();code=raw.slice(nl+1);}
          out.push({t:'code',lang,code}); pos=end+3; continue;
        }
      }
      // LaTeX 公式：\[...\]（块）、\(...\)（行内）、$$...$$（块）
      // 必须在 {表达式} 之前识别，否则 \text{Agent} 里的 {Agent} 会被当 DIL 表达式吃掉。
      if(src.startsWith('\\[',pos)){
        const e=src.indexOf('\\]',pos+2);
        if(e>pos){out.push({t:'math',tex:src.slice(pos+2,e).trim(),display:true});pos=e+2;continue;}
      }
      if(src.startsWith('$$',pos)){
        const e=src.indexOf('$$',pos+2);
        if(e>pos){out.push({t:'math',tex:src.slice(pos+2,e).trim(),display:true});pos=e+2;continue;}
      }
      if(src.startsWith('\\(',pos)){
        const e=src.indexOf('\\)',pos+2);
        if(e>pos){out.push({t:'math',tex:src.slice(pos+2,e).trim(),display:false});pos=e+2;continue;}
      }
      // 注意：不识别行内 $...$。原文里 $ 主要是 shell 提示符 "$ python"、
      // JS 模板字符串 "${...}" 和货币 "$2/M"，真正的行内公式统一用 \(...\)。
      // {@body ...}
      if(src.startsWith('{@body',pos)){
        const end=findExprEnd(src,pos);
        out.push({t:'body',code:src.slice(pos+6,end).trim()}); pos=end+1; continue;
      }
      // {#each ...}
      if(src.startsWith('{#each',pos)){
        // 用配对括号定位结尾：表达式常含对象数组 [{...},{...}]，
        // 简单 indexOf('}') 会在第一个对象处截断。
        const end=findExprEnd(src,pos);
        const expr=src.slice(pos+6,end<0?src.length:end).trim(); pos=(end<0?src.length:end)+1;
        const ch=nodes(p=>src.startsWith('{/each}',p));
        if(src.startsWith('{/each}',pos))pos+=7;
        out.push({t:'each',expr,ch}); continue;
      }
      // {#if ...}
      if(src.startsWith('{#if',pos)){
        const end=findExprEnd(src,pos);
        const expr=src.slice(pos+4,end<0?src.length:end).trim(); pos=(end<0?src.length:end)+1;
        const ch=nodes(p=>src.startsWith('{:else}',p)||src.startsWith('{/if}',p));
        let alt=[];
        if(src.startsWith('{:else}',pos)){pos+=7;alt=nodes(p=>src.startsWith('{/if}',p));}
        if(src.startsWith('{/if}',pos))pos+=5;
        out.push({t:'if',expr,ch,alt}); continue;
      }
      // {/each} {/if} {:else} —— 遇到则停止（交给上层）
      if(src.startsWith('{/each}',pos)||src.startsWith('{/if}',pos)||src.startsWith('{:else}',pos)) break;
      // 标签
      if(src[pos]==='<'){
        const end=findTagEnd(src,pos);
        if(end>pos){
          const raw=src.slice(pos,end+1);
          if(raw.startsWith('</')) break; // 闭合标签交给上层
          const name=tagName(raw);
          if(/\/>$/.test(raw.trim())){
            out.push({t:'comp',name,raw:raw.replace(/\/\s*>$/,''),ch:[]}); pos=end+1; continue;
          }
          pos=end+1;
          // 代码块标签：内容当纯文本，绝不解析其中的 <...>。
          // 否则源码里 BOS = "<BOS>" 这类字符串会把后续内容整段吞掉。
          if(name==='CodeBlock'||name==='code'||name==='pre'){
            const close='</'+name+'>';
            const ce=src.indexOf(close,pos);
            // <CodeBlock ...> 标签后常紧跟一个换行（书写格式），不属于代码内容
            let codeText=ce>pos?src.slice(pos,ce):src.slice(pos);
            codeText=codeText.replace(/^\n+/,'');
            const lm=/language="([^"]+)"/.exec(raw);
            out.push({t:'codeblock',lang:lm?lm[1]:'',code:codeText});
            pos=ce>pos?ce+close.length:src.length;
            continue;
          }
          const ch=nodes(p=>src.startsWith('</'+name+'>',p));
          if(src.startsWith('</'+name+'>',pos))pos+=name.length+3;
          out.push({t:'comp',name,raw,ch}); continue;
        }
      }
      // {表达式}
      if(src[pos]==='{'&&!/[#@/]/.test(src[pos+1]||'')){
        const end=findExprEnd(src,pos);
        if(end>pos){ out.push({t:'expr',code:src.slice(pos+1,end).trim()}); pos=end+1; continue; }
      }
      // 普通文本：累积到下一个特殊标记
      let j=pos+1;
      while(j<src.length){
        if(src[j]==='{')break;
        if(src[j]==='<')break;
        if(src.startsWith('```',j))break;
        // 公式起始符也是中断点，否则 \[ ... \text{...} 会被整段吞进文本
        if(src[j]==='\\'&&(src[j+1]==='['||src[j+1]==='('))break;
        // 换行后紧跟 Markdown 表格：在这里断开，让主循环用 tableAt 整体接管
        if(src[j]==='\n'){
          const e1=src.indexOf('\n',j+1), l1=e1<0?src.slice(j+1):src.slice(j+1,e1);
          if(/^\s*\|/.test(l1)&&e1>0){
            const e2=src.indexOf('\n',e1+1), l2=e2<0?src.slice(e1+1):src.slice(e1+1,e2);
            if(/^\s*\|[\s:|-]+\|\s*$/.test(l2)){j++;break;}
          }
        }
        j++;
      }
      out.push({t:'text',v:src.slice(pos,j)}); pos=j;
    }
    return out;
  }
  return nodes();
}

/* ---------- LaTeX 公式渲染 ---------- */
function renderMath(tex,display){
  const cls='d-math'+(display?' d-math-block':' d-math-inline');
  // katex 由阅读器全局注入；Node 测试环境无 katex 时降级为等宽原文，不中断渲染
  if(typeof katex!=='undefined'&&katex&&typeof katex.renderToString==='function'){
    try{
      const html=katex.renderToString(tex,{displayMode:!!display,throwOnError:false,strict:'ignore'});
      return `<span class="${cls}">${html}</span>`;
    }catch(e){}
  }
  return `<code class="${cls} d-math-fallback">${esc(tex)}</code>`;
}

/* ---------- 代码块：语言标签 + 行号 + 复制按钮 ---------- */
const CODE_LANG_ALIAS={'py':'python','sh':'bash','shell':'bash','zsh':'bash','console':'bash',
  'yml':'yaml','js':'javascript','ts':'typescript','docker':'dockerfile','jsonl':'json',
  'plaintext':'text','txt':'text','none':'text','text':'text','mermaid':'text','csv':'text',
  'gherkin':'text','promql':'text'};
function renderCodeBlock(code,lang){
  const raw=String(lang||'').trim().toLowerCase();
  const key=CODE_LANG_ALIAS[raw]||raw;
  // 只保留能安全放进 class 属性的语言名
  const safe=/^[a-z0-9+#._-]{1,24}$/.test(key)?key:'text';
  const label=raw&&raw!=='text'&&raw!=='plaintext'?raw:(raw==='plaintext'?'text':'');
  const body=String(code==null?'':code).replace(/\n$/,'');
  // 行号栏容器由前端在语法高亮后填充（先高亮再编号，避免 hljs 重建 DOM 时冲掉行号）
  return `<div class="d-codewrap" data-lang="${escAttr(safe)}">`+
    `<div class="d-codebar"><span class="d-codelang">${esc(label||'code')}</span>`+
    `<button class="d-copy" type="button" data-copy title="复制代码">复制</button></div>`+
    `<div class="d-codebody"><div class="d-codegutter" aria-hidden="true"></div>`+
    `<pre class="d-code"><code class="language-${escAttr(safe)}">${esc(body)}</code></pre></div>`+
    `</div>`;
}

/* ---------- 行内 Markdown ---------- */
function inline(s){
  let h=esc(s);
  h=h.replace(/`([^`]+)`/g,'<code class="il-code">$1</code>');
  h=h.replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>');
  h=h.replace(/(^|[^*\w])\*([^*\n]+)\*/g,'$1<em>$2</em>');
  h=h.replace(/\[([^\]]+)\]\(([^)]+)\)/g,'<a href="$2" target="_blank" rel="noopener">$1</a>');
  return h;
}

/* ---------- 组件 -> HTML ---------- */
const COLORS={secondary:'var(--d-t2)',muted:'var(--d-t3)',success:'#16a34a',
  danger:'#dc2626',warning:'#d97706',info:'#2563eb',primary:'var(--d-accent)'};
function cssColor(c){if(!c)return'';return typeof c==='string'&&c[0]==='#'?c:(COLORS[c]||c);}

/* ---------- Chart 图表渲染（柱状/折线，纯 SVG） ---------- */
const CHART_PALETTE=['#6ea8fe','#4ade80','#fbbf24','#f472b6','#a78bfa','#38bdf8','#fb923c','#34d399'];
function fmtChartValue(v,sr){
  if(v==null||v==='')return '';
  const num=Number(v);
  const isNum=isFinite(num);
  let s;
  const fmt=sr&&sr.valueFormat;
  if(isNum&&fmt==='compact'){
    const a=Math.abs(num);
    if(a>=1e8)s=(num/1e8).toFixed(a>=1e9?0:1)+'亿';
    else if(a>=1e4)s=(num/1e4).toFixed(a>=1e5?0:1)+'万';
    else if(a>=1e3)s=(num/1e3).toFixed(1)+'K';
    else s=String(num);
  } else if(isNum&&fmt==='integer'){
    s=Math.round(num).toLocaleString('en-US');
  } else if(isNum){
    // 默认：整数不带小数，小数最多2位
    s=Number.isInteger(num)?String(num):String(parseFloat(num.toFixed(2)));
  } else s=String(v);
  const pre=(sr&&sr.valuePrefix)||'', suf=(sr&&sr.valueSuffix)||'';
  return pre+s+suf;
}
function renderChart(cfg){
  if(!cfg||typeof cfg!=='object')return '';
  const type=cfg.chartType||'bar';
  const xKey=cfg.xKey||'x';
  const series=Array.isArray(cfg.series)?cfg.series:[];
  const data=Array.isArray(cfg.data)?cfg.data:[];
  if(!series.length||!data.length)return '';
  // 计算 y 值域
  let yMin=cfg.yAxisMin, yMax=cfg.yAxisMax;
  if(yMin==null||yMax==null){
    let lo=Infinity,hi=-Infinity;
    data.forEach(d=>series.forEach(s=>{const v=Number(d[s.dataKey]);if(isFinite(v)){if(v<lo)lo=v;if(v>hi)hi=v;}}));
    if(!isFinite(lo)){lo=0;hi=1;}
    if(yMin==null)yMin=Math.min(0,lo);
    if(yMax==null)yMax=hi>lo?hi:(hi+1);
  }
  yMin=Number(yMin); yMax=Number(yMax);
  const span=(yMax-yMin)||1;
  if(yMax<=yMin)yMax=yMin+1;
  // 画布几何
  const W=560,H=280;
  const pad={l:54,r:16,t:16,b:52};
  const plotW=W-pad.l-pad.r, plotH=H-pad.t-pad.b;
  const n=data.length;
  const yPix=v=>pad.t+plotH-((Number(v)-yMin)/(yMax-yMin))*plotH;
  // y 轴刻度（5 档）
  let parts=[];
  const gridN=4;
  for(let i=0;i<=gridN;i++){
    const val=yMin+(span*i/gridN);
    const y=yPix(val);
    parts.push(`<line x1="${pad.l}" y1="${y.toFixed(1)}" x2="${W-pad.r}" y2="${y.toFixed(1)}" stroke="currentColor" stroke-opacity=".13" stroke-width="1"/>`);
    parts.push(`<text x="${pad.l-8}" y="${(y+4).toFixed(1)}" text-anchor="end" font-size="11" fill="currentColor" fill-opacity=".6">${esc(fmtChartValue(val,series[0]))}</text>`);
  }
  // x 轴标签
  const stepX=plotW/n;
  data.forEach((d,i)=>{
    const label=String(d[xKey]??'');
    const cx=pad.l+stepX*(i+0.5);
    // 长标签截断
    const shown=label.length>10?label.slice(0,9)+'…':label;
    parts.push(`<text x="${cx.toFixed(1)}" y="${H-pad.b+18}" text-anchor="middle" font-size="10.5" fill="currentColor" fill-opacity=".7">${esc(shown)}</text>`);
  });
  // 数据系列
  if(type==='line'){
    series.forEach((sr,si)=>{
      const color=CHART_PALETTE[si%CHART_PALETTE.length];
      const pts=data.map((d,i)=>[pad.l+stepX*(i+0.5), yPix(d[sr.dataKey])]);
      const path=pts.map((p,i)=>(i?'L':'M')+p[0].toFixed(1)+' '+p[1].toFixed(1)).join(' ');
      parts.push(`<path d="${path}" fill="none" stroke="${color}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>`);
      pts.forEach((p,i)=>{
        parts.push(`<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="3.5" fill="${color}" stroke="var(--d-panel)" stroke-width="1.5"/>`);
        // 数据标签（点少时显示）
        if(n<=8) parts.push(`<text x="${p[0].toFixed(1)}" y="${(p[1]-9).toFixed(1)}" text-anchor="middle" font-size="10" fill="${color}" font-weight="600">${esc(fmtChartValue(data[i][sr.dataKey],sr))}</text>`);
      });
    });
  } else { // bar
    const m=series.length;
    const groupW=stepX*0.72;
    const barW=groupW/m;
    data.forEach((d,i)=>{
      const gx=pad.l+stepX*(i+0.5)-groupW/2;
      series.forEach((sr,si)=>{
        const color=CHART_PALETTE[si%CHART_PALETTE.length];
        const v=Number(d[sr.dataKey]);
        const y=yPix(v), y0=yPix(Math.max(yMin,0));
        const h=Math.max(0,y0-y);
        const bx=gx+barW*si;
        parts.push(`<rect x="${bx.toFixed(1)}" y="${y.toFixed(1)}" width="${(barW-2).toFixed(1)}" height="${h.toFixed(1)}" rx="3" fill="${color}" fill-opacity=".9"/>`);
        if(n<=8) parts.push(`<text x="${(bx+barW/2-1).toFixed(1)}" y="${(y-5).toFixed(1)}" text-anchor="middle" font-size="10" fill="currentColor" fill-opacity=".8">${esc(fmtChartValue(v,sr))}</text>`);
      });
    });
  }
  // x 轴线
  parts.push(`<line x1="${pad.l}" y1="${pad.t+plotH}" x2="${W-pad.r}" y2="${pad.t+plotH}" stroke="currentColor" stroke-opacity=".3" stroke-width="1"/>`);
  // 图例
  if(series.length>1||series[0].label){
    const legend=series.map((sr,si)=>{
      const color=CHART_PALETTE[si%CHART_PALETTE.length];
      return `<span class="d-chart-legend"><i style="background:${color}"></i>${esc(sr.label||sr.dataKey)}</span>`;
    }).join('');
    return `<div class="d-chart"><svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet" role="img">${parts.join('')}</svg><div class="d-chart-legends">${legend}</div></div>`;
  }
  return `<div class="d-chart"><svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet" role="img">${parts.join('')}</svg></div>`;
}

function component(name,attrs,inner,ctx,opts){
  opts=opts||{};
  // text 既是 SVG 元素又是布局组件：仅在 SVG 上下文内当 SVG 标签
  const isSvgTag = SVG_TAGS.has(name) && !(name==='text' && !opts.inSvg);
  if(isSvgTag){
    let a='';
    for(const k in attrs){
      const v=attrs[k];
      // 原文用 camelCase 的 SVG 表现属性，内联到 HTML 时必须转 kebab-case，
      // 否则浏览器会把属性名小写化导致失效（textAnchor/fillOpacity/fontSize 等）。
      // viewBox/preserveAspectRatio 等 SVG 专有驼峰属性必须保持原样。
      const ak=svgAttrName(k);
      if(v===true)a+=' '+ak;
      else a+=` ${ak}="${escAttr(val2str(v))}"`;
    }
    return `<${name}${a}>${inner}</${name}>`;
  }
  switch(name){
    case 'text':{
      let st='';
      if(attrs.color)st+=`color:${cssColor(attrs.color)};`;
      const sz=attrs.size;
      if(sz==='sm'||sz==='xs')st+='font-size:.86em;';
      if(sz==='lg'||sz==='xl')st+='font-size:1.08em;font-weight:600;';
      if(sz==='2xl')st+='font-size:1.5em;font-weight:700;';
      if(attrs.weight==='medium'||attrs.weight==='bold')st+='font-weight:600;';
      if(attrs.italic)st+='font-style:italic;';
      if(attrs.tabularNums)st+='font-variant-numeric:tabular-nums;';
      // preserveWhitespace：保留源码里的换行与缩进（ChatGPT 里格式化文本逐行显示）
      if(attrs.preserveWhitespace)st+='white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;';
      return `<span style="${st}">${inner}</span>`;
    }
    case 'caption':return `<div class="d-caption">${inner}</div>`;
    case 'title':{
      const z=attrs.size==='2xl'?'1.55em':attrs.size==='xl'?'1.28em':'1.14em';
      return `<div class="d-title" style="font-size:${z}">${inner}</div>`;
    }
    case 'badge':return `<span class="d-badge">${inner}</span>`;
    case 'label':return `<span class="d-label">${inner}</span>`;
    case 'box':case 'card':{
      let cls='d-box'+(name==='card'?' d-card':'');
      let st='';
      // theme="dark" 的盒子背景写死为深色，切到浅色页面主题时盒内文字必须保持亮色。
      // 用类名让 CSS 在盒子上重定义 --d-t1/--d-t2/--d-t3 等变量，
      // 这样内联 style="color:var(--d-t2)" 的子元素也会跟着变亮。
      if(val2str(attrs.theme)==='dark')cls+=' d-theme-dark';
      if(attrs.border)cls+=' d-border';
      // DIL 常用语义背景色：ChatGPT 内置主题中这些名称有预设底色，
      // 离线渲染器也要给出对应颜色，否则流程图节点会退化成裸文本。
      // 细长条（有 height、无 padding/border）是进度槽，底色必须走 --d-track：
      // --d-code-bg 与页面底色几乎同色，槽会「看不见」，只剩填充条。
      const isBar=!!(attrs.height&&!attrs.padding&&!attrs.border);
      const BG={'surface':'var(--d-panel)','surface-secondary':'var(--d-panel2)',
        'surface-tertiary':(isBar?'var(--d-track)':'var(--d-code-bg)'),'border':'var(--d-border)'};
      if(attrs.background&&typeof attrs.background==='string'){
        const raw=attrs.background;
        // 直接色值：#hex / rgb()/rgba()/hsl()/var() 原样透传；语义名走 BG 映射
        const isColor=/^#|^rgba?\(|^hsla?\(|^var\(/.test(raw);
        const bg=isColor?raw:(BG[raw]||'');
        if(bg)st+=`background:${bg};`;
      }
      // 固定尺寸：流程图里的分隔竖线、图标方块等用 width/height/size 指定
      const dim=v=>{const s=val2str(v);return /px$|em$|rem$|%$/.test(s)?s:(Number(s)?Number(s)+'px':'');};
      if(attrs.width){
        const w=dim(attrs.width);
        if(w){
          st+=`width:${w};`;
          // row 里的定宽列（标签列 / 百分比列）：去掉 .d-box 默认的
          // 12px padding + 14px margin，否则行高被撑到 50px+，
          // 概率条行距会比 ChatGPT 大一倍。
          if(!attrs.background&&!attrs.border&&!attrs.padding)st+='padding:0;margin:0;';
        }
      }
      if(attrs.height){const h=dim(attrs.height);if(h)st+=`height:${h};`;}
      if(attrs.size&&!name.endsWith('text')){
        const z=dim(attrs.size);
        if(z){st+=`width:${z};height:${z};display:inline-flex;align-items:center;justify-content:center;`;cls+=' d-dot';}
      }
      // 圆角：full 用于进度槽/进度条的胶囊形，其余映射到具体像素
      if(attrs.radius){
        const R={full:'999px','2xl':'16px',xl:'12px',lg:'8px',md:'6px',sm:'4px',xs:'2px',none:'0'};
        const rv=val2str(attrs.radius);
        const r=R[rv]||(/^[\d.]+(px|em|rem|%)?$/.test(rv)?dim(attrs.radius):'');
        if(r)st+=`border-radius:${r};`;
      }
      // 布局方向：分段进度条的槽用 direction="row" 让多个色段横排
      if(attrs.direction){
        const d=val2str(attrs.direction);
        if(d==='row'||d==='column')st+=`display:flex;flex-direction:${d};`;
      }
      if(attrs.clip)st+='overflow:hidden;';
      // flex={n}：在 .d-row 里撑满剩余宽度。概率分布条、进度槽都靠它占位；
      // 缺失时外层槽宽度由「百分比宽度的子元素」决定，会塌缩成 0，
      // 结果只剩左右文字标签，整条消失（第 4 课 2.1 即此问题）。
      // 内联 flex 同时覆盖 .d-box.d-bar 的 flex-shrink:0。
      if(attrs.flex){
        const f=val2str(attrs.flex);
        st+=(/^\d+(\.\d+)?$/.test(f)?`flex:${f} 1 0%;`:`flex:${f};`);
        // row 里的文本列盒：作为纯布局容器，需去掉 .d-box 默认内/外边距，
        // 并让其中的说明文字左对齐，否则标题与说明会被推离编号块。
        cls+=' d-col';
      }
      // 进度槽 / 进度条：有固定 height 且不带 padding/border 的细长条。
      // .d-box 默认的 12px padding + 14px margin 会把内外两条撑开并错位，
      // 必须单独归零，且用 overflow:hidden 让条被槽的圆角裁切。
      if(isBar)cls+=' d-bar';
      if(attrs.align){
        const al=val2str(attrs.align);
        if(al==='center'){cls+=' d-center';st+='text-align:center;';}
        else if(al==='left'||al==='start')st+='text-align:left;';
        else if(al==='right'||al==='end')st+='text-align:right;';
      }
      if(attrs.padding)st+='padding:calc(var(--d-unit) * '+Math.min(4,Number(attrs.padding)||1)+');';
      return `<div class="${cls}" style="${st}">${inner}</div>`;
    }
    case 'row':return `<div class="d-row" style="${attrs.wrap?'flex-wrap:wrap;':''}${attrs.flex?'flex:'+val2str(attrs.flex)+' 1 0%;':''}${attrs.align?'align-items:'+val2str(attrs.align)+';':''}${attrs.justify?'justify-content:'+val2str(attrs.justify)+';':''}${attrs.gap?'gap:calc(var(--d-unit)*'+Math.min(6,Number(attrs.gap)||1)+');':''}">${inner}</div>`;
    case 'grid':return `<div class="d-grid" style="grid-template-columns:repeat(${Number(attrs.columns)||3},minmax(0,1fr));${attrs.gap?'gap:calc(var(--d-unit)*'+Number(attrs.gap)+');':''}">${inner}</div>`;
    case 'grid-item':return `<div class="d-grid-item">${inner}</div>`;
    case 'divider':return '<hr class="d-divider"/>';
    case 'spacer':return '<div style="flex:1;min-width:4px"></div>';
    case 'icon':{
      const sz=attrs.size==='xl'?'1.5em':attrs.size==='lg'?'1.25em':attrs.size==='sm'?'0.9em':'';
      const col=attrs.color&&COLORS[attrs.color]?`color:${cssColor(attrs.color)};`:'';
      return `<span class="d-icon"${sz?` style="font-size:${sz};${col}"`:col?` style="${col}"`:''}>${iconGlyph(attrs.name)}</span>`;
    }
    case 'radio-group':{
      // direction=col 时纵向排列（ChatGPT 里单选列表是纵排）
      const dir=val2str(attrs.direction||'col');
      const st=dir==='row'?'display:flex;flex-direction:row;gap:8px;flex-wrap:wrap;':'';
      // 注册 onChange：自测题与表单都靠它更新 answers/scope 等状态。
      // 前端根据"所在卡片是否含提交按钮"决定是否触发重渲染。
      const gid='c'+(ctx.ctlSeq=(ctx.ctlSeq||0)+1);
      if(typeof attrs.onChange==='function') registerCtl(gid,attrs.onChange);
      return `<div class="d-radiogroup" data-rgid="${gid}" data-value="${escAttr(val2str(attrs.value))}" style="${st}">${inner}</div>`;
    }
    case 'radio':{
      // 单选圆点：选中态由父 radio-group 的 value 决定，
      // 交互时由 JS 切换 .sel 类（保持与自测题同一套 DOM 结构）
      const v=attrs.value!==undefined?val2str(attrs.value):'';
      return `<label class="d-choice d-radio" data-rval="${escAttr(v)}">`+
        `<span class="d-radio-dot"></span><span>${inner}</span></label>`;
    }
    case 'checkbox':{
      const sid='c'+(ctx.ctlSeq=(ctx.ctlSeq||0)+1);
      const checked=!!attrs.checked;
      if(typeof attrs.onChange==='function') registerCtl(sid,attrs.onChange);
      // ChatGPT 里 checkbox 是圆形对勾（与 radio-dot 同款），不是方块
      return `<label class="d-choice d-checkbox d-check${checked?' sel':''}" data-cbid="${sid}" data-checked="${checked?'1':'0'}">`+
        `<span class="d-radio-dot d-check-dot"></span><span>${inner}</span></label>`;
    }
    case 'button':{
      const cls='d-btn'+(attrs.variant?' d-btn-'+escAttr(val2str(attrs.variant)):'')+(attrs.block?' d-btn-block':'');
      const rawAttrs=opts.rawAttrs||'';
      let clickAttr='';
      const bm=/onClick\s*=\s*\{\s*(?:\(\)\s*=>\s*)?([\s\S]*?)\s*;?\s*\}\s*>?\s*$/.exec(rawAttrs);
      if(bm){
        const body=bm[1].trim();
        // GenUI.copy(文本)：离线渲染时把文本求值成 data-copy-text，由前端复制
        const cm=/^GenUI\.copy\(([\s\S]*)\)$/.exec(body);
        if(cm){
          try{
            const txt=evalExpr(cm[1],opts.scope||{});
            if(txt!==undefined&&txt!==null)clickAttr=` data-copy-text="${escAttr(val2str(txt))}"`;
          }catch(e){}
        }else{
          // 真实状态更新（如 setSubmitted(true)）：编译成函数并注册，
          // 点击时执行，setter 会改 state 并触发重渲染
          try{
            const scope=opts.scope||{};
            const keys=Object.keys(scope), vals=keys.map(k=>scope[k]);
            // 非 strict：with 需要非严格模式（strict 下 with 非法）。
            // body 可能是单条表达式或多条语句，统一按语句体执行。
            const fn=new Function(...keys,'with(this){'+body+'}');
            const sid='b'+(ctx.ctlSeq=(ctx.ctlSeq||0)+1);
            registerCtl(sid,()=>{ fn.apply(scope,vals); });
            clickAttr=` data-bsid="${sid}"`;
          }catch(e){}
        }
      }
      return `<button class="${cls}" type="button" ${attrs.disabled?'disabled':''}${clickAttr}>${inner}</button>`;
    }
    case 'slider':{
      // 用渲染顺序生成稳定 sid（同一课重渲染时顺序一致）
      const sid='c'+(ctx.ctlSeq=(ctx.ctlSeq||0)+1);
      if(typeof attrs.onChange==='function') registerCtl(sid,attrs.onChange);
      const mn=Number(attrs.min)||0, mx=(attrs.max==null?100:Number(attrs.max));
      let st=Number(attrs.step); if(!isFinite(st)||st<=0)st=(mx-mn)/100||1;
      let v=Number(attrs.value); if(!isFinite(v))v=mn;
      const pct=mx>mn?Math.max(0,Math.min(100,(v-mn)/(mx-mn)*100)):0;
      // 刻度标签
      let marks='';
      if(Array.isArray(attrs.marks)&&attrs.marks.length){
        marks='<div class="d-slider-marks">'+
          attrs.marks.map(mk=>{
            const mv=Number(mk&&mk.value)||0;
            const mp=mx>mn?Math.max(0,Math.min(100,(mv-mn)/(mx-mn)*100)):0;
            return `<span class="d-slider-mark" style="left:${mp}%">${esc(val2str(mk&&mk.label))}</span>`;
          }).join('')+'</div>';
      }
      return `<div class="d-slider-wrap" data-slider="${sid}">`+
        `<div class="d-slider-top"><span class="d-slider-readout" data-readout="${sid}">${esc(fmtNum(v))}</span></div>`+
        `<input type="range" class="d-slider-input" min="${mn}" max="${mx}" step="${st}" value="${v}" `+
        `style="--fill:${pct.toFixed(2)}%" data-sid="${sid}" aria-label="滑块"/>`+
        marks+`</div>`;
    }
    case 'select':{
      const sid='c'+(ctx.ctlSeq=(ctx.ctlSeq||0)+1);
      if(typeof attrs.onChange==='function') registerCtl(sid,attrs.onChange);
      const opts=Array.isArray(attrs.options)?attrs.options:[];
      const cur=val2str(attrs.value);
      const os=opts.map(o=>{
        const v=val2str(o&&o.value!==undefined?o.value:o);
        const lb=val2str(o&&o.label!==undefined?o.label:o);
        return `<option value="${escAttr(v)}"${v===cur?' selected':''}>${esc(lb)}</option>`;
      }).join('');
      const cls='d-select'+(attrs.block?' d-select-block':'');
      return `<select class="${cls}" data-sid="${sid}"${attrs.size?` data-size="${escAttr(val2str(attrs.size))}"`:''}>${os}</select>`;
    }
    case 'input':case 'textarea':{
      const sid='c'+(ctx.ctlSeq=(ctx.ctlSeq||0)+1);
      if(typeof attrs.onChange==='function') registerCtl(sid,attrs.onChange);
      const val=val2str(attrs.value!==undefined?attrs.value:(attrs.v!==undefined?attrs.v:''));
      const ph=val2str(attrs.placeholder||'');
      const isTa=name==='textarea';
      const cls='d-field'+(isTa?' d-textarea':' d-input')+(attrs.size==='sm'?' d-field-sm':'');
      if(isTa){
        const rows=Number(attrs.rows)||2;
        return `<textarea class="${cls}" data-sid="${sid}" rows="${rows}" placeholder="${escAttr(ph)}">${esc(val)}</textarea>`;
      }
      const it=val2str(attrs.inputType||'text');
      return `<input class="${cls}" type="${escAttr(it)}" data-sid="${sid}" value="${escAttr(val)}" placeholder="${escAttr(ph)}"/>`;
    }
    case 'segmented-control':{
      const sid='c'+(ctx.ctlSeq=(ctx.ctlSeq||0)+1);
      if(typeof attrs.onChange==='function') registerCtl(sid,attrs.onChange);
      const opts=Array.isArray(attrs.options)?attrs.options:[];
      const cur=val2str(attrs.value);
      const bs=opts.map(o=>{
        const v=val2str(o&&o.value!==undefined?o.value:o);
        const lb=val2str(o&&o.label!==undefined?o.label:o);
        return `<button class="d-seg-btn${v===cur?' sel':''}" type="button" data-sid="${sid}" data-val="${escAttr(v)}">${esc(lb)}</button>`;
      }).join('');
      return `<div class="d-seg" data-sid="${sid}">${bs}</div>`;
    }
    case 'table':return `<table class="d-table">${inner}</table>`;
    case 'table-row':return `<tr>${inner}</tr>`;
    case 'table-cell':return `<td>${inner}</td>`;
    case 'list':return `<ul class="d-list">${inner}</ul>`;
    case 'list-item':return `<li>${inner}</li>`;
    case 'CodeBlock':return renderCodeBlock(inner.replace(/<\/?code[^>]*>/g,''),'');
    case 'math':return `<span class="d-math">${inner}</span>`;
    case 'Chart':case 'chart':{
      const cfg=attrs.content||attrs.chart||(typeof inner==='string'&&inner.trim()?null:null);
      const out=renderChart(cfg);
      return out||`<div class="d-chart">${inner}</div>`;
    }
    case 'Cite':case 'MemoryCite':case 'Entity':case 'favicon':case 'BOS':case 'EOS':
    case 'UUID':case 'access_token':case 'scoped_token':case 'pressable':case 'AsyncImage':
      return '';
    default:return inner; // 未知组件：透传内容
  }
}

/* ---------- Markdown 块级 ---------- */
function renderMarkdownBlocks(text,emit){
  const lines=text.split('\n');
  let i=0;
  while(i<lines.length){
    const ln=lines[i];
    // 标题
    let m=/^(#{1,4})\s+(.*)$/.exec(ln);
    if(m){const lv=m[1].length;emit(`<h${lv} class="d-h${lv}">${inline(m[2])}</h${lv}>`);i++;continue;}
    // 分隔线
    if(/^\s*---+\s*$/.test(ln)){emit('<hr class="d-sep"/>');i++;continue;}
    // 表格
    if(/^\s*\|/.test(ln)&&i+1<lines.length&&/^\s*\|[\s:|-]+\|\s*$/.test(lines[i+1])){
      const head=ln.split('|').slice(1,-1).map(s=>s.trim());
      i+=2;const rows=[];
      while(i<lines.length&&/^\s*\|/.test(lines[i])){rows.push(lines[i].split('|').slice(1,-1).map(s=>s.trim()));i++;}
      let h='<div class="d-tablewrap"><table class="d-table"><thead><tr>';
      head.forEach(x=>h+=`<th>${inline(x)}</th>`);h+='</tr></thead><tbody>';
      rows.forEach(r=>{h+='<tr>';r.forEach(x=>h+=`<td>${inline(x)}</td>`);h+='</tr>';});
      h+='</tbody></table></div>';emit(h);continue;
    }
    // 列表
    if(/^\s*([-*]|\d+\.)\s+/.test(ln)){
      const ordered=/^\s*\d+\./.test(ln);let items=[];
      while(i<lines.length&&/^\s*([-*]|\d+\.)\s+/.test(lines[i])){
        items.push(lines[i].replace(/^\s*(?:[-*]|\d+\.)\s+/,''));i++;
      }
      emit(`<${ordered?'ol':'ul'} class="d-list">`+items.map(x=>`<li>${inline(x)}</li>`).join('')+`</${ordered?'ol':'ul'}>`);
      continue;
    }
    // 空行
    if(/^\s*$/.test(ln)){i++;continue;}
    // 普通段落：累积到空行或下一个块级标记
    let para=[ln];i++;
    while(i<lines.length){
      const nx=lines[i];
      if(/^\s*$/.test(nx)||/^(#{1,4})\s/.test(nx)||/^\s*\|/.test(nx)||/^\s*([-*]|\d+\.)\s/.test(nx)||/^\s*---+\s*$/.test(nx)||/^\s*[<\({]/.test(nx))break;
      para.push(nx);i++;
    }
    // 去掉源码缩进：DIL 组件内的段落常带 8 个空格缩进，
    // 折叠后仍会在标题前留一个空格，导致与下方 caption 左缘不齐。
    const clean=para.map(x=>x.replace(/^[ \t]+/,'')).join('\n');
    emit(`<p class="d-p">${inline(clean).replace(/\n/g,'<br/>')}</p>`);
  }
}

/* 内联渲染：用于文本类组件内部，不跑块级 Markdown */
function renderInlineNodes(list,scope,ctx,opts){
  opts=opts||{};
  // INLINE_COMPS（grid-item 等）的内层走本函数而非 renderNodes，早期版本没把
  // inSvg 传下来，导致 SVG 内的 <text> 被当成布局 text 组件输出成 <span>，
  // 图形只剩空框、文字掉到 SVG 外。这里与 renderNodes 保持同一套上下文传递。
  const inSvg=!!opts.inSvg;
  let out='';
  for(const n of list){
    if(n.t==='text'){out+=inSvg?esc(n.v):inline(n.v);continue;}
    if(n.t==='expr'){const s=val2str(evalExpr(n.code,scope));out+=inSvg?esc(s):inline(s);continue;}
    if(n.t==='body'){execBody(n.code,scope,ctx);continue;}
    if(n.t==='code'){out+=`<code class="il-code">${esc(n.code)}</code>`;continue;}
    if(n.t==='math'){out+=renderMath(n.tex,n.display);continue;}
    if(n.t==='mdtable'){
      const cell=s=>renderInlineNodes(parse(s),scope,ctx);
      out+='<table class="d-table"><thead><tr>'+n.head.map(c=>`<th>${cell(c)}</th>`).join('')+
        '</tr></thead><tbody>'+n.rows.map(r=>'<tr>'+r.map(c=>`<td>${cell(c)}</td>`).join('')+'</tr>').join('')+
        '</tbody></table>';continue;
    }
    if(n.t==='comp'){
      const rawAttrs=n.raw.slice(n.raw.indexOf(n.name)+n.name.length);
      const attrs=parseAttrs(rawAttrs,scope);
      const childInSvg=inSvg||n.name==='svg'||(SVG_TAGS.has(n.name)&&n.name!=='text');
      const inner=renderInlineNodes(n.ch,scope,ctx,{inSvg:childInSvg});
      out+=component(n.name,attrs,inner,ctx,{inSvg:inSvg,rawAttrs:rawAttrs,scope:scope});continue;
    }
    if(n.t==='each'){
      const mm=/^([\s\S]+?)\s+as\s+(\w+)(?:\s*,\s*(\w+))?$/.exec(n.expr);
      let arr=evalExpr(mm?mm[1]:n.expr,scope);if(!Array.isArray(arr))arr=[];
      for(let k=0;k<arr.length;k++){
        const child=Object.create(scope);
        if(mm){child[mm[2]]=arr[k];if(mm[3])child[mm[3]]=k;}
        out+=renderInlineNodes(n.ch,child,ctx,{inSvg:inSvg});
      }
      continue;
    }
    if(n.t==='if'){
      const expr=n.expr.trim();
      if(/^\w+$/.test(expr)&&('state:'+expr) in ctx.state){
        const c=!!evalExpr(expr,scope);
        out+='<span class="d-cond" data-cond="'+escAttr(expr)+'" data-on="'+(c?'1':'0')+'">'+
          '<span class="d-cond-t" style="display:'+(c?'inline':'none')+'">'+renderInlineNodes(n.ch,scope,ctx,{inSvg:inSvg})+'</span>'+
          '<span class="d-cond-f" style="display:'+(c?'none':'inline')+'">'+renderInlineNodes(n.alt,scope,ctx,{inSvg:inSvg})+'</span></span>';
      }else{
        out+=renderInlineNodes(evalExpr(n.expr,scope)?n.ch:n.alt,scope,ctx,{inSvg:inSvg});
      }
      continue;
    }
  }
  return out;
}

/* ---------- 渲染 AST ---------- */
function renderNodes(list,scope,ctx,opts){
  opts=opts||{};
  const inSvg=!!opts.inSvg;
  let html='';
  function emit(s){html+=s;}
  const textBuf=[];
  function flushText(){
    if(!textBuf.length)return;
    if(inSvg){ emit(esc(textBuf.join(''))); }
    else { renderMarkdownBlocks(textBuf.join(''),emit); }
    textBuf.length=0;
  }
  for(const node of list){
    if(node.t==='text'){textBuf.push(node.v);continue;}
    if(node.t==='expr'){
      const v=evalExpr(node.code,scope);
      textBuf.push(val2str(v)); // 统一在 flush 时处理（SVG 下 esc，正文下走 inline）
      continue;
    }
    flushText();
    switch(node.t){
      case 'math': emit(renderMath(node.tex,node.display)); break;
      case 'mdtable':{
        const cell=s=>renderInlineNodes(parse(s),scope,ctx);
        let h='<div class="d-tablewrap"><table class="d-table"><thead><tr>';
        node.head.forEach(c=>h+=`<th>${cell(c)}</th>`);h+='</tr></thead><tbody>';
        node.rows.forEach(r=>{h+='<tr>';r.forEach(c=>h+=`<td>${cell(c)}</td>`);h+='</tr>';});
        h+='</tbody></table></div>';emit(h);break;
      }
      case 'codeblock':{
        emit(renderCodeBlock(node.code,node.lang));break;
      }
      case 'code':{
        emit(renderCodeBlock(node.code,node.lang));break;
      }
      case 'body': execBody(node.code,scope,ctx); break;
      case 'comp':{
        const rawAttrs=node.raw.slice(node.raw.indexOf(node.name)+node.name.length);
        const attrs=parseAttrs(rawAttrs,scope);
        const childInSvg=inSvg||node.name==='svg'||(SVG_TAGS.has(node.name)&&node.name!=='text');
        const INLINE_COMPS=new Set(['text','caption','title','badge','label','radio','checkbox','button','grid-item']);
        let inner;
        if(INLINE_COMPS.has(node.name)&&!inSvg){
          inner=renderInlineNodes(node.ch,scope,ctx);
        }else{
          inner=renderNodes(node.ch,scope,ctx,{inSvg:childInSvg});
        }
        emit(component(node.name,attrs,inner,ctx,{inSvg:inSvg,rawAttrs:rawAttrs,scope:scope}));break;
      }
      case 'each':{
        // node.expr 形如 "questions as q,i" —— 只 eval as 之前的数组表达式
        const mm=/^([\s\S]+?)\s+as\s+(\w+)(?:\s*,\s*(\w+))?$/.exec(node.expr);
        const arrExpr=mm?mm[1]:node.expr;
        let arr=evalExpr(arrExpr,scope);if(!Array.isArray(arr))arr=[];
        for(let k=0;k<arr.length;k++){
          const child=Object.create(scope);
          if(mm){child[mm[2]]=arr[k];if(mm[3])child[mm[3]]=k;}
          else{child.item=arr[k];child.i=k;}
          emit(renderNodes(node.ch,child,ctx,opts));
        }
        break;
      }
      case 'if':{
        const expr=node.expr.trim();
        // 状态驱动的 if（如 checked）：双分支都渲染，交由 JS 切换，实现可交互
        if(/^\w+$/.test(expr) && ('state:'+expr) in ctx.state){
          const c=!!evalExpr(expr,scope);
          emit('<span class="d-cond" data-cond="'+escAttr(expr)+'" data-on="'+(c?'1':'0')+'">'+
               '<span class="d-cond-t" style="display:'+(c?'inline':'none')+'">'+renderNodes(node.ch,scope,ctx,opts)+'</span>'+
               '<span class="d-cond-f" style="display:'+(c?'none':'inline')+'">'+renderNodes(node.alt,scope,ctx,opts)+'</span>'+
               '</span>');
        } else {
          const c=evalExpr(node.expr,scope);
          emit(renderNodes(c?node.ch:node.alt,scope,ctx,opts));
        }
        break;
      }
    }
  }
  flushText();
  return html;
}

function execBody(code,scope,ctx){
  let m=/^const\s*\[\s*(\w+)\s*,\s*(\w+)\s*\]\s*=\s*DIL\.useState\(([\s\S]*)\)$/.exec(code);
  if(m){
    const name=m[1],setter=m[2],init=m[3];
    // 用变量名作稳定 key：同一课多次渲染时状态保持
    const key='state:'+name;
    if(!(key in ctx.state)) ctx.state[key]=evalExpr(init,scope);
    scope[name]=ctx.state[key];
    scope[setter]=v=>{ctx.state[key]=(typeof v==='function')?v(ctx.state[key]):v;if(!isSilent())ctx.rerender();};
    return;
  }
  m=/^const\s+(\w+)\s*=\s*([\s\S]+)$/.exec(code);
  if(m){try{scope[m[1]]=evalExpr(m[2],scope);}catch(e){scope[m[1]]='';}}
}

function renderLesson(src,rerender,state){
  const ast=parse(src);
  const ctx={state:state||{},rerender:rerender||function(){},ctlSeq:0};
  const scope=Object.create(null);
  // 每次渲染重建控件表：sid 由文档顺序决定，稳定一致
  _ctlHandlers=Object.create(null);
  const html=renderNodes(ast,scope,ctx);
  return html;
}

global.DIL={renderLesson,parse,evalExpr,esc,inline,fireCtl,fireCtlLive,setSilent,isSilent};
})(typeof window!=='undefined'?window:globalThis);

if(typeof module!=='undefined'&&module.exports)module.exports=globalThis.DIL;
