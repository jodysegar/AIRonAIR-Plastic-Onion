# How to shut down AI Reporting on AI Reporting

You own everything: the GitHub repo, the domain, and all the data. Claude has no account of its own, so anything it can do, you can undo. Pick the step that fits.

## Take the whole site offline (1 minute, reversible)
1. Open the site's GitHub repository → **Settings** → **Pages**.
2. Under "Build and deployment", set Source to **None**, or click **Unpublish site**.
The site stops loading within a few minutes. Turn Pages back on later to restore it.

## Stop the daily bot (30 seconds, reversible)
Repo → **Actions** → "Daily wire and images" (it is asked to run hourly) → **⋯** → **Disable workflow**.

## Stop the daily AI-written stories
Twice a day Claude writes new pieces: about 3:40 AM New York time (up to two pieces and one small fix) and about 10:45 PM (one piece). To stop them, open your scheduled tasks in Claude and turn off "AI Reporting on AI Reporting: daily newsroom run" and "AI Reporting on AI Reporting: evening newsroom run". Or just tell Claude in the project.

## Hide the code and history too
Repo → **Settings** → scroll to **Danger Zone** → **Change visibility** → **Private**.
This also takes the site down on a free GitHub account.

## Remove one story, profile or Wire item
Tell Claude in the project, or edit `app.html` on github.com (pencil icon) and delete the entry from the `STORIES` or `PROFILES` list. Pieces written by the daily run live in `data/stories.json`. Wire items live in `data/wire.json`. The change is live within a few minutes.

## Stop Claude's access
claude.ai Settings → Connectors → GitHub → disconnect, or remove the Claude app at github.com/settings/installations.

## The domain
In the Cloudflare dashboard, delete the DNS records that point to GitHub, or turn off auto-renew to let the domain lapse.

## Permanent deletion (cannot be undone)
Repo → Settings → Danger Zone → **Delete this repository**. Keep a copy first: Code → Download ZIP.
