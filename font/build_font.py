# Gradi varijabilni font "Zapuse" iz istih slova od crtica kao animacija na početnoj.
#
# Svako slovo je mreža 5 x 7 crtica; znak u mreži kaže kamo je crtica okrenuta:
#   |  okomito   -  vodoravno   /  \  kose   (  )  strme kose (kao u slovu V)
#
# Osi:
#   wght  100–900  debljina crtica, od vlasi do punih crtica (zadano 400)
#   WIND    0–100  vjetar: svaka crtica se zakrene za burom i malo odnese,
#                  svaka malo drukčije, pa se pri jakom vjetru slova raspadnu u polje crtica
# Dodatno: ss01 pretvara E u glagoljično E (Ⰵ, U+2C05 je u fontu i sam za sebe).
#
# Pokretanje:  pip install fonttools brotli  pa  python3 font/build_font.py
import math, os
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor
from fontTools.varLib import build as build_vf
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

HERE = os.path.dirname(os.path.abspath(__file__))
CELL, LEN = 100, 96                       # jedna crtica = jedno polje od 100 jedinica

# ---- slova: prvih 19 su ista kao u animaciji, ostala su nacrtana po istom pravilu
ABC = {
'A':[' /-\\ ','/   \\','|   |','|---|','|   |','|   |','|   |'],
'B':['|---\\','|   |','|   /','|---\\','|   |','|   |','|---/'],
'C':['/----','|    ','|    ','|    ','|    ','|    ','\\----'],
'D':['|--\\ ','|   \\','|   |','|   |','|   |','|   /','|--/ '],
'E':['|----','|    ','|    ','|--- ','|    ','|    ','|----'],
'F':['|----','|    ','|    ','|--- ','|    ','|    ','|    '],
'G':['/----','|    ','|    ','|  --','|   |','|   |','\\---/'],
'H':['|   |','|   |','|   |','|---|','|   |','|   |','|   |'],
'I':[' | ',' | ',' | ',' | ',' | ',' | ',' | '],
'J':['    |','    |','    |','    |','    |','|   |','\\---/'],
'K':['|   /','|  / ','| /  ','|-   ','| \\  ','|  \\ ','|   \\'],
'L':['|    ','|    ','|    ','|    ','|    ','|    ','|----'],
'M':['|   |','|\\ /|','| | |','| | |','|   |','|   |','|   |'],
'N':['|   |','|\\  |','| \\ |','|  \\|','|   |','|   |','|   |'],
'O':['/---\\','|   |','|   |','|   |','|   |','|   |','\\---/'],
'P':['|---\\','|   |','|   |','|---/','|    ','|    ','|    '],
'Q':['/---\\','|   |','|   |','|   |','|   |','|  \\|','\\---\\'],
'R':['|---\\','|   |','|   |','|---/','| \\  ','|  \\ ','|   \\'],
'S':['/----','|    ','|    ','\\---\\','    |','    |','----/'],
'T':['-----','  |  ','  |  ','  |  ','  |  ','  |  ','  |  '],
'U':['|   |','|   |','|   |','|   |','|   |','|   |','\\---/'],
'V':['(   )','(   )','(   )',' ( ) ',' ( ) ',' ( ) ',' \\ / '],
'W':['|   |','|   |','|   |','| | |','| | |','|/ \\|','|   |'],
'X':['\\   /','\\   /',' \\ / ','  |  ',' / \\ ','/   \\','/   \\'],
'Y':['\\   /','\\   /',' \\ / ','  |  ','  |  ','  |  ','  |  '],
'Z':['-----','    /','   / ','  /  ',' /   ','/    ','-----'],
'Đ':['|--\\ ','|   \\','|   |','|-  |','|   |','|   /','|--/ '],
'Ⰵ':['/---\\','|   |','    |',' ---|','    |','|   |','\\---/'],
'0':['/---\\','|   |','|  /|','| / |','|/  |','|   |','\\---/'],
'1':['  /| ',' / | ','   | ','   | ','   | ','   | ','  -|-'],
'2':['/---\\','    |','    |','   / ','  /  ',' /   ','-----'],
'3':['----\\','    |','    |',' ---|','    |','    |','----/'],
'4':['|   |','|   |','|   |','\\---|','    |','    |','    |'],
'5':['-----','|    ','|    ','\\---\\','    |','    |','----/'],
'6':['/----','|    ','|    ','|---\\','|   |','|   |','\\---/'],
'7':['-----','    /','    |','   / ','  |  ','  |  ','  |  '],
'8':['/---\\','|   |','|   |',')---(','|   |','|   |','\\---/'],
'9':['/---\\','|   |','|   |','\\---|','    |','    |','----/'],
'.':[' ',' ',' ',' ',' ',' ','|'],
',':['  ','  ','  ','  ','  ',' |','/ '],
'!':['|','|','|','|','|',' ','|'],
'?':['/---\\','    |','    |','  --/','  |  ','     ','  |  '],
':':[' ','|',' ',' ',' ','|',' '],
';':['  ',' |','  ','  ','  ',' |','/ '],
"'":['|',' ',' ',' ',' ',' ',' '],
'"':['| |','   ','   ','   ','   ','   ','   '],
'(':[' /','| ','| ','| ','| ','| ',' \\'],
')':['\\ ',' |',' |',' |',' |',' |','/ '],
'/':['    /','   / ','   / ','  /  ',' /   ',' /   ','/    '],
'-':['   ','   ','   ','---','   ','   ','   '],
'+':['     ','     ','  |  ',' -|- ','  |  ','     ','     '],
'=':['    ','    ','----','    ','----','    ','    '],
' ':['   ','   ','   ','   ','   ','   ','   '],
}
# dijakritici: kvačica i akcent nad slovom (dva retka iznad)
CARON, ACUTE = ' \\ / ', '   / '
ACCENTED = {'Š':('S',CARON), 'Č':('C',CARON), 'Ž':('Z',CARON), 'Ć':('C',ACUTE)}
for ch,(base,mark) in ACCENTED.items(): ABC[ch] = (ABC[base], mark)

# smjer crtice u fontu (os y gore; u animaciji ide dolje, pa su kutovi suprotni)
TURN = {'|':90, '-':0, '/':45, '\\':-45, '(':-73.3, ')':73.3}

def strokes(ch):
    """[(stupac, redak, kut)] za znak; redak 0 je vrh slova, -2 je dijakritik."""
    g = ABC[ch]; mark = None
    if isinstance(g, tuple): g, mark = g
    out = [(x, y, TURN[c]) for y, row in enumerate(g) for x, c in enumerate(row) if c != ' ']
    if mark: out += [(x, -2, TURN[c]) for x, c in enumerate(mark) if c != ' ']
    return out, len(g[0])

def rnd(*k):                               # stalan "slučajan" broj za svaku crticu
    h = 2166136261
    for v in k:
        for b in str(v).encode(): h = ((h ^ b) * 16777619) & 0xffffffff
    return h / 0xffffffff

def dash(pen, cx, cy, ang, length, thick):
    a = math.radians(ang); c, s = math.cos(a), math.sin(a)
    hl, ht = length/2, thick/2
    pts = [(-hl,-ht), (-hl,ht), (hl,ht), (hl,-ht)]   # u smjeru kazaljke (TrueType)
    P = [(round(cx+c*px-s*py), round(cy+s*px+c*py)) for px, py in pts]
    pen.moveTo(P[0])
    for p in P[1:]: pen.lineTo(p)
    pen.closePath()

def glyph(ch, thick, wind):
    pen = TTGlyphPen(None); pts, w = strokes(ch)
    for i, (x, y, ang) in enumerate(pts):
        cx, cy = x*CELL + CELL/2 + CELL/2, (6-y)*CELL + CELL/2   # pola polja lijevog razmaka
        if wind:
            # bura puše s desna malo prema dolje; svaka crtica se okrene prema njoj, ali svaka malo drukčije
            r1, r2, r3 = rnd(ch, i, 'a'), rnd(ch, i, 'b'), rnd(ch, i, 'c')
            target = 18 + (r1 - .5) * 70
            d = (target - ang + 90) % 180 - 90                      # najkraći okret (crtica nema smjera)
            ang += d * wind
            push = wind * (25 + 45 * r2)                              # i odnese je malo niz vjetar
            cx -= push * .95; cy -= push * .3 + wind * (r3 - .5) * 30
        dash(pen, cx, cy, ang, LEN, thick)
    return pen.glyph(), (w + 1) * CELL

NAMES = {ch: n for ch, n in [(c, c) for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ']}
NAMES.update({'0':'zero','1':'one','2':'two','3':'three','4':'four','5':'five','6':'six','7':'seven','8':'eight','9':'nine',
  '.':'period',',':'comma','!':'exclam','?':'question',':':'colon',';':'semicolon',"'":'quotesingle','"':'quotedbl',
  '(':'parenleft',')':'parenright','/':'slash','-':'hyphen','+':'plus','=':'equal',' ':'space',
  'Š':'Scaron','Č':'Ccaron','Ž':'Zcaron','Ć':'Cacute','Đ':'Dcroat','Ⰵ':'uni2C05'})
ORDER = ['.notdef'] + list(NAMES.values()) + ['E.ss01']

def master(thick, wind):
    fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(ORDER)
    cmap = {ord(ch): n for ch, n in NAMES.items()}
    for ch, n in NAMES.items():                       # mala slova su ista kao velika
        lo = ch.lower()
        if lo != ch and len(lo) == 1: cmap[ord(lo)] = n
    cmap[0x0111] = 'Dcroat'
    fb.setupCharacterMap(cmap)
    glyphs, metrics = {}, {}
    nd = TTGlyphPen(None)
    for r in [(50,0,550,700), (100,100,500,600)]:
        x0,y0,x1,y1 = r; nd.moveTo((x0,y0)); nd.lineTo((x0,y1)); nd.lineTo((x1,y1)); nd.lineTo((x1,y0)); nd.closePath()
    glyphs['.notdef'] = nd.glyph(); metrics['.notdef'] = (600, 50)
    for ch, n in list(NAMES.items()) + [('Ⰵ', 'E.ss01')]:
        g, adv = glyph(ch, thick, wind); glyphs[n] = g; metrics[n] = (adv, 0)
    fb.setupGlyf(glyphs)
    glyf = fb.font['glyf']
    lsb = {}
    for n in metrics:
        g = glyf[n]; g.recalcBounds(glyf); lsb[n] = getattr(g, 'xMin', 0)
    fb.setupHorizontalMetrics({n: (adv, lsb[n]) for n, (adv, _) in metrics.items()})
    fb.setupHorizontalHeader(ascent=950, descent=-250)
    fb.setupNameTable({'familyName': 'Zapuse', 'styleName': 'Regular', 'uniqueFontIdentifier': 'Zapuse-Variable',
                       'fullName': 'Zapuse', 'psName': 'Zapuse-Regular', 'version': 'Version 1.000',
                       'designer': 'Volim kad zapuše', 'description': 'Slova složena od crtica koje okreće bura.'})
    fb.setupOS2(sTypoAscender=950, sTypoDescender=-250, sTypoLineGap=100, usWinAscent=1000, usWinDescent=300,
                sCapHeight=700, sxHeight=700, achVendID='NONE')
    fb.setupPost(); fb.setupMaxp()
    addOpenTypeFeaturesFromString(fb.font, 'languagesystem DFLT dflt; languagesystem latn dflt;\n'
        'feature ss01 { featureNames { name "Glagoljično E"; }; sub E by E.ss01; } ss01;\n'
        'feature salt { sub E by E.ss01; } salt;\n')
    return fb.font

THICK = {100: 12, 400: 34, 900: 72}
WIND = [0, 50, 100]
doc = DesignSpaceDocument()
for tag, name, lo, df, hi in [('wght', 'Weight', 100, 400, 900), ('WIND', 'Vjetar', 0, 0, 100)]:
    a = AxisDescriptor(); a.tag, a.name, a.minimum, a.default, a.maximum = tag, name, lo, df, hi
    a.labelNames = {'en': name}; doc.addAxis(a)
for wg, t in THICK.items():
    for wd in WIND:
        s = SourceDescriptor(); s.font = master(t, wd / 100); s.location = {'Weight': wg, 'Vjetar': wd}
        s.name = f'w{wg}-v{wd}'; doc.addSource(s)
vf, _, _ = build_vf(doc)
# imenovane točke: nekoliko gotovih kombinacija
from fontTools.otlLib.builder import buildStatTable
buildStatTable(vf, [
    {'tag': 'wght', 'name': 'Weight', 'values': [{'value': 100, 'name': 'Vlas'}, {'value': 400, 'name': 'Regular', 'flags': 2}, {'value': 900, 'name': 'Puna'}]},
    {'tag': 'WIND', 'name': 'Vjetar', 'values': [{'value': 0, 'name': 'Zatisje', 'flags': 2}, {'value': 50, 'name': 'Reful'}, {'value': 100, 'name': 'Bura'}]},
])
out = os.path.join(HERE, 'Zapuse-Variable')
vf.save(out + '.ttf'); vf.flavor = 'woff2'; vf.save(out + '.woff2')
print('gotovo:', out + '.ttf', out + '.woff2', len(ORDER), 'znakova')
