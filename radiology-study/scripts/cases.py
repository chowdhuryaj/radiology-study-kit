"""Local, read-only case-book discovery and single-view rendering. No network."""
import argparse
import json
from pathlib import Path
import re
import sys

try:
    import pymupdf
except ImportError:
    sys.exit("PyMuPDF unavailable. Use the assistant's native PDF viewer instead.")


def figures(page, minimum=.08):
    # Drop logos and deduplicate repeated drawing calls. Ambiguity needs a human check.
    boxes = []
    for image in page.get_image_info():
        rect = (pymupdf.Rect(image['bbox']) * page.rotation_matrix) & page.rect
        if rect.get_area() >= minimum * page.rect.get_area() and rect not in boxes:
            boxes.append(rect)
    return boxes


def pairs(doc):
    """Only the adjacent numbered-case / report layout. Never infer an offset."""
    result = []
    for i in range(len(doc) - 1):
        page = doc[i]
        text = page.get_text()
        numbers = re.findall(r'(?im)^[ \t]*case[ \t]+(\d+)[ \t]*$', text)
        if len(numbers) != 1 or re.search(r'(?im)^\s*report\b', text):
            continue
        key = doc[i+1].get_text()
        if not re.search(r'(?im)^[ \t]*report\b', key) or re.search(r'(?im)^case\s+\d+', key):
            continue
        boxes = figures(page)
        if not boxes:
            continue
        result.append(dict(case=int(numbers[0]), film=i+1, report=i+2, figures=len(boxes)))
    return result


def render(page, figure, output, mark, minimum=.08, detail=False):
    boxes = figures(page, minimum)
    if not 1 <= figure <= len(boxes):
        raise ValueError('No such figure. Inspect the original page.')
    r = boxes[figure-1]
    if r.get_area() > .94 * page.rect.get_area():
        raise ValueError('Likely full-page scan. Inspect manually for answers and crop safely.')
    if detail and not mark:
        raise ValueError("A detail view requires a verified mark.")
    if mark:
        x,y,w,h = mark
        if not (0 < w <= 100 and 0 < h <= 100 and w/2 <= x <= 100-w/2 and h/2 <= y <= 100-h/2):
            raise ValueError('Target is outside the image.')
        box = pymupdf.Rect(r.x0+(x-w/2)*r.width/100,r.y0+(y-h/2)*r.height/100,
                           r.x0+(x+w/2)*r.width/100,r.y0+(y+h/2)*r.height/100)
        if detail:
            margin = max(box.width, box.height)
            r = (box + (-margin, -margin, margin, margin)) & r
    scale = min(300/72, 3000/max(r.width, r.height))
    pix = page.get_pixmap(matrix=pymupdf.Matrix(scale,scale),clip=r,alpha=False,annots=False)
    if mark:
        # Mark only the output pixels so a subsequent blind render stays clean.
        from math import cos, sin, tau
        cx, cy = (box.x0 + box.x1)*scale/2 - pix.x, (box.y0 + box.y1)*scale/2 - pix.y
        rx, ry = box.width*scale/2, box.height*scale/2
        steps = max(32, int(tau * max(rx, ry)) + 1)
        for i in range(steps):
            x = round(cx + rx*cos(i*tau/steps))
            y = round(cy + ry*sin(i*tau/steps))
            pix.set_rect(pymupdf.IRect(x-2+pix.x,y-2+pix.y,x+3+pix.x,y+3+pix.y), (255,166,0))
    if output.suffix.lower() != '.png':
        raise ValueError('Choose a new PNG path.')
    with output.open('xb') as f:
        f.write(pix.tobytes('png'))
    return dict(width=pix.width,height=pix.height,marked=bool(mark),needs_visual_check=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('pdf',type=Path)
    p.add_argument('--case',type=int)
    p.add_argument('--page',type=int,help='One-based PDF page, for manual figure selection')
    p.add_argument('--panels',action='store_true',help='Include small article panels in PDF drawing order')
    p.add_argument('--figure',type=int,default=1)
    p.add_argument('--out',type=Path)
    p.add_argument('--detail',action='store_true',help='Crop around a feedback mark with surrounding context')
    p.add_argument('--mark',nargs=4,type=float,metavar=('X','Y','W','H'))
    a=p.parse_args()
    if a.case is not None and a.page is not None:
        p.error('Choose a case or a page.')
    if a.detail and not a.mark:
        p.error('--detail requires --mark.')
    if a.mark and not a.out:
        p.error('A mark requires --out.')
    with pymupdf.open(a.pdf) as d:
        if d.needs_pass:
            p.error('Use an accessible authorized copy.')
        page=a.page
        if page is None:
            candidates=pairs(d)
            if a.case is None:
                if a.out:
                    p.error('Select a case or page before rendering.')
                print(json.dumps(dict(pages=len(d),candidates=candidates)))
                return
            rows=[r for r in candidates if r['case']==a.case]
            if len(rows)!=1:
                p.error('Missing or ambiguous case. Verify the film and report manually.')
            page=rows[0]['film']
            print(json.dumps(rows[0]))
        if not 1 <= page <= len(d):
            p.error('Page outside PDF.')
        minimum = .012 if a.panels else .08
        if a.out:
            print(json.dumps(render(d[page-1],a.figure,a.out,a.mark,minimum,a.detail)))
        elif a.page is not None:
            boxes = figures(d[page-1], minimum)
            print(json.dumps(dict(page=page,figures=len(boxes),boxes=[list(b) for b in boxes])))


if __name__=='__main__':
    try:
        main()
    except (RuntimeError, ValueError, OSError) as exc:
        sys.exit(str(exc))
