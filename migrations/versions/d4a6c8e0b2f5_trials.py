"""Trials: plan, run and review club trials

Revision ID: d4a6c8e0b2f5
Revises: 299ddb1983d3
Create Date: 2026-12-23

Adds the trial tables (app/models/trial.py), all empty, and
team_settings.trials_enabled (on for every team). Nothing existing changes:
trialists are kept apart from players, seasons and sessions.
"""
from alembic import op
import sqlalchemy as sa


revision = 'd4a6c8e0b2f5'
down_revision = '299ddb1983d3'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('trial',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('team_organization_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=120), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('contact_email', sa.String(length=120), nullable=True),
        sa.Column('teams', sa.String(length=200), nullable=True),
        sa.Column('status', sa.String(length=10), server_default='draft', nullable=False),
        sa.Column('public_token', sa.String(length=32), nullable=False),
        sa.Column('results_released_at', sa.DateTime(), nullable=True),
        sa.Column('created_by_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['created_by_id'], ['user.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['team_organization_id'], ['team_organization.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_token')
    )
    with op.batch_alter_table('trial') as batch_op:
        batch_op.create_index('ix_trial_team_organization_id', ['team_organization_id'])

    op.create_table('trial_assessor',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('team_organization_id', sa.Integer(), nullable=False),
        sa.Column('trial_id', sa.Integer(), nullable=False),
        sa.Column('access_code', sa.String(length=20), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=120), nullable=True),
        sa.Column('active', sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['team_organization_id'], ['team_organization.id'], ),
        sa.ForeignKeyConstraint(['trial_id'], ['trial.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('access_code')
    )
    with op.batch_alter_table('trial_assessor') as batch_op:
        batch_op.create_index('ix_trial_assessor_team_organization_id', ['team_organization_id'])
        batch_op.create_index('ix_trial_assessor_trial_id', ['trial_id'])

    op.create_table('trial_criterion',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('team_organization_id', sa.Integer(), nullable=False),
        sa.Column('trial_id', sa.Integer(), nullable=False),
        sa.Column('position', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=60), nullable=False),
        sa.Column('description', sa.String(length=300), nullable=True),
        sa.ForeignKeyConstraint(['team_organization_id'], ['team_organization.id'], ),
        sa.ForeignKeyConstraint(['trial_id'], ['trial.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('trial_criterion') as batch_op:
        batch_op.create_index('ix_trial_criterion_team_organization_id', ['team_organization_id'])
        batch_op.create_index('ix_trial_criterion_trial_id', ['trial_id'])

    op.create_table('trial_day',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('team_organization_id', sa.Integer(), nullable=False),
        sa.Column('trial_id', sa.Integer(), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('start_time', sa.Time(), nullable=True),
        sa.Column('end_time', sa.Time(), nullable=True),
        sa.Column('location', sa.String(length=200), nullable=True),
        sa.Column('invite_only', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column('info', sa.Text(), nullable=True),
        sa.Column('coach_notes', sa.Text(), nullable=True),
        sa.Column('show_plan', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.ForeignKeyConstraint(['team_organization_id'], ['team_organization.id'], ),
        sa.ForeignKeyConstraint(['trial_id'], ['trial.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('trial_day') as batch_op:
        batch_op.create_index('ix_trial_day_team_organization_id', ['team_organization_id'])
        batch_op.create_index('ix_trial_day_trial_id', ['trial_id'])

    op.create_table('trialist',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('team_organization_id', sa.Integer(), nullable=False),
        sa.Column('trial_id', sa.Integer(), nullable=False),
        sa.Column('access_code', sa.String(length=20), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('bib', sa.Integer(), nullable=True),
        sa.Column('matchup', sa.String(length=10), nullable=True),
        sa.Column('position', sa.String(length=10), nullable=True),
        sa.Column('in_club', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column('email', sa.String(length=120), nullable=True),
        sa.Column('phone', sa.String(length=40), nullable=True),
        sa.Column('emergency_contact', sa.String(length=200), nullable=True),
        sa.Column('experience', sa.Text(), nullable=True),
        sa.Column('needs', sa.Text(), nullable=True),
        sa.Column('outcome', sa.String(length=10), nullable=True),
        sa.Column('outcome_team', sa.String(length=60), nullable=True),
        sa.Column('private_note', sa.Text(), nullable=True),
        sa.Column('feedback', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['team_organization_id'], ['team_organization.id'], ),
        sa.ForeignKeyConstraint(['trial_id'], ['trial.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('access_code')
    )
    with op.batch_alter_table('trialist') as batch_op:
        batch_op.create_index('ix_trialist_team_organization_id', ['team_organization_id'])
        batch_op.create_index('ix_trialist_trial_id', ['trial_id'])

    op.create_table('trial_activity',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('team_organization_id', sa.Integer(), nullable=False),
        sa.Column('day_id', sa.Integer(), nullable=False),
        sa.Column('position', sa.Integer(), nullable=False),
        sa.Column('kind', sa.String(length=10), nullable=False),
        sa.Column('title', sa.String(length=120), nullable=False),
        sa.Column('minutes', sa.Integer(), nullable=True),
        sa.Column('saved_drill_id', sa.Integer(), nullable=True),
        sa.Column('look_for', sa.Text(), nullable=True),
        sa.Column('result_unit', sa.String(length=20), nullable=True),
        sa.Column('lower_is_better', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.ForeignKeyConstraint(['day_id'], ['trial_day.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['saved_drill_id'], ['saved_drill.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['team_organization_id'], ['team_organization.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('trial_activity') as batch_op:
        batch_op.create_index('ix_trial_activity_day_id', ['day_id'])
        batch_op.create_index('ix_trial_activity_saved_drill_id', ['saved_drill_id'])
        batch_op.create_index('ix_trial_activity_team_organization_id', ['team_organization_id'])

    op.create_table('trial_note',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('team_organization_id', sa.Integer(), nullable=False),
        sa.Column('trialist_id', sa.Integer(), nullable=False),
        sa.Column('day_id', sa.Integer(), nullable=False),
        sa.Column('author_key', sa.String(length=20), nullable=False),
        sa.Column('author_name', sa.String(length=100), nullable=False),
        sa.Column('body', sa.Text(), nullable=True),
        sa.Column('standout', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['day_id'], ['trial_day.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['team_organization_id'], ['team_organization.id'], ),
        sa.ForeignKeyConstraint(['trialist_id'], ['trialist.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('trialist_id', 'day_id', 'author_key', name='uq_trial_note')
    )
    with op.batch_alter_table('trial_note') as batch_op:
        batch_op.create_index('ix_trial_note_day_id', ['day_id'])
        batch_op.create_index('ix_trial_note_team_organization_id', ['team_organization_id'])
        batch_op.create_index('ix_trial_note_trialist_id', ['trialist_id'])

    op.create_table('trial_score',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('team_organization_id', sa.Integer(), nullable=False),
        sa.Column('trialist_id', sa.Integer(), nullable=False),
        sa.Column('day_id', sa.Integer(), nullable=False),
        sa.Column('criterion_id', sa.Integer(), nullable=False),
        sa.Column('author_key', sa.String(length=20), nullable=False),
        sa.Column('author_name', sa.String(length=100), nullable=False),
        sa.Column('score', sa.Integer(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['criterion_id'], ['trial_criterion.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['day_id'], ['trial_day.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['team_organization_id'], ['team_organization.id'], ),
        sa.ForeignKeyConstraint(['trialist_id'], ['trialist.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('trialist_id', 'day_id', 'criterion_id', 'author_key', name='uq_trial_score')
    )
    with op.batch_alter_table('trial_score') as batch_op:
        batch_op.create_index('ix_trial_score_criterion_id', ['criterion_id'])
        batch_op.create_index('ix_trial_score_day_id', ['day_id'])
        batch_op.create_index('ix_trial_score_team_organization_id', ['team_organization_id'])
        batch_op.create_index('ix_trial_score_trialist_id', ['trialist_id'])

    op.create_table('trial_signup',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('team_organization_id', sa.Integer(), nullable=False),
        sa.Column('trialist_id', sa.Integer(), nullable=False),
        sa.Column('day_id', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(length=10), nullable=False),
        sa.Column('attended', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column('group_number', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['day_id'], ['trial_day.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['team_organization_id'], ['team_organization.id'], ),
        sa.ForeignKeyConstraint(['trialist_id'], ['trialist.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('trialist_id', 'day_id', name='uq_trial_signup')
    )
    with op.batch_alter_table('trial_signup') as batch_op:
        batch_op.create_index('ix_trial_signup_day_id', ['day_id'])
        batch_op.create_index('ix_trial_signup_team_organization_id', ['team_organization_id'])
        batch_op.create_index('ix_trial_signup_trialist_id', ['trialist_id'])

    op.create_table('trial_result',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('team_organization_id', sa.Integer(), nullable=False),
        sa.Column('trialist_id', sa.Integer(), nullable=False),
        sa.Column('activity_id', sa.Integer(), nullable=False),
        sa.Column('value', sa.Float(), nullable=False),
        sa.Column('author_name', sa.String(length=100), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['activity_id'], ['trial_activity.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['team_organization_id'], ['team_organization.id'], ),
        sa.ForeignKeyConstraint(['trialist_id'], ['trialist.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('trialist_id', 'activity_id', name='uq_trial_result')
    )
    with op.batch_alter_table('trial_result') as batch_op:
        batch_op.create_index('ix_trial_result_activity_id', ['activity_id'])
        batch_op.create_index('ix_trial_result_team_organization_id', ['team_organization_id'])
        batch_op.create_index('ix_trial_result_trialist_id', ['trialist_id'])

    with op.batch_alter_table('team_settings') as batch_op:
        batch_op.add_column(sa.Column('trials_enabled', sa.Boolean(), server_default=sa.true(), nullable=False))


def downgrade():
    with op.batch_alter_table('team_settings') as batch_op:
        batch_op.drop_column('trials_enabled')
    for table in ('trial_result', 'trial_signup', 'trial_score', 'trial_note', 'trial_activity', 'trialist', 'trial_day', 'trial_criterion', 'trial_assessor', 'trial'):
        op.drop_table(table)
