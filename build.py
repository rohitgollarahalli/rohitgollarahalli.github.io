#!/usr/bin/env python3
"""Tiny static site builder: posts/*.md (front matter: title, date, tags, source) -> dist/ (no dependencies)."""
import re, html, pathlib, datetime
ROOT=pathlib.Path(__file__).parent; OUT=ROOT/'docs'
def esc(s): return html.escape(s, quote=False)
def inline(s):
    s=esc(s)
    s=re.sub(r'`([^`]+)`',r'<code>\1</code>',s)
    s=re.sub(r'(https?://[^\s<]+[^\s<.,;:)])',r'<a href="\1">\1</a>',s)
    return s
def md(body):
    out=[];para=[];lst=[]
    def flush():
        nonlocal para,lst
        if para: out.append('<p>'+inline(' '.join(para))+'</p>'); para=[]
        if lst: out.append('<ul>'+''.join('<li>'+inline(x)+'</li>' for x in lst)+'</ul>'); lst=[]
    for ln in body.split('\n'):
        if not ln.strip(): flush(); continue
        if ln.startswith('- '): 
            if para: flush()
            lst.append(ln[2:]); continue
        if lst: flush()
        para.append(ln.strip())
    flush(); return '\n'.join(out)
def parse(p):
    t=p.read_text(); m=re.match(r'---\n(.*?)\n---\n(.*)',t,re.S); fm={}
    for l in m.group(1).split('\n'):
        k,v=l.split(':',1); fm[k.strip()]=v.strip()
    fm['body']=m.group(2).strip(); fm['slug']=p.stem; return fm
CSS=open(ROOT/'style.css').read()
def page(title,body,desc=''):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><style>{CSS}</style></head><body><main>{body}</main></body></html>'''
posts=sorted([parse(p) for p in (ROOT/'posts').glob('*.md')],key=lambda x:x['date'],reverse=True)
tagcls={'AI security':'sec','Open source':'oss','Math':'math','Agents':'agents','Policy':'pol'}
def pill(t): return f'<span class="pill {tagcls.get(t.strip(),"x")}">{esc(t.strip())}</span>'
home=open(ROOT/'home.html').read()
items=''.join(f'<li><a href="posts/{p["slug"]}.html"><b>{esc(p["title"])}</b></a> {"".join(pill(t) for t in p["tags"].split(","))}<br><span class="meta">{p["date"]}</span></li>' for p in posts)
(OUT/'posts').mkdir(parents=True,exist_ok=True)
(OUT/'index.html').write_text(page('Rohit Gollarahalli',home.replace('{{POSTS}}',items),'Rohit Gollarahalli: software engineer building MCP security tools.'))
for p in posts:
    b=f'<p class="back"><a href="../index.html">&larr; Rohit Gollarahalli</a></p><h1>{esc(p["title"])}</h1><p class="meta">{p["date"]} &middot; {"".join(pill(t) for t in p["tags"].split(","))}</p>{md(p["body"])}<p class="meta">Originally posted on X: <a href="{p["source"]}">{p["source"]}</a></p>'
    (OUT/'posts'/f'{p["slug"]}.html').write_text(page(p['title']+' · Rohit Gollarahalli',b,p['title']))
print('built',len(posts),'posts')
