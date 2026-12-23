"""Trials: groups, who watches whom, notes per drill, and photos of paper sheets

Revision ID: f1c3e5a7b9d1
Revises: d4a6c8e0b2f5
Create Date: 2026-12-23

Only adds to the trial tables. Nothing existing changes.
"""
from alembic import op
import sqlalchemy as sa


revision = 'f1c3e5a7b9d1'
down_revision = 'd4a6c8e0b2f5'
branch_labels = None
depends_on = None


def _own(*columns):
    return [sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('team_organization_id', sa.Integer(), sa.ForeignKey('team_organization.id'), nullable=False),
            *columns]


def _link(name, table, ondelete='CASCADE'):
    return sa.Column(name, sa.Integer(), sa.ForeignKey(f'{table}.id', ondelete=ondelete),
                     nullable=ondelete != 'CASCADE')


TABLES = {
    'trial_assignment': ('team_organization_id', 'day_id', 'activity_id'),
    'trial_drill_note': ('team_organization_id', 'trialist_id', 'activity_id'),
    'trial_scan': ('team_organization_id', 'day_id', 'activity_id'),
}


def upgrade():
    with op.batch_alter_table('trial_day') as batch_op:
        batch_op.add_column(sa.Column('group_count', sa.Integer(), server_default='0', nullable=False))
        batch_op.add_column(sa.Column('group_names', sa.JSON(), nullable=True))
    with op.batch_alter_table('trial_note') as batch_op:
        batch_op.add_column(sa.Column('verdict', sa.String(length=10), nullable=True))
    with op.batch_alter_table('trialist') as batch_op:
        batch_op.add_column(sa.Column('tier', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('work_on', sa.Text(), nullable=True))

    op.create_table('trial_assignment', *_own(
        _link('day_id', 'trial_day'),
        sa.Column('activity_id', sa.Integer(), sa.ForeignKey('trial_activity.id', ondelete='CASCADE'), nullable=True),
        sa.Column('author_key', sa.String(length=20), nullable=False),
        sa.Column('group_number', sa.Integer(), nullable=False)))
    op.create_table('trial_drill_note', *_own(
        _link('trialist_id', 'trialist'), _link('activity_id', 'trial_activity'),
        sa.Column('author_key', sa.String(length=20), nullable=False),
        sa.Column('author_name', sa.String(length=100), nullable=False),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.UniqueConstraint('trialist_id', 'activity_id', 'author_key', name='uq_trial_drill_note')))
    op.create_table('trial_scan', *_own(
        _link('day_id', 'trial_day'), _link('activity_id', 'trial_activity', 'SET NULL'),
        sa.Column('author_key', sa.String(length=20), nullable=False),
        sa.Column('author_name', sa.String(length=100), nullable=False),
        sa.Column('group_number', sa.Integer(), nullable=True),
        sa.Column('uploaded_by', sa.String(length=100), nullable=False),
        sa.Column('mime_type', sa.String(length=50), nullable=False),
        sa.Column('data', sa.Text(), nullable=False),
        sa.Column('typed_up', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False)))
    for table, columns in TABLES.items():
        for column in columns:
            op.create_index(f'ix_{table}_{column}', table, [column])


def downgrade():
    for table in TABLES:
        op.drop_table(table)
    with op.batch_alter_table('trialist') as batch_op:
        batch_op.drop_column('work_on')
        batch_op.drop_column('tier')
    with op.batch_alter_table('trial_note') as batch_op:
        batch_op.drop_column('verdict')
    with op.batch_alter_table('trial_day') as batch_op:
        batch_op.drop_column('group_names')
        batch_op.drop_column('group_count')
