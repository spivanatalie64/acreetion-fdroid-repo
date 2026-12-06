# Publishing to this repo -- read this before you publish

This repo is served by GitHub Pages (Fastly edge, `Cache-Control: max-age=600`)
at https://fdroid.acreetionos.org/repo. The rules below exist because of a
real incident (2026-12-04, recorded at the bottom). They are not optional.

## Rule 1 -- APK filenames are versioned, always

Every APK in `repo/` is named

```
<packageId>_<versionCode>.apk      e.g. org.acreetionos.launcher_8.apk
```

`fdroid update` puts whatever filename it finds in `repo/` into the index,
so the versioned name must be the file's name **before** `fdroid update`
runs. Never copy a new version over a fixed name like `acreetion-launcher.apk`.

Why: a fixed filename means a new version replaces the old version's bytes
at the *same URL*. Caches (the edge's 600 s max-age, and every client's own
caches) can then pair an index entry with the wrong version's bytes, and
F-Droid refuses the install with "Download failed: IOException Hash not
matching". With versioned names, a new version is a new URL; an old index
entry still points at the old version's URL, whose bytes still match its
hash. The race is structurally impossible.

## Rule 2 -- keep the previous version listed

When you publish version N of an app, keep version N-1's APK in `repo/`
under its versioned name so the regenerated index lists both. A client
holding a slightly stale index then still finds a file whose hash matches
the entry it picked. (The launcher carries codes 7 and 8 this way since
2026-12-04.) Drop a version only deliberately, never as a side effect.

## Rule 3 -- APKs land first, the index lands last

Publish order in the commit(s): the new/changed APK files first, then the
regenerated index files (`index-v1.json`, `index-v2.json`, `index-v1.jar`,
`index.jar`, `index.xml`). If the pushes are split, wait out the edge
max-age (600 s) between the APK push and the index push. A client must
never be able to fetch an index that references bytes the edge cannot
serve yet.

## Rule 4 -- a publish is done only when the EDGE check passes

After pushing, run:

```
python3 verify-edge.py
```

It fetches the live index from fdroid.acreetionos.org and downloads every
version of every package from the public edge, comparing sha256 + size.
"Verified locally" is not verified: the local `repo/` directory cannot
show cache behaviour, and this repo's worst failure was invisible locally.
If the edge still serves the previous index (timestamp unchanged), wait
for the cache/deploy to roll and re-run until it passes.

## Rule 5 -- after the edge check passes, regenerate the app lists

The app lists on the ROM site (natalies-rom.nataliespiva.us/apps) and on
this repo's site root (fdroid.acreetionos.org) are generated from the
repo index by `gen-applist.py` -- never hand-edited (Natalie's rule,
2026-12-06: new apps must appear on the websites automatically).

Once `verify-edge.py` passes for a publish, run:

```
python3 gen-applist.py
```

It renders both pages from the live index, deploys them (ROM site via
Cloudflare Pages; the root page via the PC clone, in its own commit --
root-page commits stay separate from APK/index commits), and verifies
both live pages against the index before it calls itself done. A publish
is **not done** until the app lists are regenerated, or a
`gen-applist.py --check` run confirms they already match the live index.
A safety-net cron on the VM also runs `--check` every 3 hours and
redeploys only what is stale; its log is `applist-live.log`. If the
generator fails loud (index unreachable or unparseable), it changes
nothing -- fix the index problem first, then re-run it.

## How a publish runs today (2026-12-04 state)

1. Stage the signed APK in the maintainer tree (`~/workspace/fdroid-repo`)
   under its versioned name; keep the previous version's file in place.
2. Update `metadata/<packageId>.yml` if the release needs it.
3. Regenerate + re-sign the index:
   `fdroid update` with the fdroidenv venv, JDK 21 and build-tools 35 on
   PATH (repo key fingerprint
   B9:DA:C1:88:FB:C9:09:5D:28:86:55:6A:FB:54:B1:4E:DF:77:EB:B3:2E:6C:63:D1:05:BD:6D:43:EB:79:25:A5).
4. Sync `repo/` (+ any root docs) to the PC clone of this repo, review
   `git status`, commit, push (never force-push).
5. Run `python3 verify-edge.py` until it passes against the live edge.
6. Regenerate the app lists (Rule 5): `python3 gen-applist.py`, or
   confirm with `python3 gen-applist.py --check` that both websites
   already match the live index.

## Incident record -- 2026-12-04, "Hash not matching"

- 16:21 PT: launcher code 8 / 1.6-generic published the old way -- its
  bytes overwrote code 7's at the fixed URL `repo/acreetion-launcher.apk`.
- ~16:26 PT: Natalie tapped Install and got "Download failed: IOException
  Hash not matching". The edge could still pair the new index with cached
  old bytes inside the 600 s cache window.
- ~16:30 PT: an integrity check fetched the live index and every APK from
  the edge: 16/16 matched, and the incident was called a cleared race.
- 16:39 PT: Natalie retried and got the *identical* error. The live index
  (v1 and v2) listed only code 8, and the edge served code 8's bytes with
  matching hash -- the server side was provably consistent. The remaining
  explanation is client-side state: her F-Droid client still held code 7's
  hash for that URL (a not-yet-refreshed index and/or the failed 16:26
  download sitting in its cache). Against a shared filename, that state
  fails forever; no server-side fix can satisfy two different hashes at
  one URL.
- Fix (same day): all 16 current versions migrated to versioned filenames,
  launcher code 7 restored to the index at its own versioned URL alongside
  code 8, index regenerated and re-signed, old fixed-name files removed,
  and Rules 1-4 above written down. From here on, any index a client can
  hold points at URLs whose bytes match that index's hashes.
