import json,re,os,sys,hashlib
R=os.path.dirname(os.path.abspath(__file__));os.chdir(R+'/rules');sys.path.insert(0,'.')
import base
from full import text
B,leave,fix,_=base.build()
J=re.compile('[بتثجحخسشصضطظعغفقكلمنهيئـ][\u064b-\u0652]*$')
ar=lambda x:x.replace(',','،').replace('?','؟').replace(';','؛')
ids=json.load(open('../data/ids.json')) if os.path.exists('../data/ids.json') else {}
for s in B:
    if s['id'] not in ids:ids[s['id']]=max(ids.values(),default=0)+1
json.dump(ids,open('../data/ids.json','w'))
batches=json.load(open('../data/batches.json'))
EASY={'حرف جر','حرف عطف','حرف نفي','حرف استقبال','حرف استفهام','حرف نفي وجزم','حرف نفي ونصب'}
rev=lambda x:hashlib.sha256(x.encode()).hexdigest()[:6]
out=[];index={};n=0
for s in B:
    W=[];O=s['w']
    for j,o in enumerate(O):
        d=dict(w=ar(o['w']) if o.get('punct') else o['w'])
        if o['glue']:d['g']=1
        if not o.get('punct'):
            n+=1;w=o['w'];p=O[j-1] if j else None;q=O[j+1] if j+1<len(O) else None
            if p and p['glue'] and p['w']=='ل' and w[0]=='ل' and 'name' in o and o['al']:w='ا'+w
            if o['glue'] and q and not q.get('punct') and J.search(w):w+='ـ'
            if p and p['glue'] and not p.get('punct') and ('st' in p or 'verb' in p or 'part' in p) and w in('ه','ها','هم','هما','نا','ك','كم','ي') and J.search(p['w']):w='ـ'+w
            x=text(o).replace(' | ','، ').replace('، الجملة ابتدائية','، والجملة ابتدائية').replace('، الجملة','، والجملة')
            kind=re.sub(r'^(اسم|خبر) (كان|أصبح|ظل|بات|صار|زال|ليس|فتئ)$',r'\1 كان',re.sub(r'^(اسم|خبر) (إن|أن|لكن|كأن)( مؤخر)?$',r'\1 إن',o['name'])) if 'name' in o else 'فعل' if 'verb' in o else 'حرف'
            kind=re.sub(r'^اسم استفهام: ','',kind);kind=re.sub(r' \(.*|(?<=جار ومجرور) .*| للخطاب.*','',kind)
            i=f"{ids[s['id']]}.{o['i']}"
            d.update(i=i,s=w,x=x,k=kind,t='n' if 'name' in o else 'v' if 'verb' in o else 'p',r=rev(x))
            if o.get('note'):d['n']=o['note']
            if o.get('d'):d['d']=o['d']
            if not('part' in o and o['part'] in EASY or kind=='جزء من الاسم'):d['q']=1;index[i]=d['r']
        W.append(d)
    out.append(dict(n=ids[s['id']],b=1,w=W))
out.sort(key=lambda s:s['n'])
checks=json.load(open('../data/checks.json')) if os.path.exists('../data/checks.json') else []
by={w['i']:w for s in out for w in s['w'] if 'i' in w}
C=[]
for c in checks:
    w=by[c['word']];C.append(dict(i='c'+c['word'],of=c['word'],x=c.get('shown') or w['x'],a='no' if c.get('shown') else 'yes'))
data=dict(sentences=out,checks=C,batches=batches,left=len(leave))
D=lambda x,p,**k:open(p,'w').write(json.dumps(x,ensure_ascii=False,separators=(',',':'),**k)+'\n')
D(data,'../data/irab.json')
D(dict(words=index,checks={c['i']:c['a'] for c in C}),'../service/src/index.json')
print(len(out),'sentences',n,'pieces',len(index),'asked',sum('d' in w for s in out for w in s['w']),'doubtful',len(C),'checks')
import collections
print(collections.Counter(w['k'] for s in out for w in s['w'] if 'q' in w).most_common())
