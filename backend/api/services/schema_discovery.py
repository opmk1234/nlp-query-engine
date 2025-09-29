from sqlalchemy import create_engine, inspect, MetaData
from sqlalchemy.exc import SQLAlchemyError

class SchemaDiscovery:
    def __init__(self):
        # noob note: keep schema here after analyzing
        self.schema_info = {}

    def analyze_database(self, connection_string: str) -> dict:
        """
        connect to db and discover schema:
        - tables
        - columns and types
        - relationships
        - sample data
        """
        try:
            engine = create_engine(connection_string)
            insp = inspect(engine)
            metadata = MetaData()
            metadata.reflect(bind=engine)

            schema = {"tables": {}, "relationships": []}

            for table_name in insp.get_table_names():
                columns = []
                for col in insp.get_columns(table_name):
                    columns.append({
                        "name": col["name"],
                        "type": str(col["type"])
                    })

                sample_data = []
                try:
                    with engine.connect() as conn:
                        result = conn.execute(f"SELECT * FROM {table_name} LIMIT 5")
                        for row in result:
                            sample_data.append(dict(row._mapping))
                except Exception:
                    # noob: maybe table empty so ignore
                    pass

                schema["tables"][table_name] = {
                    "columns": columns,
                    "sample_data": sample_data
                }

            for table_name, table in metadata.tables.items():
                for fk in table.foreign_keys:
                    schema["relationships"].append({
                        "from_table": table_name,
                        "from_column": fk.parent.name,
                        "to_table": fk.column.table.name,
                        "to_column": fk.column.name
                    })

            self.schema_info = schema
            return schema

        except SQLAlchemyError as e:
            return {"error": str(e)}

    def map_natural_language_to_schema(self, query: str, schema: dict) -> dict:
        """
        map words in query to actual schema columns
        """
        mapping = {}
        tokens = query.lower().split()

        for table, info in schema.get("tables", {}).items():
            for col in info["columns"]:
                col_name = col["name"].lower()
                for token in tokens:
                    if token in col_name or col_name in token:
                        mapping[token] = col["name"]

        return mapping

