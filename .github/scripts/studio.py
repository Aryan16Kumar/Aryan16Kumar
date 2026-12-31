"""Render the profile in portable SVG. Run with Python 3.9 or newer."""
from pathlib import Path
import weather
from html import escape
import json, os, base64, textwrap
from urllib.request import Request, urlopen

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'pixel-studio'
USER = 'Aryan16Kumar'
ABOUT = 'Working on how AI agents remember what matters and learn from experience.'
PROJECTS = ['Headroom', 'Aegis', 'Project20', 'Earth-Jukebox']
MONITOR = ['Earth-Jukebox', 'Headroom']
GREEN, WHITE, GREY = '#7bcc70', '#f0f6fc', '#9da4ae'
MONO = "ui-monospace, 'SFMono-Regular', Consolas, 'Liberation Mono', monospace"
SANS = "system-ui, -apple-system, 'Segoe UI', sans-serif"

# Each digit is one column of a five-by-seven dot matrix, starting at the top.
FONT = {
    'A':'7e1111117e','B':'7f49494936','C':'3e41414122','D':'7f4141413e',
    'E':'7f49494941','F':'7f09090901','G':'3e4141497a','H':'7f0808087f',
    'I':'00417f4100','J':'2040413f01','K':'7f08142241','L':'7f40404040',
    'M':'7f0204027f','N':'7f0608187f','O':'3e4141413e','P':'7f09090906',
    'Q':'3e4151215e','R':'7f09192946','S':'2649494932','T':'01017f0101',
    'U':'3f4040403f','V':'1f2040201f','W':'7f2018207f','X':'6314081463',
    'Y':'0304780403','Z':'6151494543',' ':'0000000000','>':'0041221408',
    '0':'3e5149453e','1':'00427f4000','2':'6251494946','3':'2241494d33',
    '4':'1814127f10','5':'2745454539','6':'3c4a494930','7':'0171090503',
    '8':'3649494936','9':'064949493e','*':'142a1f2a14','+':'08083e0808'
}

def rect(x,y,w,h,c,r=0,extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" {extra}/>'

def label(x,y,s,size,color=WHITE,weight=400,face=SANS,extra=''):
    return (f'<text x="{x}" y="{y}" font-family="{face}" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}" {extra}>{escape(str(s))}</text>')

def dots(x,y,word,scale,c):
    path=[]
    for i,ch in enumerate(word):
        for j,bits in enumerate(bytes.fromhex(FONT[ch])):
            for k in range(7):
                if bits & (1<<k):
                    path.append(f'M{i*6+j} {k}h1v1h-1z')
    return f'<path transform="translate({x} {y}) scale({scale})" fill="{c}" d="{"".join(path)}"/>'

def save(name,w,h,body,title,panel=True):
    bg = rect(.5,.5,w-1,h-1,'#161b22',16,'stroke="#252b33"') if panel else ''
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">\n'
           f'<title>{escape(title)}</title>\n{bg}\n{body}\n</svg>\n')
    (OUT / (name+'.svg')).write_text(svg,encoding='utf-8')

def room(messages,languages):
    ink, wood = '#12121a','#654b38'
    art=['''<defs>
<clipPath id="room"><rect width="880" height="448" rx="16"/></clipPath>
<clipPath id="glass"><rect x="40" y="56" width="192" height="152"/></clipPath>
<clipPath id="screen"><rect x="344" y="120" width="216" height="128"/></clipPath>
</defs>
<g clip-path="url(#room)">''']
    add=art.append
    def box(*a): add(rect(*a))
    box(0,0,880,448,'#1e2130')
    for x in range(0,880,64):box(x,0,32,352,'#212433')
    box(0,352,880,96,'#382d25')
    box(0,352,880,8,'#513c2f')
    for i in range(3):
        for x in range(-i*8,880,184):
            box(x,380+24*i,178,4,'#30271f')
    # Retain the last good weather if a refresh is unavailable.
    box(32,48,208,168,ink)
    add(weather.START+weather.previous()+weather.END)
    box(132,56,8,152,ink)
    box(40,128,192,8,ink)
    box(24,216,224,12,wood)
    box(24,228,224,3,'#41322b')
    # Name plate and wall clock
    box(284,40,292,52,ink)
    box(288,44,284,44,'#f4ebd8')
    add(dots(300,52,'ARYAN KUMAR',4,'#282018'))
    add('<circle cx="768" cy="64" r="28" fill="#f4ebd8" stroke="#14151d" stroke-width="5"/><path d="M756 56L768 64L788 53" fill="none" stroke="#261e18" stroke-width="3"/>')
    for y in [176,248]:
        box(680,y,176,8,wood)
        box(680,y+8,176,4,'#4a372a')
    palette={'TypeScript':'#4676bc','JavaScript':'#f0e16d','HTML':'#c55b34','Python':'#4176a4','CSS':'#704095','C':'#667cb3'}
    x=684
    for i,(lang,width,height) in enumerate(zip(languages,[28,24,18,15,13],[44,48,44,40,44])):
        add('<g><title>'+escape(lang)+'</title>')
        box(x,176-height,width,height,palette.get(lang,'#704095'))
        box(x,184-height,width,4,'#161729',0,'opacity=".45"')
        add('</g>')
        x+=width+4
    # Plant
    for x,y,w,h in [(164,248,9,66),(144,264,24,12),(172,256,28,12),(136,284,28,12),(176,280,24,12)]:
        box(x,y,w,h,'#539952')
    box(144,320,48,40,'#945f41')
    box(140,312,56,8,'#764932')
    # Lamp, desk and monitor
    add('<path d="M280 156H328L372 264H248Z" fill="#f3cd76" opacity=".07"/>')
    box(296,156,8,108,'#414147')
    box(280,136,48,20,'#edce71')
    for x in [280,604]:box(x,284,12,76,'#513c30')
    box(264,264,368,16,wood)
    box(264,280,368,6,'#513c30')
    box(384,256,112,8,'#383c49')
    box(416,264,64,4,'#383c49')
    box(328,112,240,144,'#3c404c')
    box(336,120,224,128,'#191e2b')
    add('<g clip-path="url(#screen)"><g>')
    add(f'<animateTransform attributeName="transform" type="translate" from="0 0" to="0 -{len(messages)*17}" dur="{len(messages)*2}s" repeatCount="indefinite"/>')
    for i,msg in enumerate(messages+messages):
        add(label(344,126+i*17,msg[:42],10.5,'#acf1b3',400,MONO))
    add('</g></g>')
    # Mug and steam
    box(552,232,24,32,'#ded7c5')
    box(576,240,8,12,'#ded7c5')
    add('<g><animateTransform attributeName="transform" type="translate" from="0 6" to="0 -14" dur="3s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;.24;0" dur="3s" repeatCount="indefinite"/>')
    box(562,210,4,12,'#fff')
    add('</g>')
    box(496,240,12,56,'#30343d')
    box(440,296,72,12,'#30343d')
    box(468,308,12,52,'#30343d')
    # Sleeping cat
    box(680,344,32,8,'#bb844d')
    box(704,336,64,24,'#e8b46f')
    box(712,344,40,4,'#bf854d')
    box(752,324,24,20,'#e8b46f')
    for x in [752,768]:box(x,320,8,8,'#d1975f')
    add('<g><animateTransform attributeName="transform" type="translate" from="0 10" to="0 -26" dur="3.6s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;.8;.55;0" dur="3.6s" repeatCount="indefinite"/>')
    add(dots(790,284,'Z',3,'#acafc0'))
    add('</g>')
    add('</g>')
    save('studio',880,448,'\n'.join(art),"Aryan Kumar’s pixel studio",False)

def about(avatar,followers,count,stars):
    image=base64.b64encode(avatar).decode()
    fmt='png' if avatar.startswith(b'\x89PNG') else 'jpeg'
    body=[dots(36,40,'> ABOUT',2,GREEN),label(36,103,'Aryan Kumar',30,WHITE,800,SANS,'letter-spacing="-1.25"'),
          label(36,140,ABOUT,17),
          label(36,190,f'{followers} followers · {count} repositories · ★ {stars} stars',13,GREY,400,MONO),
          rect(726,57,124,124,'none',0,'stroke="#f0f6fc" stroke-width="3"'),
          f'<image x="732" y="63" width="112" height="112" href="data:image/{fmt};base64,{image}"/>']
    save('about',880,230,'\n'.join(body),f'About Aryan Kumar • {ABOUT}')

def stats(commits,prs,stars,best):
    blocks=[]
    for i,(v,k) in enumerate([(commits,'COMMITS'),(prs,'PULL REQS'),(stars,'STARS'),(f'{best}D','BEST STREAK')]):
        x=28+i*214
        blocks.extend([dots(x,18,str(v),4,WHITE),dots(x,56,k,2,GREY)])
    save('stats',880,84,'\n'.join(blocks),f'{commits} commits, {prs} pull requests, {stars} stars, {best}-day best streak')
    save('projects',880,44,dots(-3,14,'> PROJECTS',3,GREEN)+'<path d="M196 24H880" stroke="#30363d" stroke-dasharray="6 6"/>','Projects',False)

# Symmetric pixel sprites drawn on a twelve-cell grid.
SPRITES=[
    ('#70652c','#f5e568',['000002','000000','001222','012020','002202','222020','100000','201000','101220','010000','010022','012000']),
    ('#223248','#416e9d',['202022','200001','202222','222221','201220','020110','001200','200200','200001','002002','020001','020200']),
    ('#41454c','#939ba4',['000220','000210','220200','102002','202221','002222','100022','200000','012012','002222','000022','000000']),
    ('#1c3356','#4375b8',['000002','000210','020002','000020','020222','020221','012220','020002','001022','020100','200012','000210'])
]

def project(i,repo):
    name=repo['name']
    bg,fg,pattern=SPRITES[i]
    body=[rect(14,34,100,100,bg,7)]
    for row,line in enumerate(pattern):
        for col,v in enumerate(line+line[::-1]):
            if v!='0':body.append(rect(22+col*7,40+row*7,7,7,fg,0,'opacity=".43"' if v=='1' else ''))
    body.append(label(132,44,name,16,WHITE,700,MONO))
    desc=repo['description'] or 'A project in progress.'
    for j,s in enumerate(textwrap.wrap(desc,width=32)[:3]):
        body.append(label(132,70+19*j,s,13,'#b8bfc8'))
    body.append(dots(132,138,'* '+str(repo['stargazers_count']),2,GREEN))
    lang=repo['language']
    if lang:
        x=410-len(lang)*7.2-20
        if lang in ('JavaScript','TypeScript'):
            body.append(rect(x,136,16,16,fg))
            body.append(label(x+14.7,150,lang[0]+'S',10,'#111722',800,SANS,'text-anchor="end"'))
        else:
            body.append(f'<g transform="translate({x} 136)"><path fill="{fg}" d="M4 2Q4 0 8 0T12 2V7H6Q3 7 3 11H2Q0 11 0 8T2 4H8V3H4Z M12 14Q12 16 8 16T4 14V9H10Q13 9 13 5H14Q16 5 16 8T14 12H8V13H12Z"/><circle cx="6" cy="1.8" r=".8"/><circle cx="10" cy="14" r=".8"/></g>')
        body.append(label(410,149,lang,12,'#b8bfc8',400,MONO,'text-anchor="end"'))
    save(name.lower(),430,168,'\n'.join(body),name+' • '+desc)

def activity(grid,total):
    body=[dots(36,40,'> ACTIVITY',2,GREEN)]
    levels=[v for k,v in sorted(grid.items())]
    run=best=0
    for n in levels:
        run=run+1 if n else 0
        best=max(run,best)
    palette=['#1e222d','#1c3d2b','#2f6b41','#45994e','#72d268']
    for i,l in enumerate(([0]*182+levels)[-182:]):
        body.append(rect(36+(i//7)*16,86+(i%7)*16,13,13,palette[l]))
    for j,(key,value) in enumerate([('CURRENT STREAK',run),('BEST STREAK',best),('THIS YEAR',total)]):
        s=str(value)+(' day' if value==1 else ' days') if j<2 else str(value)
        body.append(label(520,91+56*j,key,12,'#b8bfc8',400,MONO,'letter-spacing=".9"'))
        body.append(label(520,118+56*j,s,22,WHITE,800))
    save('activity',880,264,'\n'.join(body),f'{total} contributions this year • current streak {run} days • best streak {best} days')
    return best

def render(repos,followers,avatar,messages,grid,total,commits,prs,languages=None):
    OUT.mkdir(parents=True,exist_ok=True)
    owned={r['name']:r for r in repos if not r['fork']}
    stars=sum(r['stargazers_count'] for r in owned.values())
    languages=languages or {'TypeScript','JavaScript','HTML','Python','CSS'}
    order=['TypeScript','JavaScript','HTML','Python','CSS']
    room(messages,([lang for lang in order if lang in languages]+sorted(languages-set(order)))[:5])
    about(avatar,followers,len(owned),stars)
    best=activity(grid,total)
    stats(commits,prs,stars,best)
    for i,name in enumerate(PROJECTS):
        project(i,owned[name])

def fetch(url,data=None):
    headers={'User-Agent':'Aryan16Kumar-profile'}
    if url.startswith('https://api.github.com/') and os.getenv('GITHUB_TOKEN'):
        headers['Authorization']='Bearer '+os.environ['GITHUB_TOKEN']
    with urlopen(Request(url,data=data,headers=headers),timeout=25) as response:
        return response.read()

def main():
    # Read public metadata only. Preserve the existing artwork on an API error.
    query="""query {
      user(login: "Aryan16Kumar") {
        avatarUrl followers {totalCount}
        repositories(first:100, ownerAffiliations:[OWNER], privacy:PUBLIC, isFork:false) {
          nodes {name description stargazerCount primaryLanguage {name} languages(first:8, orderBy:{field:SIZE,direction:DESC}) {nodes {name}}
            defaultBranchRef {target {... on Commit {history(first:4) {nodes {messageHeadline}}}}}
          }
        }
        contributionsCollection {
          totalCommitContributions totalPullRequestContributions
          contributionCalendar {totalContributions weeks {contributionDays {date contributionLevel}}}
        }
      }
    }"""
    response=json.loads(fetch('https://api.github.com/graphql',json.dumps({'query':query}).encode()))
    if response.get('errors'):
        raise RuntimeError(response['errors'][0]['message'])
    user=response['data']['user']
    nodes=user['repositories']['nodes']
    repos=[dict(name=r['name'],description=r['description'],stargazers_count=r['stargazerCount'],
                language=(r['primaryLanguage'] or {}).get('name'),fork=False) for r in nodes]
    messages=[]
    for name in MONITOR:
        repo=next(r for r in nodes if r['name']==name)
        for c in repo['defaultBranchRef']['target']['history']['nodes']:
            messages.append(f"{name}: {c['messageHeadline']}")
    cc=user['contributionsCollection']
    cal=cc['contributionCalendar']
    values=['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE']
    grid={d['date']:values.index(d['contributionLevel']) for w in cal['weeks'] for d in w['contributionDays']}
    avatar=fetch(user['avatarUrl'])
    if not avatar.startswith((b'\x89PNG',b'\xff\xd8')):
        raise ValueError('Expected a PNG or JPEG avatar')
    render(repos,user['followers']['totalCount'],avatar,messages,grid,cal['totalContributions'],
           cc['totalCommitContributions'],cc['totalPullRequestContributions'],
           {l['name'] for r in nodes for l in r['languages']['nodes']})

if __name__=='__main__':
    main()
