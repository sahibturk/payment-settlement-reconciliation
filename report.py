from pathlib import Path
from model import run

scores = run()
scores.to_csv('scores.csv', float_format='%.5f')
frame = scores.drop(index='Matched', errors='ignore')[['records']]
label = 'Exceptions by category'

height = 108 + 60 * len(frame)
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 780 {height}" font-family="sans-serif" fill="#163045">',
       '<rect width="100%" height="100%" fill="#f2f7fa" rx="16"/>',
       f'<text x="28" y="38" font-size="23" font-weight="bold">{label}</text>']
colors = ['#087e74', '#80542a']
for j, column in enumerate(frame):
    svg.append(f'<text x="{28+210*j}" y="69" fill="{colors[j]}">{column.replace("_"," ").title()}</text>')
for i, (key, row) in enumerate(frame.iterrows()):
    y = 94 + 60*i
    name = f'District {key}' if frame.index.name == 'district' else str(key).title()
    svg.append(f'<text x="28" y="{y+16}">{name}</text>')
    for j, v in enumerate(row):
        width = 445*v/frame.max().max()
        svg.append(f'<rect x="215" y="{y+20*j}" width="{width}" height="14" fill="{colors[j]}"/>')
        svg.append(f'<text x="{225+width}" y="{y+13+20*j}">{v:.2f}</text>')
Path('results.svg').write_text('\n'.join(svg+['</svg>']))
