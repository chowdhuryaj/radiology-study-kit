"""Rebuild the shareable kit from the skill and the checked-in walkthroughs."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from html import escape
import os
os.chdir(Path(__file__).parent)
kit=Path('Radiology-Study-Kit')
skill=Path('radiology-study/SKILL.md')
coach='Follow these study instructions for this conversation. If no specific request accompanies them, offer the demo.\n'+skill.read_text().split('---',2)[2]
(kit/'Coach.txt').write_text(coach)
with ZipFile(kit/'radiology-study.zip','w',ZIP_DEFLATED) as z:
    z.write(skill)
page=Path('index.html')
s=page.read_text()
start=s.index('Follow these study instructions')
end=s.index('Run the demo now.', start)
page.write_text(s[:start]+escape(coach)+'\n'+s[end:])
with ZipFile('Radiology-Study-Kit.zip','w',ZIP_DEFLATED) as z:
    for name in ('START HERE.html','Setup and resources.html','study.html','THIRD-PARTY-NOTICES.txt','Coach.txt','radiology-study.zip','Radiology Study/Start here.md','Radiology Study/10 Studying/Practice 01.md','Radiology Study/10 Studying/Session template.md'):
        z.write(kit/name)
    for folder in ('Library','Attachments'):
        z.writestr(f'{kit}/Radiology Study/{folder}/',b'')
