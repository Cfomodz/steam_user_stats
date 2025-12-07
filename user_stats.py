import requests
import json
import os
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

class SteamUserStats:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "http://api.steampowered.com"
    
    def get_recently_played_games(self, steamid):
        """Get recently played games for a Steam user."""
        url = f"{self.base_url}/IPlayerService/GetRecentlyPlayedGames/v0001/"
        params = {
            'key': self.api_key,
            'steamid': steamid,
            'format': 'json'
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching recently played games: {e}")
            return None
    
    def get_owned_games(self, steamid):
        """Get owned games for a Steam user with app info."""
        url = f"{self.base_url}/IPlayerService/GetOwnedGames/v0001/"
        params = {
            'key': self.api_key,
            'steamid': steamid,
            'include_appinfo': 1,
            'format': 'json'
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching owned games: {e}")
            return None
    
    def check_game_played_today(self, steamid, game_name_or_appid):
        """Check if a user has played a specific game today."""
        # Get recently played games (last 2 weeks)
        recent_games_data = self.get_recently_played_games(steamid)
        
        if not recent_games_data or 'response' not in recent_games_data:
            return {
                'success': False, 
                'message': 'Unable to fetch recent games data. Check Steam ID and privacy settings.'
            }
        
        recent_games = recent_games_data['response'].get('games', [])
        
        # Find the specific game
        target_game = None
        for game in recent_games:
            # Check by name or appid
            if (str(game.get('appid', '')) == str(game_name_or_appid) or 
                game.get('name', '').lower() == str(game_name_or_appid).lower()):
                target_game = game
                break
        
        if not target_game:
            # Check if the game exists in owned games but wasn't played recently
            owned_games_data = self.get_owned_games(steamid)
            if owned_games_data and 'response' in owned_games_data:
                owned_games = owned_games_data['response'].get('games', [])
                for game in owned_games:
                    if (str(game.get('appid', '')) == str(game_name_or_appid) or 
                        game.get('name', '').lower() == str(game_name_or_appid).lower()):
                        return {
                            'success': True,
                            'played_today': False,
                            'game_found': True,
                            'game_name': game.get('name', 'Unknown'),
                            'message': 'Game found in library but not played in the last 2 weeks.'
                        }
            
            return {
                'success': True,
                'played_today': False,
                'game_found': False,
                'message': 'Game not found in user\'s library or recent games.'
            }
        
        # Check if played today
        # Since Steam API doesn't provide daily breakdown, we'll check if there's recent playtime
        # This is a limitation of the Steam API - it only shows 2-week totals
        playtime_2weeks = target_game.get('playtime_2weeks', 0)
        
        return {
            'success': True,
            'played_today': playtime_2weeks > 0,  # Approximation - if played in 2 weeks
            'game_found': True,
            'game_name': target_game.get('name', 'Unknown'),
            'playtime_2weeks': playtime_2weeks,
            'playtime_forever': target_game.get('playtime_forever', 0),
            'message': f"{'Game was played recently (within 2 weeks)' if playtime_2weeks > 0 else 'Game not played in the last 2 weeks'}"
        }

# Initialize Steam API client
steam_api = None

@app.route('/')
def index():
    """Main page with form to check game activity."""
    return render_template('index.html')

@app.route('/check_game', methods=['POST'])
def check_game():
    """API endpoint to check if user played a game today."""
    global steam_api
    
    if not steam_api:
        return jsonify({
            'success': False,
            'message': 'Steam API not configured. Please set STEAM_API_KEY environment variable.'
        })
    
    data = request.get_json()
    steamid = data.get('steamid')
    game = data.get('game')
    
    if not steamid or not game:
        return jsonify({
            'success': False,
            'message': 'Please provide both Steam ID and game name/ID.'
        })
    
    result = steam_api.check_game_played_today(steamid, game)
    return jsonify(result)

@app.route('/search_games/<steamid>')
def search_games(steamid):
    """Get user's owned games for autocomplete."""
    global steam_api
    
    if not steam_api:
        return jsonify([])
    
    games_data = steam_api.get_owned_games(steamid)
    if not games_data or 'response' not in games_data:
        return jsonify([])
    
    games = games_data['response'].get('games', [])
    game_list = [{'appid': game['appid'], 'name': game['name']} for game in games]
    return jsonify(game_list)

def initialize_steam_api():
    """Initialize Steam API with API key from environment."""
    global steam_api
    api_key = os.environ.get('STEAM_API_KEY')
    
    if not api_key:
        print("Warning: STEAM_API_KEY environment variable not set.")
        print("Get your API key from: https://steamcommunity.com/dev/apikey")
        return False
    
    steam_api = SteamUserStats(api_key)
    return True

if __name__ == '__main__':
    if initialize_steam_api():
        print("Steam API initialized successfully!")
    else:
        print("Steam API not initialized. Some features may not work.")
    
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    
    app.run(debug=True, host='0.0.0.0', port=5000)

