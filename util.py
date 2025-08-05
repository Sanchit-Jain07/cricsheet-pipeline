import requests
import pandas as pd

VENUE_MAP = {
    'Green Park': 'Green Park Stadium, Kanpur',
    'Shaheed Veer Narayan Singh International Stadium': 'Shaheed Veer Narayan Singh International Cricket Stadium, Raipur',
    'Barabati Stadium': 'Barabati Stadium, Cuttack',
    'Maharashtra Cricket Association Stadium': 'Maharashtra Cricket Association Stadium, Pune',
    'JSCA International Stadium Complex': 'JSCA International Stadium Complex, Ranchi',
    'Subrata Roy Sahara Stadium': 'Maharashtra Cricket Association Stadium, Pune',
    'Rajiv Gandhi International Stadium': 'Rajiv Gandhi International Cricket Stadium, Hyderabad',
    'Rajiv Gandhi International Stadium, Uppal': 'Rajiv Gandhi International Cricket Stadium, Hyderabad',
    'Rajiv Gandhi International Stadium, Uppal, Hyderabad': 'Rajiv Gandhi International Cricket Stadium, Hyderabad',
    'Feroz Shah Kotla': 'Arun Jaitley Stadium, Delhi',
    'Himachal Pradesh Cricket Association Stadium': 'Himachal Pradesh Cricket Association Stadium, Dharamsala',
    'M Chinnaswamy Stadium': 'M. Chinnaswamy Stadium, Bengaluru',
    "St George's Park": "St George's Park, Port Elizabeth",
    'Eden Gardens': 'Eden Gardens, Kolkata',
    'De Beers Diamond Oval': 'De Beers Diamond Oval, Kimberley',
    'Arun Jaitley Stadium': 'Arun Jaitley Stadium, Delhi',
    'OUTsurance Oval': 'OUTsurance Oval, Bloemfontein',
    'Sawai Mansingh Stadium': 'Sawai Mansingh Stadium, Jaipur',
    'Sardar Patel Stadium, Motera': 'Narendra Modi Stadium, Ahmedabad',
    'Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium': 'Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium, Visakhapatnam',
    'Sharjah Cricket Stadium': 'Sharjah Cricket Stadium, Sharjah',
    'Holkar Cricket Stadium': 'Holkar Cricket Stadium, Indore',
    'Saurashtra Cricket Association Stadium': 'Saurashtra Cricket Association Stadium, Rajkot',
    'SuperSport Park': 'SuperSport Park, Centurion',
    'Wankhede Stadium': 'Wankhede Stadium, Mumbai',
    'MA Chidambaram Stadium': 'M. A. Chidambaram Stadium, Chennai',
    'MA Chidambaram Stadium, Chepauk, Chennai': 'M. A. Chidambaram Stadium, Chennai',
    'Sheikh Zayed Stadium': 'Sheikh Zayed Stadium, Abu Dhabi',
    'MA Chidambaram Stadium, Chepauk': 'M. A. Chidambaram Stadium, Chennai',
    'Dr DY Patil Sports Academy': 'Dr DY Patil Sports Academy, Mumbai',
    'New Wanderers Stadium': 'New Wanderers Stadium, Johannesburg',
    'Punjab Cricket Association IS Bindra Stadium, Mohali, Chandigarh': 'Punjab Cricket Association IS Bindra Stadium, Mohali',
    'Buffalo Park': 'Buffalo Park, East London',
    'Newlands': 'Newlands, Cape Town',
    'Punjab Cricket Association Stadium, Mohali': 'Punjab Cricket Association IS Bindra Stadium, Mohali',
    'Punjab Cricket Association IS Bindra Stadium': 'Punjab Cricket Association IS Bindra Stadium, Mohali',
    'Kingsmead': 'Kingsmead, Durban',
    'Nehru Stadium': 'Nehru Stadium, Kochi',
    'Brabourne Stadium': 'Brabourne Stadium, Mumbai',
}

def get_espn_id(name):
    """
    Get the ESPN ID for a given player name.
    
    Args:
        name (str): The name of the player.
    
    Returns:
        str: The ESPN ID of the player.
    """
    df = pd.read_csv('people.csv')
    df = df[df['name'].str.contains(name, case=False)]
    if not df.empty:
        return int(df.iloc[0]['key_cricinfo'])
    else:
        return None  


def get_player_full_name(name):
    espn_id = get_espn_id(name)
    if espn_id is None:
        return None
    url = f"http://core.espnuk.org/v2/sports/cricket/athletes/{espn_id}"
    session = requests.Session()
    try:
        response = session.get(url)
        data = response.json()
        if 'displayName' in data:
            return data['displayName']
        else:
            return None
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data for {name}: {e}")
        return None