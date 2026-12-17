#!/usr/bin/env python3
"""Build livery tokens: tokens/*.json (W3C DTCG 2025.10) -> dist/livery.css, livery-gtk.css, livery.json"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'tokens'); OUT = os.path.join(ROOT, 'dist')
THEMES = ['dark', 'light', 'high-contrast', 'night', 'oled']
PREFIX = 'livery'

def load(n): return json.load(open(os.path.join(SRC, n)))

def flatten(tree, path=(), out=None):
    out = {} if out is None else out
    for k, v in tree.items():
        if k.startswith('$'): continue
        if isinstance(v, dict) and '$value' in v: out['.'.join(path + (k,))] = v
        elif isinstance(v, dict): flatten(v, path + (k,), out)
    return out

REF = re.compile(r'^\{([^}]+)\}$')
def resolve(val, toks, seen=()):
    if isinstance(val, str):
        m = REF.match(val)
        if m:
            name = m.group(1)
            if name in seen: sys.exit('cycle at ' + name)
            if name not in toks: sys.exit('missing token ' + name)
            return resolve(toks[name]['$value'], toks, seen + (name,))
        return val
    if isinstance(val, list): return [resolve(v, toks, seen) for v in val]
    if isinstance(val, dict): return {k: resolve(v, toks, seen) for k, v in val.items()}
    return val

def num(x): return ('%g' % x)
def color(v):
    a = v.get('alpha', 1)
    if a == 1: return v['hex'].upper()
    r, g, b = (round(c * 255) for c in v['components'])
    return 'rgba(%d, %d, %d, %s)' % (r, g, b, num(a))
def dim(v): return num(v['value']) + v['unit']

def css_value(t, v):
    if t == 'color': return color(v)
    if t in ('dimension', 'duration'): return dim(v)
    if t == 'cubicBezier': return 'cubic-bezier(%s)' % ', '.join(num(x) for x in v)
    if t == 'fontFamily': return ', '.join(('"%s"' % f) if ' ' in f else f for f in (v if isinstance(v, list) else [v]))
    if t in ('number', 'fontWeight'): return num(v)
    if t == 'string': return '"%s"' % v
    if t == 'shadow':
        return ', '.join(('inset ' if s.get('inset') else '') + ' '.join([dim(s['offsetX']), dim(s['offsetY']), dim(s['blur']), dim(s['spread']), color(s['color'])]) for s in v)
    return None

def var(name): return '--%s-%s' % (PREFIX, name.replace('.', '-'))

def css_lines(name, tok, v):
    t = tok['$type']
    if t == 'typography':
        fam = css_value('fontFamily', v['fontFamily'])
        return [(var(name), '%s %s/%s %s' % (num(v['fontWeight']), dim(v['fontSize']), num(v['lineHeight']), fam)),
                (var(name + '.letter-spacing'), dim(v['letterSpacing']))]
    return [(var(name), css_value(t, v))]

def build():
    prim, sem, comp = load('primitives.json'), load('semantic.json'), load('component.json')
    themes = {t: load('themes/%s.json' % t) for t in THEMES}
    base = {}; [base.update(flatten(x)) for x in (prim, sem)]
    comp_f = flatten(comp)
    resolved = {}
    for th in THEMES:
        toks = dict(base); toks.update(flatten(themes[th])); toks.update(comp_f)
        resolved[th] = {k: (toks[k], resolve(toks[k]['$value'], toks)) for k in toks}
    themed_keys = sorted(set(flatten(themes['dark'])) | set(comp_f))
    for th in THEMES:
        if set(flatten(themes[th])) != set(flatten(themes['dark'])):
            sys.exit('theme %s does not define the same tokens as dark' % th)
    os.makedirs(OUT, exist_ok=True)

    # CSS
    head = '/* livery tokens v0.1, generated from tokens/*.json, do not edit by hand */\n'
    static = [k for k in sorted(base) if k not in themed_keys]
    L = [head, ':root {']
    for k in static:
        tok, v = resolved['dark'][k]
        for n, val in css_lines(k, tok, v): L.append('  %s: %s;' % (n, val))
    L.append('}\n')
    def block(sel, th, indent=''):
        out = [indent + sel + ' {']
        if th in ('light',): out.append(indent + '  color-scheme: light;')
        else: out.append(indent + '  color-scheme: dark;')
        for k in themed_keys:
            tok, v = resolved[th][k]
            for n, val in css_lines(k, tok, v): out.append(indent + '  %s: %s;' % (n, val))
        out.append(indent + '}')
        return out
    L += block(':root, [data-theme="dark"]', 'dark'); L.append('')
    L.append('/* follow the system unless a theme is picked */')
    L.append('@media (prefers-color-scheme: light) {')
    L += block(':root:not([data-theme])', 'light', '  '); L.append('}')
    L.append('@media (prefers-contrast: more) {')
    L += block(':root:not([data-theme])', 'high-contrast', '  '); L.append('}\n')
    for th in THEMES[1:]:
        L += block('[data-theme="%s"]' % th, th); L.append('')
    L.append('@media (prefers-reduced-motion: reduce) {\n  :root { --%s-duration-morph: 0ms; --%s-duration-content-fade: 0ms; --%s-duration-content-delay: 0ms; }\n}' % ((PREFIX,) * 3))
    open(os.path.join(OUT, 'livery.css'), 'w').write('\n'.join(L) + '\n')

    # GTK
    G = ['/* livery tokens v0.1 for GTK, generated, do not edit by hand */',
         '/* one block per theme: load the one you need, colours are @livery_<group>_<role> */']
    for th in THEMES:
        G.append('\n/* ---- %s ---- */' % th)
        for k in sorted(resolved[th]):
            tok, v = resolved[th][k]
            if tok['$type'] != 'color': continue
            if k.startswith('base.color.') and k.split('.')[-1].split('-')[0] in THEMES + ['high']: continue
            G.append('@define-color %s_%s %s;' % (PREFIX, k.replace('.', '_').replace('-', '_'), color(v)))
    open(os.path.join(OUT, 'livery-gtk.css'), 'w').write('\n'.join(G) + '\n')
    # per-theme GTK files are handier for a shell
    for th in THEMES:
        lines = ['/* livery %s theme for GTK, generated */' % th]
        for k in sorted(resolved[th]):
            tok, v = resolved[th][k]
            if tok['$type'] != 'color' or k.startswith('base.'): continue
            lines.append('@define-color %s_%s %s;' % (PREFIX, k.replace('.', '_').replace('-', '_'), color(v)))
        os.makedirs(os.path.join(OUT, 'gtk'), exist_ok=True)
        open(os.path.join(OUT, 'gtk', 'livery-%s.css' % th), 'w').write('\n'.join(lines) + '\n')

    # flat JSON
    def plain(tok, v):
        t = tok['$type']
        if t == 'color': return color(v)
        if t in ('dimension', 'duration'): return v['value']
        if t == 'typography': return {'fontFamily': v['fontFamily'], 'fontSize': v['fontSize']['value'], 'fontWeight': v['fontWeight'], 'lineHeight': v['lineHeight'], 'letterSpacing': v['letterSpacing']['value']}
        if t == 'shadow': return css_value(t, v)
        synth = tok.get('$extensions', {}).get('livery.synth')
        if synth: return {'file': v, **synth}
        return v
    J = {'version': '0.1', 'units': {'dimension': 'px', 'duration': 'ms'}, 'base': {}, 'themes': {}}
    for k in static:
        J['base'][k] = plain(*resolved['dark'][k])
    for th in THEMES:
        J['themes'][th] = {k: plain(*resolved[th][k]) for k in themed_keys}
    json.dump(J, open(os.path.join(OUT, 'livery.json'), 'w'), indent=2, ensure_ascii=False)
    print('built', len(static), 'shared +', len(themed_keys), 'themed tokens x', len(THEMES), 'themes')

if __name__ == '__main__': build()
