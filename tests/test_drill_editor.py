"""The drill diagram editor saves drills with a PNG, an SVG and the editable
drawing, and reopens them; the season import leaves editor diagrams alone."""
import io
import json
import os

import pytest
from PIL import Image

from app import db
from app.models.drill import SavedDrill, DrillDiagram
from tests import stats_data
from tests.test_teams import make_user

FIXTURES = os.path.join(os.path.dirname(__file__), 'fixtures')

STATE = {'version': 1, 'field': {'length': 70, 'width': 40, 'endzone': 20},
         'objects': [{'type': 'circle', 'left': 100, 'top': 50, 'radius': 7, 'herdType': 'disc'}]}


def png_bytes(colour='red'):
    buf = io.BytesIO()
    Image.new('RGB', (40, 20), colour).save(buf, 'PNG')
    return buf.getvalue()


def editor_form(title='Ho stack', colour='red', state=STATE):
    return {'data': json.dumps({'title': title, 'skill_level': 'beginner',
                                'recommended_duration': '15', 'min_players': ''}),
            'editor': json.dumps(state),
            'svg': '<svg xmlns="http://www.w3.org/2000/svg"></svg>',
            'diagram': (io.BytesIO(png_bytes(colour)), 'diagram.png')}


@pytest.fixture
def coach(app, team):
    user = make_user(team, 'coachy', role='coach')
    return stats_data.Client(app, user.id, team.id)


def test_editor_pages_render(app, team, coach):
    page = coach.get('/sessions/drills/editor')
    assert page.status_code == 200
    assert b'drill_editor.js' in page.data and b'id="editor-state"' in page.data
    assert b'Draw a Drill' in coach.get('/sessions/drills').data


def test_create_reopen_and_update_a_drill(app, team, coach):
    r = coach.post('/sessions/api/drills', data=editor_form(),
                   content_type='multipart/form-data')
    assert r.status_code == 201, r.get_data(as_text=True)
    drill_id = r.get_json()['drill_id']

    drill = db.session.get(SavedDrill, drill_id)
    assert drill.title == 'Ho stack' and drill.recommended_duration == 15
    assert drill.min_players is None and drill.team_organization_id == team.id
    diagram = drill.editor_diagram
    assert json.loads(diagram.editor_json) == STATE
    image = coach.get(diagram.image_url)
    assert image.status_code == 200 and image.data == png_bytes('red')
    assert coach.get(diagram.svg_url).status_code == 200

    # Reopening embeds the drawing; the API returns it too
    page = coach.get(f'/sessions/drills/editor/{drill_id}').get_data(as_text=True)
    assert '"herdType": "disc"' in page or '"herdType":"disc"' in page
    assert coach.get(f'/sessions/api/drills/{drill_id}').get_json()['editor'] == STATE
    assert 'Edit Diagram' in coach.get(f'/sessions/drills/{drill_id}').get_data(as_text=True)

    # Saving again replaces the same diagram
    new_state = {**STATE, 'objects': []}
    r = coach.put(f'/sessions/api/drills/{drill_id}',
                  data=editor_form('Renamed', 'blue', new_state), content_type='multipart/form-data')
    assert r.status_code == 200, r.get_data(as_text=True)
    db.session.expire_all()
    drill = db.session.get(SavedDrill, drill_id)
    assert drill.title == 'Renamed' and len(drill.diagrams) == 1
    assert json.loads(drill.editor_diagram.editor_json) == new_state
    assert coach.get(drill.editor_diagram.image_url).data == png_bytes('blue')


def test_bad_uploads_and_permissions(app, team, coach):
    form = editor_form()
    form['diagram'] = (io.BytesIO(b'<script>not a png</script>'), 'diagram.png')
    r = coach.post('/sessions/api/drills', data=form, content_type='multipart/form-data')
    assert r.status_code == 400
    assert SavedDrill.query.count() == 0

    player = stats_data.Client(app, make_user(team, 'playa', role='player').id, team.id)
    r = player.post('/sessions/api/drills', data=editor_form(), content_type='multipart/form-data')
    assert r.status_code in (302, 403)
    assert SavedDrill.query.count() == 0

    r = coach.post('/sessions/api/drills', data=editor_form(), content_type='multipart/form-data')
    drill_id = r.get_json()['drill_id']
    assert player.put(f'/sessions/api/drills/{drill_id}', data=editor_form('Hacked'),
                      content_type='multipart/form-data').status_code == 403

    other_team = stats_data.build_team('Herd 2028', 'herd-2028')
    other = stats_data.Client(app, make_user(other_team, 'othercoach', role='coach').id, other_team.id)
    assert other.get(f'/sessions/api/drills/{drill_id}').status_code == 404
    assert other.get(f'/sessions/drills/editor/{drill_id}').status_code == 404


def test_season_reimport_keeps_editor_diagrams(app, team, coach):
    from app.utils.season_import import import_season
    with open(os.path.join(FIXTURES, 'sample_season.json')) as f:
        season = json.load(f)
    images = os.path.join(FIXTURES, 'season_images')
    import_season(season, images, team.id)
    drill = SavedDrill.query.filter_by(external_id='flik-sideline-wrinkle').one()
    imported = len(drill.diagrams)
    page = coach.get(f'/sessions/drills/editor/{drill.id}').get_data(as_text=True)
    assert 'already has' in page

    r = coach.put(f'/sessions/api/drills/{drill.id}', data=editor_form(drill.title),
                  content_type='multipart/form-data')
    assert r.status_code == 200, r.get_data(as_text=True)
    db.session.expire_all()
    assert len(db.session.get(SavedDrill, drill.id).diagrams) == imported + 1

    # A changed file re-syncs the imported diagrams but keeps the drawn one
    season['drills'][0]['diagrams'][0]['caption'] = 'Changed'
    import_season(season, images, team.id)
    db.session.expire_all()
    drill = db.session.get(SavedDrill, drill.id)
    assert len(drill.diagrams) == imported + 1
    assert drill.diagrams[0].caption == 'Changed'
    assert drill.editor_diagram is not None
    assert DrillDiagram.query.filter(DrillDiagram.editor_json.isnot(None)).count() == 1


STAGED = {'version': 2, 'field': {'length': 70, 'width': 40, 'endzone': 20},
          'stages': [{'name': 'Setup', 'notes': '', 'objects': []},
                     {'name': 'First cut', 'notes': 'O1 cuts deep', 'objects': []},
                     {'name': 'Throw', 'notes': '', 'objects': []}]}


def staged_form(stages, colours=('red', 'green', 'blue'), state=STAGED):
    form = editor_form(state=state)
    form['diagram'] = [(io.BytesIO(png_bytes(c)), f'stage-{i + 1}.png') for i, c in enumerate(colours)]
    form['svg'] = ['<svg xmlns="http://www.w3.org/2000/svg"></svg>'] * len(colours)
    form['stage_name'] = [s['name'] for s in stages]
    form['stage_notes'] = [s['notes'] for s in stages]
    return form


def test_stages_save_as_one_diagram_each(app, team, coach):
    r = coach.post('/sessions/api/drills', data=staged_form(STAGED['stages']),
                   content_type='multipart/form-data')
    assert r.status_code == 201, r.get_data(as_text=True)
    drill_id = r.get_json()['drill_id']
    drill = db.session.get(SavedDrill, drill_id)
    stages = drill.editor_diagrams
    assert [d.step_label for d in stages] == ['Setup', 'First cut', 'Throw']
    assert [d.caption for d in stages] == [None, 'O1 cuts deep', None]
    assert json.loads(drill.editor_diagram.editor_json) == STAGED
    assert [coach.get(d.image_url).data for d in stages] == [png_bytes(c) for c in ('red', 'green', 'blue')]
    detail = coach.get(f'/sessions/drills/{drill_id}').get_data(as_text=True)
    assert 'First cut' in detail and 'O1 cuts deep' in detail

    # Saving fewer stages removes the extra ones; one stage has no heading
    one = {**STAGED, 'stages': STAGED['stages'][:1]}
    r = coach.put(f'/sessions/api/drills/{drill_id}', data=staged_form(one['stages'], ('blue',), one),
                  content_type='multipart/form-data')
    assert r.status_code == 200, r.get_data(as_text=True)
    db.session.expire_all()
    drill = db.session.get(SavedDrill, drill_id)
    assert len(drill.diagrams) == 1 and drill.editor_diagram.step_label is None
    assert json.loads(drill.editor_diagram.editor_json) == one
    assert coach.get(drill.editor_diagram.image_url).data == png_bytes('blue')

    page = coach.get(f'/sessions/drills/editor/{drill_id}').get_data(as_text=True)
    assert '"stages"' in page and 'id="stage-tabs"' in page


def test_too_many_stages(app, team, coach):
    stages = [{'name': f'S{i}', 'notes': ''} for i in range(21)]
    r = coach.post('/sessions/api/drills', data=staged_form(stages, ['red'] * 21),
                   content_type='multipart/form-data')
    assert r.status_code == 400
    assert SavedDrill.query.count() == 0


def test_drill_page_plays_staged_drawings(app, team, coach):
    r = coach.post('/sessions/api/drills', data=staged_form(STAGED['stages']),
                   content_type='multipart/form-data')
    drill_id = r.get_json()['drill_id']
    page = coach.get(f'/sessions/drills/{drill_id}').get_data(as_text=True)
    assert 'id="drill-animation"' in page and 'drill_viewer.js' in page
    assert page.count('drill_viewer.js') == 1

    # A single stage has nothing to play
    one = {**STAGED, 'stages': STAGED['stages'][:1]}
    coach.put(f'/sessions/api/drills/{drill_id}', data=staged_form(one['stages'], ('blue',), one),
              content_type='multipart/form-data')
    page = coach.get(f'/sessions/drills/{drill_id}').get_data(as_text=True)
    assert 'id="drill-animation"' not in page and 'drill_viewer.js' not in page


# ---- Drawings in the season file (drills[].drawing) ----------------------

def drawing_file(folder, name='drawing.json', stages=2, colour='red', notes='Cut under'):
    """A drawing file as imports/drills/tools/build_drawings.py writes it."""
    import base64
    editor = {'version': 2, 'field': {'length': 30, 'width': 20, 'endzone': 5},
              'stages': [{'name': f'Step {i + 1}', 'notes': notes, 'objects': STATE['objects']}
                         for i in range(stages)]}
    images = [{'png': base64.b64encode(png_bytes(colour)).decode(),
               'svg': '<svg xmlns="http://www.w3.org/2000/svg"></svg>'} for _ in range(stages)]
    with open(os.path.join(folder, name), 'w') as f:
        json.dump({'editor': editor, 'images': images}, f)
    return editor


def drawing_season(path='drawing.json'):
    return {'schema': 'herd-session-v1', 'season': '2027/28',
            'drills': [{'external_id': 'herd-x', 'title': 'Game X', 'drawing': path}]}


def test_imported_drawing_becomes_editor_diagrams(app, team, coach, tmp_path):
    from app.utils.season_import import import_season, IMPORTED_DRAWING
    editor = drawing_file(tmp_path)
    summary = import_season(drawing_season(), str(tmp_path), team.id)
    assert summary.counts['drawing']['created'] == 1

    drill = SavedDrill.query.filter_by(external_id='herd-x').one()
    stages = drill.editor_diagrams
    assert [d.step_label for d in stages] == ['Step 1', 'Step 2']
    assert [d.caption for d in stages] == ['Cut under', 'Cut under']
    assert all(d.source == IMPORTED_DRAWING for d in stages)
    assert json.loads(stages[0].editor_json) == editor
    assert json.loads(stages[1].editor_json) == {'stage': 2}
    assert coach.get(stages[0].image_url).data == png_bytes('red')
    assert coach.get(stages[1].svg_url).status_code == 200
    # It opens in the editor, and the drill page animates it
    assert coach.get(f'/sessions/drills/editor/{drill.id}').status_code == 200
    assert coach.get(f'/sessions/drills/{drill.id}').status_code == 200

    # Same file again: nothing changes
    summary = import_season(drawing_season(), str(tmp_path), team.id)
    assert summary.counts['drawing']['unchanged'] == 1
    assert DrillDiagram.query.count() == 2


def test_changed_drawing_is_updated_in_place(app, team, tmp_path):
    from app.utils.season_import import import_season
    drawing_file(tmp_path, stages=3)
    import_season(drawing_season(), str(tmp_path), team.id)
    drawing_file(tmp_path, stages=1, colour='blue', notes='Changed')
    summary = import_season(drawing_season(), str(tmp_path), team.id)
    assert summary.counts['drawing']['updated'] == 1

    db.session.expire_all()
    drill = SavedDrill.query.filter_by(external_id='herd-x').one()
    assert len(drill.diagrams) == 1
    only = drill.editor_diagram
    assert only.step_label is None and only.caption == 'Changed'  # one stage: no heading
    assert only.image_hash and only.image_url.endswith('.png')


def test_drawing_redrawn_on_the_site_is_kept(app, team, coach, tmp_path):
    from app.utils.season_import import import_season
    drawing_file(tmp_path)
    import_season(drawing_season(), str(tmp_path), team.id)
    drill = SavedDrill.query.filter_by(external_id='herd-x').one()
    r = coach.put(f'/sessions/api/drills/{drill.id}', data=editor_form(drill.title, colour='green'),
                  content_type='multipart/form-data')
    assert r.status_code == 200, r.get_data(as_text=True)

    drawing_file(tmp_path, colour='blue')
    summary = import_season(drawing_season(), str(tmp_path), team.id)
    assert summary.counts['drawing']['kept'] == 1
    assert 'kept (redrawn on the site)' in summary.report()
    db.session.expire_all()
    drill = db.session.get(SavedDrill, drill.id)
    assert json.loads(drill.editor_diagram.editor_json) == STATE
    assert coach.get(drill.editor_diagram.image_url).data == png_bytes('green')


def test_bad_drawings_are_refused(app, team, tmp_path):
    from app.utils.season_import import import_season, SeasonImportError
    drawing_file(tmp_path)
    with open(tmp_path / 'drawing.json') as f:
        good = json.load(f)
    bad_cases = {
        'missing.json': None,
        'images.json': {**good, 'images': good['images'][:1]},
        'png.json': {**good, 'images': [{'png': 'bm90IGEgcG5n', 'svg': None}] * 2},
        'stages.json': {'editor': {'stages': []}, 'images': []},
    }
    for name, content in bad_cases.items():
        if content is not None:
            with open(tmp_path / name, 'w') as f:
                json.dump(content, f)
    season = drawing_season()
    season['drills'] = [{'external_id': f'd{i}', 'title': name, 'drawing': name}
                        for i, name in enumerate(bad_cases)]
    season['drills'].append({'external_id': 'out', 'title': 'Out', 'drawing': '../x.json'})
    with pytest.raises(SeasonImportError) as exc:
        import_season(season, str(tmp_path), team.id)
    errors = '\n'.join(exc.value.errors)
    assert 'file not found: missing.json' in errors
    assert 'one image per stage (2 stages, 1 images)' in errors
    assert 'png must be a base64 PNG' in errors
    assert 'at least one stage' in errors
    assert 'outside --images-dir' in errors
    assert SavedDrill.query.count() == 0


def test_herd_library_drawings_import(app, team):
    """Every drawing linked from herd-drills.json is valid and imports."""
    from app.utils.season_import import import_season
    folder = os.path.join(os.path.dirname(__file__), '..', 'imports', 'drills')
    with open(os.path.join(folder, 'herd-drills.json')) as f:
        data = json.load(f)
    drawn = [d for d in data['drills'] if d.get('drawing')]
    summary = import_season(data, folder, team.id)
    assert len(drawn) >= 25 and summary.counts['drawing']['created'] == len(drawn)
    for d in drawn:
        drill = SavedDrill.query.filter_by(external_id=d['external_id']).one()
        assert drill.editor_diagram is not None
