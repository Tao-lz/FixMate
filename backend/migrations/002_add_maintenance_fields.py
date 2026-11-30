from pathlib import Path
import sys

from sqlalchemy import create_engine, inspect, text


ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app.settings import settings  # noqa: E402


def add_column(
    conn,
    existing_columns: set[str],
    table: str,
    column: str,
    definition: str,
) -> None:
    if column in existing_columns:
        print(f"跳过已有字段: {table}.{column}")
        return

    conn.execute(
        text(
            f"ALTER TABLE `{table}` "
            f"ADD COLUMN `{column}` {definition}"
        )
    )
    existing_columns.add(column)
    print(f"新增字段: {table}.{column}")


def add_index(
    conn,
    existing_indexes: set[str],
    table: str,
    column: str,
) -> None:
    index_name = f"ix_{table}_{column}"
    if index_name in existing_indexes:
        print(f"跳过已有索引: {index_name}")
        return

    conn.execute(
        text(
            f"CREATE INDEX `{index_name}` "
            f"ON `{table}` (`{column}`)"
        )
    )
    existing_indexes.add(index_name)
    print(f"新增索引: {index_name}")


def migrate() -> None:
    engine = create_engine(
        settings.DATABASE_URL,
        pool_pre_ping=True,
    )

    with engine.begin() as conn:
        inspector = inspect(conn)
        print(f"目标数据库类型: {conn.dialect.name}")

        knowledge_base_columns = {
            item["name"]
            for item in inspector.get_columns("knowledge_bases")
        }
        document_columns = {
            item["name"]
            for item in inspector.get_columns("documents")
        }
        knowledge_base_indexes = {
            item["name"]
            for item in inspector.get_indexes("knowledge_bases")
        }
        document_indexes = {
            item["name"]
            for item in inspector.get_indexes("documents")
        }

        add_column(
            conn,
            knowledge_base_columns,
            "knowledge_bases",
            "equipment_name",
            "VARCHAR(100) NOT NULL DEFAULT ''",
        )
        add_column(
            conn,
            knowledge_base_columns,
            "knowledge_bases",
            "equipment_model",
            "VARCHAR(100) NOT NULL DEFAULT '未标注'",
        )
        add_column(
            conn,
            knowledge_base_columns,
            "knowledge_bases",
            "firmware_version",
            "VARCHAR(50) NOT NULL DEFAULT '未标注'",
        )
        add_column(
            conn,
            knowledge_base_columns,
            "knowledge_bases",
            "manual_revision",
            "VARCHAR(50) NOT NULL DEFAULT '未标注'",
        )
        add_column(
            conn,
            knowledge_base_columns,
            "knowledge_bases",
            "lifecycle_status",
            "VARCHAR(20) NOT NULL DEFAULT 'active'",
        )

        add_column(
            conn,
            document_columns,
            "documents",
            "doc_category",
            "VARCHAR(30) NOT NULL DEFAULT 'other'",
        )
        add_column(
            conn,
            document_columns,
            "documents",
            "version_label",
            "VARCHAR(50) NOT NULL DEFAULT ''",
        )
        add_column(
            conn,
            document_columns,
            "documents",
            "effective_date",
            "DATE NULL",
        )
        add_column(
            conn,
            document_columns,
            "documents",
            "is_active",
            "BOOLEAN NOT NULL DEFAULT 1",
        )

        add_index(
            conn,
            knowledge_base_indexes,
            "knowledge_bases",
            "equipment_name",
        )
        add_index(
            conn,
            knowledge_base_indexes,
            "knowledge_bases",
            "equipment_model",
        )
        add_index(
            conn,
            knowledge_base_indexes,
            "knowledge_bases",
            "lifecycle_status",
        )
        add_index(
            conn,
            document_indexes,
            "documents",
            "doc_category",
        )

        # 旧知识库用原名称回填设备名称
        conn.execute(
            text(
                """
                UPDATE knowledge_bases
                SET equipment_name = name
                WHERE trim(equipment_name) = ''
                """
            )
        )

    print("迁移完成")


if __name__ == "__main__":
    migrate()
