# Postfiatd VaultWithdraw evidence pack

VaultWithdraw transactor rules at a pinned commit:
transaction format (type 69, delegatable, VaultID and
Amount required, Destination optional) and
single-asset-vault feature gate, universal-only flags,
preflight zero-ID/amount/destination checks, preclaim
vault, asset-or-share, transferability, withdrawal
policy, canWithdraw, weak/strong destination auth, and
freeze checks, apply fixed-assets and fixed-shares share
redemption with precision-loss and overflow handling,
share-balance and assets-available funds checks,
total/available accounting, share return with empty
MPToken removal, payout to destination, and result codes.
Evidence: `evidence/2026-12-26-vaultwithdraw/`
(REPORT.md, INDEX.md, harness/model.py,
scripts/verify-upstream-pin.sh, unedited logs,
MANIFEST.sha256, clean-clone transcript archived in repo;
the clean-clone check also runs in CI). CI: harness,
upstream pin, manifest, tamper detection, clean clone;
separate tamper-abort expected-failure workflow.
`ci-evidence.md` at the repository root archives the
verification evidence for this pack: harness result and
digest, manifest and tamper checks, and clean-clone
evidence.
