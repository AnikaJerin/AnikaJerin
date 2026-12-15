# GitHub profile activity

1. Push the README, `assets/github-activity.svg`, `scripts/activity.py`, and `.github/workflows/activity.yml` to the default branch of `AnikaJerin/AnikaJerin`.
2. Run **Refresh GitHub activity** from the Actions tab. The workflow fetches the profile data and commits the refreshed README card when it changes. The repository must allow Actions to write to the default branch.

The card appears directly on the GitHub profile README. GitHub Pages can stay disabled. The refresh is scheduled hourly at minute 17 UTC. GitHub can delay contribution indexing or scheduled workflows. The card shows the date the displayed data was collected.

The contribution total follows GitHub’s profile calendar. Depending on profile visibility settings, that calendar may include anonymized private activity. Active days counts UTC dates with at least one contribution in the last 90 days. Commit contributions uses GitHub’s separate commit count for the same period.
