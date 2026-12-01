# Usage Examples

## Quick Start

### Method 1: Direct Environment Variable (One-time use)
```bash
export TOPDECK_API_KEY="a8861b39-6f0c-4d43-8c31-7170bf875b78"
python gemini-code-1796091452167.py
```

### Method 2: Use .env File (Recommended for local development)
```bash
# Create your local .env file
cp .env.example .env

# Edit .env and add your API key:
# TOPDECK_API_KEY=a8861b39-6f0c-4d43-8c31-7170bf875b78

# Load and run
set -a
source .env
set +a
python gemini-code-1796091452167.py
```

### Method 3: One-liner with Inline Export
```bash
TOPDECK_API_KEY="a8861b39-6f0c-4d43-8c31-7170bf875b78" python gemini-code-1796091452167.py
```

## What Gets Generated

After running the script, you'll have:

```
mtg_standard_matchup_matrix.html  ← Open this in your browser!
matchup_matrix.csv                ← Raw matchup data
archetype_summary.csv             ← Archetype statistics
raw_tournaments.json              ← Full API response backup
```

## Viewing Results

Open the HTML file in your browser:
```bash
# macOS/Linux
open mtg_standard_matchup_matrix.html

# Windows
start mtg_standard_matchup_matrix.html

# Or just drag & drop into your browser
```

## Automatic Updates

The HTML includes auto-refresh functionality:
- **Every 30 minutes**, the page checks for updated data
- If a newer HTML file exists, it auto-loads the latest data
- No manual refresh needed!

## Scheduled Updates

### Linux/Mac - Run every 6 hours
Create `update_mtg_data.sh`:
```bash
#!/bin/bash
export TOPDECK_API_KEY="a8861b39-6f0c-4d43-8c31-7170bf875b78"
cd /path/to/project
python gemini-code-1796091452167.py
```

Add to crontab:
```bash
crontab -e
# Add this line:
0 */6 * * * /path/to/update_mtg_data.sh
```

### Windows - Using Task Scheduler
1. Create a batch file `update_mtg.bat`:
```batch
@echo off
cd C:\path\to\project
set TOPDECK_API_KEY=a8861b39-6f0c-4d43-8c31-7170bf875b78
python gemini-code-1796091452167.py
```

2. Open Task Scheduler → Create Task
3. Set trigger: "Repeat every 6 hours"
4. Set action: Run `update_mtg.bat`

## Customization Examples

### Fetch last 180 days instead of 90
```bash
export TOPDECK_API_KEY="your-key"
export TOPDECK_LAST_DAYS=180
python gemini-code-1796091452167.py
```

### Only include tournaments with 32+ players
```bash
export TOPDECK_API_KEY="your-key"
export TOPDECK_PARTICIPANT_MIN=32
python gemini-code-1796091452167.py
```

### Both customizations together
```bash
export TOPDECK_API_KEY="your-key"
export TOPDECK_LAST_DAYS=180
export TOPDECK_PARTICIPANT_MIN=32
python gemini-code-1796091452167.py
```

## Verifying It Works

After running the script, you should see:
```
Fetching Standard tournaments from the last 90 days (min 16 players)...
Retrieved X tournaments.
Wrote X matchup pairs to matchup_matrix.csv
Wrote X archetypes to archetype_summary.csv
Saved raw response backup to raw_tournaments.json
Generated/updated mtg_standard_matchup_matrix.html
```

If you see this output, the HTML was successfully generated with fresh data!

## Troubleshooting

**Error: "TOPDECK_API_KEY environment variable is not set"**
- Make sure to export the variable BEFORE running the script
- Check: `echo $TOPDECK_API_KEY` (should show your key)

**HTML has no data**
- Check that the script ran successfully (look for final success message)
- Ensure at least one tournament was found in the data range
- Try expanding TOPDECK_LAST_DAYS to get more data

**Browser shows old data**
- The auto-refresh waits 30 minutes before checking for updates
- Force a refresh: Ctrl+F5 (Windows) or Cmd+Shift+R (Mac)
- Or manually run the script again and reload the page
