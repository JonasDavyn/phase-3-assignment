# 🚀 Quick Start Guide

## In 30 Seconds

```bash
# 1. Set your API key
export TOPDECK_API_KEY="a8861b39-6f0c-4d43-8c31-7170bf875b78"

# 2. Run the script
python gemini-code-1796091452167.py

# 3. Open in browser
open mtg_standard_matchup_matrix.html
```

**Done!** 🎉 You now have an interactive MTG matchup matrix with the latest tournament data.

---

## What Just Happened?

✅ Fetched latest tournament data from TopDeck.gg  
✅ Generated fresh HTML with current statistics  
✅ Created CSV files with matchup data  
✅ HTML includes auto-refresh (checks every 30 min)  

---

## See Updated Data

**Every time you run the script:**
- HTML regenerates with new data
- Timestamp updates to show when data was fetched
- Browser auto-checks for updates every 30 minutes

---

## For Regular Updates

Add to crontab (runs every 6 hours):
```bash
0 */6 * * * export TOPDECK_API_KEY="a8861b39-6f0c-4d43-8c31-7170bf875b78" && cd /path/to/project && python gemini-code-1796091452167.py
```

---

## Color Legend

🟢 **Green** = Good matchup (>60% win rate)  
🟡 **Gray** = Neutral matchup (40-60% win rate)  
🔴 **Red** = Bad matchup (<40% win rate)  

---

## Need Help?

- **Setup issues?** → Read [SETUP.md](SETUP.md)
- **Usage examples?** → Read [USAGE_EXAMPLE.md](USAGE_EXAMPLE.md)
- **Full details?** → Read [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)

---

## Security Reminder

⚠️ Your API key is in `TOPDECK_API_KEY` environment variable  
✅ Never commit it to git (`.gitignore` protects you)  
✅ Use `.env` file for local development (also ignored by git)  

---

**That's it!** Enjoy your MTG metagame analytics! 🃏
