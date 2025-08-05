from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base
from data_insert import insert_teams, insert_players, insert_venues, insert_matches, insert_deliveries, insert_player_matches
from dotenv import load_dotenv
import os

# load_dotenv()

DATABASE_URL = "postgresql://postgres:sanchitjain2004@localhost/ipl2"

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

from sqlalchemy import text

def get_all_table_schemas():
    with engine.connect() as conn:
        result = conn.execute(
            text("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_type = 'BASE TABLE'
            """)
        )
        tables = [row[0] for row in result]
        schemas = {}
        for table in tables:
            columns = conn.execute(
                text(f"""
                    SELECT column_name, data_type, is_nullable
                    FROM information_schema.columns
                    WHERE table_name = :table
                    ORDER BY ordinal_position
                """), {"table": table}
            ).fetchall()
            schemas[table] = columns
        return schemas
# print(get_all_table_schemas())

def create_tables():
    Base.metadata.create_all(engine)
    print("Tables created successfully.")

create_tables()

insert_teams(session)
insert_players(session)
insert_venues(session)
insert_matches(session)
insert_deliveries(session)
insert_player_matches(session)