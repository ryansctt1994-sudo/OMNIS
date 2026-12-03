# Rollback procedure · v1.0.0 → v0.6.0

The rollback baseline is **v0.6.0 Sanctuary**, commit `cc553fd`, tag `v0.6.0`. The tag and `master` both point there,
and release work lives on the branch `release/1.0`. The v0.6.0 release ZIPs are in the rollback package with their
original checksums:

```
0b68247a9233b6c9…f8bc  lux-ordo-os-0.6.0-repo.zip
fb7ffc8251efad53…2110  lux-ordo-os-0.6.0-portable.zip
```

(Full hashes are in the package's `SHA256SUMS`.)

## Steps

| What | How |
| --- | --- |
| Repository | `git checkout v0.6.0`, or `git switch master`. Nothing on `master` changed during the v1.0 work. |
| Portable app | Replace the folder with the contents of `lux-ordo-os-0.6.0-portable.zip`, then verify it with `sha256sum -c`. |
| Hosted page | It has not been replaced. It stays at v0.6 until v1.0.0 is authorized and published. After a publication, roll back by republishing `dist/artifact/` from `v0.6.0`, or by restoring the previous artifact version. |

## Before rolling back: export your writing

The Sanctuary keeps writing only in the open page. **Export the vault before switching versions**, then import it
into the other version. This was tested in both directions with synthetic data and both engines (`cc553fd` and
v1.0.0):

- **v0.6.0 export → v1.0.0 import:** all records accepted, every record identical.
- **v1.0.0 export → v0.6.0 import:** all records accepted, every record identical.
- **What may differ:** only the file's ordering and formatting.
- **One known asymmetry: dates.** v0.6.0 accepted impossible calendar dates such as 30 February. v1.0.0 rejects such
  a record and names the reason, so check the import summary when you move a vault from v0.6.0 to v1.0.0.

## Verification

Rollback was exercised on this release:

- **v0.6.0's own suite.** Checked out in a separate worktree, it rebuilt its committed `dist/` byte for byte. It then
  passed 87/87 data tests and 56/56 browser checks, in both file:// and loopback modes. The logs are in the release
  bundle under `logs/rollback/`.
- **Vault in both directions.** The cross-version vault round trip, above.
