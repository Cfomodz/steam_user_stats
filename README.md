# Steam User Game Activity Checker

A Flask web application that checks if a Steam user has played a specific game recently using the Steam Web API.

## Features

- Check if a user has played a specific game in the last 2 weeks
- Search by game name or Steam App ID  
- Autocomplete game suggestions from user's library
- Beautiful, responsive web interface
- Displays playtime statistics

## Setup

### 1. Get a Steam API Key

1. Visit [Steam API Key Registration](https://steamcommunity.com/dev/apikey)
2. Sign in with your Steam account
3. Register for a Steam Web API Key
4. Copy your API key

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Environment Variable

Set your Steam API key as an environment variable:

```bash
# Linux/Mac
export STEAM_API_KEY="your_steam_api_key_here"

# Windows
set STEAM_API_KEY=your_steam_api_key_here
```

### 4. Run the Application

```bash
python user_stats.py
```

The application will be available at: `http://localhost:5000`

## Usage

1. **Get your Steam ID**: 
   - Your Steam ID is a 17-digit number starting with `7656`
   - You can find it by visiting your Steam profile and looking at the URL
   - Or use a Steam ID converter website

2. **Enter game information**:
   - Type the game name (e.g., "Counter-Strike 2") 
   - Or use the Steam App ID (e.g., "730")
   - The app will suggest games from your library as you type

3. **View results**:
   - See if the game was played recently (within 2 weeks)
   - View playtime statistics
   - Check total hours played

## Important Notes

- **Privacy**: Your Steam profile must be set to "Public" for the API to access your game data
- **Limitations**: The Steam API only provides playtime data for the last 2 weeks, not daily breakdowns
- **Recent Activity**: The app checks if you've played in the last 2 weeks, which is the closest approximation to "today" that the Steam API allows

## API Endpoints

- `GET /` - Main web interface
- `POST /check_game` - Check if user played a specific game
- `GET /search_games/<steamid>` - Get user's owned games for autocomplete

## Steam API Reference

This application uses the following Steam Web API endpoints:
- `IPlayerService/GetRecentlyPlayedGames` - Gets games played in the last 2 weeks
- `IPlayerService/GetOwnedGames` - Gets user's complete game library

## Error Handling

The application handles various error cases:
- Invalid Steam IDs
- Private profiles
- Games not found in library
- Network connection issues
- Missing API key

## Security

- API key is stored as an environment variable
- No user data is stored or logged
- All API calls are made server-side

