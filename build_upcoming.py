"""Build supplemental official BEA release dates. No forecast/impact estimates."""
import json, re, sys
from pathlib import Path
from datetime import datetime, timezone
text = Path(sys.argv[1]).read_text(encoding='utf-8-sig')
if 'BEGIN:VCALENDAR' not in text:
    raise ValueError('Invalid BEA calendar')
text = re.sub(r'\r?\n[ \t]', '', text)
events = []
for block in text.split('BEGIN:VEVENT')[1:]:
    date = re.search(r'^DTSTART[^:]*:(\d{8}T\d{6}Z)', block, re.M)
    title = re.search(r'^SUMMARY:(.+)', block, re.M)
    if not date or not title:
        continue
    dt = datetime.strptime(date[1], '%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc)
    if dt < datetime.now(timezone.utc):
        continue
    events.append(dict(title=title[1].strip().replace('\\,', ',').replace('\\n', ' '), date=dt.isoformat(),country='USD',impact='Unknown',forecast='',previous='',source='BEA',sourceUrl='https://www.bea.gov/news/schedule'))
if not events:
    raise ValueError('No future BEA dates')
Path('usd-upcoming.json').write_text(json.dumps(dict(updated=datetime.now(timezone.utc).isoformat(),events=events)), encoding='utf8')
print(len(events), 'official upcoming releases')
