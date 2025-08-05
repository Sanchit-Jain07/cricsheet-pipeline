import json
import os
from typing import Generator, Dict, Any
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, Teams, Players, Venues, PlayerTeams, Matches, Deliveries
from data_insert import insert_teams, insert_players, insert_venues, insert_matches, insert_deliveries, insert_player_matches

engine = create_engine("postgresql://postgres:sanchitjain2004@localhost/ipl2")
Session = sessionmaker(bind=engine)
session = Session()
def load_match_files(directory: str) -> Generator[Dict[str, Any], None, None]:
    """
    Load each JSON file from the directory and yield parsed dict.

    Args:
        directory (str): Path to Cricsheet match files.

    Yields:
        dict: Parsed match JSON data.
    """
    matches_left = []
    for filename in os.listdir(directory):
        if filename.endswith(".json"):
            with open(os.path.join(directory, filename), "r") as f:
                data = json.load(f)
                match = session.query(Matches).filter_by(date=data["info"]["dates"][0]).first()
                if match is None:
                    matches_left.append(filename)
    return matches_left
print(load_match_files("./matches/"))