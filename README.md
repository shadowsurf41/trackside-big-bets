# Trackside Big Bets alerts

Checks https://trackside.co.nz/market-signals (Big Bets) every ~5 minutes and
sends a push notification to your phone for each new one.

## Setup (about 5 minutes)

1. **Phone:** install the free **ntfy** app (iOS / Android). Tap **+**, subscribe to a
   topic with a long random name nobody would guess, e.g. `bigbets-k7q2xv9m4t`.
   (Anyone who knows the topic name can read it, so don't use something obvious.)
2. **GitHub:** create a new repository and upload these files, keeping the
   `.github/workflows/` folder structure.
3. In the repo go to **Settings → Secrets and variables → Actions → New repository secret**.
   Name: `NTFY_TOPIC`, value: your topic name from step 1.
4. Go to the **Actions** tab, enable workflows if asked, open
   **Trackside Big Bets alert** and click **Run workflow** once.
   - The first run only records what's already there (no flood of alerts).
   - From then on, each new Big Bet arrives as a notification. Tapping it opens the race on TAB.

## Notes

- GitHub's 5-minute schedule is "best effort"; runs are often 5–15 minutes apart.
- GitHub disables scheduled workflows after 60 days with no repo activity. The bot's
  commits to `seen.json` count as activity whenever big bets appear, but if it ever
  stops, re-enable it in the Actions tab.
- If runs fail with HTTP 403, Trackside is blocking GitHub's servers and this
  approach won't work as-is.
- Public repo = unlimited free Actions minutes. In a private repo, a 5-minute schedule
  uses roughly 9,000 minutes/month, over the free 2,000. Use `*/15` instead if private.
