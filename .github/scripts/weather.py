"""Update only the animated view beyond the studio window."""
from pathlib import Path
import json, os, time
from urllib.request import urlopen

ROOM = Path(__file__).resolve().parents[2] / 'assets/pixel-studio/studio.svg'
START, END = '<!-- window:start -->', '<!-- window:end -->'
DEFAULT_URL = ('https://api.open-meteo.com/v1/forecast?latitude=28.61&longitude=77.21'
               '&current=weather_code,is_day&timezone=auto')
GROUPS = {
    'clear':[0], 'fair':[1], 'partly cloudy':[2], 'overcast':[3], 'fog':[45,48],
    'drizzle':[51,53,55,56,57], 'rain':[61,63,66,80,81], 'heavy rain':[65,67,82],
    'snow':[71,73,75,77,85,86], 'thunderstorm':[95,96,97,99]
}
CODES = {v:k for k,vs in GROUPS.items() for v in vs}
PALETTE = {
    'clear':('#88c1fa','#142349'), 'fair':('#88c1fa','#19294e'),
    'partly cloudy':('#89bce9','#233558'), 'overcast':('#91a5bf','#29344e'),
    'fog':('#a5b7c5','#42516b'), 'drizzle':('#829ab6','#293d5c'),
    'rain':('#637e9f','#1c2d4c'), 'heavy rain':('#4e668a','#19283f'),
    'snow':('#9bb4ce','#314366'), 'thunderstorm':('#394765','#151e39')
}

def panel(kind,day):
    sky=PALETTE[kind][0 if day else 1]
    out=['<g clip-path="url(#glass)" shape-rendering="crispEdges">',
         f'<title>{kind.capitalize()} by {"day" if day else "night"} · Weather by Open-Meteo</title>']
    def box(x,y,w,h,c):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
    def motion(path,duration,offset=0):
        out.append(f'<g><animateTransform attributeName="transform" type="translate" values="{path}" dur="{duration}s" begin="-{offset}s" repeatCount="indefinite"/>')
    def end():
        out.append('</g>')
    box(40,56,192,152,sky)
    if kind in ('clear','fair','partly cloudy'):
        if day:
            box(172,84,40,16,'#ffdb72')
            box(177,76,30,31,'#ffdb72')
        else:
            for i in range(21):
                x=45+i*41%181
                y=63+i*79%138
                if 163<x<217 and y<115: continue
                box(x,y,3,3,'#e1ebff' if i%2 else '#889fd5')
                if i in (2,6,10):
                    box(x-3,y,9,3,'#dceaff')
                    box(x,y-3,3,9,'#dceaff')
            box(172,81,34,21,'#fff2c4')
            box(178,75,22,33,'#fff2c4')
            box(185,70,27,24,sky)
            box(191,94,21,5,sky)
    def cloud(x,y,s,c):
        box(x,y,12*s,3*s,c)
        box(x+2*s,y-2*s,8*s,2*s,c)
        box(x+4*s,y-3*s,4*s,s,c)
    if kind in ('fair','partly cloudy'):
        motion('-64 0;192 0',25,6)
        cloud(42,85,4,'#f8fdff' if day else '#6378a1')
        end()
    if kind=='partly cloudy':
        motion('0 0;272 0',39,3)
        for x in (-232,40):
            cloud(x,108,6,'#e7f2ff' if day else '#485d89')
            cloud(x+125,163,4,'#d4e6f6' if day else '#3d5178')
        end()
    elif kind=='fog':
        for i in range(6):
            motion('0 0;96 0',14+i*2,i*3)
            for x in range(-80,240,96):
                box(x,66+i*25,69,9,'#d7e0e3' if day else '#687892')
                box(x+15,61+i*25,36,5,'#d7e0e3' if day else '#687892')
            end()
    elif kind not in ('clear','fair'):
        for j,(y,shade) in enumerate([(78,'#c6d2df' if day else '#465775'),(103,'#b0c2d5' if day else '#394c6b')]):
            if kind in ('rain','heavy rain','thunderstorm'):
                shade=(['#435876','#536c8d'] if day else ['#233251','#324263'])[j]
            motion('0 0;160 0',26-8*j,7*j)
            for x in range(-200,241,160):
                cloud(x,y,8,shade)
                cloud(x+84,y-8,7,shade)
            end()
        if kind=='overcast':
            motion('0 0;224 0',35,10)
            for x in [-176,48]:
                cloud(x,160,5,'#bacadb' if day else '#40516f')
                cloud(x+101,184,4,'#b1c3d5' if day else '#3c4c66')
            end()
    if kind in ('drizzle','rain','heavy rain','thunderstorm','snow'):
        snow=kind=='snow'
        count={'drizzle':11,'rain':21,'heavy rain':34,'thunderstorm':28,'snow':23}[kind]
        for i in range(count):
            dur=(4+i%4*.6) if snow else ((1.6 if kind=='drizzle' else .85)+i%4*.11)
            motion('0 -15;8 47;-4 105;0 164' if snow else '0 -15;-24 164',round(dur,2),round(dur*(i*31%count)/count,3))
            x=43+(i*83+17*(i%3))%209
            if snow:
                box(x,55,5,5,'#f6fbff')
                if i%4==0:
                    box(x-3,56,11,3,'#fff')
                    box(x+1,52,3,11,'#fff')
            else:
                box(x,56,3,5 if kind=='drizzle' else 9,'#c4e4f8')
                if kind!='drizzle': box(x-2,65,3,6,'#a7cfe9')
            end()
    if kind=='thunderstorm':
        out.append('<path d="M176 101h25l-19 31h16l-39 47 13-35h-14z" fill="#ffefae" opacity=".15"><animate attributeName="opacity" values=".15;.15;1;.3;.15" keyTimes="0;.66;.69;.77;1" dur="6s" repeatCount="indefinite"/></path>')
    end()
    return ''.join(out)

def feed_at(feed,now):
    # The Mac sends only time and WMO/daylight pairs. No coordinates.
    if not feed: return None
    data=json.loads(feed)
    idx=(now-int(data['start']))//3600
    if idx<0 or idx>=len(data['hours']): return None
    code,day=data['hours'][idx]
    if code not in CODES or day not in (0,1): return None
    return CODES[code],bool(day)

def current():
    feed=os.environ.get('PIXEL_WEATHER','').strip()
    if feed:
        value=feed_at(feed,int(time.time()))
        if not value:
            print('::warning::Travel forecast expired. Keeping the last view until the Mac reconnects.')
        return value
    with urlopen(DEFAULT_URL,timeout=15) as response:
        weather=json.load(response)['current']
    return CODES[weather['weather_code']],bool(weather['is_day'])

def previous():
    if ROOM.exists():
        src=ROOM.read_text()
        if START in src and END in src:
            return src.split(START,1)[1].split(END,1)[0]
    return panel('overcast',True)

def refresh():
    state=current()
    if not state: return
    src=ROOM.read_text()
    before, rest=src.split(START,1)
    _, after=rest.split(END,1)
    ROOM.write_text(before+START+panel(*state)+END+after)
    print('Window refreshed.')

if __name__=='__main__':
    refresh()
