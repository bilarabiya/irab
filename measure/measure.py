import collections, pathlib, re, subprocess, sys

here = pathlib.Path(__file__).resolve().parent
first = here / 'first'
left = set((first / 'left.txt').read_text().split())
run = subprocess.run([sys.executable, 'full.py', str(here.parent / 'rules/test.conllu'), '0', '100'], cwd=first, capture_output=True, text=True, check=True)
words, sentence = 0, None
for line in run.stdout.split('\n'):
    start = re.match(r'#(\d+) ', line)
    if start:
        sentence = start[1]
    elif line.strip() and sentence not in left:
        words += len(re.findall(r'(?:^|¦)\s*\d+\.', line))
judged = [line.split(' ', 3) for line in (first / 'judged.txt').read_text().split('\n') if line.strip()]
kinds = collections.Counter(j[2] for j in judged)
wrong = {j[0] for j in judged if j[2] != '?'}
total = 100 - len(left)
print('الكلمات', words)
print('خطأ من المصدر', kinds['م'])
print('خطأ من القواعد', kinds['خ'])
print('بلا موقع', kinds['ن'])
print('محل خلاف', kinds['?'])
print('الصواب', f'{100 * (words - len(judged)) / words:.1f}%')
print('جمل بلا خطأ', total - len(wrong), 'من', total)
