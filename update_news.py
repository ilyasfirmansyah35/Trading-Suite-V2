import json, time, urllib.request, sys
from pathlib import Path
from datetime import datetime, timezone

output = Path(__file__).with_name('usd-calendar.json')
def update():
    url = 'https://nfs.faireconomy.media/ff_calendar_thisweek.json'
    with urllib.request.urlopen(url, timeout=25) as response:
        rows = json.load(response)
    if not isinstance(rows, list) or not rows:
        raise ValueError('Calendar unavailable')
    events = [row for row in rows if row.get('country') == 'USD']
    data = {'updated': datetime.now(timezone.utc).isoformat(), 'events': events}
    tmp = output.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding='utf8')
    tmp.replace(output)
    print(len(events), 'USD events', flush=True)

if __name__ == '__main__':
    if '--watch' not in sys.argv:
        update()
    else:
        import sched
        scheduler = sched.scheduler()
        def refresh():
            try:
                update()
            except Exception as error:
                print(error, flush=True)
            scheduler.enter(3600, 1, refresh)
        refresh()
        scheduler.run()
