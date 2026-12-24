"""The trials scoring page on a phone, in a real browser: scores save as
they're tapped, and wait for signal when there isn't any.

Needs Playwright and its Chromium; skipped otherwise.
"""
from datetime import date, time

from app import db
from app.models.trial import Trial, TrialActivity, TrialAssessor, TrialCriterion, TrialDay, Trialist, TrialNote
from app.models.trial import TrialResult, TrialScore, TrialSignup
from tests.test_drill_editor_browser import browser, live_server  # noqa: F401


def test_guest_assessor_scores_on_a_phone_without_signal(app, team, live_server, browser):  # noqa: F811
    own = {'team_organization_id': team.id}
    trial = Trial(name='Trials 2027', status='open', **own)
    day = TrialDay(date=date(2027, 1, 30), start_time=time(10), location='Battersea Park', **own)
    trial.days.append(day)
    day.activities.append(TrialActivity(title='Sprint', kind='test', result_unit='s', **own))
    trial.criteria += [TrialCriterion(name=n, position=i, **own) for i, n in enumerate(('Throwing', 'Defence'))]
    trial.assessors.append(TrialAssessor(name='Gail', **own))
    for n, name in enumerate(('Sam', 'Kit'), start=1):
        t = Trialist(name=name, shirt=n, **own)
        t.signups.append(TrialSignup(day=day, attended=True, **own))
        trial.trialists.append(t)
    db.session.add(trial)
    db.session.commit()
    context = browser.new_context(viewport={'width': 390, 'height': 844})
    page = context.new_page()
    page.goto(f'{live_server}/trials/assess/{trial.assessors[0].access_code}/days/{day.id}')
    assert page.evaluate('document.documentElement.scrollWidth') <= 390

    sam = page.locator('.tr-person', has_text='Sam')
    sam.locator('summary').click()
    sam.locator('.tr-dots').first.get_by_text('4').click()
    page.locator('#tr-save.saved').wait_for()
    assert sam.locator('.tr-done').inner_text() == '1/2'

    context.set_offline(True)
    sam.locator('.tr-dots').first.get_by_text('5').click()
    sam.locator('.tr-dots').nth(1).get_by_text('2').click()
    sam.locator('textarea').fill('Broke the mark twice')
    sam.locator('textarea').blur()
    page.locator('#tr-save.waiting').wait_for()
    context.set_offline(False)
    page.locator('#tr-save.saved').wait_for(timeout=15000)
    db.session.expire_all()
    assert sorted(s.score for s in TrialScore.query.all()) == [2, 5]
    assert TrialNote.query.one().body == 'Broke the mark twice'

    page.locator('.tr-tab', has_text='Sprint').click()
    page.get_by_label('Kit', exact=True).fill('1.92')
    page.get_by_label('Kit', exact=True).blur()
    page.locator('#tr-save.saved').wait_for()
    page.wait_for_timeout(500)
    db.session.expire_all()
    assert TrialResult.query.one().value == 1.92
    page.fill('#tr-search', '1')
    assert page.locator('.tr-testrow:visible').count() == 1
    context.close()


def test_photo_a_sheet_then_type_it_up(app, team, live_server, browser, tmp_path):  # noqa: F811
    from PIL import Image

    from app.models.trial import TrialDrillNote, TrialScan
    from tests.test_teams import make_user
    own = {'team_organization_id': team.id}
    trial = Trial(name='Trials 2027', status='open', **own)
    day = TrialDay(date=date(2027, 1, 30), start_time=time(10), group_count=2, **own)
    trial.days.append(day)
    day.activities.append(TrialActivity(title='Break mark', kind='drill', **own))
    trial.assessors.append(TrialAssessor(name='Gail', **own))
    for n, name in enumerate(('Sam', 'Kit'), start=1):
        t = Trialist(name=name, shirt=n, **own)
        t.signups.append(TrialSignup(day=day, attended=True, group=n, **own))
        trial.trialists.append(t)
    db.session.add(trial)
    db.session.commit()
    user = make_user(team, 'captain-b', 'captain')
    client = app.test_client()
    with client.session_transaction() as s:
        s['_user_id'], s['_fresh'] = user.get_id(), True
    for n in (1, 2):
        Image.effect_noise((3200, 2400), 60).convert('RGB').save(tmp_path / f'{n}.jpg', quality=95)
    context = browser.new_context(viewport={'width': 390, 'height': 844})
    context.add_cookies([{'name': 'session', 'value': client.get_cookie('session').value, 'url': live_server}])
    page = context.new_page()
    guest, act = f'a{trial.assessors[0].id}', day.activities[0].id
    page.goto(f'{live_server}/trials/days/{day.id}/sheets?activity={act}&assessor={guest}&group=2')
    page.set_input_files('#photos', [tmp_path / '1.jpg', tmp_path / '2.jpg'])  # together, more than one form may hold
    page.get_by_role('button', name='Add', exact=True).click()
    page.locator('.tr-scan').nth(1).wait_for(timeout=20000)
    assert page.evaluate('document.documentElement.scrollWidth') <= 390
    page.get_by_role('link', name='Type it up').first.click()
    # Opens on that drill, showing only the group on the sheet
    page.locator('.tr-testrow:visible').first.wait_for()
    assert page.locator('.tr-testrow:visible').count() == 1
    page.get_by_label('Break mark: notes on Kit').fill('Lovely backhand break')
    page.get_by_label('Break mark: notes on Kit').blur()
    page.locator('#tr-save.saved').wait_for()
    page.locator('.tr-tab', has_text='Score players').click()
    page.locator('#tr-group').select_option('2')
    page.locator('.tr-person:visible summary').click()
    page.locator('.tr-person:visible .tr-verdict').get_by_text('Maybe').click()
    page.wait_for_timeout(300)
    page.locator('#tr-save.saved').wait_for()
    page.reload()
    page.locator('#tr-group').wait_for()
    db.session.expire_all()
    assert TrialScan.query.count() == 2
    assert (TrialDrillNote.query.one().author_name, TrialNote.query.one().verdict) == ('Gail', 'maybe')
    assert page.evaluate('document.documentElement.scrollWidth') <= 390
    context.close()
