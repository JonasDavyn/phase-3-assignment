# MTG Standard Matchup Matrix Analytics

A Python script that fetches Magic: The Gathering Standard tournament data from [TopDeck.gg](https://topdeck.gg) and generates an interactive HTML matchup matrix with real-time win rate statistics.

## Features

✅ **Automatic HTML Generation** - HTML is regenerated every time the script runs with fresh data  
✅ **Live Data Updates** - Fetches latest tournament data from TopDeck.gg API  
✅ **Win Rate Analysis** - Calculates win rates with 95% Wilson score interval confidence  
✅ **Archetype Classification** - Automatically classifies decks into Standard archetypes  
✅ **Interactive Visualization** - Beautiful dark-themed HTML with sticky headers and color-coded win rates  
✅ **Auto-Refresh** - Browser automatically checks for updates every 30 minutes  
✅ **Secure Configuration** - API key managed via environment variables

## Setup

### 1. Install Dependencies

```bash
pip install pandas requests
```

### 2. Configure Your API Key

You have two options:

**Option A: Set environment variable (recommended for scripts)**
```bash
export TOPDECK_API_KEY="a8861b39-6f0c-4d43-8c31-7170bf875b78"
```

**Option B: Create a `.env` file (recommended for local development)**
```bash
cp .env.example .env
# Edit .env and replace "your-api-key-here" with your actual API key
```

Then load it before running:
```bash
set -a
source .env
set +a
python gemini-code-1796091452167.py
```

### 3. Run the Script

```bash
python gemini-code-1796091452167.py
```

## Output Files

The script generates:

- **mtg_standard_matchup_matrix.html** - Interactive visualization (view in browser)
- **matchup_matrix.csv** - Raw matchup data
- **archetype_summary.csv** - Archetype statistics
- **raw_tournaments.json** - Full tournament data backup

## How It Works

1. **Fetches Data**: Queries TopDeck.gg API for recent Standard tournaments
2. **Processes Matches**: Extracts deck info and match results
3. **Classifies Decks**: Identifies archetypes based on card signatures
4. **Calculates Stats**: Computes win rates with confidence intervals
5. **Generates HTML**: Creates a fresh HTML file with all current data
6. **Updates Display**: HTML includes auto-refresh every 30 minutes

## Customization

Control data retrieval with environment variables:

```bash
# Fetch last 180 days instead of 90
export TOPDECK_LAST_DAYS=180

# Only include tournaments with 32+ players
export TOPDECK_PARTICIPANT_MIN=32
```

## Archetype Detection

The script recognizes these Standard archetypes (customize in code):
- Mono-Red Aggro
- Azorius Control
- Golgari Midrange
- Domain Ramp
- Gruul Prowess
- Esper Pixie / Bounce
- Rogue / Other (fallback)

Add or modify archetype rules in the `classify_deck()` function.

## HTML Features

- **Color-Coded Win Rates**: Green (60%+) → Red (<40%)
- **Sticky Headers**: Easily navigate large matchup tables
- **Confidence Intervals**: 95% Wilson score intervals for statistical validity
- **Summary Statistics**: Pilot counts and aggregate matchup data
- **Auto-Refresh**: Browser checks for updates every 30 minutes

## Scheduling Updates

### Linux/Mac (cron)
```bash
# Update every 6 hours
0 */6 * * * cd /path/to/project && export TOPDECK_API_KEY="your-key" && python gemini-code-1796091452167.py
```

### Windows (Task Scheduler)
Create a batch file and schedule it to run periodically with your TOPDECK_API_KEY set.

## Important Security Notes

⚠️ **Never commit your API key to version control**
- Use `.env` files (added to `.gitignore`)
- Use environment variables in production
- Use `.env.example` as a template for collaborators

## Troubleshooting

**"TOPDECK_API_KEY environment variable is not set"**
- Ensure you've set the environment variable before running
- Check: `echo $TOPDECK_API_KEY`

**"HTTP error from TopDeck.gg API"**
- Verify your API key is correct
- Check TopDeck.gg API status
- Review rate limiting (wait a moment and retry)

**No data displayed**
- Ensure the script ran successfully (check output messages)
- Verify sufficient tournaments exist in the data range
- Check browser console for JavaScript errors

## License

Provide as needed.

## Support

For TopDeck.gg API documentation, visit: https://topdeck.gg/api
