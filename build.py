#!/usr/bin/env python3
"""Tiny static site builder: posts/*.md (front matter: title, date, tags, source) -> dist/ (no dependencies)."""
import re, html, pathlib, datetime
ROOT=pathlib.Path(__file__).parent; OUT=ROOT/'docs'
def esc(s): return html.escape(s, quote=False)
def inline(s):
    s=esc(s)
    s=re.sub(r'`([^`]+)`',r'<code>\1</code>',s)
    s=re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)',r'<a href="\2">\1</a>',s)
    s=re.sub(r'(?<!")(https?://[^\s<]+[^\s<.,;:)])',r'<a href="\1">\1</a>',s)
    return s
def md(body):
    out=[];para=[];lst=[];code=None
    def flush():
        nonlocal para,lst
        if para: out.append('<p>'+inline(' '.join(para))+'</p>'); para=[]
        if lst: out.append('<ul>'+''.join('<li>'+inline(x)+'</li>' for x in lst)+'</ul>'); lst=[]
    for ln in body.split('\n'):
        if code is not None:
            if ln.startswith('```'): out.append('<pre><code>'+esc('\n'.join(code))+'</code></pre>'); code=None
            else: code.append(ln)
            continue
        if ln.startswith('```'): flush(); code=[]; continue
        if ln.startswith('> '): flush(); out.append('<blockquote><p>'+inline(ln[2:])+'</p></blockquote>'); continue
        if not ln.strip(): flush(); continue
        if ln.startswith('## '): flush(); out.append('<h2>'+inline(ln[3:])+'</h2>'); continue
        m=re.match(r'!\[(.*?)\]\((.*?)\)$',ln.strip())
        if m: flush(); out.append('<p><img src="../assets/'+m.group(2)+'" alt="'+esc(m.group(1))+'"></p>'); continue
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
ICON={
'mail':'<svg viewBox="0 0 24 24"><path d="M3 5h18a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zm1.3 2 7.7 6 7.7-6H4.3zM4 9.2V17h16V9.2l-8 6.2-8-6.2z"/></svg>',
'github':'<svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-3.2 19.5c.5.1.7-.2.7-.5v-1.7c-2.8.6-3.4-1.3-3.4-1.3-.5-1.2-1.1-1.5-1.1-1.5-.9-.6.1-.6.1-.6 1 .1 1.5 1 1.5 1 .9 1.5 2.4 1.1 3 .8.1-.7.4-1.1.6-1.3-2.2-.3-4.6-1.1-4.6-5 0-1.1.4-2 1-2.7-.1-.3-.4-1.300.1-2.700 0 0 .8-.3 2.800 1a9.600 9.600 0 0 1 5 0c1.900-1.300 2.800-1 2.800-1 .5 1.400.2 2.400.1 2.700.6.7 1 1.600 1 2.700 0 3.900-2.400 4.700-4.600 5 .4.3.7.9.7 1.900v2.800c0 .3.2.6.7.5A10 10 0 0 0 12 2z"/></svg>',
'linkedin':'<svg viewBox="0 0 24 24"><path d="M4.500 3a1.800 1.800 0 1 1 0 3.600 1.800 1.800 0 0 1 0-3.600zM3 8.500h3V21H3V8.500zm5 0h2.900v1.700c.5-.9 1.700-2 3.600-2 3.500 0 4.200 2.300 4.200 5.300V21h-3v-6.600c0-1.600 0-3.500-2.200-3.500s-2.500 1.700-2.500 3.400V21H8V8.500z"/></svg>',
'x':'<svg viewBox="0 0 24 24"><path d="M17.800 3h3l-6.600 7.600L22 21h-6.100l-4.800-6.300L5.600 21h-3l7.100-8.100L2.200 3h6.200l4.300 5.700L17.800 3zm-1.100 16.200h1.700L7.400 4.700H5.600l11.100 14.500z"/></svg>'}
LINKS=[('mail','Email','mailto:rohit.gollarahalli@gmail.com'),('github','GitHub','https://github.com/rohitgollarahalli'),('linkedin','LinkedIn','https://www.linkedin.com/in/rohitgollarahalli/'),('x','X (Twitter)','https://x.com/sedZeplinn')]
def icons(): return '<p class="icons">'+''.join(f'<a href="{u}">{ICON[k]} {n}</a>' for k,n,u in LINKS if k!='mail')+'</p>'
def navbar(r):
    pj=[('mcpx','https://github.com/rohitgollarahalli/mcpx'),('Lisa','https://github.com/rohitgollarahalli/lisa'),('querywise','https://github.com/rohitgollarahalli/querywise'),('claude-skills','https://github.com/rohitgollarahalli/claude-skills'),('Open source contributions',r+'projects.html#open-source')]
    wr=[(p['title'],r+'posts/'+p['slug']+'.html') for p in posts[:5]]+[('All writing →',r+'writing.html')]
    def dd(label,href,items): return f'<div class="dd"><a href="{href}" class="dl">{label}</a><div class="menu">'+''.join(f'<a href="{u}">{esc(t)}</a>' for t,u in items)+'</div></div>'
    return '<header class="top"><a class="brand" href="'+r+'index.html">Rohit Gollarahalli</a><nav>'+dd('Projects',r+'projects.html',pj)+dd('Writing',r+'writing.html',wr)+'<a href="'+r+'experience.html">Experience</a><a href="'+r+'about.html">About</a><a href="'+r+'contact.html">'+ICON['mail']+' Contact</a></nav></header>'
def page(title,body,desc='',r=''):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><style>{CSS}</style></head><body>{navbar(r)}<main>{body}</main><footer>{icons()}<p class="meta">&copy; 2026 Rohit Gollarahalli &middot; Toronto &middot; Built with a small Python script &middot; Hosted on GitHub Pages</p></footer></body></html>'''
posts=sorted([parse(p) for p in (ROOT/'posts').glob('*.md')],key=lambda x:(x['date'],x['slug']),reverse=True)
tagcls={'AI security':'sec','Open source':'oss','Math':'math','Agents':'agents','Policy':'pol'}
def pill(t): return f'<span class="pill {tagcls.get(t.strip(),"x")}">{esc(t.strip())}</span>'
home=open(ROOT/'home.html').read()
items=''.join(f'<li><a href="posts/{p["slug"]}.html"><b>{esc(p["title"])}</b></a> {"".join(pill(t) for t in p["tags"].split(","))}<br><span class="meta">{p["date"]}</span></li>' for p in posts)
(OUT/'posts').mkdir(parents=True,exist_ok=True)
(OUT/'index.html').write_text(page('Rohit Gollarahalli',home.replace('{{POSTS}}',items),'Rohit Gollarahalli: technical lead in Toronto, building open-source tools for AI-agent security.'))
for nm,ttl in [('experience','Experience'),('projects','Projects'),('writing','Writing'),('about','About'),('contact','Contact')]:
    t=open(ROOT/(nm+'.html')).read().replace('{{POSTS}}',items).replace('{{ICONS}}',icons())
    (OUT/(nm+'.html')).write_text(page(ttl+' · Rohit Gollarahalli',t,ttl))
for p in posts:
    b=f'<p class="back"><a href="../index.html">&larr; Rohit Gollarahalli</a></p><h1>{esc(p["title"])}</h1><p class="meta">{p["date"]} &middot; {"".join(pill(t) for t in p["tags"].split(","))}</p>{md(p["body"])}{('<p class="meta">Also on X: <a href="'+p["source"]+'">'+p["source"]+'</a></p>') if p.get("source") else ""}'
    (OUT/'posts'/f'{p["slug"]}.html').write_text(page(p['title']+' · Rohit Gollarahalli',b,p['title'],'../'))
import shutil; shutil.copytree(ROOT/'assets',OUT/'assets',dirs_exist_ok=True)
print('built',len(posts),'posts')
