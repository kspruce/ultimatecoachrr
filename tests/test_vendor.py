"""Drawings, charts and tables use libraries kept on this site
(app/static/vendor), so a page never waits on, or breaks with, somebody
else's server."""
import re
from pathlib import Path

APP = Path(__file__).parent.parent / 'app'
# Google's fonts may stay (without them a page uses the device's own), and
# YouTube's player can only come from YouTube
SCRIPT = re.compile(r"""(?:<script[^>]+src=|\.src\s*=)\s*["'](?:https?:)?//(?!www\.youtube\.com/)""")
LIBRARY = re.compile(r"""https?://[^"'\s]+\.(?:js|css)\b""")


def test_no_page_loads_a_library_from_another_site():
    found = []
    for path in [*APP.glob('templates/**/*.html'), *APP.glob('static/js/**/*.js')]:
        for n, line in enumerate(path.read_text().splitlines(), start=1):
            if SCRIPT.search(line) or LIBRARY.search(line):
                found.append(f'{path.relative_to(APP)}:{n} {line.strip()[:120]}')
    assert not found, 'Put it in app/static/vendor/<name>-<version>/ instead:\n' + '\n'.join(found)


def test_every_library_a_page_asks_for_is_here(app):
    wanted = {m for path in APP.glob('templates/**/*.html')
              for m in re.findall(r"filename='(vendor/[^']+)'", path.read_text())}
    assert len(wanted) > 20
    client = app.test_client()
    for name in sorted(wanted):
        r = client.get(f'/static/{name}')
        assert r.status_code == 200 and len(r.data) > 500, name
        # Kept for good only when a new version would have a new address
        versioned = re.match(r'vendor/[^/]+-\d+\.\d+\.\d+/', name)
        assert ('immutable' in r.headers['Cache-Control']) == bool(versioned), name
