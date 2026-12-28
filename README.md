# arcana-avizier

Upcoming events of the public [Arcana Inn calendar on Luma](https://luma.com/arcanainn),
saved as `events.json` for the notice board on https://arcanainn.ro/pages/calendar.

`sync.py` rebuilds the file from Luma's public feed. It runs on a schedule; don't
edit `events.json` by hand. If a run fails, the last good file stays in place.
