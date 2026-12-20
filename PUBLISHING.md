# Publishing to this repo -- read this before you publish

This repo is served by nginx on the US server (usiso) at
https://fdroid.acreetionos.org/repo -- since 2026-12-11, at Natalie's
direction, after GitHub Pages deployments started timing out (the Pages
artifact was 1,400,220,151 bytes, over the 1 GB Pages limit). The server
serves a git clone of the same GitHub repo
(`spivanatalie64/acreetion-fdroid-repo`) at
`/var/www/fdroid.acreetionos.org/site` (vhost
`/etc/nginx/sites-available/fdroid.acreetionos.org`, wildcard cert);
DNS is a CNAME to `us.iso.acreetionos.org`. GitHub remains the source of
truth and the push target: after a publish push, update the server with
`ssh usiso 'cd /var/www/fdroid.acreetionos.org/site && git pull'` and
then run the Rule 4 edge check.

## Git LFS -- launcher APKs over 100 MB (added 2026-12-19, Natalie's direction)

GitHub rejects regular git blobs over 100 MB (GH001). Launcher builds
since the GeckoView Feed landed are ~200 MB (1.22-generic:
215,250,327 bytes), so launcher APKs are stored in Git LFS:

- `.gitattributes` tracks `repo/org.acreetionos.launcher_*.apk` with
  `filter=lfs diff=lfs merge=lfs -text`. Only files staged AFTER this
  rule are LFS objects; older launcher APKs already in the repo remain
  regular blobs (`git lfs fsck` notes them as "should have been a
  pointer" -- that is expected, do not migrate history for it).
- Every clone needs git-lfs installed and `git lfs install` run, and a
  plain `git pull` is NOT enough: run `git lfs pull` after it, then
  verify the served APK is the real file (size + sha256), never a
  ~130-byte LFS pointer text file. This applies in particular to the
  usiso serving clone above (git-lfs 3.7.0 lives in `~/.local/bin`
  there; prepend it to PATH for pull commands).
- The GitHub Pages fallback CANNOT serve LFS files (Pages would serve
  the pointer text). If traffic is ever repointed to Pages, LFS-tracked
  APKs break until they are materialised another way. The GitHub Pages deployment still exists
but no longer receives traffic; it is the fallback (repoint the CNAME to
`spivanatalie64.github.io` to revert). The rules below exist because of a
real incident (2026-12-04, recorded at the bottom). They are not optional.

## Rule 1 -- APK filenames are versioned, always

Every APK in `repo/` is named with its version in the filename, so a new
version is always a new URL (see "Why" below). The exact form depends on
when the release is published:

**Releases published AFTER 2026-12-11** (Natalie's naming rule, 2026-12-11)
are named

```
<packageId>_<versionName>_<versionCode>_<sourceCommitShort>.apk
      e.g. org.acreetionos.tube_1.5_6_<commit>.apk
```

The `<sourceCommitShort>` is the short commit identifier of the source
commit the APK was built from. That means the source must be committed
**before** the release build runs: a source tree that is not a git repo
yet gets committed first. Never invent a commit identifier -- if there is
no commit, there is no release name yet, and the release waits until the
source is committed.

**Releases published on or before 2026-12-11 keep the old form**,

```
<packageId>_<versionCode>.apk      e.g. org.acreetionos.launcher_8.apk
```

Files already published under the old scheme keep their names: Natalie's
2026-12-11 rule applies going forward only, and existing/live releases are
NOT renamed. The new scheme extends the old one -- it adds the versionName
and the source commit to the same unique-per-version filename -- it does
not replace any of the protections below.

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
5. Update the US server's serving clone:
   `ssh usiso 'cd /var/www/fdroid.acreetionos.org/site && git pull'`
   (added 2026-12-11 with the move off GitHub Pages).
6. Run `python3 verify-edge.py` until it passes against the live edge.
7. Regenerate the app lists (Rule 5): `python3 gen-applist.py`, or
   confirm with `python3 gen-applist.py --check` that both websites
   already match the live index. (Since 2026-12-11 the root page is
   served from the US server clone, so after gen-applist's root-page
   commit, repeat step 5's `git pull` on usiso before its live check
   can pass.)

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
