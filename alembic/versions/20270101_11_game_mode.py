"""Replace score settings with the five explicit game modes."""

import sqlalchemy as sa

from alembic import op

revision = "20270101_11"
down_revision = "20261231_10"
branch_labels = None
depends_on = None


def upgrade() -> None:
    schema = op.get_context().opts["database_settings"].schema
    op.add_column(
        "game",
        sa.Column(
            "game_mode", sa.String(), nullable=False, server_default="game_final"
        ),
        schema=schema,
    )
    game = sa.table(
        "game",
        sa.column("score_mode", sa.String()),
        sa.column("score_visibility", sa.String()),
        sa.column("game_mode", sa.String()),
        schema=schema,
    )
    op.execute(
        game.update().values(
            game_mode=sa.case(
                (game.c.score_mode == "grade_only", "exam"),
                (
                    sa.and_(
                        game.c.score_mode == "grade_default",
                        game.c.score_visibility.in_(["hidden", "forbidden"]),
                    ),
                    "exam",
                ),
                (
                    sa.and_(
                        game.c.score_mode == "grade_default",
                        game.c.score_visibility == "live_and_final",
                    ),
                    "assessment",
                ),
                (game.c.score_mode == "grade_default", "assessment_final"),
                (game.c.score_visibility == "forbidden", "exam"),
                (game.c.score_visibility == "live_and_final", "game"),
                else_="game_final",
            )
        )
    )
    op.drop_constraint("ck_game_score_mode", "game", type_="check", schema=schema)
    op.drop_constraint("ck_game_score_visibility", "game", type_="check", schema=schema)
    op.drop_column("game", "score_mode", schema=schema)
    op.drop_column("game", "score_visibility", schema=schema)
    op.create_check_constraint(
        op.f("ck_game_game_mode"),
        "game",
        "game_mode IN ('game', 'game_final', 'assessment', 'assessment_final', 'exam')",
        schema=schema,
    )


def downgrade() -> None:
    schema = op.get_context().opts["database_settings"].schema
    op.add_column(
        "game",
        sa.Column(
            "score_mode", sa.String(), nullable=False, server_default="score_default"
        ),
        schema=schema,
    )
    op.add_column(
        "game",
        sa.Column(
            "score_visibility", sa.String(), nullable=False, server_default="hidden"
        ),
        schema=schema,
    )
    game = sa.table(
        "game",
        sa.column("score_mode", sa.String()),
        sa.column("score_visibility", sa.String()),
        sa.column("game_mode", sa.String()),
        schema=schema,
    )
    op.execute(
        game.update().values(
            score_mode=sa.case(
                (game.c.game_mode == "exam", "grade_only"),
                (
                    game.c.game_mode.in_(["assessment", "assessment_final"]),
                    "grade_default",
                ),
                else_="score_default",
            ),
            score_visibility=sa.case(
                (game.c.game_mode == "exam", "forbidden"),
                (game.c.game_mode.in_(["game", "assessment"]), "live_and_final"),
                else_="final_only",
            ),
        )
    )
    op.drop_constraint("ck_game_game_mode", "game", type_="check", schema=schema)
    op.drop_column("game", "game_mode", schema=schema)
    op.create_check_constraint(
        op.f("ck_game_score_mode"),
        "game",
        "score_mode IN ('score_default', 'grade_default', 'grade_only')",
        schema=schema,
    )
    op.create_check_constraint(
        op.f("ck_game_score_visibility"),
        "game",
        "score_visibility IN ('live_and_final', 'final_only', 'hidden', 'forbidden')",
        schema=schema,
    )
