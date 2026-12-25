"""Draws contributions.svg and languages.svg for the profile README from public GitHub data."""
import datetime
import json
import os
import random
import re
import urllib.request
from collections import Counter

USER = 'Fastumkj'


def fetch(address, headers={}):
    request = urllib.request.Request(address, headers={'User-Agent': 'profile-readme', **headers})
    return urllib.request.urlopen(request, timeout=30).read().decode()


def brush(x, y, length, thickness, colour, opacity):
    """A dry ink stroke: ragged edges, thick at the start and thin at the tip."""
    steps = length // 12
    top = [(x + step * 12, y - thickness * (1 - step / steps) * random.uniform(.6, 1)) for step in range(steps + 1)]
    bottom = [(x + step * 12, y + thickness * (1 - step / steps) * random.uniform(.6, 1)) for step in range(steps + 1)]
    points = ' '.join(f'{across:.0f},{down:.1f}' for across, down in top + bottom[::-1])
    return f'<polygon points="{points}" fill="{colour}" opacity="{opacity}"/>'


def ridge(height, base, rise, colour):
    points = ' '.join(f'{across},{height - base - random.uniform(0, rise):.0f}' for across in range(0, 901, 45))
    return f'<polygon points="0,{height} {points} 900,{height}" fill="{colour}"/>'


def backdrop(height):
    random.seed(height)
    splatter = ''.join(f'<circle cx="{random.gauss(560, 70):.0f}" cy="{random.gauss(64, 26):.0f}" r="{random.uniform(.8, 3.4):.1f}"/>' for _ in range(16))
    return (ridge(height, 46, 34, '#1a1a21') + ridge(height, 14, 34, '#202029')
            + '<g transform="translate(330 4) scale(.58)"><circle cx="640" cy="78" r="52" fill="#e9e2d0" opacity=".9"/>'
            + brush(560, 66, 200, 5, '#121216', 1) + brush(585, 92, 170, 4, '#121216', 1)
            + f'<g transform="rotate(-14 640 80)">{brush(470, 96, 400, 9, "#c1272d", .9)}{brush(500, 112, 300, 3, "#c1272d", .6)}</g>'
            + f'<g fill="#8d8779" opacity=".6">{splatter}</g></g>')


def card(height, title, subtitle, drawing):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {height}" role="img" aria-label="{title}. {subtitle}">
<title>{title}. {subtitle}</title>
<style>text {{ font-family: 'Segoe UI', Helvetica, Arial, sans-serif; fill: #f4efe4; font-size: 16px; }} .soft {{ fill: #b9b3a6; }}</style>
<clipPath id="card"><rect width="900" height="{height}" rx="12"/></clipPath>
<g clip-path="url(#card)"><rect width="900" height="{height}" fill="#121216"/>{backdrop(height)}</g>
<rect x=".5" y=".5" width="899" height="{height - 1}" rx="12" fill="none" stroke="#3a3a44"/>
<text x="36" y="48" style="font-size:23px;font-weight:600">{title}</text>
<text class="soft" x="36" y="74">{subtitle}</text>
{drawing}
</svg>
'''


def contributions_card():
    page = fetch(f'https://github.com/users/{USER}/contributions')
    dates = dict(re.findall(r'data-date="([\d-]+)" id="([\w-]+)"', page))
    counts = {cell: 0 if count == 'No' else int(count.replace(',', ''))
              for cell, count in re.findall(r'<tool-tip[^>]* for="([\w-]+)"[^>]*>(No|[\d,]+) contribution', page)}
    months = Counter()
    for date, cell in dates.items():
        months[date[:7]] += counts[cell]
    names = sorted(months)[-12:]
    most = max(months[name] for name in names)
    drawing = '<path d="M36 230.5H864" stroke="#5a5650"/>'
    for index, name in enumerate(names):
        x = 70 + index * 69
        height = round(months[name] / most * 84)
        if months[name]:
            drawing += f'<rect x="{x - 19}" y="{230 - height}" width="38" height="{height}" rx="3" fill="#d8343b"/><text x="{x}" y="{221 - height}" text-anchor="middle" style="font-weight:600">{months[name]}</text>'
        month = datetime.date.fromisoformat(name + '-01').strftime('%b')
        drawing += f'<text class="soft" x="{x}" y="254" text-anchor="middle">{month}</text>'
    return card(276, 'Contributions', f'{sum(counts.values()):,} in the last year, by month', drawing)


def languages_card():
    repositories = json.loads(fetch(f'https://api.github.com/users/{USER}/repos?per_page=100', {'Authorization': f'Bearer {os.environ["GITHUB_TOKEN"]}'}))
    languages = Counter(repository['language'] for repository in repositories if repository['language'] and not repository['fork'])
    top = languages.most_common(5)
    drawing = ''
    for row, (language, amount) in enumerate(top):
        y = 104 + row * 34
        drawing += f'<text x="36" y="{y + 13}">{language}</text><rect x="170" y="{y}" width="600" height="14" rx="7" fill="#34343e"/><rect x="170" y="{y}" width="{round(amount / top[0][1] * 600)}" height="14" rx="7" fill="#d8343b"/><text class="soft" x="864" y="{y + 13}" text-anchor="end">{amount} {"repo" if amount == 1 else "repos"}</text>'
    return card(118 + len(top) * 34, 'Languages', 'Main language of each public repository', drawing)


for file_name, drawing in [('contributions.svg', contributions_card()), ('languages.svg', languages_card())]:
    with open(file_name, 'w') as file:
        file.write(drawing)
