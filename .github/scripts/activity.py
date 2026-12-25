"""Draws contributions.svg and languages.svg for the profile README from public GitHub data."""
import datetime
import json
import re
import urllib.request
from collections import Counter

USER = 'Fastumkj'


def fetch(address):
    request = urllib.request.Request(address, headers={'User-Agent': 'profile-readme'})
    return urllib.request.urlopen(request, timeout=30).read().decode()


def card(height, title, subtitle, drawing):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {height}" role="img" aria-label="{title}. {subtitle}">
<title>{title}. {subtitle}</title>
<style>text {{ font-family: 'Segoe UI', Helvetica, Arial, sans-serif; fill: #e6edf3; font-size: 16px; }} .soft {{ fill: #9fb3c8; }}</style>
<rect x=".5" y=".5" width="899" height="{height - 1}" rx="12" fill="#0f2338" stroke="#27435f"/>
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
    drawing = '<path d="M36 230.5H864" stroke="#27435f"/>'
    for index, name in enumerate(names):
        x = 70 + index * 69
        height = round(months[name] / most * 110)
        if months[name]:
            drawing += f'<rect x="{x - 19}" y="{230 - height}" width="38" height="{height}" rx="3" fill="#4aa8e0"/><text x="{x}" y="{221 - height}" text-anchor="middle" style="font-weight:600">{months[name]}</text>'
        month = datetime.date.fromisoformat(name + '-01').strftime('%b')
        drawing += f'<text class="soft" x="{x}" y="254" text-anchor="middle">{month}</text>'
    return card(276, 'Contributions', f'{sum(counts.values()):,} in the last year, by month', drawing)


def languages_card():
    repositories = json.loads(fetch(f'https://api.github.com/users/{USER}/repos?per_page=100'))
    languages = Counter(repository['language'] for repository in repositories if repository['language'] and not repository['fork'])
    top = languages.most_common(5)
    drawing = ''
    for row, (language, amount) in enumerate(top):
        y = 104 + row * 34
        drawing += f'<text x="36" y="{y + 13}">{language}</text><rect x="170" y="{y}" width="600" height="14" rx="7" fill="#1b3550"/><rect x="170" y="{y}" width="{round(amount / top[0][1] * 600)}" height="14" rx="7" fill="#4aa8e0"/><text class="soft" x="864" y="{y + 13}" text-anchor="end">{amount} {"repo" if amount == 1 else "repos"}</text>'
    return card(118 + len(top) * 34, 'Languages', 'Main language of each public repository', drawing)


for file_name, drawing in [('contributions.svg', contributions_card()), ('languages.svg', languages_card())]:
    with open(file_name, 'w') as file:
        file.write(drawing)
