# Axios CED Lead Finder

Finds Ahmedabad-area manufacturers that could buy **CED (e-coat) coating** from Axios Coating, finds their email IDs, and writes a ready-to-use list for **Claude**, which then sends the emails from your Gmail. This tool itself never sends email and does no tracking.

## Flow
1. `python -m src.main run` -> discover companies (Google Places) -> find emails on their websites -> write `leads_for_claude.md` (+ `.csv`) with up to 30 NEW companies (already-exported ones never appear again).
2. Open a chat with Claude (Gmail connector ON), paste or upload `leads_for_claude.md`, and say: **"Send these emails."** Claude sends one email per company.

## Everything on GitHub (nothing installed on your PC)
1. Create a **private** repo, upload all files (keep the `.github` folder).
2. Get a Google Places API key (browser only, console.cloud.google.com -> enable "Places API (New)" -> Credentials -> API key).
3. Repo -> Settings -> Secrets and variables -> Actions -> New secret: `GOOGLE_PLACES_API_KEY`.
4. Repo -> Actions tab -> "Find new CED leads" -> Run workflow. (It also runs by itself Mon-Sat 10:00 IST.)
5. Open the finished run: the lead list is shown on the run's summary page and saved as `leads_for_claude.md` in the repo. Copy it, paste it to Claude, say "Send these emails."

Edit search terms, areas and the email text in `config.yaml` (you can edit files right on github.com).
Optional: set `catalogue_link` in `config.yaml` to a public Google Drive link of your catalogue.
Keep batches small (about 30/day) to protect your Gmail reputation.
