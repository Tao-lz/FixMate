from pathlib import Path
import sys

from sqlalchemy import inspect


ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app import models  # noqa: E402
from app.database import engine  # noqa: E402
from app.models.message_feedback import MessageFeedback  # noqa: E402


def migrate() -> None:
    table_name = MessageFeedback.__tablename__
    inspector = inspect(engine)

    if table_name in inspector.get_table_names():
        print(f"跳过已有数据表: {table_name}")
    else:
        models.Base.metadata.create_all(
            bind=engine,
            tables=[MessageFeedback.__table__],
        )
        print(f"新增数据表: {table_name}")

    columns = [
        item["name"]
        for item in inspect(engine).get_columns(table_name)
    ]
    print(f"字段: {columns}")
    print(f"迁移完成: {engine.dialect.name}")


if __name__ == "__main__":
    migrate()
