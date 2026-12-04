# Per-App Icons -- Acreetion F-Droid Repo

Direction: Natalie (2026-12-03 ~22:19 PT) -- "All of my applications need
to have different logos."

Design: one family, one icon per app. Every icon is a rounded square on
the same dark violet-charcoal base (#2b2042 -> #141020), with an accent
rim in the app's own colour and one bold glyph, no text, legible at
48dp. Icons are drawn programmatically (PIL, vector-style shapes at
768px, downscaled to the 192x192 `res/drawable/icon.png` each build
uses) -- generator: `~/workspace/icon-work/gen_icons.py`, masters:
`~/workspace/icon-work/masters/`, contact sheet:
`~/workspace/icon-work/contact-sheet-all16.png`.

Old shared icon: sha256 prefix `47d08942` (1,200 bytes) -- it was the
icon for adapter, calendar, cloud, contacts, docs, messages, phone,
photos, services, tty, tube and watch. Postdrip had a 401-byte
placeholder of its own; Viewer (View3D) had an 8,736-byte icon of its
own; both are replaced too so the whole repo is one family.

| App | Glyph | Accent | Old icon -> new icon (sha256, first 8) | Version before -> after |
|---|---|---|---|---|
| AcreetionServices | gear in orbit ring | violet #9b59b6 | 47d08942 -> adec86c0 | 1.4 (5) -> 1.5 (6) |
| Acreetion Cloud | cloud | green #2ecc71 | 47d08942 -> 6d0cada1 | 1.7 (8) -> 1.8 (9) |
| Acreetion Docs | document page with lines | blue #3498db | 47d08942 -> f1433130 | 1.4 (5) -> 1.5 (6) |
| Acreetion Calendar | calendar page with date grid | red #e74c3c | 47d08942 -> cdaca1b2 | 1.4 (5) -> 1.5 (6) |
| Acreetion Contacts | person in address book | yellow #f1c40f | 47d08942 -> 790c44ca | 1.4 (5) -> 1.5 (6) |
| Acreetion Photos | framed picture, sun + mountains | pink #e87eb8 | 47d08942 -> 50cdf10a | 1.4 (5) -> 1.5 (6) |
| Acreetion Phone | handset | green #2ecc71 | 47d08942 -> 64c2ff6f | 2.0 (3) -> 2.1 (4) |
| Acreetion Messages | speech bubble with dots | teal #1abc9c | 47d08942 -> 2244424b | 1.1 (2) -> 1.2 (3) |
| Acreetion Tube | play button in a screen | orange-red #ff5733 | 47d08942 -> 772f2be1 | 1.2 (3) -> 1.3 (4) |
| Acreetion TTY | terminal prompt >_ | green #2ecc71 | 47d08942 -> 02fb2565 | 1.1 (2) -> 1.2 (3) |
| Acreetion Watch | eye (VNC viewer) | sky #5dade2 | 47d08942 -> 07446d35 | 1.6 (7) -> 1.7 (8) |
| Acreetion Viewer | 3D cube | purple #af7ac5 | own icon -> 068e6653 | 1.0 (1) -> 1.1 (2) |
| Acreetion Adapter | plug | orange #ff9f43 | 47d08942 -> 0272909b | 2.0 (2) -> 2.1 (3) |
| Postdrip | droplet | cyan #48dbfb | own placeholder -> 424e8db4 | 0.2.0 (2) -> 0.2.1 (3) |
| Acreetion Launcher | rocket over home grid | green #2ecc71 | master b73022ed -- NOT rebuilt (see note) | 1.4-generic (6) unchanged |
| Acreetion Launcher Legacy | same rocket, classic monochrome | grey/white | master a7fd9c59 -- NOT rebuilt (see note) | 1.0-legacy (1) unchanged |

Launcher note: the launcher source is not in this workspace (it lives
in the launcher repos / her PC build tree), so the two launcher APKs
could not be rebuilt here. Their shipped icons are already distinct
from each other and from every other app (Launcher: its own adaptive
icon; Legacy: its own PNG set, sha256 prefixes e734c532 / c65383b6 /
08b0bc62 by density) and neither uses the old shared 47d08942 icon.
Family-style rocket masters are designed and saved with the other
masters, ready to drop into the launcher source at its next build.

Signer notes (verified against the live repo APKs): most apps use the
suite key (SHA-256 F3:98:F3:6F:...:48:34). Three apps have their own
keystores BY DESIGN, and the staged builds match their live APKs
exactly, so in-place updates work for them too: Viewer
(CN=Acreetion Viewer, 32:4B:A0:70:...:AB:A8), Adapter
(CN=Acreetion Adapter, 01:B2:6B:C3:...:1B:CB), Postdrip
(CN=Acreetion Postdrip, E2:62:9F:50:...:A5:BC).

Verification history: Checker A round 1 FAILED 11 apps on strict
pixel equality -- the only differences were 1-3 fully transparent
(alpha=0) pixels whose invisible RGB value 1 was normalised to 0 by
aapt2 crunch (master pixel e.g. (0, 0, 1, 0) -> APK (0, 0, 0, 0)).
Fixed at the source (transparent pixels in the masters cleaned to
RGB 0), rebuilt, and round 2 strict pixel diffs are 0 for all 14.
Checker A round 1 also flagged view3d/adapter signer certs against a
suite-key expectation; the source of truth (the live repo APKs)
shows both apps ship with their own certs and the staged builds
match them exactly -- expectation corrected, not the builds.
Checker B (adversarial distinctness / old-hash sweep) passed round 1
and was re-run on the final staged APKs.

Status: STAGED, NOT PUBLISHED. The own-accounts emulator test was
still running when this work was done, so per sequencing nothing was
pushed to the F-Droid repo. Remaining publish steps are listed in the
handoff report.
