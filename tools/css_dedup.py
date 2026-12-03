#!/usr/bin/env python3
"""Remove CSS declarations that can never take effect because a later (or !important) declaration
for the same property, same exact selector and same @media context always overrides them.
Files are processed in the order the page loads them. Usage: css_dedup.py out_dir file1.css file2.css ..."""
import sys, re, os, tinycss2
outdir, files = sys.argv[1], sys.argv[2:]
DEAD = set(os.environ.get('DEAD', '').split())
dead_sel = lambda m: any(re.search(r'[.#]' + re.escape(t) + r'(?![\w-])', m) for t in DEAD)
dead_rules = 0
RISKY = ('dvh', 'svh', 'lvh', 'color-mix', 'oklch', 'oklab', 'lch(', 'lab(', 'light-dark', 'cqw', 'cqi', 'cqh',
         '-webkit-', '-moz-', 'anchor', 'round(', 'mod(', 'rem(', 'abs(', 'sign(', 'text-wrap', 'balance', 'pretty')
norm_sel = lambda t: re.sub(r'\s*([>+~,])\s*', r'\1', re.sub(r'\s+', ' ', t.strip()))
sheets, decls = [], []
ITEMS, SUB = {}, {}  # decl: dict(file, rule, idx, ctx, members, prop, imp, value, order)
order = 0
def walk(rules, ctx, fi):
    global order
    for r in rules:
        if r.type == 'qualified-rule':
            sel = norm_sel(tinycss2.serialize(r.prelude)); members = sel.split(',') if '(' not in sel else [sel]
            items = tinycss2.parse_blocks_contents(r.content)
            ITEMS[id(r)] = items
            for i, d in enumerate(items):
                if d.type == 'declaration':
                    decls.append(dict(rule=r, item=d, ctx=ctx, members=members, prop=d.lower_name, imp=d.important,
                                      value=tinycss2.serialize(d.value).strip(), order=order)); order += 1
        elif r.type == 'at-rule' and r.lower_at_keyword in ('media', 'supports') and r.content is not None:
            sub = tinycss2.parse_rule_list(r.content); SUB[id(r)] = sub
            walk(sub, ctx + (r.lower_at_keyword + ' ' + re.sub(r'\s+', ' ', tinycss2.serialize(r.prelude).strip()),), fi)
for fi, f in enumerate(files):
    rules = tinycss2.parse_stylesheet(open(f, encoding='utf8').read()); sheets.append(rules); walk(rules, (), fi)
win = {}
for d in decls:
    for s in d['members']:
        k = (d['ctx'], s, d['prop']); w = win.get(k)
        if w is None or d['imp'] or not w['imp']: win[k] = d
removed = set(); kept_for_risk = 0
for d in decls:
    if all(win[(d['ctx'], s, d['prop'])] is not d for s in d['members']):
        winners = [win[(d['ctx'], s, d['prop'])] for s in d['members']]
        if any(any(x in w['value'].lower() for x in RISKY) or w['prop'].startswith('-') for w in winners) or \
           any(w['rule'] is d['rule'] and w['value'] != d['value'] for w in winners):
            kept_for_risk += 1; continue          # keep fallbacks / possibly-unsupported values
        removed.add(id(d['item']))
def rebuild(rules):
    out = []
    global dead_rules
    for r in rules:
        if r.type == 'qualified-rule' and DEAD:
            sel = tinycss2.serialize(r.prelude)
            if '(' not in sel:
                mem = [m for m in sel.split(',')]
                live = [m for m in mem if not dead_sel(m)]
                if not live: dead_rules += 1; continue
                if len(live) < len(mem):
                    r.prelude = tinycss2.parse_component_value_list(','.join(live).strip() + ' ')
        if r.type == 'qualified-rule' and id(r) in ITEMS and any(id(x) in removed for x in ITEMS[id(r)]):
            keep = [x for x in ITEMS[id(r)] if x.type == 'declaration' and id(x) not in removed]
            if not keep: continue  # whole rule overridden
            body = ';'.join(tinycss2.serialize([x]).strip() for x in keep)
            out.append(tinycss2.serialize(r.prelude).rstrip() + '{' + body + '}')
        elif r.type == 'at-rule' and id(r) in SUB:
            inner = rebuild(SUB[id(r)])
            if not inner.strip(): continue
            out.append('@' + r.at_keyword + tinycss2.serialize(r.prelude) + '{' + inner + '}')
        else:
            out.append(tinycss2.serialize([r]))
    return ''.join(out)
for f, rules in zip(files, sheets):
    txt = rebuild(rules); open(os.path.join(outdir, os.path.basename(f)), 'w', encoding='utf8').write(txt)
    src = open(f, encoding='utf8').read()
    print(os.path.basename(f), len(src), '->', len(txt), '| !important', src.count('!important'), '->', txt.count('!important'))
print('dead rules removed', dead_rules); print('declarations', len(decls), 'removed', len(removed), 'kept (fallback/risky)', kept_for_risk)
