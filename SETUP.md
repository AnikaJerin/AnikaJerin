# GitHub activity dashboard

1. Push the README, `assets/github-activity.svg`, `docs/`, `scripts/activity.py`, and `.github/workflows/activity.yml` to the default branch of `AnikaJerin/AnikaJerin`.
2. In **Settings → Pages**, choose **GitHub Actions** as the publishing source. The dashboard uses this profile repository’s Pages URL. It can also be linked from the portfolio.
3. Run **Refresh GitHub activity** from the Actions tab. The workflow fetches the profile data, commits the refreshed README card when it changes, and publishes the dashboard. The repository must allow Actions to write to the default branch.

The refresh is scheduled hourly at minute 17 UTC. The dashboard checks for a new snapshot every five minutes while open. GitHub can delay contribution indexing or scheduled workflows. The timestamp shows when the displayed data was collected.

The contribution trend follows GitHub’s profile calendar. Depending on profile visibility settings, that calendar may include anonymized private activity. The merged PR metric counts PRs authored by AnikaJerin and merged into public repositories owned by another account or organization during the selected period.
