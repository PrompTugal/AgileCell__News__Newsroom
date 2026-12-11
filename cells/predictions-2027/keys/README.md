# Keys

- `predictions-2027-vault-key.sealed-to-cl-1.maestro.enc`: the vault key of the Predictions 2027 vault
  (`wh0vdu7y`), exactly the string `sgit clone <key> <dir>` takes, sealed with `sgit pki encrypt` to
  cl-1.maestro's published public key (`sha256:1f20cd34302e8a74`) and signed with this cell's key.
  Only maestro's private key opens it.
- This cell's public key: `../site/keys/cl-1.newsroom.predictions-2027.json` (encryption
  `sha256:7d1b699bc9befd2c`, signing `sha256:1f1bdc33ed3a333a`).
- The public read key is in `../cell.json`. No key appears here in the clear.
