"""Trials: games rotated across pitches, some filmed, and mini teams for 3v3

Revision ID: b5e7a9c1d3f6
Revises: a3d5f7b9c1e4
Create Date: 2026-12-24

Only adds columns to the trial tables. Nothing existing changes.
"""
from alembic import op
import sqlalchemy as sa


revision = 'b5e7a9c1d3f6'
down_revision = 'a3d5f7b9c1e4'
branch_labels = None
depends_on = None

ADDED = {
    'trial_day': [sa.Column('mini_count', sa.Integer(), server_default='0', nullable=False)],
    'trial_signup': [sa.Column('mini_team', sa.Integer(), nullable=True)],
    'trial_activity': [sa.Column('pitches', sa.Integer(), nullable=True),
                       sa.Column('rounds', sa.Integer(), nullable=True),
                       sa.Column('filmed', sa.JSON(), nullable=True),
                       sa.Column('fixtures', sa.JSON(), nullable=True)],
    'trial_scan': [sa.Column('other_group', sa.Integer(), nullable=True)],
}


def upgrade():
    for table, columns in ADDED.items():
        with op.batch_alter_table(table) as batch_op:
            for column in columns:
                batch_op.add_column(column._copy())


def downgrade():
    for table, columns in ADDED.items():
        with op.batch_alter_table(table) as batch_op:
            for column in columns:
                batch_op.drop_column(column.name)
