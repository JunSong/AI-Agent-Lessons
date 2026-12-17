#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 vendor/ 下的离线资源。

  vendor/katex.min.js      —— KaTeX 0.16.47
  vendor/katex_inline.css  —— KaTeX CSS，字体以 base64 内嵌（离线可用）
  vendor/hljs_bundle.js    —— highlight.js 11.13.0，esbuild 打包为 IIFE
  vendor/mermaid_bundle.js —— Mermaid，esbuild 打包为单文件 IIFE

这些资源已随仓库提交，因此 CI 不需要联网下载第三方包。
需要重新生成时：npm install && python3 tools/build_vendor.py
"""
import base64
import os
import re
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENDOR = os.path.join(BASE, 'vendor')
NODE_MODULES = os.path.join(BASE, 'node_modules')

KATEX_VERSION = '0.16.47'
HLJS_VERSION = '11.13.0'
HLJS_LANGS = ['python', 'bash', 'json', 'sql', 'yaml', 'http',
              'dockerfile', 'plaintext', 'xml']


def need(*mods):
    missing = [m for m in mods if not os.path.isdir(os.path.join(NODE_MODULES, m))]
    if missing:
        print(f'缺少依赖: {missing}\n先执行: npm install', file=sys.stderr)
        sys.exit(1)


def build_katex():
    need('katex')
    dist = os.path.join(NODE_MODULES, 'katex', 'dist')
    shutil.copyfile(os.path.join(dist, 'katex.min.js'),
                    os.path.join(VENDOR, 'katex.min.js'))

    css = open(os.path.join(dist, 'katex.min.css'), encoding='utf-8').read()
    fonts_dir = os.path.join(dist, 'fonts')
    fonts = sorted(f for f in os.listdir(fonts_dir) if f.endswith('.woff2'))
    embedded = 0
    for f in fonts:
        b64 = base64.b64encode(open(os.path.join(fonts_dir, f), 'rb').read()).decode()
        pat = re.compile(r'url\(fonts/' + re.escape(f) + r'\)')
        css, n = pat.subn('url(data:font/woff2;base64,' + b64 + ')', css)
        embedded += n
    with open(os.path.join(VENDOR, 'katex_inline.css'), 'w', encoding='utf-8') as fh:
        fh.write(css)
    print(f'  katex.min.js     {os.path.getsize(os.path.join(VENDOR, "katex.min.js"))//1024} KB')
    print(f'  katex_inline.css {len(css)//1024} KB（内嵌 {embedded} 个字体）')


def build_hljs():
    need('highlight.js')
    entry = os.path.join(BASE, 'tools', '_hljs_entry.js')
    with open(entry, 'w', encoding='utf-8') as f:
        f.write('const hljs = require(\'highlight.js/lib/core\');\n')
        for lang in HLJS_LANGS:
            f.write(f"hljs.registerLanguage('{lang}', "
                    f"require('highlight.js/lib/languages/{lang}'));\n")
        f.write('globalThis.hljs = hljs;\n')
    out = os.path.join(VENDOR, 'hljs_bundle.js')
    subprocess.run(
        ['npx', 'esbuild', entry, '--bundle', '--minify',
         '--format=iife', '--outfile=' + out],
        check=True, cwd=BASE, stdout=subprocess.DEVNULL)
    os.remove(entry)
    size = os.path.getsize(out) // 1024
    print(f'  hljs_bundle.js   {size} KB（{len(HLJS_LANGS)} 种语言：'
          f'{", ".join(HLJS_LANGS)}）')


def build_mermaid():
    need('mermaid')
    entry = os.path.join(BASE, 'tools', '_mermaid_entry.js')
    with open(entry, 'w', encoding='utf-8') as f:
        f.write("import mermaid from 'mermaid';\n")
        f.write('globalThis.mermaid = mermaid;\n')
    out = os.path.join(VENDOR, 'mermaid_bundle.js')
    subprocess.run(
        ['npx', 'esbuild', entry, '--bundle', '--minify',
         '--format=iife', '--platform=browser', '--outfile=' + out],
        check=True, cwd=BASE, stdout=subprocess.DEVNULL)
    os.remove(entry)
    size = os.path.getsize(out) / 1024 / 1024
    print(f'  mermaid_bundle.js    {size:.1f} MB（单文件，含流程图/时序图）')


def main():
    os.makedirs(VENDOR, exist_ok=True)
    print(f'KaTeX {KATEX_VERSION} / highlight.js {HLJS_VERSION}')
    build_katex()
    build_hljs()
    build_mermaid()
    print('完成')


if __name__ == '__main__':
    main()
