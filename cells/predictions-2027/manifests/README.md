# Vault manifests

One file per reviewed vault head: the sha256 of every file in vault `wh0vdu7y` at that head, as a read-only
clone with the public read key (in `../cell.json`) gives them. Kept outside the vault so a reader can name, and
check, the exact version reviewed.

Check a clone: `sgit clone <public read key> v && cd v && sha256sum -c <manifest>`.

| Vault head | Manifest | Files | Made |
| --- | --- | --- | --- |
| obj-cas-imm-1d0cd084cb58 | `vault-wh0vdu7y-obj-cas-imm-1d0cd084cb58.sha256` | 758 | 12 Dec 2026, final for F-0036 sign-off: video and gap card with the review wording |
| obj-cas-imm-e3a827045fed | `vault-wh0vdu7y-obj-cas-imm-e3a827045fed.sha256` | 758 | 12 Dec 2026, review round 1 complete (records, Our view) |
| obj-cas-imm-11a32233cb89 | `vault-wh0vdu7y-obj-cas-imm-11a32233cb89.sha256` | 754 | 11 Dec 2026, after external review round 1, part 2 |

The commit that adds each manifest is signed with the cell's key (signing `sha256:1f1bdc33ed3a333a`, published at
`../site/keys/cl-1.newsroom.predictions-2027.json`).
