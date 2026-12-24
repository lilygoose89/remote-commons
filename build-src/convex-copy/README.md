# Convex copy versions

This folder is the Convex function source for the preview copy editor, plus the existing hackathon tables and functions so a later deploy from here does not drop them.

Deployment: `https://calm-hare-950.convex.cloud`

Do not commit a deploy key, token, or `.env` file. The browser uses only the public Convex URL and the public function names `copy:save`, `copy:latest`, `copy:list`, and `copy:latestAll`.

## Tables

Unchanged from the hackathon schema:

- `votes`
- `room`
- `anon`

Also listed so a later deploy does not drop it:

- `views` (Save your view on the Index)

New table:

- `copyVersions` — append-only page copy saves

## Functions the preview page calls

- `copy:save` — mutation. Inserts one new version with page, text before, text after, HTML before, HTML after, writer name, and date/time. Never updates or deletes an older row.

The pull script calls:

- `copy:latestAll` — query. Latest saved version of each page.

Other copy queries, unused by the page:

- `copy:latest`
- `copy:list`

Existing functions kept in this folder: `votes.ts`, `room.ts`, and `views.ts`. `votes.ts` and `room.ts` are the hackathon sources, unchanged. `views.ts` is reconstructed from the live Index save-your-view client, because that module is not in this repository. Before deploying, compare `views.ts` with the functions currently on the deployment.

## Deploy (needs a Convex deploy key)

This change is not deployed yet. Save on the preview will fail until someone with the deploy key runs:

```
cd build-src/convex-copy
npm install
npx convex deploy
```

Point the CLI at the existing `calm-hare-950` deployment. Do not create a new project. Confirm the dashboard still lists `votes`, `room`, `anon`, and `views` after deploy.

Until that deploy, the Edit button still works, and Save shows an error instead of claiming the version was stored.
