#!/usr/bin/env python3
"""Rebuild brendan-tm.com (Readymag) as static HTML from the exported widget data."""
import json, os, re, html, hashlib, shutil, subprocess
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', '/home/claude/btmcgoldrick-svg.github.io')        # where the published site is written
A = os.path.join(OUT, 'assets')
DESK_W, PHONE_W = 1024, 320
SITE = 'Brendan T. McGoldrick'
DESC = ('Brendan T. McGoldrick works across design, photography, research, and publishing, '
        'with projects shaped by fieldwork, archives, and visual inquiry.')

W = json.load(open(f'{SRC}/widgets.json'))
SD = json.load(open(f'{SRC}/serverdata.json'))
MAG = SD['mags']['mag']
PAGES = MAG['pages']
PAGE_BY_ID = {p['_id']: p for p in PAGES}


def _w(uri, tail):
    return next(w for w in W[uri]['widgets'] if w['_id'].endswith(tail))


# The Serf: magazine cover first, the old first image second-to-last
_ss = _w('work-the-serf', 'b807fc'); _p = _ss['pictures']
_ss['pictures'] = _p[1:7] + [_p[0]] + _p[7:]
# GST carousel (Stella Martis): the faculty-bios page moves from last to 7th
_ss = _w('work-stella-martis', 'b2ac1e'); _p = _ss['pictures']
_ss['pictures'] = _p[:6] + [_p[-1]] + _p[6:-1]
# Misc. & Independent Projects: text a comfortable distance from its images, like the sections above
_w('work-stella-martis', 'e8f2d5')['x'] = 547


# Blog 9.2025, phone column: the tea set image loses its transparent top, so it follows the 9.27 text closely
_tea = _w('blog.9.2025', '4f340e'); _txt = _w('blog.9.2025', 'f6f8c0')
_tea['_fpos'] = {'y': _txt['y'] + _txt['h'] + 10, 'cropX': 0, 'cropY': 1780, 'cropW': 3024, 'cropH': 1790,
                 'h': _tea['w'] * 1790 / 3024}


# Blog 12.2025, phone column: the two portraits stack directly under the card, to the left of the poem
_big = _w('blog.12.2025', '610e79'); _top = _big['y'] + _big['h'] + 14
_w('blog.12.2025', '1f3ccd')['_fpos'] = {'y': _top}
_w('blog.12.2025', '8da36d')['_fbreak'] = True     # the 12.3 entry always starts a new row
for _k, (_id, _y) in enumerate((('a87ae0', 4), ('132ebc', 4 + 104 + 10))):
    _p = _w('blog.12.2025', _id)     # scaled so the pair is no taller than the poem
    _p['_fpos'] = {'x': _big['x'], 'y': _top + _y, 'h': 104, 'w': _p['w'] * 104 / _p['h']}


# Stella Martis: each entry's two small images sit side by side directly under its carousel/video
def _shift_from(uri, y0, dy, keep=()):
    for w in W[uri]['widgets']:
        if w.get('y', 0) >= y0 and w['type'] != 'background' and w['_id'][-6:] not in keep:
            w['y'] += dy
    if W[uri]['page'].get('height'):
        W[uri]['page']['height'] += dy


def _pair(uri, a, b, x0, y0, width, gap=12):
    A, B = _w(uri, a), _w(uri, b)
    ra, rb = A['w'] / A['h'], B['w'] / B['h']
    h = (width - gap) / (ra + rb)
    A.update(x=x0, y=y0, w=ra * h, h=h)
    B.update(x=x0 + ra * h + gap, y=y0, w=rb * h, h=h)
    return y0 + h


def _text_to(uri, tail, x, y, width):
    t = _w(uri, tail)
    t['h'] = round(t['h'] * t['w'] / width * 1.08)    # same words, rewrapped to the new width
    t.update(x=x, y=y, w=width)
    return y + t['h']


_S = 'work-stella-martis'


def _visible(ss):
    # the first slide's footprint inside the carousel box (slides are letterboxed, not cropped)
    p = ss['pictures'][0]
    vw = min(ss['w'], ss.get('images_h', ss['h']) * p['width'] / p['height'])
    return ss['x'] + (ss['w'] - vw) / 2, vw

SECTION_GAP = 56          # last item of an entry → next entry's heading
PAIR_GAP = 14             # media → image pair → text
TEXT_W = 600
# Lucky Stone Living: pair under the carousel, text stays to its right
_ss = _w(_S, 'b8ce9c')
_next = _w(_S, 'e0476d')['y']                 # Velin Vivant heading
_vx, _vw = _visible(_ss)
_bottom = _ss['y'] + _ss['h'] + PAIR_GAP + (_vw - 12) / (150 / 137 + 165 / 199)
_shift_from(_S, _next - 30, round(_bottom + SECTION_GAP - _next))
_pair(_S, '7e0e8a', '21704d', _vx, _ss['y'] + _ss['h'] + PAIR_GAP, _vw)
_t = _w(_S, 'da3cb7')
_t['h'] = round(_t['h'] * _t['w'] / 500 * 1.08); _t.update(x=_ss['x'] + _ss['w'] + 40, w=500)
_t['y'] = _ss['y'] + _ss['h'] - 30 - _t['h']        # bottom level with the carousel image
_t['_fpos'] = {'y': _w(_S, '21704d')['y'] + _w(_S, '21704d')['h'] + 10}   # phone column: after the image pair
# Velin Vivant: pair under the video, text below
_v = _w(_S, '74c8df')
_y = _pair(_S, 'fc0b2a', 'deb988', _v['x'], _v['y'] + _v['h'] + PAIR_GAP, _v['w'])
_end = _text_to(_S, 'f0080f', _v['x'], _y + PAIR_GAP + 6, TEXT_W)
_next = _w(_S, '510a7e')['y']                 # Global Studies heading
_shift_from(_S, _next - 30, round(_end + SECTION_GAP - _next), ('fc0b2a', 'deb988', 'f0080f'))
# Global Studies: pair under the carousel, text below
_ss = _w(_S, 'b2ac1e')
_vx, _vw = _visible(_ss)
_y = _pair(_S, '73f058', 'e11938', _vx, _ss['y'] + _ss['h'] + PAIR_GAP, _vw)
_end = _text_to(_S, '6b2c8c', _vx, _y + PAIR_GAP + 6, TEXT_W)
_next = _w(_S, '5e960a')['y']                 # Misc. heading
_shift_from(_S, _next - 30, round(_end + SECTION_GAP - _next), ('73f058', 'e11938', '6b2c8c'))
# R.O.C.K.: carousel arrows like the other carousels; text bottom lines up with the first photo
_rock = _w('work-rock', '4e7847'); _serf = _w('work-the-serf', 'b807fc')
for _k in ('left_icon_noun', 'right_icon_noun'):
    _rock['theme_data'][_k] = _serf['theme_data'][_k]
_rock['theme_data']['controls_color'] = _serf['theme_data'].get('controls_color', _rock['theme_data'].get('controls_color'))
_txt = _w('work-rock', '8108d7284')
_first_bottom = _rock['y'] + (_rock['images_h'] + _rock['w'] * 768 / 1024) / 2
_txt['y'] = round(_first_bottom - _txt['h'] - 8, 1)   # rendered text runs ~8 units taller than its stored box
TEXT_STYLES = {s['name']: s['cssProperties'] for s in MAG['textStyles']['project']}

# Fixes for clear errors on the old site
URL_FIX = {'https://www.https://www.are.na/brendan-m': 'https://www.are.na/brendan-m/channels',
           'https://www.https://www.are.na/brendan-m/channels': 'https://www.are.na/brendan-m/channels'}


def esc(s):
    return html.escape(s or '', quote=True)


def page_href(uri):
    return '/' if uri == 'home' else f'/{uri}/'


def color(c, extra_opacity=1.0):
    """Readymag colours: RRGGBB + optional 2 hex digits holding opacity in percent."""
    if c is None:
        return None
    c = str(c).lstrip('#')
    if len(c) == 3:
        c = ''.join(ch * 2 for ch in c)
    r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    a = (int(c[6:8], 16) / 100) if len(c) >= 8 else 1.0
    a = round(min(1, a) * extra_opacity, 3)
    return f'rgb({r},{g},{b})' if a >= 1 else f'rgba({r},{g},{b},{a})'


def font_stack(f):
    if not f:
        return None
    m = {'scrp': "'p22-folk-art-stitch','Courier Prime',monospace", 'Space Mono': "'Space Mono',monospace",
         'Syne Mono': "'Syne Mono',monospace", 'Arial': 'Arial,Helvetica,sans-serif'}
    return m.get(f, f"'{f}',sans-serif")


def link_href(target):
    """clickLink on buttons/pictures: page id, mailto or URL."""
    if not target:
        return None
    target = URL_FIX.get(target, target)
    if target in PAGE_BY_ID:
        return page_href(PAGE_BY_ID[target]['uri'])
    if re.match(r'^[0-9a-f]{24}$', target):
        return None
    if '@' in target and not target.startswith(('mailto:', 'http')):
        return 'mailto:' + target
    return target


# ---------------------------------------------------------------- images
os.makedirs(f'{A}/img', exist_ok=True)
_img_cache = {}


def src_file(url):
    return f'{SRC}/img/' + url.split('/')[-1].split('?')[0]


WIDTHS = [320, 640, 960, 1280, 1920]


class Img:
    def __init__(self, variants, w, h):
        self.variants = variants  # [(width, path)] ascending
        self.w, self.h = w, h     # pixel size of the largest variant

    def pick(self, css_w):
        """Fallback src: smallest variant covering css_w at 2x."""
        for vw, p in self.variants:
            if vw >= css_w * 2:
                return p
        return self.variants[-1][1]

    def srcset(self):
        return ', '.join(f'{p} {vw}w' for vw, p in self.variants)

    def tag(self, desk_w, flow_sizes='100vw', extra=''):
        """<img> whose browser-chosen size fits the layout it is shown in."""
        sizes = f'(max-width:999px) {flow_sizes}, {round(desk_w * 1.25)}px'
        return (f'<img src="{self.pick(desk_w)}" srcset="{self.srcset()}" sizes="{sizes}" '
                f'width="{self.w}" height="{self.h}" alt="" loading="lazy" decoding="async"{extra}>')


def make_image(url, crop=None, orig_w=None, extra_widths=()):
    """Crop (in Readymag's original-size coordinates) and save several widths for srcset."""
    fn = src_file(url)
    key = (fn, tuple(crop) if crop else None, tuple(extra_widths))
    if key in _img_cache:
        return _img_cache[key]
    im = Image.open(fn)
    im.load()
    aw, ah = im.size
    if crop:
        f = aw / orig_w if orig_w else 1
        cx, cy, cw, ch = [v * f for v in crop]
        im = im.crop((round(cx), round(cy), round(min(aw, cx + cw)), round(min(ah, cy + ch))))
    has_alpha = im.mode in ('RGBA', 'LA', 'P') and (im.mode != 'P' or 'transparency' in im.info)
    im = im.convert('RGBA' if has_alpha else 'RGB')
    widths = [w for w in list(WIDTHS) + list(extra_widths) if w < im.width] + [min(im.width, max(list(WIDTHS) + list(extra_widths)))]
    h = hashlib.sha1(repr(key).encode()).hexdigest()[:8]
    base = os.path.basename(fn).split('.')[0].replace('image-', '')[:8]
    variants = []
    for vw in sorted(set(widths)):
        v = im if vw == im.width else im.resize((vw, max(1, round(im.height * vw / im.width))), Image.LANCZOS)
        if has_alpha:
            name = f'{base}-{h}-{vw}.webp'
            v.save(f'{A}/img/{name}', 'WEBP', quality=86, method=4)
        else:
            name = f'{base}-{h}-{vw}.jpg'
            v.save(f'{A}/img/{name}', 'JPEG', quality=82, optimize=False, progressive=True)
        variants.append((vw, f'/assets/img/{name}'))
    top = variants[-1][0]
    _img_cache[key] = Img(variants, top, round(im.height * top / im.width))
    return _img_cache[key]


# ---------------------------------------------------------------- text
def text_style_css(name):
    p = TEXT_STYLES.get(name)
    if not p:
        return ''
    css = []
    if p.get('fontFamily'): css.append(f"font-family:{font_stack(p['fontFamily'])}")
    if p.get('fontSize'): css.append(f"font-size:{p['fontSize']}px")
    if p.get('lineHeight'): css.append(f"line-height:{p['lineHeight']}px")
    if p.get('color'): css.append(f"color:{color(p['color'])}")
    if p.get('fontWeight'): css.append(f"font-weight:{p['fontWeight']}")
    if p.get('fontStyle'): css.append(f"font-style:{p['fontStyle']}")
    if p.get('letterSpacing'): css.append(f"letter-spacing:{p['letterSpacing']}px")
    if p.get('textAlign'): css.append(f"text-align:{p['textAlign']}")
    for k in ('paddingTop', 'paddingRight', 'paddingBottom', 'paddingLeft'):
        if p.get(k):
            css.append(f"{re.sub('([A-Z])', lambda m: '-' + m.group(1).lower(), k)}:{p[k]}px")
    return ';'.join(css)


def inline_css(key, val):
    if key == 'FONT_SIZE': return f'font-size:{val}px'
    if key == 'COLOR': return f'color:{color(val)}'
    if key == 'FONT_FAMILY': return f'font-family:{font_stack(val)}'
    if key == 'FONT_WEIGHT': return f'font-weight:{val}'
    if key == 'FONT_STYLE': return f'font-style:{val}'
    if key == 'TRANSFORM': return f'text-transform:{val}'
    if key == 'LETTER_SPACING': return f'letter-spacing:{val}px'
    return ''


def entity_href(data):
    t = data.get('type')
    if t == 'Page':
        return page_href(data.get('pageUri') or PAGE_BY_ID.get(data.get('pageId'), {}).get('uri', 'home'))
    if t == 'Email':
        return 'mailto:' + data['url']
    u = URL_FIX.get(data.get('url', ''), data.get('url', ''))
    if u and not re.match(r'^[a-z]+:', u):
        u = 'https://' + u
    return u


def render_text(w):
    styles = {s['key']: s for s in w.get('styles') or []}
    metas = {m['key']: m['data'] for m in w.get('blocksMeta') or []}
    ents = w.get('entityMap') or {}
    out = []
    for b in w.get('blocks') or []:
        txt = b.get('text', '')
        st = styles.get(b['key'], {})
        meta = metas.get(b['key'], {})
        pcss = []
        if meta.get('lineHeight'): pcss.append(f"line-height:{meta['lineHeight']}px")
        if meta.get('align'): pcss.append('text-align:' + meta['align'].replace('align-', ''))
        for side, v in (meta.get('paddings') or {}).items():
            if v: pcss.append(f'padding-{side}:{v}px')
        cls = meta.get('textStyle') or ''
        # per-character inline styles
        n = len(txt)
        char_css = [[] for _ in range(n)]
        ist = st.get('inlineStyles') or {}
        keys, vals = ist.get('keys', []), ist.get('values', [])
        for r in ist.get('styles', []):
            decl = []
            for pair in r['styles']:
                a, bb = pair.split(';')
                c = inline_css(keys[int(a)], vals[int(bb)])
                if c: decl.append(c)
            for i in range(r['offset'], min(n, r['offset'] + r['length'])):
                char_css[i] += decl
        # styles shared by the whole paragraph go on the <p>, so line boxes use the real font size
        if n:
            common = [d for d in char_css[0] if all(d in cc for cc in char_css)]
            if common:
                pcss = common + pcss
                char_css = [[d for d in cc if d not in common] for cc in char_css]
        char_ent = [None] * n
        for er in b.get('entityRanges') or []:
            for i in range(er['offset'], min(n, er['offset'] + er['length'])):
                char_ent[i] = str(er['key'])
        # group runs
        parts, i = [], 0
        while i < n:
            j = i
            while j < n and char_css[j] == char_css[i] and char_ent[j] == char_ent[i]:
                j += 1
            seg = esc(txt[i:j])
            if char_css[i]:
                seg = f'<span style="{";".join(char_css[i])}">{seg}</span>'
            e = ents.get(char_ent[i]) if char_ent[i] is not None else None
            if e and e.get('type') == 'LINK':
                href = entity_href(e['data'])
                tgt = ' target="_blank" rel="noopener"' if e['data'].get('target') == '_blank' else ''
                seg = f'<a class="lnk" href="{esc(href)}"{tgt}>{seg}</a>'
            parts.append(seg)
            i = j
        inner = ''.join(parts) or '<br>'
        out.append(f'<p class="{cls}" style="{";".join(pcss)}">{inner}</p>')
    return ''.join(out)


# ---------------------------------------------------------------- widgets
def merged(w, phone):
    if not phone:
        return w
    ph = w.get('viewport_phone_portrait') or {}
    m = dict(w)
    m.update(ph)
    return m


def anim_attr(w):
    an = w.get('animation')
    if not an:
        return ''
    data = []
    for a in an:
        data.append({'type': a['type'], 'trigger': a.get('trigger') or [], 'steps': a['steps']})
    return f" data-anim='{esc(json.dumps(data))}'"


def box_style(w, extra=''):
    if '_flow' in w:
        return w['_flow'] + (';' + extra if extra else '')
    if '_geo' in w:
        s = w['_geo'] + f";z-index:{w.get('z', 1)}"
        if w.get('angle'):
            s += f";transform:rotate({w['angle']}deg)"
        return s + (';' + extra if extra else '')
    s = f"left:{w['x']}px;top:{w['y']}px;width:{w['w']}px;height:{w['h']}px;z-index:{w.get('z', 1)}"
    if w.get('angle'):
        s += f";transform:rotate({w['angle']}deg)"
    return s + (';' + extra if extra else '')


class Ctx:
    def __init__(self, uri, phone):
        self.uri, self.phone = uri, phone
        self.css = []
        self.n = 0

    def uid(self):
        self.n += 1
        return f"{'m' if self.phone else 'd'}{self.n}"


def r_button(w, c):
    i = c.uid()
    href = link_href(w.get('clickLink'))
    tgt = ' target="_blank" rel="noopener"' if w.get('clickTarget') == '_blank' else ''
    bg = color(w.get('background-color', 'ffffff'), (w.get('background-color-opacity', 0)) / 100)
    fg = color(w.get('color', '000000'), w.get('color-opacity', 100) / 100)
    if w.get('_current') and w.get('hover-color'):
        fg = color(w['hover-color'], w.get('hover-color-opacity', 100) / 100)
    bc = color(w.get('border-color', '000000'), w.get('border-color-opacity', 100) / 100)
    css = (f"#{i}{{background:{bg};color:{fg};border:{w.get('border-width', 0)}px solid {bc};"
           f"border-radius:{w.get('border-radius', 0)}px;letter-spacing:{w.get('letter-spacing', 0)}px;"
           f"font-family:{font_stack(w.get('font-family') or 'Arial')};"
           f"font-size:{w.get('font-size', 18)}px;font-weight:{w.get('font-weight', 400)};"
           f"font-style:{w.get('font-style', 'normal')};"
           f"line-height:{w['h']}px}}")
    hc = w.get('hover-color')
    if hc:
        css += (f"#{i}:hover{{color:{color(hc, w.get('hover-color-opacity', 100) / 100)};"
                f"background:{color(w.get('hover-background-color', 'ffffff'), w.get('hover-background-color-opacity', 0) / 100)};"
                f"border-width:{w.get('hover-border-width', w.get('border-width', 0))}px}}")
    if w.get('transition'):
        css += f"#{i}{{transition:all {w.get('transitionTime', 0.2)}s}}"
    c.css.append(css)
    tag = 'a' if href else 'div'
    hattr = f' href="{esc(href)}"{tgt}' if href else ' role="button" tabindex="0"'
    if w.get('_current'):
        hattr += ' aria-current="page"'
    return (f'<{tag} id="{i}" class="w w-btn" data-wid="{w["_id"]}"{hattr}{anim_attr(w)} '
            f'style="{box_style(w)}"><span>{esc(w.get("text", ""))}</span></{tag}>')


def r_picture(w, c):
    if 'picture' not in w:
        return ''
    pic = w['picture']
    crop = [w.get('cropX', 0), w.get('cropY', 0), w.get('cropW'), w.get('cropH')] if w.get('cropW') else None
    im = make_image(pic['url'], crop, w.get('originalW'))
    extra = ''
    if w.get('isShadowEnabled') and w.get('shadow'):
        sh = w['shadow']
        extra = f"filter:drop-shadow({sh.get('x', 0)}px {sh.get('y', 0)}px {sh.get('blur', 0)}px {color(sh.get('color', '00000032'))})"
    img = im.tag(w['w'], w.get('_sizes') or f"{round(w['w'] / (3.2 if c.phone else 10.24))}vw")
    href = link_href(w.get('clickLink'))
    if href:
        tgt = ' target="_blank" rel="noopener"' if w.get('clickTarget') == '_blank' else ''
        img = f'<a href="{esc(href)}"{tgt}>{img}</a>'
    return f'<div class="w w-pic" data-wid="{w["_id"]}"{anim_attr(w)} style="{box_style(w, extra)}">{img}</div>'


def r_shape(w, c):
    bg = color(w.get('bg_color', 'ffffff'), w.get('bg_opacity', 1))
    br = w.get('borders', 0)
    bc = color(w.get('color', '000000'), w.get('opacity', 1))
    rad = '50%' if w.get('tp') == 'ellipse' else f"{w.get('radius', 0)}px"
    extra = f"background:{bg};border:{br}px solid {bc};border-radius:{rad}"
    return f'<div class="w w-shape" data-wid="{w["_id"]}"{anim_attr(w)} style="{box_style(w, extra)}"></div>'


def r_text(w, c):
    return (f'<div class="w w-text" data-wid="{w["_id"]}"{anim_attr(w)} '
            f'style="{box_style(w)};height:auto;min-height:{w["h"]}px">{render_text(w)}</div>')


def r_video(w, c):
    mp4 = f"/assets/media/{w['_id']}.mp4"
    poster = f"/assets/media/{w['_id']}.jpg"
    loop = ' loop' if w.get('loop') else ''
    return (f'<div class="w w-video" data-wid="{w["_id"]}" style="{box_style(w)}">'
            f'<video src="{mp4}" poster="{poster}" autoplay muted playsinline{loop} preload="metadata"></video></div>')


def r_slideshow(w, c):
    td = w.get('theme_data') or {}
    ih = w.get('images_h', w['h'])
    slides = []
    for p in w.get('pictures') or []:
        im = make_image(p['url'])
        slides.append(f'<div class="ss-slide">{im.tag(w["w"], w.get("_sizes") or "100vw")}</div>')
    larr = (td.get('left_icon_noun') or {}).get('b64url', '')
    rarr = (td.get('right_icon_noun') or {}).get('b64url', '')
    ccol = color(td.get('controls_color', '4f646f'), td.get('controls_opacity', 1))
    dots = ''.join(f'<button type="button" aria-label="Show image {k + 1}"></button>' for k in range(len(slides)))
    fit = 'cover' if td.get('fill') else 'contain'
    trans = td.get('slider_transition', 0.5)
    return (f'<div class="w w-ss" data-wid="{w["_id"]}" style="{box_style(w)};--ss-c:{ccol};--ss-t:{trans}s">'
            f'<div class="ss-view" style="{('aspect-ratio:' + str(w['w']) + '/' + str(ih)) if '_flow' in w else ('height:' + str(ih) + 'px')}"><div class="ss-track">{"".join(slides)}</div>'
            f'<button type="button" class="ss-prev" aria-label="Previous image" style="background-image:url({larr})"></button>'
            f'<button type="button" class="ss-next" aria-label="Next image" style="background-image:url({rarr})"></button></div>'
            f'<div class="ss-dots">{dots}</div></div>').replace('class="ss-slide"', f'class="ss-slide fit-{fit}"')


def r_shots(w, c):
    n = w.get('numberOfImages', 12)
    frames = [f'/assets/shots/{k:02d}.webp' for k in range(1, n + 1)]
    return (f'<div class="w w-shots" data-wid="{w["_id"]}" data-frames=\'{json.dumps(frames)}\' '
            f'data-speed="{w.get("scrollSpeed", 0.15)}" style="{box_style(w)}">'
            f'<img src="{frames[0]}" alt=""></div>')


def r_code(w, c):
    code = CODE_PATCH(w.get('code') or '')
    if w.get('use_iframe'):
        doc = ('<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;height:100%;'
               'overflow:hidden;background:transparent}</style></head><body>' + code + '</body></html>')
        return (f'<div class="w w-code" data-wid="{w["_id"]}" style="{box_style(w)}">'
                f'<iframe srcdoc="{esc(doc)}" title="Brendan wordmark" loading="lazy" '
                f'sandbox="allow-scripts allow-same-origin"></iframe></div>')
    return f'<div class="w w-code rmwidget" data-wid="{w["_id"]}" style="{box_style(w)}">{code}</div>'


def r_popup(w, c):
    """A popup window: picture plus its buttons, moving and closing as one."""
    p = w['_pic']
    pic = p['picture']
    crop = [p.get('cropX', 0), p.get('cropY', 0), p.get('cropW'), p.get('cropH')] if p.get('cropW') else None
    im = make_image(pic['url'], crop, p.get('originalW'))
    shadow = ''
    if p.get('isShadowEnabled') and p.get('shadow'):
        sh = p['shadow']
        shadow = f"filter:drop-shadow({sh.get('x', 0)}px {sh.get('y', 0)}px {sh.get('blur', 0)}px {color(sh.get('color', '00000032'))})"
    loads = [a for a in p.get('animation') or [] if a['type'] == 'load']
    anim = f" data-anim='{esc(json.dumps([{'type': 'load', 'trigger': [], 'steps': a['steps']} for a in loads]))}'" if loads else ''
    btns = []
    for b in w['_buttons']:
        st = f"left:{b['x']}px;top:{b['y']}px;width:{b['w']}px;height:{b['h']}px"
        if b.get('href'):
            btns.append(f'<a class="pp-btn" href="{esc(b["href"])}" target="_blank" rel="noopener" style="{st}" '
                        f'aria-label="{esc(b["label"])}"></a>')
        else:
            btns.append(f'<button type="button" class="pp-btn" data-close style="{st}" aria-label="{esc(b["label"])}"></button>')
    bar = max(10, round(w['h'] * 0.16))
    return (f'<div class="w w-popup" role="dialog" aria-label="{esc(w["_label"])}" data-wid="{w["_id"]}"{anim} '
            f'style="{box_style(w, shadow)}"><img src="{im.pick(w["w"])}" srcset="{im.srcset()}" '
            f'sizes="{round(w["w"] * 1.75)}px" alt="" draggable="false"><div class="pp-drag" style="height:{bar}px"></div>'
            f'{"".join(btns)}</div>')


def r_tile(w, c):
    """Background graphic repeated at a smaller size so it spans the page width."""
    p = w['picture']
    crop = [w.get('cropX', 0), w.get('cropY', 0), w.get('cropW'), w.get('cropH')] if w.get('cropW') else None
    im = make_image(p['url'], crop, w.get('originalW'))
    tw = round(w['w'] * 0.6)
    return (f'<div class="w w-tile" aria-hidden="true" style="{w["_geo"]};z-index:{w.get("z", 1)};'
            f'background-image:url({im.pick(tw * 1.5)});background-size:{tw}px auto;'
            f'background-repeat:repeat-x;background-position:left bottom"></div>')


def r_bg(w, c):
    im = make_image('circuit-home.png', extra_widths=(2600, 3200, 3801))
    sizes = '100vw'
    return (f'<div class="w w-bg" aria-hidden="true" style="{w["_geo"]};z-index:{w.get("z", 1)}">'
            f'<img src="{im.pick(1600)}" srcset="{im.srcset()}" sizes="{sizes}" alt="" decoding="async"></div>')


RENDER = {'blognav': lambda w, c: r_blognav(w, c), 'bg': r_bg, 'wordmark': r_code, 'popup': r_popup, 'tile': r_tile, 'button': r_button, 'picture': r_picture, 'shape': r_shape, 'text': r_text, 'video': r_video,
          'slideshow': r_slideshow, 'shots': r_shots, 'iframe': r_code}


def CODE_PATCH(code):
    # Homepage wordmark: load the lettering from this site instead of Imgur
    code = re.sub(r'https://i\.imgur\.com/(\w+)\.jpg', r'/assets/wordmark/\1.png', code)
    # Wordmark: the brendan + tm pair spans 0-92% of its frame; centre it
    if 'width:60%;' in code:      # phone lockup: b 52% wide, TM 38% (was 60/30), pair centred in the frame
        code = code.replace('.btm-lockup .brendan{\n    left:0;', '.btm-lockup .brendan{\n    left:6%;')
        code = code.replace('width:60%;', 'width:52%;', 1)
        code = code.replace('left:50%;           \n    top:22%;\n    width:30%;', 'left:56%;           \n    top:24%;\n    width:38%;')
    else:                         # desktop lockup: brendan 0-80%, tm 75-92% -> shift 4%
        code = code.replace('.btm-lockup .brendan{\n    left:0;', '.btm-lockup .brendan{\n    left:4%;')
        code = code.replace('left:75%;           \n    top:22%;', 'left:79%;           \n    top:22%;')
    # Work-page cabinet: local links/assets, run on a normal scrolling page
    code = code.replace('https://brendan-tm.com/', '/')
    code = re.sub(r'<link rel="preconnect"[^>]*>\s*<link href="https://fonts.googleapis.com[^>]*>\s*', '', code)
    code = re.sub(r'const FOLDER_IMG = "[^"]*";', 'const FOLDER_IMG = "/assets/img/folder.webp";', code)
    code = code.replace('gesture = isReadymag && measure().room < 40;', 'gesture = measure().room < 40;')
    code = re.sub(r"if \(!isReadymag\) \{\s*root\.style\.position = 'fixed';.*?\n  \}\n", '', code, flags=re.S)
    return code


def fixed_geom(w):
    """Readymag pinned widgets: anchor letter(s) n/s/e/w/c; x,y are offsets from that anchor."""
    fp = w.get('fixed_position') or 'n'
    x, y, ww, hh = w['x'], w['y'], w['w'], w['h']
    if 'e' in fp:
        ax, lx = '100%', -x - ww
    elif 'w' in fp:
        ax, lx = '0', x
    else:
        ax, lx = '50%', x - ww / 2
    if 'n' in fp:
        ay, ly = '0', y
    elif 's' in fp:
        ay, ly = '100%', -y - hh
    else:
        ay, ly = '50%', y - hh / 2
    return ax, ay, lx, ly


def spread_geo(w, phone):
    """Keep each element's size but spread positions across extra width.
    Elements on the left stay left-aligned, those on the right stay right-aligned,
    centred ones stay centred; near full-width elements stretch with the page."""
    base, sx = (320, 'var(--sxm,1)') if phone else (1024, 'var(--sxd,1)')
    x, y, ww, hh = w['x'], w['y'], w['w'], w['h']
    if w['type'] == 'tile':
        return f'left:0;top:{y}px;width:calc({base}px * {sx});height:{hh}px'
    wide_pic = w['type'] in ('picture',) and ww >= 0.85 * base
    wide = wide_pic or (w['type'] in ('text', 'shape') and ww >= 0.75 * base)
    if wide:
        height = f'calc({hh}px * {sx})' if wide_pic else f'{hh}px'
        return f'left:calc({x}px * {sx});top:{y}px;width:calc({ww}px * {sx});height:{height}'
    centre = (x + ww / 2) / base
    if x < 0.35 * base or centre < 0.45:
        left = f'calc({x}px * {sx})'
    elif centre > 0.55:
        left = f'calc({x + ww}px * {sx} - {ww}px)'
    else:
        left = f'calc({x + ww / 2}px * {sx} - {ww / 2}px)'
    return f'left:{left};top:{y}px;width:{ww}px;height:{hh}px'


def fixed_spread_geo(w, phone):
    """Pinned elements: offsets from their anchor grow with the page width too."""
    sx = 'var(--sxm,1)' if phone else 'var(--sxd,1)'
    fp = w.get('fixed_position') or 'n'
    x, y, ww, hh = w['x'], w['y'], w['w'], w['h']
    if 'e' in fp:
        left = f'calc({-x}px * {sx} - {ww}px)'
    elif 'w' in fp:
        left = f'calc({x}px * {sx})'
    else:
        left = f'calc({x}px * {sx} - {ww / 2}px)'
    if 'n' in fp:
        top = f'{y}px'
    elif 's' in fp:
        top = f'{-y - hh}px'
    else:
        top = f'{y - hh / 2}px'
    return f'left:{left};top:{top};width:{ww}px;height:{hh}px'


def group_geos(widgets, phone):
    """Elements that touch or overlap in the design move together as one group,
    so text alignment and overlapping collages stay exactly as designed.
    Each group is then kept left, centred or right as the page widens."""
    base, sx = (320, 'var(--sxm,1)') if phone else (1024, 'var(--sxd,1)')
    items = []
    vs = set()
    for w0 in widgets:
        w = merged(w0, phone)
        hidden = (w0.get('viewport_phone_portrait') or {}).get('hidden') if phone else w0.get('hidden')
        if hidden or 'x' not in w or 'w' not in w or w.get('fixed_position') or w['type'] in ('background', 'bg', 'wordmark'):
            continue
        items.append((w0['_id'], w['x'], w['y'], w['w'], w['h']))
        if phone and w.get('_vs'):
            vs.add(w0['_id'])
    parent = {i[0]: i[0] for i in items}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    M = 64
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            if a[1] - M < b[1] + b[3] and b[1] - M < a[1] + a[3] and a[2] - M < b[2] + b[4] and b[2] - M < a[2] + a[4]:
                parent[find(a[0])] = find(b[0])
    groups = {}
    for it in items:
        groups.setdefault(find(it[0]), []).append(it)
    geo = {}
    for g in groups.values():
        X = min(i[1] for i in g); R = max(i[1] + i[3] for i in g)
        Wd = R - X
        centre = (X + Wd / 2) / base
        if X < 0.35 * base or centre < 0.45:
            a, b = X, 0
        elif centre > 0.55:
            a, b = R, -Wd
        else:
            a, b = X + Wd / 2, -Wd / 2
        for (wid, x, y, ww, hh) in g:
            top = f'calc({y}px + var(--pshift,0px))' if wid in vs else f'{y}px'
            geo[wid] = f'left:calc({a}px * {sx} + {round(b + x - X, 2)}px);top:{top};width:{ww}px;height:{hh}px'
    return geo


def render_layer(widgets, c, shared):
    flow, fixed = [], []
    ggeo = group_geos(widgets, c.phone)
    for w0 in widgets:
        if w0['type'] == 'background':
            continue
        w = merged(w0, c.phone)
        ph = w0.get('viewport_phone_portrait') or {}
        inline_code = w0['type'] == 'iframe' and not w0.get('use_iframe')
        if inline_code:
            # custom code that runs in the page itself: render once, placed per layout with CSS
            if c.phone:
                continue
            sid = 'code-' + w0['_id'][-6:]
            parts = []
            for phone in (False, True):
                ww = merged(w0, phone)
                if (phone and ph.get('hidden')) or (not phone and w0.get('hidden')) or 'x' not in ww:
                    parts.append((phone, None)); continue
                if ww.get('fixed_position'):
                    ax, ay, x, y = fixed_geom(ww)
                    parts.append((phone, (True, ax, ay, x, y, ww)))
                else:
                    parts.append((phone, (False, '0', '0', ww['x'], ww['y'], ww)))
            ww = merged(w0, False)
            body = r_code(dict(ww, x=0, y=0), c).replace('class="w w-code rmwidget"', 'class="w w-code rmwidget" id="' + sid + '-w"')
            css = []
            for phone, g in parts:
                mq = '(max-width:767px)' if phone else '(min-width:768px)'
                z = 'var(--zm)' if phone else 'var(--zd)'
                if g is None:
                    css.append(f'@media {mq}{{#{sid}{{display:none}}}}'); continue
                isfixed, ax, ay, x, y, gw = g
                if isfixed:
                    css.append(f'@media {mq}{{#{sid}{{position:fixed;left:{ax};top:{ay};z-index:{gw.get("z", 1)}}}'
                               f'#{sid}>.fx-inner{{zoom:{z}}}#{sid}-w{{left:{x}px!important;top:{y}px!important;width:{gw["w"]}px!important;height:{gw["h"]}px!important}}}}')
                else:
                    css.append(f'@media {mq}{{#{sid}{{position:absolute;left:0;top:0;z-index:{gw.get("z", 1)}}}'
                               f'#{sid}>.fx-inner{{zoom:{z}}}#{sid}-w{{left:{x}px!important;top:{y}px!important;width:{gw["w"]}px!important;height:{gw["h"]}px!important}}}}')
            c.css.append(''.join(css))
            shared.append(f'<div class="fx-shared" id="{sid}"><div class="fx-inner">{body}</div></div>')
            continue
        if c.phone and ph.get('hidden'):
            continue
        if not c.phone and w0.get('hidden'):
            continue
        if 'x' not in w or 'w' not in w:
            continue
        fn = RENDER.get(w['type'])
        if not fn:
            continue
        if w.get('fixed_position'):
            ax, ay, x, y = fixed_geom(w)
            fixed.append(f'<div class="fx-anchor" style="left:{ax};top:{ay};z-index:{w.get("z", 1)}">'
                         f'<div class="fx-inner">{fn(dict(w, x=x, y=y, _geo=fixed_spread_geo(w, c.phone)), c)}</div></div>')
        else:
            if w['type'] in ('bg', 'wordmark'):
                base, sx = (320, 'var(--sxm,1)') if c.phone else (1024, 'var(--sxd,1)')
                if w['type'] == 'bg':
                    if c.phone:
                        # Readymag phone crop: centre slice of the artwork at 0.166 scale, top at y 140
                        k = 0.16622
                        geo = (f'left:calc(160px * {sx} - {round(1901 * k, 1)}px);top:calc({140 + PHONE_POP_SHIFT}px + var(--pshift,0px));'
                               f'width:{round(3801 * k, 1)}px;height:{round(5655 * k, 1)}px')
                    else:
                        # desktop: Readymag crop placement (artwork row 878 at page y 163), 50 units higher
                        geo = (f'left:0;top:calc(113px - {round(878 * base / 3801, 2)}px * {sx});'
                               f'width:calc({base}px * {sx});height:calc({round(base * 5655 / 3801, 2)}px * {sx})')
                    flow.append(fn(dict(w, _geo=geo), c))
                    continue
                # wordmark lives outside the scaled page, so every browser draws the frame and its contents alike
                if c.phone:
                    fw, fh = 250, round(250 * 316 / 291, 1)
                    geo = (f'left:calc(50% - {fw / 2}px * var(--zm,1));'
                           f'top:max(calc((100svh - {fh}px * var(--zm,1)) / 2 - var(--hl,0px)), calc(64px * var(--zm,1)));'
                           f'width:calc({fw}px * var(--zm,1));height:calc({fh}px * var(--zm,1))')
                    cls = 'wm wm-m'
                else:
                    wexp = '(100% - 96px * var(--zd,1))'
                    hexp = f'({wexp} * {round(335 / 887, 5)})'
                    geo = (f'left:calc(48px * var(--zd,1));width:calc{wexp};height:calc{hexp};'
                           f'top:max(calc((100svh - {hexp}) / 2 - var(--hl,0px)), calc(90px * var(--zd,1)))')
                    cls = 'wm wm-d'
                shared.append(r_code(dict(w, _geo=geo, use_iframe=True), c).replace('class="w w-code"', f'class="w w-code {cls}"', 1))
                continue
            g = ggeo.get(w0['_id']) if w['type'] not in ('tile',) else None
            flow.append(fn(dict(w, _geo=g or spread_geo(w, c.phone)), c))
    return flow, fixed


def page_height(widgets, phone, declared):
    if declared:
        return declared
    hmax = 0
    for w0 in widgets:
        w = merged(w0, phone)
        if 'y' in w and 'h' in w and not w.get('fixed_position'):
            hmax = max(hmax, w['y'] + w['h'])
    return max(hmax + 40, 568 if phone else 768)


TEMPLATE = open(f'{SRC}/template.html').read()

CANVAS_PAGES = {'home', 'work'}      # keep their designed phone layouts
MENU_SHIFT = 100                      # room for the menu bar on desktop
MENU_ITEMS = [('home', '/'), ('cv', '/cv/'), ('work', '/work/'), ('contact', 'mailto:me@brendan-tm.com'), ('blog', '/blog/')]


def section_of(uri):
    if uri.startswith('blog'):
        return 'blog'
    if uri.startswith('work'):
        return 'work'
    return uri


def desktop_menu(uri):
    """The homepage's cv/work/contact/blog buttons plus a "home" button, on every other page."""
    src = {w['text']: w for w in W['home']['widgets']
           if w['type'] == 'button' and w.get('text') in ('cv', 'work', 'contact', 'blog') and not w.get('hidden') and 'x' in w}
    order = ['home', 'cv', 'work', 'contact', 'blog']
    widths = {'home': 140, **{k: src[k]['w'] for k in src}}
    left, right = src['cv']['x'] - 40, src['blog']['x'] + src['blog']['w']
    gap = (right - left - sum(widths[k] for k in order)) / (len(order) - 1)
    out, x = [], left
    pinned = uri == 'work'
    for k in order:
        m = dict(src.get(k) or src['cv'])
        m.update(text=k, _id='menu-' + k, w=widths[k], x=round(x, 1), y=18, h=68, z=360,
                 viewport_phone_portrait={'hidden': True}, _menu=True, _current=(k == section_of(uri)),
                 clickLink='68329302ff9f9a0b05402fc1' if k == 'home' else m.get('clickLink'))
        m.pop('animation', None)
        if pinned:
            m['fixed_position'] = 'n'
            m['x'] = round(x + widths[k] / 2 - 512, 1)   # pinned: offset of the centre from mid-page
        out.append(m)
        x += widths[k] + gap
    if pinned:
        out.append({'_id': 'menu-bar', 'type': 'shape', 'x': 0, 'y': 0, 'w': 3000, 'h': 92, 'z': 359,
                    'bg_color': 'ffffff', 'bg_opacity': 1, 'borders': 0, 'fixed_position': 'n', '_menu': True,
                    'viewport_phone_portrait': {'hidden': True}})
    return out


def drop_page_title(uri, widgets):
    """The menu now names the page, so remove the page-name heading (cv, blog) and close the gap."""
    def is_title(w):
        if uri == 'cv' and w['type'] == 'text':
            return ''.join(b['text'] for b in w.get('blocks') or []).strip().lower() == 'cv'
        if uri.startswith('blog') and w['type'] in ('button', 'text') and w.get('y', 999) < 120:
            txt = w.get('text') if w['type'] == 'button' else ''.join(b['text'] for b in w.get('blocks') or [])
            return (txt or '').strip().lower() == 'blog'
        return False
    widgets = [w for w in widgets if not is_title(w)]
    tops = [w['y'] for w in widgets if 'y' in w and w['type'] != 'background' and not w.get('hidden')
            and not w.get('fixed_position')]
    lift = max(0, min(tops) - 24) if tops and uri != 'work' else 0
    if not lift:
        return widgets
    out = []
    for w in widgets:
        if 'y' in w and not w.get('fixed_position'):
            w = dict(w, y=w['y'] - lift, _lift=lift)
        out.append(w)
    return out


def nav_html(uri, cls):
    cur = section_of(uri)
    items = [it for it in MENU_ITEMS if not (uri == 'home' and it[0] == 'home')]
    def link(t, h):
        if t != cur:
            return f'<a href="{h}">{t}</a>'
        # decorative window (non-functional) around the current section, styled like the homepage popups
        win = (f'<span class="nav-win" aria-hidden="true"><span class="nw-bar"><span class="nw-title">{t}.exe</span>'
               f'<span class="nw-x">\u2715</span></span></span>')
        return f'<a href="{h}" aria-current="page">{win}<span class="nav-txt">{t}</span></a>'
    links = ''.join(link(t, h) for t, h in items)
    # closed folder + "menu"; a click opens the folder and shows the site menu beside it
    tog = ('<button class="nav-tog" type="button" aria-expanded="false">'
           '<span class="nf"><img class="nf-c" src="/assets/folder-closed.png" alt="" width="64" height="54">'
           '<img class="nf-o" src="/assets/folder-open.png" alt="" width="64" height="54"></span>'
           '<span class="nav-tog-txt">menu</span></button>')
    return f'<nav class="topnav {cls}" aria-label="Main">{tog}<div class="nav-links">{links}</div></nav>'


def shifted(w):
    """Move a desktop widget down to make room for the menu (pinned-to-top widgets too)."""
    w = dict(w)
    if 'y' in w and (not w.get('fixed_position') or w.get('fixed_position') in ('n', 'ne', 'nw')):
        w['y'] = w['y'] + MENU_SHIFT
    return w


# ---------------------------------------------------------------- single-column phone layout
def max_font_size(w):
    sizes = []
    for st in w.get('styles') or []:
        ist = st.get('inlineStyles') or {}
        for k, v in zip(ist.get('keys', []), ist.get('values', [])):
            pass
        keys, vals = ist.get('keys', []), ist.get('values', [])
        for r in ist.get('styles', []):
            for pair in r['styles']:
                a, b = pair.split(';')
                if keys[int(a)] == 'FONT_SIZE':
                    sizes.append(float(vals[int(b)]))
    for m in w.get('blocksMeta') or []:
        p = TEXT_STYLES.get(m['data'].get('textStyle')) or {}
        if p.get('fontSize') and not sizes:
            sizes.append(float(p['fontSize']))
    return max(sizes) if sizes else 14


def flow_zoom(size):
    """Large type is reduced for phones; body text keeps its size."""
    if size <= 16:
        return 1
    return round((16 + (size - 16) * 0.55) / size, 3)


def flow_item(w, c, slot_full):
    t = w['type']
    if t == 'blognav':
        return w['_html']
    if t == 'text':
        z = flow_zoom(max_font_size(w))
        return (f'<div class="w w-text" data-wid="{w["_id"]}" style="position:relative;zoom:{z}">'
                f'{render_text(w)}</div>')
    if t == 'button':
        href = link_href(w.get('clickLink'))
        if not href:
            return ''
        z = flow_zoom(w.get('font-size', 18))
        fs = round(w.get('font-size', 18) * z)
        fg = color(w.get('color', '000000'), w.get('color-opacity', 100) / 100)
        hc = color(w.get('hover-color') or w.get('color', '000000'))
        tgt = ' target="_blank" rel="noopener"' if w.get('clickTarget') == '_blank' else ''
        return (f'<a class="f-btn" href="{esc(href)}"{tgt} style="font-family:{font_stack(w.get("font-family") or "Arial")};'
                f'font-size:{fs}px;color:{fg};--hc:{hc}">{esc(w.get("text", ""))}</a>')
    if t == 'picture':
        if 'picture' not in w:
            return ''
        big = w['w'] >= 200
        ww = dict(w, _flow=(f'position:relative;width:100%;aspect-ratio:{w["w"]}/{w["h"]}' if big else
                            f'position:relative;width:{w["w"]}px;max-width:100%;aspect-ratio:{w["w"]}/{w["h"]}'),
                  _sizes=('min(100vw, 720px)' if big else f'{w["w"]}px'))
        if w.get('angle'):
            ww['_flow'] += f';transform:rotate({w["angle"]}deg)'
        return r_picture(ww, c)
    if t == 'slideshow':
        return r_slideshow(dict(w, _flow='position:relative;width:100%;height:auto', _sizes='min(100vw, 720px)'), c)
    if t == 'video':
        return r_video(dict(w, _flow=f'position:relative;width:100%;aspect-ratio:{w["w"]}/{w["h"]}'), c)
    if t == 'iframe' and w.get('use_iframe'):
        return r_code(dict(w, _flow=f'position:relative;width:100%;aspect-ratio:{w["w"]}/{w["h"]}'), c)
    if t == 'shape':
        return ''
    if t == 'shots':
        return r_shots(dict(w, _flow='position:relative;width:100%;aspect-ratio:1'), c)
    return ''


def is_blank_text(w):
    return w['type'] == 'text' and not ''.join(b.get('text', '') for b in w.get('blocks') or []).strip(' ‍​\n\t')


def flow_rows(items):
    """Group widgets that sit next to each other on desktop into rows."""
    items = sorted(items, key=lambda w: (w['y'], w['x']))
    rows = []
    for w in items:
        if rows and not w.get('_fbreak') and w['y'] < rows[-1]['bottom'] - 4:
            rows[-1]['items'].append(w)
            rows[-1]['bottom'] = max(rows[-1]['bottom'], w['y'] + w['h'])
        else:
            rows.append({'top': w['y'], 'bottom': w['y'] + w['h'], 'items': [w]})
    return rows


def columns(items):
    """Split a row into columns of widgets whose horizontal extents overlap."""
    cols = []
    for w in sorted(items, key=lambda w: w['x']):
        ew = text_ew(w)
        if cols and w['x'] < cols[-1]['right'] - 4:
            cols[-1]['items'].append(w)
            cols[-1]['right'] = max(cols[-1]['right'], w['x'] + ew)
        else:
            cols.append({'left': w['x'], 'right': w['x'] + ew, 'items': [w]})
    for c in cols:
        c['items'].sort(key=lambda w: w['y'])
        c['w'] = c['right'] - c['left']
    return cols


def split_groups(w):
    """Split a multi-paragraph text widget into entries at blank paragraphs or blank lines."""
    styles = {st['key']: st for st in w.get('styles') or []}
    metas = {m['key']: m for m in w.get('blocksMeta') or []}
    segs = []  # list of (block, style, meta) or None for a gap
    for b in w.get('blocks') or []:
        txt = b.get('text', '')
        st = styles.get(b['key'], {'key': b['key'], 'type': 'unstyled', 'inlineStyles': {}})
        mt = metas.get(b['key'])
        if not txt.strip(' ‍​\n'):
            segs.append(None)
            continue
        pieces, start = [], 0
        for m in re.finditer(r'\n\s*\n|^\n', txt):
            pieces.append((start, m.start()))
            pieces.append(None)
            start = m.end()
        pieces.append((start, len(txt)))
        for k, pc in enumerate(pieces):
            if pc is None:
                segs.append(None)
                continue
            s0, e0 = pc
            while s0 < e0 and txt[s0] == '\n': s0 += 1
            while e0 > s0 and txt[e0 - 1] == '\n': e0 -= 1
            if s0 >= e0:
                continue
            key = f"{b['key']}-{k}"
            ist = st.get('inlineStyles') or {}
            rng = []
            for r in ist.get('styles', []):
                lo, hi = max(r['offset'], s0), min(r['offset'] + r['length'], e0)
                if lo < hi:
                    rng.append(dict(r, offset=lo - s0, length=hi - lo))
            ents = []
            for er in b.get('entityRanges') or []:
                lo, hi = max(er['offset'], s0), min(er['offset'] + er['length'], e0)
                if lo < hi:
                    ents.append(dict(er, offset=lo - s0, length=hi - lo))
            nb = dict(b, key=key, text=txt[s0:e0], entityRanges=ents)
            ns = dict(st, key=key, inlineStyles=dict(ist, styles=rng))
            nm = dict(mt, key=key) if mt else None
            segs.append((nb, ns, nm))
    groups, cur = [], []
    for sg in segs + [None]:
        if sg is None:
            if cur: groups.append(cur); cur = []
        else:
            cur.append(sg)
    out = []
    for k, g in enumerate(groups):
        out.append(dict(w, _id=f"{w['_id']}-{k}", blocks=[x[0] for x in g], styles=[x[1] for x in g],
                        blocksMeta=[x[2] for x in g if x[2]]))
    return out


def text_ew(w):
    """Approximate width the text actually occupies (boxes are often drawn much wider)."""
    if w['type'] != 'text':
        return w['w']
    longest = max((len(line) for b in w.get('blocks') or [] for line in b.get('text', '').split('\n')), default=0)
    return min(w['w'], longest * max_font_size(w) * 0.62 + 8)


def col_html(col, c):
    parts = []
    prev = None
    for w in col['items']:
        h = flow_item(w, c, False)
        if not h:
            continue
        mt = 0 if prev is None else round(min(40, max(6, (w['y'] - prev) * 0.4)))
        prev = w['y'] + w['h']
        parts.append(f'<div style="margin-top:{mt}px">{h}</div>')
    return ''.join(parts)


def col_style(col):
    its = col['items']
    if all(w['type'] == 'text' for w in its) and col['w'] <= 130:
        return 'flex:0 0 6.4em'
    if all(w['type'] in ('picture', 'button') for w in its) and col['w'] < 200:
        return 'flex:0 0 auto'
    return f'flex:{round(col["w"])} 1 0'


def collage_html(vis, c):
    """Overlapping images keep their designed arrangement, scaled to the column."""
    X = min(w['x'] for w in vis); Y = min(w['y'] for w in vis)
    R = max(w['x'] + w['w'] for w in vis); B = max(w['y'] + w['h'] for w in vis)
    Wd, Ht = R - X, B - Y
    kids = []
    for w in sorted(vis, key=lambda w: w.get('z', 0)):
        pos = (f'position:absolute;left:{(w["x"] - X) / Wd * 100:.3f}%;top:{(w["y"] - Y) / Ht * 100:.3f}%;'
               f'width:{w["w"] / Wd * 100:.3f}%;height:{w["h"] / Ht * 100:.3f}%')
        if w['type'] == 'picture':
            kids.append(r_picture(dict(w, _flow=pos, _sizes=f'{round(w["w"] / Wd * 100)}vw'), c))
        else:
            kids.append(r_video(dict(w, _flow=pos), c))
    return f'<div class="fcl" style="aspect-ratio:{round(Wd)}/{round(Ht)}">{"".join(kids)}</div>'


def overlapping(a, b):
    return a['x'] < b['x'] + b['w'] and b['x'] < a['x'] + a['w'] and a['y'] < b['y'] + b['h'] and b['y'] < a['y'] + a['h']


def render_row(row, c, mt):
    its = [w for w in row['items'] if not is_blank_text(w)]
    if not its:
        return []
    vis = [w for w in its if w['type'] in ('picture', 'video') and ('picture' in w or w['type'] == 'video')]
    if len(vis) >= 2 and any(overlapping(a, b) for i, a in enumerate(vis) for b in vis[i + 1:]):
        out = []
        top_y = min(w['y'] for w in vis)
        before = [w for w in its if w not in vis and w['y'] < top_y]
        after = [w for w in its if w not in vis and w['y'] >= top_y]
        for w in sorted(before, key=lambda w: w['y']):
            h = flow_item(w, c, True)
            if h: out.append(f'<div class="fb" style="margin-top:{mt if not out else 14}px">{h}</div>')
        out.append(f'<div class="fb" style="margin-top:{mt if not out else 14}px">{collage_html(vis, c)}</div>')
        for w in sorted(after, key=lambda w: w['y']):
            h = flow_item(w, c, True)
            if h: out.append(f'<div class="fb" style="margin-top:14px">{h}</div>')
        return out
    cols = columns(its)
    out = []
    if len(cols) == 2 and len(cols[0]['items']) >= 2 and len(cols[1]['items']) == 1 \
            and all(w['type'] == 'text' for w in cols[0]['items']) and cols[1]['items'][0]['type'] == 'text':
        groups = split_groups(cols[1]['items'][0])
        if len(groups) == len(cols[0]['items']):
            # e.g. CV: each date label next to its own entry
            for k, (lab, grp) in enumerate(zip(cols[0]['items'], groups)):
                out.append(f'<div class="fr" style="margin-top:{mt if k == 0 else 14}px">'
                           f'<div class="fc" style="flex:0 0 6.4em">{flow_item(lab, c, False)}</div>'
                           f'<div class="fc" style="flex:1 1 0">{flow_item(grp, c, False)}</div></div>')
            return out
    heavy = any(w['type'] in ('slideshow', 'video', 'iframe') for w in its)
    wide_cols = [col for col in cols if col['w'] > 250]
    wide_pic = any(w['type'] == 'picture' and w['w'] >= 200 for w in its)
    wide_text = any(w['type'] == 'text' and w['w'] > 250 for w in its)
    side = len(cols) > 1 and not heavy and len(wide_cols) <= 1 and not (wide_pic and wide_text)
    if side:
        cells = ''.join(f'<div class="fc" style="{col_style(col)}">{col_html(col, c)}</div>' for col in cols)
        out.append(f'<div class="fr{" fr-wrap" if all(col["w"] < 200 for col in cols) else ""}" '
                   f'style="margin-top:{mt}px">{cells}</div>')
        return out
    first = True
    def order(w):
        # text drawn over an image's empty area comes before that image
        if w['type'] == 'text':
            ys = [v['y'] for v in its if v['type'] in ('picture', 'video', 'slideshow') and overlapping(w, v)]
            if ys:
                return (min(ys + [w['y']]) - 0.5, w['x'])
        return (w['y'], w['x'])
    for col in [{'items': sorted((w for col in cols for w in col['items']), key=order)}]:
        for w in col['items']:
            h = flow_item(w, c, True)
            if not h:
                continue
            right = w['type'] in ('button', 'text') and w['w'] < 500 and (w['x'] + w['w'] / 2) > 640
            out.append(f'<div class="fb{" fb-r" if right else ""}" style="margin-top:{mt if first else 14}px">{h}</div>')
            first = False
    return out


def render_flow(widgets, uri, c):
    vis, floats = [], []
    for w in widgets:
        if w['type'] == 'background' or w.get('hidden') or 'x' not in w or w.get('_menu'):
            continue
        if w.get('fixed_position'):
            if w['type'] in ('shots', 'picture'):
                floats.append(w)
            continue
        vis.append(w)
    rows = flow_rows(vis)
    out = [nav_html(uri, 'nav-flow')]
    for f in floats:
        out.append(f'<div class="fi-float">{flow_item(f, c, False)}</div>')
    prev_bottom = None
    for row in rows:
        gap = 0 if prev_bottom is None else max(0, row['top'] - prev_bottom)
        mt = 0 if prev_bottom is None else round(min(56, max(10, gap * 0.45)))
        prev_bottom = row['bottom']
        out += render_row(row, c, mt)
    return f'<div class="flow">{"".join(out)}</div>'


POPUP_SCALE = 1.1   # desktop popups 10% larger than in the Readymag design
POPUP_LABELS = {'a69666': 'Connect', '1d18a3': 'System Message', '0c8a0a': 'System Message', '71697d': 'File Not Found (Yet)',
                'b99289': 'Reality Buffer Underrun', 'c17bba': 'This Message Will Self-Destruct'}
# extra hotspots (fractions of the window) for buttons the Readymag design left without one
POPUP_EXTRA = {'b99289': [(0.044, 0.675, 0.227, 0.167, 'This One'), (0.305, 0.675, 0.27, 0.167, 'No This One')]}
LINK_LABELS = {'instagram': 'Instagram', 'are.na': 'Are.na', 'linkedin': 'LinkedIn'}


def make_popups(widgets):
    """Fold each popup picture and the buttons that act on it into one 'popup' widget."""
    byid = {w['_id']: w for w in widgets}
    used, out = set(), []
    pops = []
    def anims(w):
        return (w.get('animation') or []) + ((w.get('viewport_phone_portrait') or {}).get('animation') or [])

    def inside(bt, pic, phone):
        b2, p2 = merged(bt, phone), merged(pic, phone)
        if 'x' not in b2 or 'x' not in p2:
            return False
        if phone and (bt.get('viewport_phone_portrait') or {}).get('hidden'):
            return False
        if not phone and bt.get('hidden'):
            return False
        return p2['x'] - 2 <= b2['x'] <= p2['x'] + p2['w'] and p2['y'] - 2 <= b2['y'] <= p2['y'] + p2['h']

    for w in widgets:
        if w['type'] == 'picture' and any(a['type'] == 'click' for a in anims(w)):
            trig = [t for a in anims(w) if a['type'] == 'click' for t in a.get('trigger') or []]
            pops.append((w, trig))
    claimed = {t for _, trig in pops for t in trig}
    for pic, trig in pops:
        members = [byid[t] for t in trig if t in byid]
        for bt in widgets:   # buttons drawn on the window: links and invisible hotspots
            if bt['type'] == 'button' and bt['_id'] not in claimed and (bt.get('text') or '') in ('', 'Edit') \
                    and (inside(bt, pic, False) or inside(bt, pic, True)):
                members.append(bt)
        claimed.update(m['_id'] for m in members)
        used.update(m['_id'] for m in members)
        used.add(pic['_id'])
        key = pic['_id'][-6:]
        comp = {'_id': 'popup-' + key, 'type': 'popup', '_pic': pic, '_label': POPUP_LABELS.get(key, 'Window'),
                'z': pic.get('z', 1), '_members': members}
        for phone in (False, True):
            pp = merged(pic, phone)
            hidden = (pic.get('viewport_phone_portrait') or {}).get('hidden') if phone else pic.get('hidden')
            geo = {'x': pp['x'], 'y': pp['y'], 'w': pp['w'], 'h': pp['h'], '_vs': pp.get('_vs', False)} if not hidden and 'x' in pp else None
            btns = []
            if geo:
                for m in members:
                    mm = merged(m, phone)
                    if 'x' not in mm or (phone and (m.get('viewport_phone_portrait') or {}).get('hidden')):
                        continue
                    href = link_href(mm.get('clickLink'))
                    lab = next((v for k, v in LINK_LABELS.items() if href and k in href), None)
                    rx, ry = mm['x'] - pp['x'], mm['y'] - pp['y']
                    is_close = ry < pp['h'] * 0.25 and rx > pp['w'] * 0.7
                    btns.append({'x': round(rx, 1), 'y': round(ry, 1), 'w': mm['w'], 'h': mm['h'], 'href': href,
                                 'label': lab or ('Close' if is_close else 'OK')})
                for fx, fy, fw, fh, lab in POPUP_EXTRA.get(key, []):
                    btns.append({'x': round(fx * pp['w'], 1), 'y': round(fy * pp['h'], 1),
                                 'w': round(fw * pp['w'], 1), 'h': round(fh * pp['h'], 1), 'label': lab})
            if geo and not phone:
                k = POPUP_SCALE
                geo = {'x': round(geo['x'] - geo['w'] * (k - 1) / 2, 1), 'y': round(geo['y'] - geo['h'] * (k - 1) / 2, 1),
                       'w': round(geo['w'] * k, 1), 'h': round(geo['h'] * k, 1), '_vs': geo.get('_vs', False)}
                btns = [dict(b, x=round(b['x'] * k, 1), y=round(b['y'] * k, 1), w=round(b['w'] * k, 1), h=round(b['h'] * k, 1)) for b in btns]
            if phone:
                comp['viewport_phone_portrait'] = dict(geo, _buttons=btns, _pic=dict(pic, **(pic.get('viewport_phone_portrait') or {}))) if geo else {'hidden': True}
            else:
                if geo:
                    comp.update(geo, _buttons=btns)
                else:
                    comp['hidden'] = True
        out.append(comp)
    return [w for w in widgets if w['_id'] not in used] + out


HOME_BG_TOP = 600        # desktop: circuit artwork starts below the wordmark
PHONE_POP_SHIFT = 190   # phone: popups overlap the lower half of the centred wordmark, then trail down
PHONE_REF_CENTRE = 346  # wordmark centre (phone-canvas units) on a 390x844 screen; popups follow it on other screens


def phone_home(widgets):
    """Phone homepage: same horizontal wordmark as desktop, centred; everything else below it."""
    desk_code = next(w['code'] for w in widgets if w['type'] == 'iframe' and not w.get('hidden'))
    out = []
    for w in widgets:
        ph = dict(w.get('viewport_phone_portrait') or {})
        if w['type'] == 'iframe' and w.get('hidden'):
            pass                      # phone keeps its own portrait "b TM" lockup
        elif not ph.get('hidden') and 'y' in ph and ph['y'] >= 120 and not (w['type'] == 'picture' and ph.get('w', 0) > 300):
            ph['y'] = ph['y'] + PHONE_POP_SHIFT
            ph['_vs'] = True
            w = dict(w, viewport_phone_portrait=ph)
        out.append(w)
    return out


def home_widgets(widgets):
    # the menu is drawn as an evenly spaced bar, so drop the Readymag menu buttons
    widgets = [w for w in widgets if not (w['type'] == 'button' and w.get('text') in ('cv', 'work', 'contact', 'blog'))]
    widgets = phone_home(widgets)
    out = []
    for w in widgets:
        ph = dict(w.get('viewport_phone_portrait') or {})
        if w['type'] == 'iframe':
            w = dict(w, type='wordmark')                       # centred, full-width wordmark
        elif w['type'] == 'picture' and (w.get('w', 0) > 1000 or ph.get('w', 0) > 300):
            w = dict(w, type='bg')                             # circuit artwork along the bottom
            if ph.get('w', 0) > 300 or (not ph.get('hidden') and 'x' in ph):
                ph.update(hidden=False)
            w['viewport_phone_portrait'] = ph
        out.append(w)
    return make_popups(out)


PHONE_HEIGHT_EXTRA = {'home': PHONE_POP_SHIFT}


def asset_ver():
    return hashlib.sha1((open(f'{A}/site.css').read() + open(f'{A}/site.js').read()).encode()).hexdigest()[:8]


def home_height(dh):
    return f'{dh}px'


def merge_one_line(w):
    """Join an entry's paragraphs into one line: 'Title, Organisation, Location'."""
    blocks = w.get('blocks') or []
    styles = {st['key']: st for st in w.get('styles') or []}
    text, ranges, ents = '', [], []
    keys, vals = [], []
    for b in blocks:
        t = b.get('text', '').replace('\n', ' ')
        t = t.rstrip()
        if not t.strip():
            continue
        if text:
            text = text.rstrip(' ,') + (' ' if t.lstrip().startswith('(') else ', ')
            t = t.lstrip()
        off = len(text)
        ist = (styles.get(b['key']) or {}).get('inlineStyles') or {}
        for r in ist.get('styles', []):
            remap = []
            for pair in r['styles']:
                a, bb = pair.split(';')
                k, v = ist['keys'][int(a)], ist['values'][int(bb)]
                if k not in keys: keys.append(k)
                if v not in vals: vals.append(v)
                remap.append(f'{keys.index(k)};{vals.index(v)}')
            ranges.append({'offset': r['offset'] + off, 'length': r['length'], 'styles': remap})
        for er in b.get('entityRanges') or []:
            ents.append(dict(er, offset=er['offset'] + off))
        text += t
    key = 'merged'
    first_meta = (w.get('blocksMeta') or [{'data': {}}])[0]['data']
    return dict(w, blocks=[{'key': key, 'text': text.rstrip(' ,'), 'entityRanges': ents}],
                styles=[{'key': key, 'type': 'unstyled', 'inlineStyles': {'styles': ranges, 'keys': keys, 'values': vals}}],
                blocksMeta=[{'key': key, 'data': {k: v for k, v in first_meta.items() if k != 'lineHeight'}}])


def cv_document():
    """CV as an aligned two-column list: dates | one-line entries."""
    ws = [w for w in W['cv']['widgets'] if w['type'] == 'text' and 'x' in w and not w.get('hidden')]
    txt = lambda w: ''.join(b['text'] for b in w.get('blocks') or []).strip()
    heads = sorted([w for w in ws if txt(w) in ('Education', 'Professional Positions', 'Leadership & Service')], key=lambda w: w['y'])
    out = []
    for k, h in enumerate(heads):
        y0, y1 = h['y'], (heads[k + 1]['y'] if k + 1 < len(heads) else 10 ** 6)
        sec = [w for w in ws if y0 < w['y'] < y1 and w is not h and txt(w)]
        dates = sorted([w for w in sec if w['x'] < 150 and w['w'] <= 130], key=lambda w: w['y'])
        bodies = sorted([w for w in sec if w['x'] >= 150 and txt(w)], key=lambda w: w['y'])
        groups = []
        for b in bodies:
            g = split_groups(b)
            groups += g if len(g) > 1 else [b]
        rows = []
        for d, g in zip(dates, groups):
            dt = ''.join(x['text'] for x in d['blocks'])
            dt = re.sub(r'\s*-\s*', '–', dt.strip())
            parts = dt.split('\u2013', 1)
            # each half stays whole, so a range only ever breaks after the dash
            date_html = (f'<span>{esc(parts[0])}\u2013</span><span>{esc(parts[1])}</span>' if len(parts) == 2
                         else f'<span>{esc(dt)}</span>')
            rows.append(f'<div class="cv-row"><div class="cv-date">{date_html}</div>'
                        f'<div class="cv-entry w-text">{render_text(merge_one_line(g))}</div></div>')
        out.append(f'<section class="cv-sec"><h2 class="cv-h">{esc(txt(h))}</h2>{"".join(rows)}</section>')
    more = next((w for w in ws if txt(w).lower().startswith('find more')), None)
    if more:
        out.append(f'<div class="cv-more w-text">{render_text(more)}</div>')
    return f'<main class="doc cv">{"".join(out)}</main>'


BLOG_POSTS = [('9.2025', 'blog.9.2025'), ('12.2025', 'blog.12.2025'), ('01.2026', 'blog.1.2026')]


def blog_nav_html(uri):
    icon = None
    for w in W['blog']['widgets']:
        if w['type'] == 'picture' and 'picture' in w and w.get('w', 99) < 60:
            crop = [w.get('cropX', 0), w.get('cropY', 0), w.get('cropW'), w.get('cropH')] if w.get('cropW') else None
            icon = make_image(w['picture']['url'], crop, w.get('originalW'))
            break
    items = []
    for label, u in BLOG_POSTS:
        cur = ' aria-current="page"' if u == uri else ''
        img = f'<img src="{icon.pick(40)}" alt="" width="33" height="24">' if icon else ''
        items.append(f'<a class="bn-item" href="/{u}/"{cur}>{img}<span>{label}</span></a>')
    return f'<nav class="blog-nav" aria-label="Blog entries">{"".join(items)}</nav>'


def r_blognav(w, c):
    return f'<div class="w w-blognav" style="{box_style(w)};height:auto">{w["_html"]}</div>'


def replace_blog_nav(uri, widgets):
    """Swap the loose folder icons and date links at the top of a post for one aligned menu."""
    is_nav = lambda w: 'y' in w and w['y'] < 200 and (
        (w['type'] == 'picture' and w.get('w', 99) < 60) or
        (w['type'] == 'text' and re.fullmatch(r'\d{1,2}\.\d{4}', ''.join(b['text'] for b in w.get('blocks') or []).strip())))
    nav = [w for w in widgets if is_nav(w) and not w.get('hidden')]
    if not nav:
        return widgets
    x, y = min(w['x'] for w in nav), min(w['y'] for w in nav)
    rest = [w for w in widgets if not is_nav(w)]
    return rest + [{'_id': 'blognav', 'type': 'blognav', 'x': x, 'y': y, 'w': 560, 'h': 30, 'z': 400,
                    '_html': blog_nav_html(uri), 'viewport_phone_portrait': {'hidden': True}}]


def build_page(pg):
    uri = pg['uri']
    data = W[uri]
    widgets = [w for w in data['widgets']
               if not (w['type'] == 'button' and (w.get('text') or '').strip().lower().startswith('home'))
               and w['type'] != 'shots']
    widgets = sorted(widgets, key=lambda w: w.get('z', 0))
    canvas = uri in CANVAS_PAGES
    if uri.startswith('blog.'):
        widgets = replace_blog_nav(uri, widgets)
    if uri != 'home':
        widgets = drop_page_title(uri, widgets)
        widgets = sorted([shifted(w) for w in widgets], key=lambda w: w.get('z', 0))
    if uri == 'home':
        widgets = home_widgets(widgets)
    if uri == 'work':
        # phone: the menu replaces the title that overlapped the "Jump To" list
        widgets = [dict(w, viewport_phone_portrait=dict(w.get('viewport_phone_portrait') or {}, hidden=True))
                   if w['type'] == 'text' and w.get('hidden') else w for w in widgets]
    d, m = Ctx(uri, False), Ctx(uri, True)
    shared = []
    dflow, dfix = render_layer(widgets, d, shared)
    dh = page_height(widgets, False, data['page'].get('height')) + (MENU_SHIFT if uri != 'home' else 0)
    title = SITE if uri == 'home' else f"{SITE} — {pg.get('title') or uri}"
    if uri == 'cv':
        canonical = 'https://brendan-tm.com/cv/'
        body = nav_html(uri, 'nav-desk') + f'<div class="doc-nav">{nav_html(uri, "nav-flow")}</div>' + cv_document()
        out = (TEMPLATE.replace('/assets/site.css', f'/assets/site.css?v={asset_ver()}').replace('/assets/site.js', f'/assets/site.js?v={asset_ver()}')
               .replace('{{TITLE}}', esc(f"{SITE} — CV")).replace('{{DESC}}', esc(DESC)).replace('{{CANONICAL}}', canonical)
               .replace('{{CSS}}', '').replace('{{BODYCLASS}}', 'flow-page doc-page').replace('{{BODY}}', body))
        os.makedirs(f'{OUT}/cv', exist_ok=True)
        open(f'{OUT}/cv/index.html', 'w').write(out)
        return uri
    lift = max([w.get('_lift', 0) for w in widgets] + [0])
    dh -= lift
    pin = ' nav-pinned' if uri == 'work' else ''
    body = (nav_html(uri, 'nav-desk' + pin) +
            f'<main class="pg pg-d" style="height:{home_height(dh) if uri == "home" else str(dh) + "px"}">{"".join(dflow)}</main>'
            f'<div class="fx fx-d">{"".join(dfix)}</div>')
    if canvas:
        mflow, mfix = render_layer(widgets, m, shared)
        mh = page_height(widgets, True, (data['page'].get('viewport_phone_portrait') or {}).get('height'))
        if uri == 'work':
            mh = 2400
        mh += PHONE_HEIGHT_EXTRA.get(uri, 0)
        nav = nav_html(uri, 'nav-canvas' + pin)
        body += (f'{nav}<div class="pg pg-m" style="height:calc({mh}px + var(--pshift,0px))">{"".join(mflow)}</div>'
                 f'<div class="fx fx-m">{"".join(mfix)}</div>')
    else:
        f = Ctx(uri, False)
        f.n = 1000
        body += render_flow([dict(w, **{k: v + (MENU_SHIFT if k == 'y' else 0) for k, v in w['_fpos'].items()}) if '_fpos' in w else w
                             for w in widgets], uri, f)
        d.css += f.css
    body += ''.join(shared)
    canonical = 'https://brendan-tm.com' + page_href(uri)
    ver = hashlib.sha1((open(f'{A}/site.css').read() + open(f'{A}/site.js').read()).encode()).hexdigest()[:8]
    out = (TEMPLATE.replace('/assets/site.css', f'/assets/site.css?v={ver}').replace('/assets/site.js', f'/assets/site.js?v={ver}')
           .replace('{{TITLE}}', esc(title)).replace('{{DESC}}', esc(DESC))
           .replace('{{CANONICAL}}', canonical).replace('{{CSS}}', ''.join(d.css + m.css))
           .replace('{{BODYCLASS}}', ('canvas-page home-page' if uri == 'home' else 'canvas-page') if canvas else 'flow-page')
           .replace('{{BODY}}', body))
    path = OUT if uri == 'home' else f'{OUT}/{uri}'
    os.makedirs(path, exist_ok=True)
    open(f'{path}/index.html', 'w').write(out)
    return uri


def assets():
    os.makedirs(f'{A}/fonts', exist_ok=True)
    fs = os.environ.get('FONTSOURCE', '/home/claude/fontpkgs/node_modules/@fontsource')   # npm i @fontsource/<font> for each font used
    for pkg, f in [('space-mono', 'space-mono-latin-400-normal'), ('space-mono', 'space-mono-latin-400-italic'),
                   ('space-mono', 'space-mono-latin-700-normal'), ('syne-mono', 'syne-mono-latin-400-normal'),
                   ('courier-prime', 'courier-prime-latin-700-normal')]:
        shutil.copy(f'{fs}/{pkg}/files/{f}.woff2', f'{A}/fonts/{f}.woff2')
    shutil.copy(f'{SRC}/site.js', f'{A}/site.js')
    styles = ''.join(f'.w-text .{n}{{{text_style_css(n)}}}' for n in TEXT_STYLES)
    open(f'{A}/site.css', 'w').write(open(f'{SRC}/site.css').read() + '\n/* Readymag text styles */\n' + styles + '\n')
    shutil.copy(f'{SRC}/media/favicon.png', f'{A}/favicon.png')
    for _f in ('folder-closed.png', 'folder-open.png'):
        shutil.copy(f'{SRC}/media/{_f}', f'{A}/{_f}')
    shutil.copy(f'{SRC}/media/og.jpg', f'{A}/og.jpg')
    # wordmark lettering (homepage chrome effect)
    os.makedirs(f'{A}/wordmark', exist_ok=True)
    for k in ['XEkUFB7', 'tBqdgsG', 'gldlt56', 'vuOp9b3', 'ttOKZWo', 'LRl9Sfw']:
        im = Image.open(f'{SRC}/imgur/{k}.jpg'); im.thumbnail((1600, 1600), Image.LANCZOS)
        im.save(f'{A}/wordmark/{k}.png', optimize=False)
    for k in ['m7Rsakj', 'CojvlJE', 'XFRq27E']:
        im = Image.open(f'{SRC}/imgur/{k}.jpg'); im = im.resize((480, round(im.height * 480 / im.width)), Image.LANCZOS)
        im.save(f'{A}/wordmark/{k}.png', optimize=False)
    # folder graphic for the cabinet (crop 102,125,337,242 like the original)
    im = Image.open(src_file('image-5f9cf5d2-d477-4395-9fa8-f307e7c6328e.png'))
    im = im.crop((102, 125, 102 + 337, 125 + 242))
    im.save(f'{A}/img/folder.webp', 'WEBP', quality=90)
    # CV portrait frames
    os.makedirs(f'{A}/shots', exist_ok=True)
    for k in range(1, 13):
        im = Image.open(f'{SRC}/shots/{k:06d}.png')
        im.thumbnail((700, 700))
        im.save(f'{A}/shots/{k:02d}.webp', 'WEBP', quality=85)
    # videos + posters
    os.makedirs(f'{A}/media', exist_ok=True)
    for f in os.listdir(f'{SRC}/media'):
        if f.endswith('.mp4'):
            vid = f[:-4]
            dst = f'{A}/media/{f}'
            if not os.path.exists(dst):
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{SRC}/media/{f}', '-an',
                                '-vf', "scale='min(1280,iw)':-2", '-c:v', 'libx264', '-preset', 'veryfast',
                                '-crf', '26', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst], check=True)
            im = Image.open(f'{SRC}/media/{vid}_poster.jpg'); im.thumbnail((1280, 1280))
            im.convert('RGB').save(f'{A}/media/{vid}.jpg', 'JPEG', quality=80)


if __name__ == '__main__':
    for d in ['assets/img']:
        shutil.rmtree(f'{OUT}/{d}', ignore_errors=True)
    os.makedirs(f'{A}/img', exist_ok=True)
    assets()
    for pg in PAGES:
        print('built', build_page(pg))
    # old /home/ address and a friendly 404
    os.makedirs(f'{OUT}/home', exist_ok=True)
    redirect = ('<!doctype html><meta charset="utf-8"><title>{t}</title>'
                '<meta http-equiv="refresh" content="0; url=/"><link rel="canonical" href="https://brendan-tm.com/">'
                '<a href="/">Continue to the homepage</a>')
    open(f'{OUT}/home/index.html', 'w').write(redirect.format(t=SITE))
    open(f'{OUT}/404.html', 'w').write(redirect.format(t='Page not found — ' + SITE))
    open(f'{OUT}/.nojekyll', 'w').write('')
    open(f'{OUT}/CNAME', 'w').write('brendan-tm.com\n')   # GitHub Pages custom domain
