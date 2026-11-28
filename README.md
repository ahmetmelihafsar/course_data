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
Merging publishes the snapshot to the legacy app. Run another refresh when a
new snapshot is needed. The existing notebook and saved HTML are historical.
