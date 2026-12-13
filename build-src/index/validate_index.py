"""Build-time checks for the Nomad Countries Index data (P1-4, P1-2).
Run as a script on a data.json, or call check(data) from the build. Raises SystemExit with every problem listed.

Rules
- Display text is never cut: no unbalanced brackets, no stray edge whitespace, and a display is never a shorter
  prefix of the full value it stands for.
- Every value has a source record check date in YYYY-MM-DD form, or the explicit marker "unchecked" (never a guessed date).
"""
import json, re, sys, datetime
PAIRS=[('(',')'),('[',']')]
def _flat(s): return re.sub(r'\[(.*?)\]\((.*?)\)',r'\1',s)
def _noparen(s): return re.sub(r'\s*\(.*?\)','',s)
def _balanced(s):
    return all(s.count(a)==s.count(b) for a,b in PAIRS)
def _truncated(disp,val):
    if not (isinstance(disp,str) and isinstance(val,str)): return False
    d=disp
    for p in ('Yes, ','General Route, '):
        if d.startswith(p): d=d[len(p):]; break
    refs=(val,_flat(val),_noparen(_flat(val)))
    if d in refs: return False
    return any(len(d)<len(ref) and ref.startswith(d) for ref in refs)
def _valid_date(s):
    try: datetime.date.fromisoformat(s); return len(s)==10
    except Exception: return False
def problems(data):
    out=[]
    for c in data['countries']:
        for k,v in c['values'].items():
            where='%s %s'%(c['code'],k)
            d=v.get('display')
            if isinstance(d,str):
                if d!=d.strip(): out.append('%s: display has edge whitespace: %r'%(where,d))
                if not _balanced(d): out.append('%s: display has unbalanced brackets: %r'%(where,d))
                if _truncated(d,v.get('value')): out.append('%s: display is cut short of its value: %r'%(where,d))
            lc=v.get('lastChecked')
            if lc is None: out.append('%s: no lastChecked field (use "unchecked" if the source record has no date)'%where)
            elif lc!='unchecked' and not _valid_date(lc): out.append('%s: bad lastChecked %r'%(where,lc))
    return out
def check(data):
    p=problems(data)
    if p:
        sys.stderr.write('Index data validation failed (%d problems):\n'%len(p)+'\n'.join(' - '+x for x in p[:60])+('\n ... and %d more'%(len(p)-60) if len(p)>60 else '')+'\n')
        raise SystemExit(1)
if __name__=='__main__':
    check(json.load(open(sys.argv[1],encoding='utf-8')))
    print('ok')
