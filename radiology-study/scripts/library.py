"""Search an explicitly selected teaching folder locally. Return leads, never answers."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import unicodedata

try:
    import pymupdf
except ImportError:
    pymupdf = None

FILLER = set('a an the of in for with example examples image images case cases show find me'.split())
TEXT = {'.txt', '.md'}
IMAGES = {'.png', '.jpg', '.jpeg', '.webp', '.tif', '.tiff'}


def words(text):
    text = unicodedata.normalize('NFKC', text).casefold()
    return re.findall(r'\w+', re.sub(r'(?<=\w)-\s*\n\s*(?=\w)', '', text).replace('_', ' '))


def search(folder, query, limit=8, budget=3000, offset=0):
    if not str(folder).strip():
        raise ValueError('Select a specific teaching folder.')
    root = Path(folder).expanduser().resolve(strict=True)
    if not root.is_dir() or root == Path(root.anchor) or root == Path.home() or root in Path.home().parents:
        raise ValueError('Select a specific teaching folder.')
    terms = words(query)
    if not terms or not (1 <= limit <= 50 and budget > 0 and offset >= 0):
        raise ValueError('Provide search terms, limit 1–50, positive budget and nonnegative offset.')
    wanted = set(terms) - FILLER
    if not wanted:
        raise ValueError('Include a finding, anatomy or modality.')
    prefixes = tuple(t for t in wanted if len(t) >= 5 and t.isalpha())
    hits, counts = [], Counter()
    position = 0

    def add(path, text, page=None, kind='text'):
        tokens = words(text)
        found = wanted.intersection(tokens)
        exact = found.copy()
        for term in prefixes:
            if term not in exact and any(token.startswith(term) for token in tokens):
                found.add(term)
        if not found:
            return False
        phrase = (' ' + ' '.join(terms) + ' ') in (' ' + ' '.join(tokens) + ' ')
        score = 10*len(found) + 6*phrase - len(found - exact)
        if kind == 'filename only':
            score -= 2
        row = dict(path=str(path.relative_to(root)), page=page, match=kind,
                   terms=sorted(found), prefix_matches=sorted(found - exact), all_terms=found == wanted, score=score)
        hits.append(row)
        hits.sort(key=lambda r: -r['score'])
        del hits[limit:]
        return True

    def inaccessible(_):
        counts['inaccessible_directories'] += 1

    def result(more):
        return dict(hits=hits, counts=dict(counts), next_offset=offset+budget if more else None,
                    pdf_search_available=pymupdf is not None)

    for here, dirs, files in os.walk(root, followlinks=False, onerror=inaccessible):
        dirs[:] = sorted(d for d in dirs if not d.startswith('.') and not (Path(here)/d).is_symlink())
        for name in sorted(files):
            path = Path(here)/name
            ext = path.suffix.lower()
            if name.startswith('.') or path.is_symlink() or not path.is_file():
                continue
            if ext not in TEXT | IMAGES | {'.pdf'}:
                continue
            try:
                if ext == '.pdf' and pymupdf:
                    with pymupdf.open(path) as doc:
                        if doc.needs_pass:
                            counts['locked'] += 1
                            continue
                        for i in range(len(doc)):
                            position += 1
                            if position <= offset:
                                continue
                            if position > offset + budget:
                                return result(True)
                            counts['pdf_pages'] += 1
                            text = doc[i].get_text('text')
                            if not text.strip():
                                counts['pages_without_text'] += 1
                            matched = add(path, text, i+1, 'page text')
                            if i == 0 and not matched:
                                add(path,path.stem,kind='filename only')
                else:
                    position += 1
                    if position <= offset:
                        continue
                    if position > offset+budget:
                        return result(True)
                    if ext in TEXT:
                        counts['text_files'] += 1
                        with path.open(encoding='utf-8',errors='replace') as f:
                            text = f.read(2_000_001)
                        if len(text)>2_000_000:
                            counts['truncated_text_files'] += 1
                        add(path, text)
                    else:
                        counts['filename_only'] += 1
                        add(path,path.stem,kind='filename only')
            except (OSError, ValueError, RuntimeError):
                counts['unreadable'] += 1
    return result(False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder')
    parser.add_argument('query')
    parser.add_argument('--limit',type=int,default=8)
    parser.add_argument('--budget',type=int,default=3000)
    parser.add_argument('--offset',type=int,default=0)
    try:
        print(json.dumps(search(**vars(parser.parse_args())), ensure_ascii=False))
    except (OSError, ValueError) as error:
        parser.error(str(error))
