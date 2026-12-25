import re,sys,collections
def load(p):
    s=[];t=e=''
    for l in open(p,encoding='utf-8'):
        l=l.rstrip('\n')
        if l.startswith('# text ='):t=l[9:]
        elif l.startswith('# text_en'):e=l[12:]
        elif not l:
            if s:yield t,e,s
            s=[]
        elif l[0]!='#':
            f=l.split('\t')
            if f[0].isdigit():s.append(W(f))
bare=lambda x:re.sub('[\u064b-\u0652\u0670`ـ]','',x)
norm=lambda x:re.sub('[أإآ]','ا',bare(x))
class W:
    def __init__(w,f):
        w.i=int(f[0])-1;w.t=bare(f[1]);w.form=f[1];w.lem=f[2];w.glue='SpaceAfter=No' in f[9];w.att=False;w.tan=f[1].endswith(('ٌ','ٍ'));w.l=norm(f[2]);w.p='ADJ' if f[3]=='VERB' and w.tan else f[3];w.x=f[4];w.f=dict(a.split('=') for a in f[5].split('|') if '=' in a);w.h=int(f[6])-1;w.r=f[7]
        w.c=w.f.get('Case');w.n=norm(f[1]);w.al2=w.n.startswith('ال') and len(w.n)>4;w.al=w.n.startswith('ال') and w.p in('NOUN','ADJ','PROPN','NUM') and len(w.n)>4
S=lambda x:set(norm(x).split())
JAR=S('م من إلى عن على في ب ل ك حتى منذ مذ رب إلي علي')
INNA=S('إن أن لكن لعل ليت لأن')
KANA=S('كان ليس أصبح صار ظل بات أضحى أمسى مازال زال فتئ دام كون يكون تكون كانت ليست يعود')-S('يعود')
ZANNA=S('اعتبر عد جعل ظن حسب سمى وجد رأى أعد ترك منح أعطى عين انتخب دعا أسمى سمي سمّى أعد عد يعد ألبس بقي')
TIME=S('يوم عام سنة شهر أسبوع ساعة صباح مساء ليلة ليل نهار الآن اليوم أمس غد دقيقة فترة لحظة حين حينما عندما عند بعد قبل أثناء خلال طوال طيلة بينما بداية مهما_ إبان وقتما حيثما قبيل بعيد قرن عقد أحيان أحيانا دائما دوما أبدا حاليا سابقا لاحقا مؤخرا حديثا قريبا غالبا عادة قرابة ثانية وقت أول أخيرا بعدما قبلما')
PLACE=S('فوق تحت أمام وراء خلف بين داخل خارج حول ضمن شمال جنوب شرق غرب قرب بجانب حوالي قبالة صوب تلقاء ثمة هنا هناك هنالك وسط عبر لدى تجاه نحو ضد مع حيث جنب مقابل دون أسفل أعلى')
MUTLAQ=S('جيدا بتاتا قطعا طبعا أيضا جدا حقا خاصة تماما فعلا وفقا جراء بدلا نتيجة نظرا علاوة فضلا مثلا مطلقا مجددا جزئيا كليا تقريبا خصوصا عموما نوعا بدءا مرة مرتين مرات كثيرا قليلا')
PARTADV=S('ربما سرعان لم لا لن ليس قد فقط ما هل س سوف لماذا أين متى إلا أي أيضا نعم كلا بل ثم فحسب إذا لذا هكذا كما لذلك')
FASL=S('هو هي هم هما هن أنا نحن أنت أنتم أنتن')
NOTN=S('أ و ف إلا كما مما أن لكن إذا كي لكي حتى لو إن كأن لعل لولا إما سواء بل أما ما إذ لأن كلما أنما إنما بما فيما')
def nominal(w):
    if w.p in('NOUN','ADJ','PROPN','NUM','PRON'):return True
    if w.p=='SYM':return w.t=='%'
    if w.n=='غير' and w.p!='VERB':return True
    if w.p=='DET':return True
    if w.p=='ADV':return w.n not in PARTADV or w.n=='ايضا'
    if w.p=='ADP':return w.n not in JAR and w.n not in NOTN
    return False
class Sent:
    def __init__(z,s):
        z.s=s;z.k=collections.defaultdict(list)
        for w in s:z.k[w.h].append(w)
        z.memo={}
        for a,b in zip(s,s[1:]):
            if b.x=='PRP' and a.glue and a.p not in('PUNCT','CCONJ') and a.t not in('ف','و'):b.att=True
            if a.t=='ل' and a.glue and b.t[:1]=='ل' and b.p!='VERB' and not b.x=='PRP' and not norm(b.l).startswith('ل'):b.al=b.al2=True
    def comma(z,w):return w.i>0 and z.s[w.i-1].t==','
    def prev(z,w,skip=True):
        i=w.i-1
        while i>=0 and z.s[i].p=='PUNCT' and z.s[i].t in '"“”«»(' :i-=1
        return z.s[i] if i>=0 else None
    def next(z,w):
        i=w.i+1
        while i<len(z.s) and z.s[i].p=='PUNCT' and z.s[i].t in '"“”«»(':i+=1
        return z.s[i] if i<len(z.s) else None
    def role(z,w):
        if w.i not in z.memo:
            z.memo[w.i]=('؟',0);z.memo[w.i]=z.find(w)
        return z.memo[w.i]
    def before(z,w,words,span=3,stop=True):
        for j in range(w.i-1,max(-1,w.i-1-span),-1):
            q=z.s[j]
            if q.n in words or q.l in words:return q
            if stop and (q.p in('VERB','ADP','SCONJ','CCONJ') or q.t in ',.:'):return None
        return None
    def governor(z,h):
        g=[x for x in z.k[h.i] if x.r in('cop','aux') or x.l in KANA and x.i<h.i and x.p in('AUX','VERB') or x.n in S('ليس ليست ليسوا') and x.i<h.i]
        return g[0] if g else None
    def find(z,w):
        p,n=z.prev(w),z.next(w);h=z.s[w.h] if w.h>=0 else None
        prep=lambda q:q and q.p=='ADP' and q.n not in NOTN
        if w.n=='غير' and n and n.n=='ان':return('منصوب على الاستثناء',1)
        if w.p=='ADP' and w.n in S('مثل غير سوى') or w.n in S('غير سوى') and w.p!='VERB':
            if p and p.p=='ADP' and p.n in JAR:return('اسم مجرور',1)
            if w.n=='سوي':return('مستثنى',1)
            v=z.next(w)
            if w.n=='غير' and z.comma(w):return('نعت',1)
            if w.n=='غير' and v and not(p and p.p in('NOUN','ADJ')) :return z.bydep(w,z.s[v.h] if v.h>=0 else None,p,n,v)
            return('نعت',1) if p and p.p in('NOUN','ADJ','PROPN','PRON') or p and p.t==',' else('حال',0)
        if p and p.n in S('غير سوى') and w.p in('ADJ','NOUN'):return('مضاف إليه',1)
        if w.n=='غير' and n and n.n=='ان':return('منصوب على الاستثناء',1)
        if w.n=='مهما' and not w.form.endswith(('اً','ًا')):return('اسم شرط',0)
        if w.n=='كذلك':return('جار ومجرور',1)
        if w.n in S('فحسب فقط'):return('؟',0)
        if w.n=='مع' and p and p.n=='حتي':return('ظرف مكان',1)
        if p and p.p in('ADP','PART') and p.n in JAR and not(p.p=='PART' and p.n!='ل'):return('اسم مجرور',1)
        if w.n in S('وحد') and n and n.x=='PRP':return('حال',1)
        if w.n in FASL and w.x=='PRP' and not w.att:
            if p and p.p in('NOUN','PROPN','PRON') and n and n.al and h and n.c!='Gen':return('ضمير فصل',1)
            return('مبتدأ ثان' if p and p.p in('NOUN','PROPN','ADJ') and z.memo.get(p.i) and any(z.memo.get(j,('',))[0]=='مبتدأ' for j in range(w.i)) and not any(q.t in ',.:' or q.p in('VERB','CCONJ') for q in z.s[:w.i]) else 'مبتدأ',1)
        if p and p.n=='لا' and p.i and z.s[p.i-1].n=='ب' and w.p in('NOUN','ADJ'):return('اسم مجرور',1)
        if p and p.n=='لا' and p.p=='PART' and w.p in('NOUN','ADJ') and not w.al and w.c!='Nom' and w.r!='conj':return('اسم لا',1)
        if w.n in S('خارج داخل') and w.p in('NOUN','ADV','ADP') and p and p.p!='ADP':return('ظرف مكان',1)
        if p and p.n in S('حوالي قرابة قبيل'):return('مضاف إليه',1)
        if p and p.n=='شبه' and w.i-p.i==1:return('مضاف إليه',1)
        if w.n=='شبه' and p and p.p in('PROPN','NOUN') and w.c!='Gen' and n and n.p=='ADJ':return('نعت',1)
        if w.n in S('عشر عشرة') and p and(p.p=='NUM' or p.al2 and p.p=='ADJ' or p.f.get('NumType')):return('جزء من العدد المركب',1)
        if w.n in S('مباشرة سوية معا') and w.p=='ADV':return('حال',1)
        if w.n in S('استنادا احتراما خوفا رغبة سعيا'):return('مفعول لأجله',0)
        if w.p=='ADP' or w.p=='ADV' and w.r not in('nsubj','obj'):
            if prep(p):return('مضاف إليه',1)
            if w.n in PLACE or w.l in PLACE:return('ظرف مكان',1)
            if w.n in MUTLAQ:return('مفعول مطلق',1)
            if w.n in TIME or w.l in TIME:return('ظرف زمان',1)
            if w.n in S('أكثر أقل') and w.p=='ADV':return('مفعول مطلق',0)
            if w.p=='ADV' and w.form.endswith(('ً','ًا','اً')) :return('حال',1) if w.n.endswith('يا') else('مفعول مطلق',1)
            if w.p=='ADP' and w.n in S('مثل غير سوى'):return('بحسب موقعه',0)
            return('ظرف',0)
        if w.p=='PRON' and w.x in('PRP','EX') and (w.att or w.n not in FASL):
            if not p:return('؟',0)
            if p.p in('VERB','AUX'):return('اسم كان',1) if p.l in S('ليس كان') else('مفعول به',1)
            if p.n in INNA or p.t=='كأن':return('اسم إن',1)
            return('مضاف إليه',1)
        if prep(p):return('مضاف إليه',1)
        if w.r=='flat':return('جزء من الاسم',1)
        d=re.fullmatch('[0-9]+',p.t) if p else None
        if p and p.p=='NUM' and re.fullmatch('[0-9.,]+',p.t) and not re.fullmatch('[0-9.,]+',w.t) and (w.p=='NOUN' or w.n in S('ألف مليون مليار')) and not re.search('[A-Za-z]',w.t):
            m=int(p.t)%100 if d else 1
            return('تمييز',1) if m in(1,2) or 11<=m<=99 else('مضاف إليه',1)
        if w.n in S('عشر عشرة') and p and p.p=='NUM':return('جزء من العدد المركب',1)
        if p and p.p in('NOUN',) and p.n=='دون' and False:pass
        if w.n=='كيف':return('حال',1)
        if p and p.r=='cc' and w.r=='conj' and w.p not in('VERB',):
            if any(x.r.startswith('nsubj') for x in z.k[w.i]) and h.p=='VERB':return z.pred(w)
            return('معطوف',1)
        if w.x=='REL' and w.n not in S('ما من') or w.n in S('الذي التي الذين اللذان اللذين اللتان اللتين اللواتي اللاتي'):
            if p and (p.p in('NOUN','ADJ','PROPN','X') or p.t==','or p.n in S('و أو') and w.r!='conj' or p.p=='PRON' or p.p=='NUM'):return('نعت',1)
            if p and p.p=='VERB':return z.bydep(w,h,p,n)
            return z.bydep(w,h,p,n)
        q=p
        if w.p in('NOUN','PROPN','ADJ') and w.al and q and (q.x=='PDEM' and q.p!='NOUN' or q.n in S('هذا هذه هذان هذين ذلك تلك هؤلاء أولئك')) and q.h==w.i:return('بدل',1)
        if w.p=='ADJ' or w.p=='NOUN' and w.r in('acl','amod') or w.x in('VBN',):
            a=z.naat(w)
            if a and p and p.n in FASL and z.role(p)[0]=='ضمير فصل':return('خبر',1)
            if a and w.n.startswith('الاكثر') and p and p.p=='VERB':a=None
            if a:return a
        if q and q.p in('NUM','DET','ADJ','NOUN','ADV') and not q.al and w.p!='NUM':
            if w.c=='Acc' and w.f.get('Definite')!='Def' and (q.p=='NUM' or q.n in S('الأكثر الأقل الأشد') or q.n in S('أكثر أقل أشد أعلى أفضل أكبر عشر عشرة مليون ألف') or q.x=='JJR') :return('تمييز',1)
            if q.h==w.i and (w.c=='Gen' or w.p=='PROPN' or not w.c) and q.r in('nummod','det','amod','advmod','case','det:predet'):return('مضاف إليه',1)
        if w.c=='Gen' and q and q.p in('NOUN','ADJ','NUM','DET','ADV','PROPN') and not(q.al and q.p!='ADJ'):
            if w.p!='ADJ' or w.r in('nmod','obl'):return('مضاف إليه',1)
        for d in(1,2):
            j=w.i+d
            if j<len(z.s) and w.h==j and w.r in('nummod','det','amod','advmod','det:predet') and z.s[j].i>w.i:
                m=z.s[j];return z.bydep(w,z.s[m.h] if m.h>=0 else None,p,n,m)
        return z.bydep(w,h,p,n)
    def naat(z,w):
        cand=[]
        j=w.i-1;steps=0
        while j>=0 and steps<9:
            q=z.s[j];steps+=1
            if q.p in('VERB','SCONJ') or q.t in '.:;':break
            if q.p in('NOUN','PROPN') or q.p=='ADV' and q.al2 or q.p=='ADJ' and q.i!=w.i and q.r not in('amod',):
                same=(not q.c or not w.c or q.c==w.c);d=w.al==(q.al2 or q.p=='PROPN' or (j+1<len(z.s) and z.s[j+1].x=='PRP') or (j+1<len(z.s) and z.s[j+1].al and z.s[j+1].c=='Gen' and z.s[j+1].p in('NOUN','PROPN')))
                if same and (d or w.h==q.i and w.r=='amod') and (w.h==q.i or steps<=2):return('نعت',1)
            j-=1
        return None
    def pred(z,w):
        g=z.governor(w)
        if g and g.i<w.i:return('خبر كان',1)
        sub=[x for x in z.k[w.i] if x.r.startswith('nsubj')]
        if sub:
            r=z.role(sub[0])[0]
            if r=='اسم إن':return('خبر إن',1)
            if r=='اسم كان':return('خبر كان',1)
            return('خبر',1)
        if w.c=='Acc':return('خبر كان',0) if z.before(w,KANA,6,False) else('؟',0)
        b=z.prev(w)
        if b and (b.n in FASL or b.x=='PDEM' and not w.al):return('خبر',1)
        return('مبتدأ' if w.i<3 else 'خبر',0)
    def inna(z,w,span=8):
        if w.c=='Nom' and not(z.prev(w) and z.prev(w).x=='PRP'):return False
        for j in range(w.i-1,max(-1,w.i-1-span),-1):
            q=z.s[j]
            if q.n in INNA and q.p!='AUX' or q.t=='كأن':return z.gap(j,w) or j==w.i-1 or w.c=='Acc' or w.i-j<=2
            if q.p in('VERB','AUX') or q.t in ',.:':return False
        return False
    def gap(z,j,w):
        m=z.s[j+1:w.i];return w.c!='Gen' and 0<len(m)<=3 and m[0].p in('ADP','ADV') and all(x.p in('ADP','PRON','ADV','DET') for x in m)
    def same(z,w,h):
        a=[c for c in h.l if c not in 'اويتنسم'];return len(a)>1 and h.p in('VERB','ADJ','NOUN') and re.search('.*'.join(map(re.escape,a)),w.l) is not None and w.l[:1]!='م' and w.i>h.i
    def subj(z,w,h):
        q=z.prev(w)
        if h and q and q.i==h.i and h.p=='NOUN' and not h.al and w.c!='Nom':return('مضاف إليه',1)
        if not h:return('مبتدأ',0)
        if z.inna(w):return('اسم إن',1)
        g=z.governor(h)
        if h.p in('VERB','AUX'):
            if w.i<h.i:
                if g and g.i<w.i:return('اسم كان',1)
                return('مبتدأ',1)
            if h.l in KANA:return('اسم كان',1)
            return('نائب فاعل',1) if w.r=='nsubj:pass' or h.f.get('Voice')=='Pass' else('فاعل',1)
        if g and g.i<w.i:return('اسم كان',1)
        return('مبتدأ',1)
    def bydep(z,w,h,p,n,m=None):
        x=z.dep(w,h,p,n,m)
        g=z.before(w,KANA,3)
        if w.c=='Nom' and x[0] in('خبر كان','مبتدأ') and g and g.p in('VERB','AUX') and g.i==w.i-1:return('اسم كان',1)
        if x[0] in('مبتدأ','خبر') and w.c=='Acc' and z.inna(w):return('اسم إن',1)
        if x[0]=='مبتدأ' and p and p.x=='PDEM' and not w.al and w.c=='Nom':return('خبر',1)
        if x[0]=='خبر' and w.c=='Acc':return('خبر كان',1)
        return x
    def dep(z,w,h,p,n,m=None):
        r=(m or w).r;hw=h
        if r.startswith('nsubj'):
            old=w.r;w.r=r;x=z.subj(w,h);w.r=old;return x
        if r=='conj':return('معطوف',1)
        if r in('obj','iobj'):
            if h and h.l in KANA:return('خبر كان',1)
            if h and h.f.get('Voice')=='Pass' and h.l in ZANNA:return('مفعول به ثان',1)
            return('مفعول به',1)
        if r=='root' or r in('ccomp','parataxis','acl:relcl','advcl','csubj','acl','xcomp','advcl:pred') and any(x.r.startswith('nsubj') or x.r=='cop' for x in z.k[(m or w).i]):return z.pred(m or w)
        if r=='xcomp' and w.c=='Acc' and z.inna(w):return('اسم إن',1)
        if r=='xcomp' or r=='ccomp' and w.c=='Acc':
            if h and h.l in KANA:return('خبر كان',1)
            if h and h.l in ZANNA:return('مفعول به ثان',1)
            return('حال',1) if w.p=='ADJ' else('مفعول به',0)
        if r=='appos':return('بدل',1)
        if r=='vocative':return('منادى',1)
        if w.n in MUTLAQ or w.l in MUTLAQ:return('مفعول مطلق',1)
        if (w.l in TIME or w.n in TIME or m and (m.l in TIME or m.n in TIME)) and (w.c=='Acc' or not w.c or w.p=='ADV'):return('ظرف زمان',1)
        if (w.l in PLACE) and w.c=='Acc':return('ظرف مكان',1)
        if r in('nmod','det','nummod','obl','obl:tmod','compound','dep'):
            if p and p.p in('NOUN','NUM','PROPN','ADV','DET') and w.c in(None,'Gen'):
                if p.al and w.p in('PROPN','NOUN'):return('بدل',1)
                return('مضاف إليه',1)
            if w.x=='PDEM':return('نعت',1) if p and p.al else('؟',0)
            if h and w.c and h.c==w.c and w.i-h.i<8 and w.i>h.i:return('بدل',0)
        if w.x=='PRP' and w.n in FASL:return('ضمير فصل',1) if n and n.al else('مبتدأ',1)
        if w.p=='NUM' and re.fullmatch('[0-9]{4}',w.n):return('مضاف إليه',1)
        if w.c=='Acc':
            if z.inna(w):return('اسم إن',1)
            if w.f.get('Definite')!='Def' and any(q.x=='JJR' or q.n in S('أكثر أقل أشد') for q in z.s[max(0,w.i-3):w.i]):return('تمييز',1)
            if h and z.same(w,h):return('مفعول مطلق',1)
            if w.p=='ADJ' or w.x=='VBN' or w.l[:1]=='م' and w.f.get('Definite')=='Ind' and w.p=='NOUN' and h and h.p=='VERB':return('حال',1)
            if h and h.p=='VERB' and h.l in KANA:return('خبر كان',0)
            return('مفعول لأجله أو مطلق أو حال',0)
        if w.c=='Nom':return('مبتدأ',0)
        if w.c=='Gen':return('مضاف إليه',0)
        return('؟',0)

def state(r):
    if r in('مبتدأ','مبتدأ ثان','خبر','فاعل','نائب فاعل','اسم كان','خبر إن'):return 'Nom'
    if r in('اسم مجرور','مضاف إليه'):return 'Gen'
    if r in('مفعول به','مفعول به ثان','خبر كان','اسم إن','تمييز','حال','مفعول مطلق','ظرف زمان','ظرف مكان'):return 'Acc'
def clash(w,r):return bool(w.c and w.p!='PRON' and state(r) and state(r)!=w.c)
