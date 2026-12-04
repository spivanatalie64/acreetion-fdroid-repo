# Own-Accounts Audit -- Acreetion F-Droid Repo

Date: 2026-12-03 (PT) / 2026-12-04 (UTC). Direction: Natalie -- "All of the
f-droid applications at f-droid.acreetionos.org (make it where they can use
their own accounts)".

Rule applied: every app ships with NO default pointing at Natalie's
accounts, servers, LAN machines, or instances. A new user enters their own
server/account, or uses a public service (Google, Proton, YouTube). Stored
values a user (including Natalie) already saved on their own phone are NOT
changed -- only shipped defaults/code changed, so Natalie's existing
sign-ins and seeded provider migration are untouched.

## What was removed

- `nextcloud.acreetionos.org` as the shipped default server in Cloud, Docs
  (NcClient.DEFAULT_SERVER, prefilled Server field), Calendar
  (CalDavClient.DEFAULT_SERVER + blank-field fallback on save), Contacts
  (CardDavClient.DEFAULT_SERVER + blank-field fallback on save), and in
  AcreetionServices provider presets (presetNextcloud blank fallback).
  All now default to EMPTY; the user must type their own server, and
  Calendar/Contacts refuse to save a blank server with an explanatory toast.
- `immich.acreetionos.org` as default in Photos (ImmichClient.DEFAULT_SERVER)
  and in the Services presetImmich blank fallback. Now empty; Photos'
  sign-in form labels the field "your own Immich server" and refuses a
  blank server.
- `invidious.acreetionos.org` as Tube's bundled Acreetionious instance
  (DEFAULT_INSTANCE). Now empty: no instance is bundled; the Provider
  dialog asks for an instance the user runs or chooses, and with none
  entered the video tab falls back to YouTube web, never to a bundled server.
- TTY: default host 192.168.0.238, default username "natalie", and the
  "Local server" / "My PC" preset buttons (192.168.0.238 / 192.168.0.187,
  user "natalie") removed. Host/username now start blank with hints.
- Watch: preset cards for 192.168.0.238:5905 and 192.168.0.187:5900 and the
  default host 192.168.0.238 removed; default port is now the standard VNC
  5900 and the host field starts blank.
- Postdrip: settings text "This app talks to the postdrip API on Natalie's
  server..." replaced with generic text: the app talks to a Postdrip server
  YOU run (or a compatible API); it ships unconfigured.

## Google OAuth decision

Config.CLIENT_ID (967092979005-...apps.googleusercontent.com) is hardcoded
identically in services, cloud, docs, calendar, contacts, photos. An
installed-app OAuth client ID is a public identifier, not a secret: there
is no client secret in any app, sign-in runs directly between the user's
phone and Google, and the client's owner cannot see or access the user's
Google account through it. A runtime-typed Android-type client ID cannot work in an already-built
APK (Android ties the OAuth redirect scheme to the client ID, and the
scheme is compiled into each app's manifest at build time). The feasible
route, implemented in AcreetionServices 1.4: the user can enter their OWN
Google OAuth client ID in AcreetionServices (a "Desktop app" type client
from their own Google Cloud project); sign-in with it returns over a
one-shot loopback (127.0.0.1) listener on the phone, tokens are bound to
that client (saving an ID disconnects the old sign-in), and suite apps
pick the resulting token up through the existing relay. The bundled public
client remains the labelled fallback when no own ID is entered -- stated
in the Services Google sign-in note and in code comments in every
Config.java. The individual apps' own fallback sign-ins still use the
bundled client, because their manifests carry only its redirect scheme.
Users who do not want Google at all can delete the Google provider and
use only their own DAV/Immich servers. Caveat: the loopback own-ID flow is
build-verified only, not device-tested.

## Standalone fallback (no AcreetionServices daemon)

Verified per app by source audit: Cloud, Docs, Calendar, Contacts each keep
their own Google OAuth sign-in and their own DAV/Nextcloud sign-in form and
treat the daemon purely as relay-first-with-direct-fallback
(RawHttp/GoogleAuth fall back to direct connections and their own stored
tokens). Photos keeps its own Immich sign-in and Google Picker. Calendar
and Contacts' not-connected status now explicitly says: enter YOUR own
server below, or install/start AcreetionServices for a custom provider.
Nothing silently fails or points at Natalie's servers.

## Photos provider path

Photos' ImmichClient resolves the active "photos" provider from
AcreetionServices first (server + API key win over the app's own saved
sign-in); all browse/search/upload calls go through server()/apiKey(), so
the data path follows the registry. Fixed in 1.4: (a) the hardcoded
default server is removed; (b) MainActivity no longer copies the registry
provider into Photos' own prefs -- that copy meant a provider deleted in
AcreetionServices survived in Photos as a stale fallback; (c) a provider
contributes its server even before a key is entered, and isConnected()
now requires a non-empty server. Photos' data traffic goes directly from
the app to the user's Immich server (not through the relay), by design:
relay would force thumbnails/originals through base64-in-JSON size caps.

## Per-app table

| App | Account type | How a new user uses their own | Natalie default removed | Version before -> after |
|---|---|---|---|---|
| AcreetionServices | Holds suite sign-ins; provider registry | Adds own providers (own Nextcloud/WebDAV/CalDAV/CardDAV/Immich), presets deletable; Google via own Desktop-app OAuth client ID (loopback) or the bundled public client (labelled) | Preset blank fallbacks to nextcloud.acreetionos.org / immich.acreetionos.org removed | 1.2 (code 3) -> 1.4 (code 5) |
| Acreetion Cloud | Google Drive + WebDAV/Nextcloud | Own Google OAuth, or own server in fallback form, or Services provider | DEFAULT_SERVER nextcloud.acreetionos.org -> empty | 1.6 (7) -> 1.7 (8) |
| Acreetion Docs | Google Drive + WebDAV/Nextcloud | Same as Cloud | Same as Cloud | 1.3 (4) -> 1.4 (5) |
| Acreetion Calendar | Google Calendar + CalDAV + Proton web | Own Google OAuth, own CalDAV server (blank no longer saves Natalie's), or Services provider | DEFAULT_SERVER + blank-save fallback removed | 1.3 (4) -> 1.4 (5) |
| Acreetion Contacts | Google People + CardDAV | Same as Calendar | Same as Calendar | 1.3 (4) -> 1.4 (5) |
| Acreetion Photos | Immich + Google Picker | Own Immich server + own API key (form refuses blank), or Services photos provider (followed live, not copied); Google Picker is user's own Google | DEFAULT_SERVER immich.acreetionos.org -> empty; stale provider copy into own prefs removed | 1.2 (3) -> 1.4 (5) |
| Acreetion Tube | YouTube web / user Invidious instance | YouTube web by default (public service); Acreetionious only with an instance the user enters | DEFAULT_INSTANCE invidious.acreetionos.org removed (no bundled instance) | 1.1 (2) -> 1.2 (3) |
| Acreetion TTY | SSH to user's machine | Enters own host, port, username, password | Defaults 192.168.0.238 / "natalie" + both LAN presets removed | 1.0 (1) -> 1.1 (2) |
| Acreetion Watch | VNC to user's machine | Enters own host, port (5900), password | Presets 192.168.0.238:5905 / 192.168.0.187:5900 + default host removed | 1.5 (6) -> 1.6 (7) |
| Postdrip | User's own Postdrip server API | Enters own server address + own API token in Settings; ships unconfigured | "Natalie's server" wording/flow replaced with your-own-server text | 0.1.0 (1) -> 0.2.0 (2) |
| Acreetion Messages | SMS + XMPP/IRC/Mattermost | All fields start blank; user enters own servers/accounts (audited clean) | None found | 1.1 (2) unchanged |
| Acreetion Phone | None (on-device dialer) | Account-free (audited clean: no network endpoints) | None found | 2.0 (3) unchanged |
| Acreetion Viewer (View3D) | None (local files) | Account-free (audited clean) | None found | 1.0 (1) unchanged |
| Acreetion Adapter | None (owner's own phone tooling) | Account-free; no server defaults. NOTE: the adapter's auth token is a build-time shared token in the app by design (her own tooling depends on it); metadata already states a caller with the token has full control -- flagged, not changed | None (no account/server defaults) | 2.0 (2) unchanged |
| Acreetion Launcher | None; optional feed panel | Account-free; feed panel off by default, user enters own Miniflux address + own API key or own RSS feeds (verified in shipped APK strings; launcher source is not in this workspace) | None found | 1.4-generic (6) unchanged |
| Acreetion Launcher Legacy | None | Account-free, no INTERNET permission | None found | 1.0-legacy (1) unchanged |

## Metadata + showcase

All 16 F-Droid metadata descriptions and the showcase at
https://fdroid.acreetionos.org now state plainly: users sign in with their
own accounts / their own servers; nothing routes through the developer's
accounts or servers unless the user types that server in themselves. The
existing honest limits stay stated: unencrypted app-private
SharedPreferences storage, and the AcreetionServices loopback relay has no
per-app authentication.

## Verification

- Maker: source edits + builds; every changed app built release and
  jarsigner-verified; signer certificate identical to the repo's existing
  APKs (CN=Acreetion Cloud, SHA-256 F3:98:F3:6F:...:48:34), so in-place
  updates work.
- Checker 1 (recompute-from-source): aapt2 badging of all 10 rebuilt APKs
  matches the table above; local index-v1.json versionCodes and SHA-256
  hashes recomputed and matched for all 16 packages.
- Checker 2 (adversarial, independent): strings sweep of the shipped APKs
  (round 1: all 10 rebuilt APKs PASS, zero banned strings, both methods;
  round 2 re-check of the Services 1.4 / Photos 1.4 APKs likewise)
  for "192.168.0.238", "192.168.0.187", "nextcloud.acreetionos.org",
  "immich.acreetionos.org", "invidious.acreetionos.org", "Natalie's server",
  "natalie" as a default user -- plus a full source audit of the unchanged
  apps (Messages/Phone/View3D/Adapter clean; Launcher APK strings clean).
- Live: pushed via the established route (PC staging -> GitHub
  spivanatalie64/acreetion-fdroid-repo, commits 75d511b and 44a79c7). Live
  https://fdroid.acreetionos.org/repo/index-v1.json timestamp and all 16
  package hashes match local; a live-downloaded APK (TTY) hashes identical
  to local; the live showcase is byte-identical to the updated local page.
- NOT device-tested: no physical-device proof was possible from here; the
  Dec 3 provider proof remains JVM-harness level. Builds are
  signature/index-verified only.

## Emulator test (2026-12-03 PT, Natalie's direction "Do it in a emulator")

Full log: emulator-test-own-accounts/TEST_LOG.md in this repo folder
(live-download hashes, per-app UI dumps + screenshots + logcats under
emulator-test-own-accounts/evidence-run4/, provider-creation proof under
evidence-run11/). Rig: her PC, API 35 AOSP x86_64 AVD on a dedicated
AVD/port, APKs downloaded fresh from the live repo (all SHA-256 matched
the live index).

- PASS (install, first-run launch, blank/neutral fields, no banned
  strings on any captured screen, zero app FATALs): Services 1.4,
  Cloud 1.7, Docs 1.4, Calendar 1.4, Contacts 1.4, Tube 1.2, TTY 1.1,
  Watch 1.6, Postdrip 0.2.0. Calendar/Contacts show the "Enter YOUR own
  server ... or install/start AcreetionServices" prompt verbatim and a
  blank save saved nothing. Services' own Google OAuth client ID field
  is on screen, and custom provider creation is proven end-to-end: a
  "TestDAV" WebDAV provider created through the UI appears in the live
  relay registry and auto-activates for files + documents.
- Upgrade path PASS in place: Services 1.2 -> 1.4 and Cloud 1.6 -> 1.7
  installed over the old versions and launched.
- Photos 1.4 NOT testable on this rig: install fails with
  INSTALL_FAILED_NO_MATCHING_ABIS for both 1.4 and the previous 1.2 --
  the APK ships arm64-v8a native libs only (GeckoView) and the PC's
  API 35 image is x86_64. Not an own-accounts defect; Photos is
  emulator-untested and still physical-device pending.
- Status correction: the 9 apps above are now EMULATOR-tested;
  physical-device testing is still pending for the whole set, and
  Photos is pending on both.

## Icons release (2026-12-03 PT, Natalie's direction "All of my applications need to have different logos")

Full detail: ICONS.md + contact-sheet-all16.png in this repo folder.
Every app now ships its own icon -- one family (dark violet-charcoal
rounded square, accent rim, bold glyph, no text), one distinct glyph +
accent colour per app: Services gear-in-orbit (violet), Cloud cloud
(green), Docs document (blue), Calendar calendar page (red), Contacts
person-in-address-book (yellow), Photos framed picture (pink), Phone
handset (green), Messages speech bubble (teal), Tube play screen
(orange-red), TTY terminal >_ (green), Watch eye (sky), Viewer 3D cube
(purple), Adapter plug (orange), Postdrip droplet (cyan). Versions:
Services 1.5(6), Cloud 1.8(9), Docs 1.5(6), Calendar 1.5(6), Contacts
1.5(6), Photos 1.5(6), Phone 2.1(4), Messages 1.2(3), Tube 1.3(4),
TTY 1.2(3), Watch 1.7(8), Viewer 1.1(2), Adapter 2.1(3), Postdrip
0.2.1(3). Launchers unchanged (their shipped icons were already
distinct; family rocket masters are in ICONS.md's masters, ready for
the launcher source's next build). Verification gate PASS (maker +
recompute checker + adversarial distinctness/old-hash sweep): the old
shared icon (sha256 47d08942...) appears in zero shipped APKs, and all
live-served per-app icons hash distinct.

## WebView-removal release (2026-12-03 PT, Natalie's direction "You are not using built in webviews")

Standing rule: no app in the suite uses the Android system (built-in)
WebView. Conversions, integrated on top of the icons release:
- Tube 1.4 (5): native Invidious API client (popular/search/videos from
  the user's own instance's /api/v1, platform-player playback) +
  GeckoView fallback for YouTube web. No longer a browser shell; the
  F-Droid description and showcase say so, and disclose the ~94 MB
  size (bundled Mozilla Gecko engine, arm64).
- Calendar 1.6 (7): Proton tab rendered with GeckoView, not the
  system WebView (Proton has no public API). ~94 MB, disclosed.
- Docs 1.6 (7): Collabora/Nextcloud editor in GeckoView; the
  android.webkit.MimeTypeMap utility replaced by an in-file MIME map.
  ~94 MB, disclosed.
Verification gate PASS: maker (source grep zero android.webkit in app
code; badging/signer/jarsigner; packaged icons pixel-identical to the
icons release) + Checker A recompute (badging, suite signer cert,
source-icon hashes == design masters, blank own-account defaults,
arm64-only native libs) + Checker B adversarial dex attribution
(every android/webkit reference in the dex belongs to Mozilla/AndroidX
library code; zero from org.acreetionos.* classes; exactly 2
android/webkit type-descriptor strings per APK, both library-origin,
as characterised in webview-removal/CHECKER_B.md).
Emulator smoke test: ABI-BLOCKED, stated plainly -- all three APKs
bundle arm64-only Gecko native libs, and her PC's API 35 AVD
(ownacct_api35, x86_64) refuses them with verbatim
"Failure [INSTALL_FAILED_NO_MATCHING_ABIS: INSTALL_FAILED_NO_MATCHING_ABIS: Failed to extract native libraries, res=-113]"
-- the same emulator-ABI limit the own-accounts test hit with Photos.
Published on the strength of the verification gate; a physical ARM
device test is still owed. Known limits carried from staging: Tube's
Gecko path has no HTML5 fullscreen delegate wired; native-path
playback is in-layout. Cloud + Photos still import
android.webkit.MimeTypeMap (a MIME utility, not a WebView) -- a future
cleanup can swap them to the Docs in-file pattern.
