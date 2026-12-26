<div align="center" dir="rtl">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/header-dark.png">
  <img alt="إعراب" width="420" src="images/header-light.png">
</picture>

### جمل حديثة مُعرَبة، يراجعها الناس كلمة كلمة

<p align="center" dir="rtl">
<a href="https://github.com/bilarabiya/irab/actions/workflows/test.yml"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/irab/tests-dark.svg"><img alt="الاختبارات" src="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/irab/tests-light.svg"></picture></a>
<a href="https://github.com/bilarabiya/irab/blob/main/LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/irab/license-dark.svg"><img alt="الرخصة" src="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/irab/license-light.svg"></picture></a>
</p>

[شارك في الحكم](https://bilarabiya.github.io/irab/)

</div>

<div dir="rtl">

في هذا المشروع 168 جملة من أخبار وموسوعات، لكل كلمة فيها إعرابها المألوف: موقعها وحالتها وعلامتها، ومعها نوع الفعل وفاعله، وموقع الجملة في أغلب الجمل الفعلية. وهي حرة لمن يريد أن يتعلم منها، أو يقيس عليها برنامجا يُعرب.

لم يراجعها مختص في النحو بعد. لهذا نعرضها على الناس في [موقع بالعربية](https://bilarabiya.github.io/irab/): تقرأ إعرابنا للكلمة، وتقول أصبنا أم أخطأنا، بلا حساب ولا اسم.

</div>

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/page-dark.png">
  <img alt="صفحة الحكم: جملة فيها كلمة مظللة، وتحتها إعرابها، وثلاثة أزرار: صحيح، غير صحيح، لا أدري" width="720" src="images/page-light.png">
</picture>
</p>

<div dir="rtl">

## كيف بُنيت

1. أخذنا جملا وضع لها باحثون روابط الكلمات وحالاتها، من بنك PUD العربي.
2. تحوّل قواعد كتبناها هذه الروابط إلى إعراب مألوف.
3. قُرئت كل كلمة، وصُحّح ما ظهر من خطأ في ملف مستقل، وفيه المواضع التي ترددنا فيها وسبب التردد.
4. تُركت 32 جملة من 200 لأن عربيتها ركيكة أو ناقصة أو في روابطها خطأ كبير.

## كم أصابت القواعد

جمّدنا القواعد، ثم جربناها على 100 جملة لم ترها، تُرك منها 11. وحكمنا على كل كلمة قبل أن نصحح شيئا:

1. أصابت في 93.3% من 1,270 كلمة، دون الحروف السهلة.
2. خلت 51 جملة من 89 من أي خطأ.
3. من الباقي 35 كلمة أصل خطئها في المصدر، و28 في القواعد، و10 لم تجد لها القواعد موقعا، و12 فيها أكثر من وجه.

الحكم في هذا القياس لنا وحدنا. والقواعد المجمدة والأحكام كلها في مجلد `measure`، ومَن شاء أعاد الحساب:

</div>

```sh
python3 measure/measure.py
```

<div dir="rtl">

## كيف تُحسب أجوبة الناس

1. تبقى الكلمة مفتوحة حتى تصلها خمسة أحكام، و«لا أدري» لا يُعَدّ حكما.
2. إن وافقنا 80% أو أكثر فهي متفق عليها، وإلا فهي مختلف فيها.
3. لا يغير التصويت الإعراب وحده. المختلف فيه يُعرض على مختص، ويُكتب القرار وسببه.
4. بين الأسئلة كلمات اختبار، نصفها مُعرَب خطأ عمدا، ونخبر المشارك بذلك. مَن أخطأ في أكثر من ثلثها لا تدخل أجوبته في الحساب.
5. لا نطلب اسما ولا بريدا، ولا نحفظ عنوان الاتصال، ويستطيع كل مشارك أن يحذف أجوبته كلها.

## ما ليس فيها

1. متعلق الجار والمجرور والظرف.
2. أغلب مواقع الجملة الاسمية والمصدر المؤول.
3. أسلوب الأدب والتراث، فأغلب الجمل مترجم من أخبار وموسوعات.

## الملفات

1. `data/irab.json`: الجمل وإعرابها، وهو الملف الذي يقرؤه الموقع.
2. `rules`: القواعد، والجمل بروابطها، والتصحيحات في `fix.txt`، والجمل المتروكة في `leave.txt`.
3. `measure`: القياس الأول.
4. `service`: الخدمة التي تحفظ الأجوبة وتَعُدّها.
5. `docs/design.md`: التصميم.

## للمطورين

يكفي بايثون لبناء الملف. والخدمة تعمل على Cloudflare، وتُجرَّب كلها في جهازك:

</div>

```sh
python3 build.py
cd service
npm ci
npm test
```

<div dir="rtl">

## مَن سبقنا

الجمل وروابطها من [بنك PUD العربي](https://github.com/UniversalDependencies/UD_Arabic-PUD)، ولولا عمل أصحابه لما بدأنا. ونشكر مَن فتح هذا الباب قبلنا: [CamelParser](https://github.com/CAMeL-Lab/camel_parser) من جامعة نيويورك أبوظبي، ونسخته الأولى تكتب الإعراب التقليدي من النص مباشرة، وبنك CamelTB، وبنك براغ PADT، ومشروع I3rab، ومشروع MASAQ، والمدونة القرآنية العربية.

## الرخصة

الشفرة برخصة MIT. والجمل وإعرابها والتصحيحات والأحكام برخصة [المشاع الإبداعي، النسبة والترخيص بالمثل 3.0](https://creativecommons.org/licenses/by-sa/3.0/deed.ar)، كرخصة الجمل الأصلية. والتفصيل في `SOURCES.md`.

جزء من [بالعربية](https://github.com/bilarabiya).

</div>
