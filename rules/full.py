import sys,re,collections,json
from names import *
import names
D='\u064b-\u0652\u0670`'
AR={'Nom':'مرفوع','Acc':'منصوب','Gen':'مجرور'}
FOLLOW={'نعت','بدل','معطوف','توكيد'}
MAB=S('هذا هذه ذلك تلك هؤلاء أولئك الذي التي الذين من ما ماذا متى أين كيف حيث هنا هناك هنالك ثمة الآن منذ إذ إذا عندما حينما بينما ذا وقتما حيثما ها هكذا')
NOTDIP=S('محمد علي نوح لوط هود زيد حسن حسين خالد سعد سعيد جمال سالم صالح لبنان_ أحد')
DIPLUR=S('أصدقاء علماء زعماء رؤساء وزراء خبراء أعضاء_ شركاء أنبياء أغنياء خلفاء شعراء سفراء مدراء أشياء حلفاء عملاء قدماء أقرباء أطباء شهداء رفقاء نبلاء فقراء أبرياء آخر_')
def stateof(z,w,r,seen=()):
    s=names.state(r)
    if r in('خبر إن','نائب فاعل'):s='Nom'
    if r in('مفعول لأجله','منصوب على الاستثناء','ظرف','خبر كان','مفعول به ثان','مفعول لأجله أو مطلق أو حال','مستثنى','اسم لا'):s='Acc'
    if s:return s
    if r=='جزء من الاسم':return None
    if r in FOLLOW:
        if w.c:return w.c
        h=z.s[w.h] if w.h>=0 else None
        if h and h.i<w.i and h.i not in seen:
            a=z.full.get(h.i)
            if a and a[0]:return stateof(z,h,a[0],seen+(w.i,))
        for j in range(w.i-1,-1,-1):
            q=z.s[j]
            if q.p in('NOUN','PROPN') and z.full.get(j,(0,))[0]:return stateof(z,q,z.full[j][0],seen+(w.i,)) if j not in seen else None
    return w.c
def sign(z,w,st,r):
    n=w.n;t=w.t;lem=w.lem;nx=z.s[w.i+1] if w.i+1<len(z.s) else None;num=w.f.get('Number')
    if r=='اسم لا':return 'مبني','الفتح'
    if n in S('قبل بعد') and w.i and z.s[w.i-1].p=='ADP' and not(nx and (nx.x=='PRP' or z.full.get(nx.i,('',))[0]=='مضاف إليه' or nx.t in('أن','ما'))):return 'مبني','الضم'
    if n=='قط':return 'مبني','الضم'
    if nx and z.full.get(nx.i,('',))[0]=='جزء من العدد المركب':return 'مبني','الفتح'
    if r=='جزء من العدد المركب':return 'مبني','الفتح' if n.startswith('عشر') else '؟'
    if w.p=='PRON' and w.x in('PRP','EX') :return 'مبني',''
    if n in S('هذان هذين هاتان هاتين اللذان اللذين اللتان اللتين') or w.n in S('هذين هذان'):return 'معرب',{'Nom':'الألف','Acc':'الياء','Gen':'الياء'}[st]
    if n in MAB or w.x in('PDEM','REL','WP') :return 'مبني',''
    if n in S('عند بعد قبل بين') and False:return
    if re.fullmatch('[0-9.,/ %]+',t) or re.search('[A-Za-z0-9]',t):return 'رقم',''
    if nx and nx.x=='PRP' and nx.n in('ي',):return 'معرب',{'Nom':'الضمة المقدرة','Acc':'الفتحة المقدرة','Gen':'الكسرة المقدرة'}[st]+' منع من ظهورها اشتغال المحل بحركة المناسبة'
    if n in S('أبو أخو حمو ذو فو أبا أخا ذا أبي أخي ذي') and (n in S('ذو ذا ذي') or nx and(nx.x=='PRP' or z.full.get(nx.i,('',))[0]=='مضاف إليه')):return 'معرب',{'Nom':'الواو','Acc':'الألف','Gen':'الياء'}[st]
    dual=num=='Dual' or n in S('اثنان اثنين اثنتان اثنتين مئتان مئتين مرتين كلاهما')
    if dual and re.search('(ان|ين|ا|ي)$',n):return 'معرب',{'Nom':'الألف','Acc':'الياء','Gen':'الياء'}[st]
    if re.fullmatch('(ال)?(عشر|ثلاث|اربع|خمس|ست|سبع|ثمان|تسع)(ون|ين)',n):return 'معرب',{'Nom':'الواو','Acc':'الياء','Gen':'الياء'}[st]+' (ملحق بجمع المذكر السالم)'
    ll=names.norm(lem)
    if (num=='Plur' or w.al) and re.search('(ون|ين)$',n) and not re.search('[يو]ن$',ll) and re.sub('^ال','',n)[:-2]==re.sub('^ال','',ll) or num=='Plur' and re.search('(ون|ين)$',n) and not re.search('[يو]ن$',ll) and n not in S('قوانين ملايين') and re.sub('^ال','',n)[:-2][:2]==ll[:2]:return 'معرب',{'Nom':'الواو','Acc':'الياء','Gen':'الياء'}[st]
    if num=='Plur' and nx and re.search('[وي]$',n) and not re.search('[يو]$',ll) and re.sub('^ال','',n)[:3]==ll[:3] and(nx.x=='PRP' or z.full.get(nx.i,('',))[0]=='مضاف إليه') and len(n)>=len(ll):return 'معرب',{'Nom':'الواو','Acc':'الياء','Gen':'الياء'}[st]
    if n in S('سنوات') or n.endswith('ات') and num=='Plur' and not ll.endswith('ات') and n not in S('أصوات أوقات أموات أبيات الأصوات الأوقات الأبيات'):
        return 'معرب',{'Nom':'الضمة','Acc':'الكسرة نيابة عن الفتحة','Gen':'الكسرة'}[st]
    if re.search('[ىا]$',t) and not(st=='Acc' and re.search('ا$',t) and w.f.get('Definite')=='Ind' and not ll.endswith('ا')) and not w.form.endswith(('اً','ًا')):
        if ll.endswith('ي') and False:pass
        dip=st=='Gen' and not w.al and (w.p in('PROPN','X') or n.endswith('يا') or ll.endswith('ى') or len(n)>4) and z.nomudaf(w)
        return 'معرب',{'Nom':'الضمة المقدرة للتعذر','Acc':'الفتحة المقدرة للتعذر','Gen':'الفتحة المقدرة للتعذر لأنه ممنوع من الصرف' if dip else 'الكسرة المقدرة للتعذر'}[st]
    manq=n.endswith('ي') and 'ّ' not in lem[-3:] and (re.search('ِي$',lem) or n in S('أراضي الأراضي أيدي الأيدي أغاني الأغاني مباني المباني ضواحي نواحي ليالي معاني المعاني الثاني ثاني ثماني حوالي')) and w.p not in('PROPN','X')
    if manq and n!=S('') :
        if st!='Acc':return 'معرب',{'Nom':'الضمة','Gen':'الكسرة'}[st]+' المقدرة للثقل'
        return 'معرب','الفتحة'
    if w.form.endswith('ٍ') and re.search('ِي$',lem) and 'ّ' not in lem[-3:] or n in S('أيد أغان أراض معان قاض ماض مبان نواد ليال'):
        return 'معرب',{'Nom':'الضمة المقدرة على الياء المحذوفة','Gen':'الكسرة المقدرة على الياء المحذوفة','Acc':'الفتحة'}[st]
    if w.p in('PROPN','X') and re.search('[يو]$',n) and (not w.al or n.endswith('و')) and w.lem[-1:]!='ّ':
        return 'معرب',{'Nom':'الضمة المقدرة','Acc':'الفتحة المقدرة' if n.endswith('و') else 'الفتحة','Gen':'الكسرة المقدرة' if w.al else 'الفتحة المقدرة لأنه ممنوع من الصرف' if n not in S('علي') else 'الكسرة'}[st]
    if st=='Gen' and not w.al and z.nomudaf(w) and z.diptote(w):return 'معرب','الفتحة نيابة عن الكسرة لأنه ممنوع من الصرف'
    return 'معرب',{'Nom':'الضمة','Acc':'الفتحة','Gen':'الكسرة'}[st]
def nomudaf(z,w):
    for j in(w.i+1,):
        if j<len(z.s):
            q=z.s[j]
            if q.x=='PRP':return False
            if z.full.get(j,('',))[0]=='مضاف إليه':return False
    return True
def diptote(z,w):
    n=w.n;t=w.t
    if n=='اخر' and w.t=='آخر' or n in S('تشرين كانون نيسان أيلول آذار أيار حزيران تموز شباط'):return True
    if n in NOTDIP or n.endswith('ة') and w.p not in('PROPN','X'):return False
    if w.p in('PROPN','X') and w.c is None or n in S('مصر فرنسا دمشق بغداد مكة لندن باريس تونس'):return True
    if w.f.get('Number')=='Plur':
        m=n
        if n in names.S('أصدقاء علماء زعماء رؤساء وزراء خبراء شركاء أنبياء أغنياء خلفاء شعراء سفراء أشياء حلفاء عملاء قدماء أقرباء أطباء شهداء نبلاء فقراء'):return True
        if len(m)==5 and m[2]=='ا' and m[-1]!='ة' and m[1]!='ا':return True
        if len(m)==6 and m[2]=='ا' and m[4] in'يو' and m[-1]!='ة':return True
        if m in S('أخر نواح'):return True
    if w.x=='JJR' and t[:1] in'أآ' and not w.form.endswith(('ٍ','ٌ')) and w.p=='ADJ':return True
    if w.lem.endswith('اء') and w.f.get('Gender')=='Fem' and len(n)>=5:return True
    return False
Sent.nomudaf=nomudaf;Sent.diptote=diptote
NASB=S('أن لن كي لكي ألا حتى');JAZM=S('لم لما')
def verb(z,w):
    f=w.f;n=w.n;t=w.t;lem=w.lem;nx=z.s[w.i+1] if w.i+1<len(z.s) else None;d=[]
    pas=f.get('Voice')=='Pass';kan=w.l in KANA or n in S('ليس ليست')
    suf='مبني للمجهول ' if pas else ''
    subj=None;perf=f.get('Aspect')=='Perf' and not n.startswith('ي') or n==names.norm(lem) and f.get('Person')=='3' or not f.get('Aspect') and n[:1] not in('ي','ت','ن','ا')
    if n in S('ليس ليست'):perf=True
    plm=False
    if f.get('Mood')=='Imp':return('فعل أمر','مبني على السكون','ضمير مستتر تقديره أنت',False)
    if perf:
        if re.search('وا$',n) or f.get('Number')=='Plur' and f.get('Person')=='3' and n.endswith('و'):sg='مبني على الضم';subj='واو الجماعة'
        elif f.get('Person') in('1','2') and re.search('(ت|نا|تم)$',n):sg='مبني على السكون';subj='نا الفاعلين' if n.endswith('نا') else 'تاء الفاعل'
        elif f.get('Number')=='Dual' and n.endswith('ا'):sg='مبني على الفتح';subj='ألف الاثنين'
        elif f.get('Number')=='Plur' and f.get('Gender')=='Fem' and n.endswith('ن') and not names.norm(lem).endswith('ن'):sg='مبني على السكون';subj='نون النسوة'
        elif n.endswith('ى') or t.endswith('ا') and not n.endswith('نا') or n.endswith('ت') and re.search('[ىا]$',lem) and not re.search('يت$',n):sg='مبني على الفتح المقدر'
        elif nx and nx.x=='PRP' and re.search('[ىا]$',lem) and n.endswith('ا'):sg='مبني على الفتح المقدر'
        else:sg='مبني على الفتح'
        if re.search('[^ي]ت$',n) and f.get('Gender')=='Fem' and f.get('Person')=='3' and not names.norm(lem).endswith('ت'):sg+=' والتاء للتأنيث'
        kind='فعل ماض '+('ناقص ' if kan else '')+suf
        mood=None
    else:
        p=None;j=w.i-1
        while j>=0 and z.s[j].n in S('قد لا') and z.s[j].p!='VERB':
            if z.s[j].n=='لا' and False:break
            j-=1
        p=z.s[j] if j>=0 else None
        mood='Ind'
        if p and (p.n in NASB and p.t not in('إن','أنّ') and p.p!='VERB' ) and not(p.n=='حتي' and f.get('Mood')!='Sub'):mood='Sub'
        if p and p.n=='ل' and p.p in('ADP','PART','SCONJ') and w.i-p.i==1:mood='Sub'
        if p and p.n=='ا' and p.p=='SCONJ':mood='Sub'
        if p and p.n in JAZM and p.p!='VERB':mood='Jus'
        if p and p.n in S('و أو') and f.get('Mood') in('Sub','Jus'):mood=f['Mood']
        five=re.search('^[يت].*(ون|ان|ين|وا|ا)$',n) and (f.get('Number') in('Plur','Dual') or re.search('وا$',n)) and (n.endswith('ون') or n.endswith('وا') or f.get('Number')=='Dual') or n.startswith('ي') and nx and nx.x=='PRP' and f.get('Number')=='Plur' and n.endswith('و')
        ms={'Ind':'مرفوع','Sub':'منصوب','Jus':'مجزوم'}[mood]
        if f.get('Number')=='Plur' and f.get('Gender')=='Fem' and f.get('Person')=='3' and n.endswith('ن') and not n.endswith('ون') and not names.norm(lem).endswith('ن'):sg='مبني على السكون';subj='نون النسوة'
        elif five:
            sg=ms+(' وعلامة رفعه ثبوت النون' if mood=='Ind' else (' وعلامة نصبه' if mood=='Sub' else ' وعلامة جزمه')+' حذف النون')
            subj='واو الجماعة' if re.search('(ون|وا|و)$',n) else 'ألف الاثنين' if re.search('(ان|ا)$',n) else 'ياء المخاطبة'
        elif re.search('[ىا]$',t) and re.search('[ىاي]$',names.norm(lem)):sg=ms+(' وعلامة رفعه الضمة المقدرة للتعذر' if mood=='Ind' else ' وعلامة نصبه الفتحة المقدرة للتعذر' if mood=='Sub' else ' ؟')
        elif re.search('[يو]$',n):sg=ms+(' وعلامة رفعه الضمة المقدرة للثقل' if mood=='Ind' else ' وعلامة نصبه الفتحة' if mood=='Sub' else ' ؟')
        elif mood=='Jus':sg=ms+(' وعلامة جزمه حذف حرف العلة' if re.search('[ىيو]$',names.norm(lem)) or re.search('[ى]$',lem) else ' وعلامة جزمه السكون')
        else:sg=ms+(' وعلامة رفعه الضمة' if mood=='Ind' else ' وعلامة نصبه الفتحة')
        kind='فعل مضارع '+('ناقص ' if kan else '')+suf
    ro='اسم كان' if kan else 'نائب فاعل' if pas else 'فاعل'
    if subj:return(kind.strip(),sg,f'{subj}: ضمير متصل في محل رفع {ro}',True)
    ex=[x for x in z.s[w.i+1:] if z.full.get(x.i,('',))[0]==ro and (x.h==w.i or x.h==w.h or True) and not any(y.p in('VERB','AUX') and y.i>w.i and y.i<x.i for y in z.s)]
    own=[x for x in z.k[w.i] if z.full.get(x.i,('',))[0]==ro]
    if n in S('يمكن أمكن ينبغي يجب يبدو يعتقد يحتمل يفترض يزعم يذكر يتوقع كفى يحق يلزم قيل ذكر يقال اعتقد') and not own:
        for x in z.s[w.i+1:w.i+6]:
            if x.p in('VERB','AUX'):break
            if x.n=='ان':return(kind.strip(),sg,f'المصدر المؤول من {x.t} وما بعدها في محل رفع {ro}',True)
    if pas and w.l in S('سمح عرف رحب نظر عثر') and nx and nx.p=='ADP' and not own:return(kind.strip(),sg,'الجار والمجرور في محل رفع نائب فاعل',True)
    if own or ex:return(kind.strip(),sg,None,True)
    pr=f.get('Person');g=f.get('Gender');nu=f.get('Number')
    a='أنا' if pr=='1' and nu=='Sing' else 'نحن' if pr=='1' else 'أنت' if pr=='2' else 'هي' if g=='Fem' else 'هو'
    return(kind.strip(),sg,f'ضمير مستتر تقديره {a} في محل رفع {ro}',nu!='Plur' or pr=='1')
PT={'و':'حرف عطف أو استئناف','ا':'حرف استفهام','س':'حرف استقبال','لم':'حرف نفي وجزم','لن':'حرف نفي ونصب','قد':'حرف تحقيق','لقد':'اللام للتوكيد وقد حرف تحقيق','هل':'حرف استفهام','او':'حرف عطف','بل':'حرف إضراب وعطف','ثم':'حرف عطف','لا':'حرف نفي','كي':'حرف مصدري ونصب','سوف':'حرف استقبال','ربما':'رب حرف جر مكفوف وما كافة','فقط':'الفاء زائدة لتزيين اللفظ وقط اسم فعل مبني على السكون','يا':'حرف نداء','اما':'حرف شرط وتفصيل','لو':'حرف شرط غير جازم','اي':'حرف تفسير','ام':'حرف عطف','ف':'الفاء حرف عطف أو استئناف','ليس':'فعل ماض ناقص','كلما':'ظرف زمان مبني متضمن معنى الشرط','فيما':'في حرف جر وما مصدرية ؟','هكذا':'الهاء للتنبيه والكاف حرف جر وذا اسم إشارة','كما':'الكاف حرف جر وما مصدرية','الا':'أداة استثناء أو حصر','مما':'من حرف جر وما اسم موصول'}
def part(z,w):
    n=w.n;t=w.t;nx=z.s[w.i+1] if w.i+1<len(z.s) else None;pv=z.s[w.i-1] if w.i else None
    if n in S('إن أن'):
        if nx and nx.p in('VERB','AUX') and (nx.f.get('Aspect')=='Imp' or nx.f.get('Mood') or t=='أن' and pv and pv.n in S('بعد منذ')):return('حرف مصدري ونصب' if t.startswith('أ') else 'حرف شرط جازم')
        if nx and nx.n=='لا' and z.s[min(w.i+2,len(z.s)-1)].p in('VERB','AUX'):return 'حرف مصدري ونصب'
        return 'حرف توكيد ونصب'
    if n=='لكن':
        a=[x for x in z.s[w.i+1:w.i+4] if z.full.get(x.i,('',))[0]=='اسم إن'];return 'حرف استدراك ونصب من أخوات إن' if a else 'حرف استدراك'
    if t=='كأن':return 'حرف تشبيه ونصب من أخوات إن'
    if n=='حتي':return 'حرف جر' if z.full.get(w.i+1,('',))[0]=='اسم مجرور' else 'حرف غاية ؟'
    if n=='ل':
        if nx and nx.p in('VERB','AUX'):return 'لام التعليل حرف جر (والفعل بعدها منصوب بأن مضمرة)'
        return 'حرف جر'
    if n=='اذ':return 'حرف تعليل'
    if n=='لا' and pv and pv.n=='ب':return 'لا زائدة بين الجار والمجرور تفيد النفي'
    if n=='لا' and z.full.get(w.i+1,('',))[0]=='اسم لا':return 'لا النافية للجنس'
    if n=='و':
        if w.i==0:return 'حرف استئناف'
        if nx and (nx.x=='PRP' or nx.n in S('قد لقد كأن')) :return 'حرف حالية أو استئناف ؟' if not(w.h>=0 and z.s[w.h].r=='conj') else 'حرف عطف'
        return 'حرف عطف'
    if w.p=='ADP' and n in JAR:return 'حرف جر'
    if n=='ا' and nx and nx.n=='لا':return 'أن المدغمة في لا: حرف مصدري ونصب'
    if n=='ما':
        if pv and pv.n in S('غالبا إذا كثيرا نادرا عادة'):return 'ما زائدة'
        if nx and nx.n=='لم':return 'حرف مصدري ظرفي'
        return 'حرف نفي' if nx and nx.p in('VERB','AUX') else 'ما ؟'
    if n in PT:return PT[n]
    if n in S('إذا'):return 'ظرف لما يستقبل من الزمان متضمن معنى الشرط'
    return '؟'
NM={'اسم إن':'اسم {}','خبر إن':'خبر {}','اسم كان':'اسم {}','خبر كان':'خبر {}'}
def full(s):
    z=Sent(s);z.full={}
    for w in s:
        if nominal(w):z.full[w.i]=z.role(w)
    out=[]
    for w in s:
        o=dict(i=w.i+1,w=w.form)
        if w.i in z.full:
            r,k=z.full[w.i];st=stateof(z,w,r);o['name']=r;o['sure']=k;o['st']=st
            if st and r not in('ضمير فصل','جار ومجرور','اسم شرط'):
                a,b=sign(z,w,st,r);o['b']=a;o['sg']=b
            if clash(w,r):o['sure']=0
            if w.c and st and w.c!=st and w.p!='PRON':o['sure']=0
        elif w.p in('VERB','AUX'):
            a,b,c,k=verb(z,w);o.update(verb=a,vs=b,sub=c,sure=int(k and '؟' not in b))
            o['cl']=clause(z,w)
        elif w.p=='PUNCT' or w.t=='ـ' or w.t in '–':o['punct']=1
        else:o['part']=part(z,w);o['sure']=int('؟' not in o['part'])
        if 'name' in o:o['show']=sister(z,w,o['name'])
        out.append(o)
    return out
def clause(z,w):
    b=w.i-1
    while b>=0 and z.s[b].n in S('س سوف لا لم لن قد لقد ما و') and z.s[b].p!='NOUN' and b not in z.full:b-=1
    q=z.s[b] if b>=0 else None
    if q and (q.x=='REL' or q.n in S('الذي التي الذين') or q.n in S('من ما') and q.i in z.full):return 'صلة الموصول لا محل لها من الإعراب'
    for j in range(w.i-1,-1,-1):
        g=z.s[j]
        if g.t in ',.:' or g.p in('SCONJ',) or g.n in INNA or g.x=='REL':break
        if g.p in('VERB','AUX'):
            if g.l in KANA and w.l not in KANA and not any(z.full.get(x.i,('',))[0]=='خبر كان' for x in z.s[j:w.i]):return 'في محل نصب خبر '+bare(g.lem)
            break
    for x in z.k[w.i]:
        r=z.full.get(x.i,('',))[0]
        if x.i<w.i and r=='اسم إن':return 'في محل رفع '+sister(z,w,'خبر إن')
        if x.i<w.i and r=='اسم كان':return 'في محل نصب خبر كان'
        if x.i<w.i and r=='مبتدأ':return 'في محل رفع خبر المبتدأ'
    if q and q.n in S('عندما بعدما حيث إذا حين') :return 'في محل جر مضاف إليه'
    if w.r in('acl','acl:relcl') and w.h>=0 and w.h<w.i and not z.s[w.h].al and z.s[w.h].p in('NOUN','ADJ'):
        h=z.s[w.h];a=stateof(z,h,z.full[h.i][0]) if h.i in z.full else None
        return 'في محل '+{'Nom':'رفع','Acc':'نصب','Gen':'جر',None:'؟'}[a]+' نعت'
    if w.l in KANA and w.h>w.i:
        for y in z.k[w.h]:
            r=z.full.get(y.i,('',))[0]
            if y.i<w.i and r in('اسم إن','مبتدأ'):return 'في محل رفع '+(sister(z,w,'خبر إن') if r=='اسم إن' else 'خبر المبتدأ')
    if w.l in KANA and w.i+1<len(z.s):
        for x in z.s[w.i+1:w.i+8]:
            if x.p=='VERB' and w.i>0 and z.s[w.i-1].i in z.full:
                for y in z.k[x.i]:
                    r=z.full.get(y.i,('',))[0]
                    if y.i<w.i and r in('اسم إن','مبتدأ'):return 'في محل رفع '+(sister(z,w,'خبر إن') if r=='اسم إن' else 'خبر المبتدأ')
                break
    return None
def sister(z,w,r):
    if r.endswith('إن'):
        for j in range(w.i-1,-1,-1):
            q=z.s[j]
            if q.n in INNA and z.full.get(j) is None and q.p!='AUX' or q.t=='كأن':return r.replace('إن',{'أن':'أن','إن':'إن','ان':'أن'}.get(q.t,q.t))
    if re.search('(اسم|خبر) كان$',r):
        for j in range(w.i-1,-1,-1):
            q=z.s[j]
            if q.l in KANA or q.n in S('ليس ليست ليسوا'):
                l={'مازال':'ما زال','كون':'كان'}.get(q.l,bare(q.lem) if q.p in('VERB','AUX') else 'ليس');return r.replace('كان','ليس' if q.n in S('ليس ليست ليسوا') else l)
    return r
def brief(o):
    if o.get('punct'):return ''
    if 'part' in o:
        x=o['part'];return '' if x in('حرف جر','حرف عطف','حرف نفي','حرف استقبال','حرف تحقيق') else x
    if 'verb' in o:
        v=o['verb'].replace('فعل ','').replace('مبني للمجهول','مجهول');s=o['vs'].replace(' وعلامة رفعه الضمة','ٌ') if o['vs'].endswith('رفعه الضمة') else '' if o['vs'].startswith('مبني على الفتح') and 'المقدر' not in o['vs'] else o['vs']
        b=(o['sub'] or '').replace('ضمير مستتر تقديره ','←').replace('في محل رفع ','').replace(' فاعل','')
        return f"{v} {s} {b}{' {'+o['cl'].replace('لا محل لها من الإعراب','').replace('في محل ','')+'}' if o['cl'] else ''}"
    r=o.get('show',o['name']);st=o.get('st')
    if 'b' not in o or r=='جزء من الاسم':return r
    a={'Nom':'ر','Acc':'ن','Gen':'ج'}[st]
    if o['b']=='مبني':return f"{r}({a} مبني)"
    g=o['sg'];d={'Nom':'الضمة','Acc':'الفتحة','Gen':'الكسرة'}[st]
    return f"{r}({a}{'' if g==d or not g else ' '+g.replace('لأنه ممنوع من الصرف','*ممنوع').replace('نيابة عن الكسرة','').replace('للتعذر','')})"
BN={}
for k,v in{'السكون':'ها هم كم نا ي ني هما هذا الذي التي ما من هنا هناك عندما أنا','الفتح':'هو هي ذلك تلك الذين ثمة الآن كيف ك','الكسر':'هذه أولئك','الضم':'حيث نحن'}.items():
    for x in v.split():BN[names.norm(x)]=v and k
def text(o):
    if o.get('punct'):return ''
    if 'part' in o:return o['part']
    if 'verb' in o:return o['verb']+' '+o['vs']+(' | '+o['sub'] if o['sub'] else '')+(' | الجملة '+o['cl'] if o['cl'] else '')
    r=o.get('show',o['name']);st=o.get('st')
    if 'b' not in o:return r
    if o['b']=='مبني' and not o['sg']:o=dict(o,sg=BN.get(names.norm(o['w']),''))
    if o['b']=='مبني':return f"{r}، مبني"+(f" على {o['sg']}" if o['sg'] else '')+' في محل '+{'Nom':'رفع','Acc':'نصب','Gen':'جر'}[st]
    if o['b']=='رقم':return r if r=='اسم مجرور' else f"{r} {AR[st]}"
    if o['b']=='رقم' and r=='اسم مجرور':return r
    x='' if r in('اسم مجرور','منصوب على الاستثناء') else ' '+AR[st]
    return f"{r}{x} بـ{o['sg'].replace('ال','ال',1)}".replace('بـ','ب')
if __name__=='__main__':
    T=list(load(sys.argv[1]));a,b=int(sys.argv[2]),int(sys.argv[3])
    for n,(t,e,s) in enumerate(T[a:b],a+1):
        print(f'#{n} {t}')
        L=[]
        for o in full(s):
            x=brief(o)
            if x:L.append(f"{o['i']}.{o['w']}={x.strip()}{'' if o['sure'] else '؟'}")
        print(' '+' ¦ '.join(L))
