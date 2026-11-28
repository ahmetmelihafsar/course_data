# Course Notifier legacy catalog

The legacy mobile app reads `data/data.json` from the `main` branch. To refresh
it, run this from a review branch with Python 3.11 or later.

```sh
python refresh_catalog.py
```

The script reads the live Course Notifier service's Sabancı catalog. That service
fetches the public SUIS Banner class schedule and reports its selected term and
section count in its health response. The script checks those values, catalog
freshness, and the mobile app's course and meeting fields before replacing the
file.

Review the new term and count, then submit the catalog change as a pull request.
Merging publishes the snapshot to the legacy app. The existing notebook and
saved HTML are historical.

## Scheduled refresh

The **Refresh Sabancı catalog** workflow runs on Mondays at 06:23 UTC and can
also run on demand from the Actions tab. It validates the live snapshot and
opens a pull request for changed data. Each snapshot gets its own branch so
retries can reuse that branch and skip snapshots that already received a pull
request.

Before the first run, enable **Allow GitHub Actions to create and approve pull
requests** under **Settings → Actions → General → Workflow permissions**.
The workflow uses the built-in `GITHUB_TOKEN` to publish the branch and open
the pull request. A maintainer reviews and merges catalog updates.
