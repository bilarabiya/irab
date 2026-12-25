import re,json,collections
from names import load
import full as E
TX=E.text
def build():
    leave={};fix=collections.defaultdict(dict)
    for l in open('leave.txt'):
        f=l.split();s=f[0];ns=[x for x in f[1:] if x.isdigit()]
        for x in ns:leave[s,int(x)]=' '.join(f[1+len(ns):])
    for l in open('fix.txt'):
        if not l.strip():continue
        a,*r=l.rstrip('\n').split('|');s,n,i=a.split();fix[s,int(n)][int(i)]=dict(x.split('=',1) for x in r)
    out=[];used=set()
    for k,p in(('F','first.conllu'),('T','test.conllu')):
        for n,(t,e,s) in enumerate(load(p),1):
            if (k,n) in leave:continue
            O=E.full(s);z=s
            for w,o in zip(s,O):
                o['glue']=w.glue;o['al']=w.al2
                if 'verb' in o and not o['cl']:
                    pv=s[w.i-1] if w.i else None
                    q=w.i-1
                    while q>=0 and s[q].n in('س','سوف','لا','لم','لن','قد','لقد','ما') and 'name' not in O[q]:q-=1
                    if q<0 or q==0 and s[0].t=='و':o['cl']='ابتدائية لا محل لها من الإعراب'
                    elif 'part' in O[q] and('مصدري ونصب' in O[q]['part'] or O[q]['part'].startswith('لام التعليل')) or s[q].n=='كما':o['cl']='صلة الحرف المصدري لا محل لها من الإعراب'
                    elif s[q].n in('و','او','ثم') and w.r=='conj':o['cl']='معطوفة على ما قبلها'
                if o.get('part')=='حرف تحقيق' and w.i+1<len(s) and 'مضارع' in ' '.join(x.get('verb','') for x in O[w.i+1:w.i+3]):o['part']='حرف تقليل'
            for j in range(len(s)-2):
                if s[j].t==':' and s[j+1].t in '"“«':
                    g=j+2
                    if any(x.l in('قال','اضاف','صرح','اعترف') for x in s[:j]):g+=s[g].n in('س','سوف','لا','لم','قد');O[g]['note']='الجملة مقول القول في محل نصب'
            for i,c in fix.get((k,n),{}).items():
                o=O[i-1];used.add((k,n,i));o['fixed']=1
                if 'part' in c:
                    for x in('name','show','st','b','sg','verb'):o.pop(x,None)
                    o['part']=c['part']
                if 'v' in c:
                    for x in('name','show','st','b','sg','part'):o.pop(x,None)
                    o['verb']=c['v'];o.setdefault('cl',None);o.setdefault('sub',None)
                if 'n' in c:
                    for x in('verb','part','vs','sub','cl'):o.pop(x,None)
                    o['name']=o['show']=c['n'];o['sure']=1
                if 'nost' in c:
                    for x in('st','b','sg'):o.pop(x,None)
                for x in('st','b','sg','vs','sub','cl','note'):
                    if x in c:o[x]=c[x] or (None if x!='sg' else '')
                if 'd' in c:o['d']=c['d']
                o['sure']=1
                if 'name' in o and o.get('st') and 'b' not in o:o['b']='معرب'
            for q,o in zip([{}]+O,O):
                if o.get('b')=='مبني' and re.sub('[\u064b-\u0652]','',o['w'])=='ه':
                    kasr=q.get('st')=='Gen' and 'الفتحة' not in (q.get('sg') or '') or q['w'][-1:]=='ي' or q.get('part') and q['w'] in('ب','في','إلى','على')
                    o['sg']='الكسر' if kasr else 'الضم'
                if 'ناقص' in o.get('verb','') and o.get('sub'):
                    l=re.sub('[\u064b-\u0652]','',s[o['i']-1].lem);l={'كون':'كان','يزال':'زال'}.get(l,l);o['sub']=o['sub'].replace('اسم كان','اسم '+l)
                if 'verb' in o:
                    if 'مقول القول' in (o.get('note') or ''):o['cl']='مقول القول في محل نصب';o.pop('note')
                    if not o['cl']:o['cl']='ابتدائية لا محل لها من الإعراب';o['auto']=1
            out.append(dict(id=f'{k}{n}',t=t,en=e,w=O))
    return out,leave,fix,used
if __name__=='__main__':
    B,leave,fix,used=build()
    for (k,n),v in fix.items():
        for i in v:
            if (k,n,i) not in used:print('unused',k,n,i)
    c=collections.Counter()
    for s in B:
        for o in s['w']:
            if o.get('punct'):continue
            c['pieces']+=1;x=TX(o);c['doubt']+='d' in o;c['fixed']+='fixed' in o
            if 'verb' in o:c['verbs']+=1;c['noclause']+=not o['cl']
            if not o['sure'] or '؟' in x or not x:print(s['id'],o['i'],o['w'],x)
    print(len(B),len(leave),c)
    P=collections.Counter((re.sub('[\u064b-\u0652]','',o['w']),o['part']) for s in B for o in s['w'] if 'part' in o)
    print(' ¦ '.join(f'{a}={b} {n}' for (a,b),n in P.most_common()))
    print(' ¦ '.join(f"{s['id']}.{o['i']}{o['w']}" for s in B for o in s['w'] if 'verb' in o and not o['cl']))
