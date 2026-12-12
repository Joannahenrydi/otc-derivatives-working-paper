"""Verify figure inventory, file types and PNG print resolution."""
from pathlib import Path
import csv
from PIL import Image
root=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((root/'figure_manifest.csv').open()))
assert len(rows)==len({r['id'] for r in rows})==39
for r in rows:
    name='%02d'%int(r['id'])
    assert (root/'figures/pdf'/f'{name}.pdf').read_bytes().startswith(b'%PDF')
    assert '<svg' in (root/'figures/svg'/f'{name}.svg').read_text()
    with Image.open(root/'figures/png'/f'{name}.png') as im:
        assert min(im.info['dpi'])>=299.9
print('Validated 39 figure triplets.')
