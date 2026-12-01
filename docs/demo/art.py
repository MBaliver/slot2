import subprocess
def scene(w,h,title,size,boat):
    b=f'<g transform="translate({boat[0]} {boat[1]}) scale({boat[2]})"><path d="M-60 0H60L44 26H-44Z" fill="#78302a"/><path d="M-60 0H60V6H-60Z" fill="#f0dcbe"/><path d="M-4 0V-140H2V0Z" fill="#46242a"/><path d="M6 -134L64 -10H6Z" fill="#fffaec"/><path d="M6 -90L26.600 -90L34 -74H6Z" fill="#e65a3c"/><path d="M-8 -126L-50 -10H-8Z" fill="#fae8c8"/></g>'
    hz=h*.6
    t=''.join(f'<text x="{w/2}" y="{size*1.25+i*size*.95}" font-family="Adwaita Sans" font-weight="900" font-size="{size}" text-anchor="middle" fill="#ffe9a8" stroke="#5a1848" stroke-width="{size/6}" paint-order="stroke" stroke-linejoin="round">{l}</text>' for i,l in enumerate(title))
    r=''.join(f'<rect x="{w*.68-w*(.16-.012*i)}" y="{hz+6+i*h*.035}" width="{w*(.32-.024*i)}" height="{h*.012}" rx="3" fill="#ffd678" opacity="{.9-.08*i}"/>' for i in range(9))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><defs><linearGradient id="s" x2="0" y2="1"><stop stop-color="#4a348c"/><stop offset=".55" stop-color="#e8708a"/><stop offset="1" stop-color="#ff965c"/></linearGradient><linearGradient id="w" x2="0" y2="1"><stop stop-color="#ec8468"/><stop offset="1" stop-color="#1e2c68"/></linearGradient><linearGradient id="u" x2="0" y2="1"><stop stop-color="#fff6be"/><stop offset="1" stop-color="#ffbe5a"/></linearGradient></defs><rect width="{w}" height="{hz}" fill="url(#s)"/><circle cx="{w*.68}" cy="{hz-h*.14}" r="{h*.17}" fill="url(#u)"/><path d="M0 {hz}V{hz-h*.12}L{w*.12} {hz-h*.24}L{w*.26} {hz-h*.09}L{w*.36} {hz-h*.17}L{w*.52} {hz}Z" fill="#704072"/><path d="M{w*.7} {hz}L{w*.88} {hz-h*.13}L{w} {hz-h*.05}V{hz}Z" fill="#3a2456"/><rect y="{hz}" width="{w}" height="{h-hz}" fill="url(#w)"/>{r}{b}{t}</svg>'
def out(n,w,h,*a):
    subprocess.run(['rsvg-convert','-o',n],input=scene(w,h,*a).encode(),check=True)
out('cover.png',512,512,['SUNSET','SAIL'],92,(200,400,1.25))
out('titlescreen.png',480,320,['SUNSET','SAIL'],62,(150,262,.75))
out('ingame.png',480,320,[],0,(250,262,1))
