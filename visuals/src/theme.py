"""Color themes. The drawing scripts use placeholder colors; paint() swaps in the theme set by THEME=blue or THEME=green."""
import os
from pathlib import Path
THEMES={'blue':dict(ac='#2F6BFF',rgb='47,107,255',hot='#FF2B3D',hrgb='255,43,61',lt='255,140,148',dim='#22336F',base='#2238A8',wait='#8F9CC4',fail='#FF2B3D',on='#FFFFFF'),
        'green':dict(ac='#19E07F',rgb='25,224,127',hot='#19E07F',hrgb='25,224,127',lt='150,255,205',dim='#0F4A30',base='#3D66F5',wait='#3D66F5',fail='#FF2B3D',on='#02140A')}
NAME=os.environ.get('THEME','blue')
OUT=Path(__file__).resolve().parent.parent/NAME; OUT.mkdir(exist_ok=True)
FONTS=Path(__file__).resolve().parent/'node_modules'
HOT='#FFC930'  # placeholder for the one accent that marks the point of each picture
def paint(s):
    t=THEMES[NAME]
    for a,b in {'#FFC930':t['hot'],'255,201,48':t['hrgb'],'#FFC931':t['ac'],'255,201,49':t['rgb'],'255,220,120':t['lt'],'255,230,150':t['rgb'],'255,240,200':t['rgb'],'#6B5A22':t['dim'],'#FF5D55':t['fail'],'#1B1400':t['on'],
        '#070B16':'#04060D','#172036':'#121C44','#19233D':'#121C44','#141C30':'#101A40','#0D1424':'#090F26','#0E1527':'#0A1026','#7F93B4':t['base'],'#B9C6DC':t['wait'],
        '#8D9BB4':'#8F9CC4','#2A3654':'#22336F','#33456F':'#1E3078','#3D5284':'#24367F','#223052':'#141F4A'}.items(): s=s.replace(a,b)
    return s
