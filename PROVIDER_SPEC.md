# Acreetion Provider Spec (v1, draft)

Status: the registry described in sections 1-3 is IMPLEMENTED in
AcreetionServices 1.2. Section 4 (third-party provider apps) is a SPEC
ONLY -- it is not implemented yet, and nothing in the suite loads
third-party code today. It exists so a future provider app can be built
against a stable contract.

## 1. The model

Backends in the Acreetion suite are providers: data, not code paths.
A provider instance is:

    {id, name, kinds[], categories[], baseUrl, user, secret, rootPath,
     rootPaths{category -> path prefix}}

- kinds: the protocol(s) the server speaks -- `webdav`, `caldav`,
  `carddav`, `google-api`, `immich`, `webtab`. One instance can carry
  several (a Nextcloud server is webdav+caldav+carddav).
- categories: what the provider is used for -- `files`, `documents`,
  `calendar`, `contacts`, `photos`.
- rootPath / rootPaths: where on the server the category lives, with
  `{user}` substituted. Defaults are the Nextcloud-shaped DAV layout;
  a custom server (Radicale, Baikal, a plain WebDAV server) sets its
  own prefix.
- The user picks, per category, which provider is active. Apps ask
  AcreetionServices and follow the answer.

## 2. How apps talk to providers

Apps never need a provider's password. They call the AcreetionServices
relay on the phone itself (127.0.0.1:18765):

    GET  /providers          -> registry without secrets + active map
    POST /relay {provider: <id>, method, path, bodyBase64, contentType}
                             -> the daemon attaches that provider's
                                credentials and executes the request
    POST /provider/secret {id} -> that provider's user + secret
                                (loopback only; Photos uses this for
                                its Immich API key)

Auth by kind: DAV kinds use HTTP Basic over raw HTTP (so PROPFIND,
REPORT, MKCOL and MOVE work); `immich` uses the `x-api-key` header;
`google-api` uses the daemon's Google OAuth token as a Bearer token;
`webtab` providers are not relayable -- the app opens baseUrl in a
browser tab (that is how Proton Calendar works: Proton has no API).

Presets (Nextcloud, Google, Immich, Proton) are ordinary provider
instances with well-known ids (`preset-nextcloud`, `preset-google`,
`preset-immich`, `preset-proton`). Deleting one deletes it everywhere:
the daemon drops it from the active map and the apps stop showing it.

## 3. Designed-for kinds (not implemented)

- `s3`: S3-compatible object storage (MinIO, Backblaze B2, AWS S3) as
  a files/documents provider. The registry can describe it today, but
  no suite client speaks S3 yet (that needs SigV4 signing and an
  object-to-file mapping). Do not configure it expecting it to work.

## 4. SPEC ONLY: provider apps (future)

Android apps cannot safely load arbitrary user code into their own
process, so new protocols will NOT be plugins inside AcreetionServices.
Instead, a provider app will be a separate Android app that:

1. Declares a bound service with the intent action
   `org.acreetionos.action.PROVIDER` and manifest meta-data naming the
   kinds and categories it can serve.
2. Receives relay requests in the same JSON shape as POST /relay
   ({method, path, bodyBase64, contentType} plus the provider instance
   it was registered with) over a Binder interface, and returns
   {status, bodyBase64}.
3. Registers its provider instances with AcreetionServices, which
   stores them like any other provider -- the user can set them
   active, edit their name, or delete them (deleting unregisters).

Until an app implements this contract, "custom provider" means what
section 1-2 deliver today: your own SERVERS, of the protocol kinds
above, configured by address and sign-in -- no rebuild, no developer.
