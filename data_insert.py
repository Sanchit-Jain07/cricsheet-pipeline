from models import Teams, Players, Venues, PlayerTeams, Matches, PlayerMatches, Deliveries
from sqlalchemy.exc import IntegrityError
import pandas as pd
import json
from loader import load_match_files
from util import get_player_full_name, VENUE_MAP

PLAYER_MAP = {}
with open('player_map.json', 'r') as file:
    PLAYER_MAP = json.load(file)

TEAM_MAP = {
    'Delhi Daredevils': 'Delhi Capitals',
    'Kings XI Punjab': 'Punjab Kings',
    'Rising Pune Supergiants': 'Rising Pune Supergiant',
    'Royal Challengers Bangalore': 'Royal Challengers Bengaluru',
    'Pune Warriors': 'Pune Warriors India'
}


def insert_teams(session):
    teams = []
    with open('team_list.txt', 'r') as file:
        for line in file:
            teams.append(line.strip())

    for team in teams:
        try:
            new_team = Teams(name=team)
            session.add(new_team)
            session.commit()
        except IntegrityError:
            session.rollback()


def insert_players(session):
    count = 0
    team_id_cache = {}
    for match in load_match_files("./matches"):
        players = set()
        data = match['info']
        season = data['dates'][0].split('-')[0]
        for team in data['players']:
            for player in data['players'][team]:
                if player in PLAYER_MAP:
                    player_name = PLAYER_MAP[player]
                else:
                    player_name = get_player_full_name(player) or player
                    PLAYER_MAP[player] = player_name
                players.add((player_name, TEAM_MAP.get(team, team)))

        for player, team in players:
            try:
                existing_player = session.query(Players).filter_by(name=player).first()
                if not existing_player:
                    new_player = Players(name=player)
                    session.add(new_player)
                    print(f"Added new player: {player}")
                    session.flush()
                    player_id = new_player.id
                else:
                    player_id = existing_player.id

                if team not in team_id_cache:
                    team_id = session.query(Teams).filter_by(name=team).first().id
                    team_id_cache[team] = team_id
                else:
                    team_id = team_id_cache[team]

                new_player_team = PlayerTeams(player_id=player_id, team_id=team_id, season=season)
                session.add(new_player_team)
                session.commit()
            except IntegrityError:
                session.rollback()
        count += 1
        print(f"Processed matches: {count}.")
    with open('player_map.json', 'w') as file:
        json.dump(PLAYER_MAP, file, indent=4)


def insert_venues(session):
    with open('unique_venues.txt') as file:
        venues = file.read().splitlines()
        for venue in venues:
            if venue in VENUE_MAP:
                venue = VENUE_MAP[venue]
            check_venue = session.query(Venues).filter_by(name=venue).first()
            if not check_venue:
                session.add(Venues(name=venue))
        session.commit()


def insert_matches(session):
    for match in load_match_files("./matches"):
        data = match
        season = data['info']['dates'][0].split('-')[0]
        date = data['info']['dates'][0]
        team1 = TEAM_MAP.get(data['info']['teams'][0], data['info']['teams'][0])
        team2 = TEAM_MAP.get(data['info']['teams'][1], data['info']['teams'][1])
        venue = VENUE_MAP.get(data['info']['venue'], data['info']['venue'])
        winner = data['info']['outcome'].get('winner')
        toss_winner = TEAM_MAP.get(data['info']['toss']['winner'], data['info']['toss']['winner']) if 'toss' in data['info'] else None
        player_of_the_match = PLAYER_MAP.get(data['info'].get('player_of_match', [None])[0])

        if team1 == toss_winner:
            if data['info']['toss']['decision'] == 'field':
                batting_first_team, batting_second_team = team2, team1
            else:
                batting_first_team, batting_second_team = team1, team2
        else:
            if data['info']['toss']['decision'] == 'field':
                batting_first_team, batting_second_team = team1, team2
            else:
                batting_first_team, batting_second_team = team2, team1

        if winner:
            winner = TEAM_MAP.get(winner, winner)

        try:
            team1_id = session.query(Teams).filter_by(name=team1).first().id
            team2_id = session.query(Teams).filter_by(name=team2).first().id
            venue_id = session.query(Venues).filter_by(name=venue).first()
            if not venue_id:
                venue_id = Venues(name=venue)
                session.add(venue_id)
                venue_id = session.query(Venues).filter_by(name=venue).first().id
                session.commit()
            else:
                venue_id = venue_id.id
            batting_first_team_id = session.query(Teams).filter_by(name=batting_first_team).first().id
            batting_second_team_id = session.query(Teams).filter_by(name=batting_second_team).first().id
            winner_id = session.query(Teams).filter_by(name=winner).first().id if winner else None
            toss_winner_id = session.query(Teams).filter_by(name=toss_winner).first().id if toss_winner else None
            player_of_the_match_id = session.query(Players).filter_by(name=player_of_the_match).first().id if player_of_the_match else None

            new_match = Matches(
                season=season,
                date=date,
                team1_id=team1_id,
                team2_id=team2_id,
                venue_id=venue_id,
                winner_id=winner_id,
                batting_first_team_id=batting_first_team_id,
                batting_second_team_id=batting_second_team_id,
                toss_winner_id=toss_winner_id,
                player_of_the_match_id=player_of_the_match_id,
                batting_first_runs=0,
                batting_first_wickets=0,
                batting_first_balls=0,
                batting_second_runs=0,
                batting_second_wickets=0,
                batting_second_balls=0
            )
            session.add(new_match)
            session.commit()
            print(f"Added new match: {team1} vs {team2} on {date}")
        except IntegrityError:
            session.rollback()


def insert_deliveries(session):
    for match in load_match_files("./matches"):
        innings = min(2, len(match['innings']))
        team1 = TEAM_MAP.get(match['info']['teams'][0], match['info']['teams'][0])
        team2 = TEAM_MAP.get(match['info']['teams'][1], match['info']['teams'][1])
        date = match['info']['dates'][0]

        matches = session.query(Matches).filter_by(date=date).all()
        if not matches:
            continue
        match_id = None
        for m in matches:
            if m.team1_id == session.query(Teams).filter_by(name=team1).first().id and m.team2_id == session.query(Teams).filter_by(name=team2).first().id:
                match_id = m.id
                break
        if not match_id:
            continue

        for i in range(innings):
            batting_team = TEAM_MAP.get(match['innings'][i]['team'], match['innings'][i]['team'])
            bowling_team = team1 if batting_team == team2 else team2
            batting_team_id = session.query(Teams).filter_by(name=batting_team).first().id
            bowling_team_id = session.query(Teams).filter_by(name=bowling_team).first().id
            innings_data = match['innings'][i]
            for overs in innings_data['overs']:
                over = overs['over']
                for delivery in range(len(overs['deliveries'])):
                    ball_data = overs['deliveries'][delivery]
                    ball = delivery + 1
                    extras_type = None
                    if 'extras' in ball_data:
                        if 'wides' in ball_data['extras']:
                            extras_type = 'wides'
                        elif 'noballs' in ball_data['extras']:
                            extras_type = 'noballs'
                        else:
                            extras_type = list(ball_data['extras'].keys())[0]
                    runs = ball_data['runs']['batter']
                    extras = ball_data['runs']['extras']
                    batter = PLAYER_MAP.get(ball_data['batter'], ball_data['batter'])
                    bowler = PLAYER_MAP.get(ball_data['bowler'], ball_data['bowler'])
                    batter_id = session.query(Players).filter_by(name=batter).first().id
                    bowler_id = session.query(Players).filter_by(name=bowler).first().id
                    wicket = ball_data.get('wickets', None)
                    player_out_id = None
                    wicket_type = None
                    if wicket:
                        player_out = PLAYER_MAP.get(wicket[0]['player_out'], wicket[0]['player_out'])
                        player_out_id = session.query(Players).filter_by(name=player_out).first().id
                        wicket_type = wicket[0]['kind']
                    new_delivery = Deliveries(
                        match_id=match_id,
                        inning=i + 1,
                        batting_team_id=batting_team_id,
                        bowling_team_id=bowling_team_id,
                        over=over,
                        ball=ball,
                        batter_id=batter_id,
                        bowler_id=bowler_id,
                        runs=runs,
                        extras=extras,
                        wicket=wicket_type,
                        player_out_id=player_out_id,
                        extras_type=extras_type
                    )
                    session.add(new_delivery)
                    session.commit()
        print(f"Added deliveries for match: {team1} vs {team2} on {date}")


def insert_player_matches(session):
    for match in load_match_files("./matches"):
        data = match
        season = data['info']['dates'][0].split('-')[0]
        date = data['info']['dates'][0]
        team1 = TEAM_MAP.get(data['info']['teams'][0], data['info']['teams'][0])
        team2 = TEAM_MAP.get(data['info']['teams'][1], data['info']['teams'][1])

        players = set()
        for team in data['info']['players']:
            for player in data['info']['players'][team]:
                player_name = PLAYER_MAP.get(player, player)
                players.add((player_name, TEAM_MAP.get(team, team)))

        matches = session.query(Matches).filter_by(date=date).all()
        match_id = None
        for m in matches:
            if m.team1_id == session.query(Teams).filter_by(name=team1).first().id and m.team2_id == session.query(Teams).filter_by(name=team2).first().id:
                match_id = m.id
        match = session.query(Matches).filter_by(id=match_id).first()

        deliveries_data = pd.read_sql(
            session.query(Deliveries)
            .filter_by(match_id=match_id)
            .statement, session.bind
        )

        # Aggregate match-level stats
        batting_first_team_deliveries = deliveries_data[deliveries_data['batting_team_id'] == match.batting_first_team_id]
        batting_first_runs = int(batting_first_team_deliveries['runs'].sum() + batting_first_team_deliveries['extras'].sum())
        batting_first_wickets = int(len(batting_first_team_deliveries[batting_first_team_deliveries['player_out_id'].notnull()]))
        batting_first_balls = int(len(batting_first_team_deliveries[~batting_first_team_deliveries['extras_type'].isin(['wides', 'noballs'])]))

        batting_second_team_deliveries = deliveries_data[deliveries_data['batting_team_id'] == match.batting_second_team_id]
        batting_second_runs = int(batting_second_team_deliveries['runs'].sum() + batting_second_team_deliveries['extras'].sum())
        batting_second_wickets = int(len(batting_second_team_deliveries[batting_second_team_deliveries['player_out_id'].notnull()]))
        batting_second_balls = int(len(batting_second_team_deliveries[~batting_second_team_deliveries['extras_type'].isin(['wides', 'noballs'])]))

        # Update match aggregates
        match.batting_first_runs = batting_first_runs
        match.batting_first_wickets = batting_first_wickets
        match.batting_first_balls = batting_first_balls
        match.batting_second_runs = batting_second_runs
        match.batting_second_wickets = batting_second_wickets
        match.batting_second_balls = batting_second_balls

        session.add(match)
        session.commit()

        for player, team in players:
            try:
                existing_player = session.query(Players).filter_by(name=player).first()
                if not existing_player:
                    continue

                player_id = existing_player.id
                batting_runs = 0
                balls_faced = 0
                fours = 0
                sixes = 0
                dismissal_type = None
                balls_bowled = 0
                bowling_runs = 0
                wickets = 0
                noballs = 0
                wides = 0
                team_id = session.query(Teams).filter_by(name=team).first().id

                batter_deliveries = deliveries_data[deliveries_data['batter_id'] == player_id]
                batting_runs = int(batter_deliveries['runs'].sum())
                balls_faced = int(len(batter_deliveries[~batter_deliveries['extras_type'].isin(['wides'])]))
                fours = int(len(batter_deliveries[batter_deliveries['runs'] == 4]))
                sixes = int(len(batter_deliveries[batter_deliveries['runs'] == 6]))
                dismissal_type = batter_deliveries.loc[
                    batter_deliveries['player_out_id'] == player_id, 'wicket'
                ].iloc[0] if not batter_deliveries.loc[
                    batter_deliveries['player_out_id'] == player_id
                ].empty else None

                # Filter deliveries for the player as a bowler
                bowler_deliveries = deliveries_data[deliveries_data['bowler_id'] == player_id]
                balls_bowled = int(len(bowler_deliveries[~bowler_deliveries['extras_type'].isin(['wides', 'noballs'])]))
                bowling_runs = int(bowler_deliveries['runs'].sum())
                wickets = int(len(bowler_deliveries[(bowler_deliveries['player_out_id'].notnull()) & (bowler_deliveries['wicket'] != 'run out')]))
                noballs = int(len(bowler_deliveries[bowler_deliveries['extras_type'] == 'noballs']))
                wides = int(len(bowler_deliveries[bowler_deliveries['extras_type'] == 'wides']))

                new_player_match = PlayerMatches(
                    player_id=player_id,
                    match_id=match_id,
                    season=season,
                    date=date,
                    batting_runs=batting_runs,
                    balls_faced=balls_faced,
                    fours=fours,
                    sixes=sixes,
                    dismissal_type=dismissal_type,
                    balls_bowled=balls_bowled,
                    bowling_runs=bowling_runs,
                    wickets=wickets,
                    noballs=noballs,
                    wides=wides,
                    team_id=team_id,
                )
                session.add(new_player_match)
                session.commit()
            except IntegrityError:
                session.rollback()
        print(f"Added player matches for match: {team1} vs {team2} on {date}")
