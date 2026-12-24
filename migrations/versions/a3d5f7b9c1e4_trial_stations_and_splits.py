"""Trials: stations that groups rotate round, FMP / MMP groups and scrim teams

Revision ID: a3d5f7b9c1e4
Revises: f1c3e5a7b9d1
Create Date: 2026-12-24

Only adds columns to the trial tables. Nothing existing changes.
"""
from alembic import op
import sqlalchemy as sa


revision = 'a3d5f7b9c1e4'
down_revision = 'f1c3e5a7b9d1'
branch_labels = None
depends_on = None

COUNTS = ('fmp_groups', 'mmp_groups', 'team_count')


def upgrade():
    with op.batch_alter_table('trial_day') as batch_op:
        for name in COUNTS:
            batch_op.add_column(sa.Column(name, sa.Integer(), server_default='0', nullable=False))
    with op.batch_alter_table('trial_signup') as batch_op:
        batch_op.add_column(sa.Column('match_group', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('team_number', sa.Integer(), nullable=True))
    with op.batch_alter_table('trial_activity') as batch_op:
        batch_op.add_column(sa.Column('split', sa.String(length=10), server_default='groups', nullable=False))
        batch_op.add_column(sa.Column('swap_minutes', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('parent_id', sa.Integer(), nullable=True))
        batch_op.create_foreign_key('fk_trial_activity_parent', 'trial_activity', ['parent_id'], ['id'],
                                    ondelete='CASCADE')
        batch_op.create_index('ix_trial_activity_parent_id', ['parent_id'])


def downgrade():
    with op.batch_alter_table('trial_activity') as batch_op:
        batch_op.drop_index('ix_trial_activity_parent_id')
        batch_op.drop_constraint('fk_trial_activity_parent', type_='foreignkey')
        batch_op.drop_column('parent_id')
        batch_op.drop_column('swap_minutes')
        batch_op.drop_column('split')
    with op.batch_alter_table('trial_signup') as batch_op:
        batch_op.drop_column('team_number')
        batch_op.drop_column('match_group')
    with op.batch_alter_table('trial_day') as batch_op:
        for name in COUNTS:
            batch_op.drop_column(name)
