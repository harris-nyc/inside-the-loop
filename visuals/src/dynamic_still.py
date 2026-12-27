"""Still: average loops used per puzzle length under the stop-when-sure rule. Fonts come from ../codex/scripts/fonts."""
import csv,gzip,collections as C
from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[2];F=(R/'visuals/codex/scripts/fonts').as_uri();OUT=R/'visuals/blue/J-harder-puzzle-more-loops.png'
M=C.defaultdict(dict)
for r in csv.DictReader(gzip.open(R/'data/answers_main.csv.gz','rt')):
    if r['task']=='heist' and r['format']=='ordered': M[int(r['steps']),r['id']][int(r['loops'])]=(int(r['correct']),float(r['p_predicted'])>=.9*float(r['p_all_valid'])>0)
stop=lambda v:next(p for p in(1,2,3,4,5) if p==5 or v[p][1])
avg=[sum(stop(v) for (k,_),v in M.items() if k==s)/300 for s in range(1,9)]
right=sum(v[stop(v)][0] for v in M.values());fixed=sum(v[4][0] for v in M.values());loops=sum(map(stop,M.values()))
more=right-fixed;fewer=round(100*(1-loops/(4*len(M))));print([round(a,1) for a in avg],len(M),right,fixed,loops,more,fewer)
assert (len(M),more,fewer)==(2400,60,18)
Y0,S,X0,W,G=868,94,66,94,28
bars=''.join(f'''<rect x="{X0+i*(W+G)}" y="{Y0-a*S:.0f}" width="{W}" height="{a*S:.0f}" rx="6" fill="#78caff"/><rect x="{X0+i*(W+G)}" y="{Y0-8}" width="{W}" height="8" fill="#78caff"/>
<text x="{X0+i*(W+G)+W/2}" y="{Y0-a*S-18:.0f}" class="b" font-size="46" letter-spacing="-1.5" text-anchor="middle" fill="#f6f9ff">{a:.1f}</text>
<text x="{X0+i*(W+G)+W/2}" y="{Y0+48}" class="r" font-size="36" text-anchor="middle" fill="#b6c8df">{i+1}</text>''' for i,a in enumerate(avg))
L=Y0-4*S
html=f'''<!doctype html><meta charset=utf-8><style>@font-face{{font-family:I;font-weight:700;src:url({F}/Inter_700Bold.ttf)}}@font-face{{font-family:I;font-weight:400;src:url({F}/Inter_400Regular.ttf)}}@font-face{{font-family:G;src:url({F}/SpaceGrotesk_700Bold.ttf)}}@font-face{{font-family:M;src:url({F}/DMMono_400Regular.ttf)}}
body{{margin:0}}.b{{font-family:I;font-weight:700}}.r{{font-family:I;font-weight:400}}.g{{font-family:G}}.m{{font-family:M}}</style>
<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350"><defs><linearGradient id="a" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#061322"/><stop offset=".5" stop-color="#030b15"/><stop offset="1" stop-color="#020811"/></linearGradient><radialGradient id="h" cx="922" cy="599" r="619" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#0b3471" stop-opacity=".17"/><stop offset="1" stop-color="#0b3471" stop-opacity="0"/></radialGradient></defs>
<rect width="1080" height="1350" fill="url(#a)"/><rect width="1080" height="1350" fill="url(#h)"/>
<text x="58" y="142" class="b" font-size="94" letter-spacing="-4.3" fill="#f6f9ff">Harder puzzle,</text><text x="58" y="240" class="b" font-size="94" letter-spacing="-4.3" fill="#78caff">more loops.</text>
<text x="62" y="312" class="r" font-size="42" letter-spacing="-1.2" fill="#b6c8df">One rule: loop until it’s 90% sure, then stop.</text>
{bars}
<line x1="62" x2="1016" y1="{L}" y2="{L}" stroke="#f6f9ff" stroke-width="3" stroke-dasharray="4 11" stroke-linecap="round"/><text x="62" y="{L-20}" class="r" font-size="34" letter-spacing="-.6" fill="#f6f9ff">Always 4 loops</text>
<text x="62" y="{Y0+104}" class="r" font-size="34" letter-spacing="-.6" fill="#b6c8df">Steps in the puzzle</text><text x="1016" y="{Y0+104}" class="r" font-size="34" letter-spacing="-.6" text-anchor="end" fill="#b6c8df">Bars = average loops used</text>
<line x1="64" x2="1016" y1="1008" y2="1008" stroke="#344659" stroke-width="1.5"/>
<text x="540" y="1062" class="r" font-size="38" letter-spacing="-.8" text-anchor="middle" fill="#b6c8df">Compared with always using 4 loops</text>
<text x="292" y="1140" class="g" font-size="60" letter-spacing="-2" text-anchor="middle" fill="#61edb4">{more} more solved</text><text x="788" y="1140" class="g" font-size="60" letter-spacing="-2" text-anchor="middle" fill="#61edb4">{fewer}% fewer loops</text>
<text x="540" y="1194" class="r" font-size="27" letter-spacing="-.5" text-anchor="middle" fill="#8fa4ba">Simulated from separate runs, max 5 loops. 2,400 puzzles, clues in order.</text>
<line x1="64" x2="1016" y1="1223" y2="1223" stroke="#344659" stroke-width="1.5"/>
<g fill="none" stroke="#7f9db7" stroke-width="3">LOGO</g><text x="120" y="1291" class="m" font-size="26" letter-spacing="1.2" fill="#9bafc5">INSIDE THE LOOP</text><text x="1016" y="1291" class="r" font-size="30" letter-spacing="-.5" text-anchor="end" fill="#a7b9cc">Thinking Machines 26B  ·  Frozen weights</text></svg>'''
html=html.replace('LOGO',''.join(f'<ellipse cx="{75+i*10.5}" cy="1281" rx="8.5" ry="12.5" transform="rotate(20 {75+i*10.5} 1281)"/>' for i in range(3)))
if __name__=='__main__':
    p=OUT.with_suffix('.html');p.write_text(html)
    with sync_playwright() as pw:
        b=pw.chromium.launch();g=b.new_page(viewport={'width':1080,'height':1350});g.goto(p.as_uri());g.evaluate('document.fonts.ready');g.wait_for_timeout(200);g.screenshot(path=str(OUT));b.close()
    p.unlink()
