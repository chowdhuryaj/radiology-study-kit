"""Synchronize the installed skill, no-install chat instructions and release ZIPs."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from html import escape
import os

os.chdir(Path(__file__).parent)
kit = Path('Radiology-Study-Kit')
skill = Path('radiology-study/SKILL.md')
body = skill.read_text().split('---', 2)[2].strip()
core, rest = body.split('## Local PDF tools when available')
coach = ('Follow these study instructions for this conversation. If I provide a resource, '
         'begin with it immediately.\n\n' + core + '## First run' + rest.split('## First run')[1])
(kit/'Coach.txt').write_text(coach)
with ZipFile(kit/'radiology-study.zip', 'w', ZIP_DEFLATED) as z:
    for path in (skill, skill.parent/'scripts/cases.py', skill.parent/'scripts/library.py'):
        z.write(path)


def inject(file, left, right, value):
    page = Path(file)
    s = page.read_text()
    start = s.index(left) + len(left)
    end = s.index(right, start)
    page.write_text(s[:start] + escape(value) + s[end:])


inject('index.html', 'overflow:auto">', '</pre></details>', coach)
inject(kit/'study.html', '<template id="session">', '</template>', core.strip())
with ZipFile('Radiology-Study-Kit.zip','w',ZIP_DEFLATED) as z:
    for name in ('START HERE.html','Setup and resources.html','study.html','THIRD-PARTY-NOTICES.txt','Coach.txt','radiology-study.zip','Radiology Study/Start here.md','Radiology Study/10 Studying/Practice 01.md','Radiology Study/10 Studying/Session template.md'):
        z.write(kit/name)
    for folder in ('Library','Attachments'):
        z.writestr(f'{kit}/Radiology Study/{folder}/',b'')
