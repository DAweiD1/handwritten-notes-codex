"""Lay out isolated equations offline at 40 pt for vector stroke placement."""

import base64
import re
from pathlib import Path

import fitz

ASSETS = Path(__file__).resolve().parents[1] / "assets" / "katex"


def measure(expressions):
    if not expressions:
        return None
    from playwright.sync_api import sync_playwright

    css = (ASSETS / "katex.min.css").read_text(encoding="utf8")

    def embed(m):
        src = ASSETS / m[1]
        return (
            "url(data:font/woff2;base64,"
            + base64.b64encode(src.read_bytes()).decode()
            + ")"
        )

    css = re.sub(r"url\((fonts/[\w.-]+\.woff2)\)", embed, css)
    css = re.sub(r",?\s*url\(fonts/[^)]+\)\s*format\([^)]*\)", "", css)
    css += """
    .math .katex,.katex{white-space:nowrap}
    .katex .text,.katex .cjk_fallback,.katex .cjk,.katex .mord.mtight{font-family:KaTeX_Main,"Songti SC",serif}
    @page {size:1500pt 180pt;margin:0}
    body {margin:0}
    .entry{height:180pt;display:flex;align-items:center;padding-left:20pt;break-inside:avoid}
    .katex-display,.katex{margin:0!important;font-size:40pt!important}
    """
    with sync_playwright() as engine:
        browser = engine.chromium.launch(headless=True)
        page = browser.new_page(offline=True)
        page.route("**/*", lambda route: route.abort())
        page.set_content(
            '<!doctype html><meta charset="utf-8"><style>'
            + css
            + "</style><body></body>"
        )
        page.add_script_tag(
            content=(ASSETS / "katex.min.js").read_text(encoding="utf8")
        )
        page.evaluate(
            r"""async expressions=>{
          for (const [tex,displayMode] of expressions){
            const div=document.createElement('div'), span=document.createElement('span');
            div.className='entry';span.className='math';div.append(span);document.body.append(div);
            katex.render(tex,span,{displayMode,trust:false,throwOnError:true,strict:false,maxSize:20,maxExpand:1000});
            const walk=document.createTreeWalker(span,NodeFilter.SHOW_TEXT);
            while(walk.nextNode())walk.currentNode.nodeValue=walk.currentNode.nodeValue.replace(/\u200b/g,'');
          }
          await document.fonts.ready;
          for(const node of document.querySelectorAll('.katex-html')){
            const rect=node.getBoundingClientRect();
            if(rect.width>1960 || rect.height>238)throw new Error('Split large expression: '+node.parentElement.textContent.slice(0,60));
          }
        }""",
            expressions,
        )
        data = page.pdf(prefer_css_page_size=True)
        browser.close()
    pdf = fitz.open(stream=data, filetype="pdf")
    if len(pdf) != len(expressions):
        raise ValueError("Equation pagination failed. Split long expressions.")
    return pdf
