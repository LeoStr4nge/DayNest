import importlib.util
from pathlib import Path
from datetime import datetime, timedelta

spec = importlib.util.spec_from_file_location('calendar_app', Path(__file__).resolve().parents[1] / 'daynest.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
start = datetime.now(m.LOCAL_TZ).replace(second=0, microsecond=0)
location = '上海，会议室 A, B; 入口\\东侧\n二楼'
raw = m.fold_ics_lines([
    'BEGIN:VCALENDAR', 'VERSION:2.0', 'BEGIN:VEVENT', 'UID:location-test',
    'DTSTART:' + m.ics_time(start), 'DTEND:' + m.ics_time(start + timedelta(hours=1)),
    'SUMMARY:地点测试', 'LOCATION:' + m.escape_ics_text(location),
    'BEGIN:VALARM', 'LOCATION:提醒地点', 'END:VALARM', 'END:VEVENT', 'END:VCALENDAR',
])
def parse(value):
    return m.parse_events(value, '个人', start - timedelta(days=1), start + timedelta(days=1))[0]

event = parse(raw)
assert m.event_location(event) == location
legacy = (*event[:4], {k: v for k, v in event[4].items() if k != 'location'})
assert m.event_location(legacy) == location
edited = m.edit_event_ics(raw, '新标题', start, start + timedelta(hours=1), '备注')
assert m.event_location(parse(edited)) == location
structured = raw.replace('BEGIN:VALARM', 'GEO:31.2;121.5\r\nX-APPLE-STRUCTURED-LOCATION;VALUE=URI:geo:31.2,121.5\r\nBEGIN:VALARM')
unchanged = m.edit_event_ics(structured, '新标题', start, start + timedelta(hours=1), location=location)
assert 'GEO:31.2;121.5' in unchanged and 'X-APPLE-STRUCTURED-LOCATION' in unchanged
changed = m.edit_event_ics(structured, '新标题', start, start + timedelta(hours=1), location='北京, 会议室; 3')
assert m.event_location(parse(changed)) == '北京, 会议室; 3'
assert 'X-APPLE-STRUCTURED-LOCATION' not in changed and 'GEO:' not in changed
assert 'LOCATION:提醒地点' in changed
cleared = m.edit_event_ics(structured, '新标题', start, start + timedelta(hours=1), location='')
assert m.event_location(parse(cleared)) == ''
assert 'X-APPLE-STRUCTURED-LOCATION' not in cleared and 'GEO:' not in cleared
_, created = m.new_event_ics('新日程', start, start + timedelta(hours=1), location=location)
assert m.event_location(parse(created)) == location
_, no_location = m.new_event_ics('无地点', start, start + timedelta(hours=1))
assert m.event_location(parse(no_location)) == ''
print('Location parsing, legacy cache and edit preservation checks passed.')
