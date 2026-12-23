"""Export one real offline response as a static, non-interactive HTML review."""
from html import escape
from pathlib import Path
from claimlens.engine import ReviewEngine, inr


def main():
    e=ReviewEngine(); cid='CLM-2026-0001'; c=e.catalogue.claim(cid); r=e.answer(cid,'Review this claim against the policy'); d=r['diagnostics']
    findings=''.join(f'<section><h3>{escape(f["title"])}</h3><p>{escape(f["text"])}</p><small>{escape(" · ".join(f["citations"]))}</small></section>' for f in r['findings'])
    sources=''.join(f'<section><h3>{escape(s["title"])}</h3><small>{escape(s["id"])}</small><p>{escape(s["text"])}</p></section>' for s in r['evidence'])
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ClaimLens — static sample review</title><style>body{{background:#f3f6f7;color:#24313a;font:15px/1.5 Arial,sans-serif;margin:0}}main{{max-width:1100px;margin:auto;padding:25px}}header{{border-bottom:1px solid #ccd9df;padding-bottom:12px}}h1{{margin:0;color:#1b5e63}}h2{{font-size:20px}}h3{{font-size:15px;margin:0}}p{{margin:5px 0}}small{{color:#4b6876;overflow-wrap:anywhere}}.grid{{display:grid;grid-template-columns:1.2fr 1fr;gap:18px}}article{{background:#fff;border:1px solid #dce3e7;padding:16px;border-radius:10px}}section{{border-top:1px solid #dce3e7;padding:12px 0}}.meta{{padding:12px 0;color:#52636d}}@media(max-width:720px){{.grid{{display:block}}article{{margin-bottom:12px}}}}</style><main><header><h1>ClaimLens</h1><p>Static sample of an actual offline response — not an interactive screenshot.</p></header><div class="meta"><strong>{cid}</strong> · {escape(c['city'])} · Provisional estimate {inr(c['estimate_inr'])}<br>Policy + claims · {len(r['evidence'])} evidence records · {d['context_bytes']} context bytes</div><div class="grid"><article><h2>Review findings</h2>{findings}<p><small>{escape(r['message'])}</small></p></article><article><h2>Evidence records</h2>{sources}</article></div><p class="meta">Fictional data only. Human review required.</p></main></html>'''
    Path('assets/sample-review.html').write_text(page,encoding='utf-8')


if __name__=='__main__': main()
