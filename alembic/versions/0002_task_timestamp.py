"""Update the timestamp for direct SQL and ORM writes."""

from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade():
    op.execute("""CREATE FUNCTION update_task_time() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN NEW.updated_at = clock_timestamp(); RETURN NEW; END $$""")
    op.execute("""CREATE TRIGGER task_time BEFORE UPDATE ON tasks
        FOR EACH ROW EXECUTE FUNCTION update_task_time()""")


def downgrade():
    op.execute("DROP TRIGGER task_time ON tasks")
    op.execute("DROP FUNCTION update_task_time()")
