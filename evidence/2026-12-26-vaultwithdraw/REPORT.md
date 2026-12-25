# Postfiatd VaultWithdraw evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. [FAKTA] Every source claim below
was read at that commit in a local checkout and cited by
file and line. [ANALISIS] The harness is a synthetic branch
model of those citations; it does not execute postfiatd or
observe a ledger. [ESTIMASI] Worked accounting numbers use
synthetic inputs, labelled where they appear. Conversion
helper outputs are supplied to the model, not computed by it.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. VaultWithdraw.cpp/.h are
transactor-detail files unless pathed.

## A1. Transactor, format, flags, feature gate

[FAKTA] `ttVAULT_WITHDRAW` is transaction type 69,
delegatable, gated on `featureSingleAssetVault`, with
privileges `mayDeleteMPT | mayAuthorizeMPT | mustModifyVault`,
required `sfVaultID` and `sfAmount` (the latter
MPT-supported), and optional `sfDestination` and
`sfDestinationTag`
(`include/xrpl/protocol/detail/transactions.macro:911-920`).
It trades shares for assets with a vault
(`transactions.macro:907`). The class derives from
`Transactor`, uses a `Normal` consequences factory, and
declares only `preflight`, `preclaim`, and `doApply`
(`VaultWithdraw.h:27-43`).
[FAKTA] No `checkExtraFeatures` or `getFlagsMask` override
is declared (`VaultWithdraw.h:27-43`), so no extra feature
gate beyond the macro feature is added by this class, and
the base flag mask applies: the base class always returns
`tfUniversalMask` (`Transactor.h:297-299`), where
`tfUniversal` is `tfFullyCanonicalSig | tfInnerBatchTxn`
(0x80000000 | 0x40000000) and `tfUniversalMask` is its
complement (`include/xrpl/protocol/TxFlags.h:60-63`).
[ANALISIS] Any specific (non-universal) flag bit is
therefore invalid for VaultWithdraw; there are no
VaultWithdraw-specific flags. The vault object is
`ltVAULT` 0x0084 with required `sfOwner`, `sfAccount`,
`sfAsset`, `sfShareMPTID`, and `sfWithdrawalPolicy`, and
defaulted `sfAssetsTotal`, `sfAssetsAvailable`,
`sfAssetsMaximum`, `sfLossUnrealized`, and `sfScale`
(`include/xrpl/protocol/detail/ledger_entries.macro:494-512`).

## A2. Preflight

[FAKTA] Preflight runs in source order: a zero `sfVaultID`
returns `temMALFORMED` (-299) (`VaultWithdraw.cpp:37-41`;
`include/xrpl/protocol/TER.h:87`); then a non-positive
`sfAmount` returns `temBAD_AMOUNT`
(`VaultWithdraw.cpp:43-44`; `TER.h:89`); then a present
but zero `sfDestination` returns `temMALFORMED`
(`VaultWithdraw.cpp:46-52`). Otherwise preflight returns
`tesSUCCESS` (`VaultWithdraw.cpp:54`). [ANALISIS] An absent
destination is valid at preflight and later defaults to
the submitting account (A3, A5); preflight does not check
that the vault exists, that the amount asset matches the
vault, or that shares are held — those are preclaim/apply
concerns.

## A3. Preclaim

[FAKTA] Preclaim checks, in source order: a missing vault
returns `tecNO_ENTRY` (140) (`VaultWithdraw.cpp:60-62`;
`TER.h:306`); an amount asset equal to neither the vault
asset (`sfAsset`) nor the share MPT (`sfShareMPTID`)
returns `tecWRONG_ASSET` (194)
(`VaultWithdraw.cpp:64-68`; `TER.h:360`). The destination
defaults to the submitting account when `sfDestination`
is absent (`VaultWithdraw.cpp:70-72`), and
`canTransfer` for the vault asset from the vault
pseudo-account to the destination passes its result
through unchanged on failure (`VaultWithdraw.cpp:73-79`).
[FAKTA] A withdrawal policy other than
`vaultStrategyFirstComeFirstServe` returns `tefINTERNAL`
as a coverage-excluded guard (`VaultWithdraw.cpp:81-88`);
that constant is 1 (`include/xrpl/protocol/Protocol.h:264`).
Then `canWithdraw` passes its result through unchanged
(`VaultWithdraw.cpp:90-91`).
[FAKTA] Authorization is weak when the destination is the
submitter (a trust line or MPToken may be created in
apply, only if authorized) and strong otherwise (the
destination holding must already exist); `requireAuth`
on the vault asset for the destination passes through
unchanged (`VaultWithdraw.cpp:93-100`). Finally,
`checkFrozen` passes through for the vault asset frozen
for the destination (`VaultWithdraw.cpp:102-104`) and
for the share frozen for the submitter, who must return
shares to the vault (`VaultWithdraw.cpp:106-109`).
Success returns `tesSUCCESS` (`VaultWithdraw.cpp:111`).
[ANALISIS] Preclaim does not check the submitter's share
balance or the vault's available assets; both are apply
checks (A5), so a preclaim pass does not guarantee the
withdrawal can be funded.

## A4. Apply: share redemption conversion

[FAKTA] `doApply` re-peeks the vault and reads the share
MPT issuance; either missing returns `tefINTERNAL` as a
coverage-excluded impossibility
(`VaultWithdraw.cpp:117-129`). The `lsfVaultPrivate` flag
is intentionally not checked: holding a share means the
holder was once authorized to deposit and remains
indefinitely authorized to withdraw
(`VaultWithdraw.cpp:131-134`).
[FAKTA] Two amount modes redeem shares. If the amount is
in the vault asset (fixed assets, variable shares),
`assetsToSharesWithdraw` converts it; a failed conversion
returns `tecINTERNAL` (144), zero resulting shares return
`tecPRECISION_LOSS` (197), and `sharesToAssetsWithdraw`
then recomputes the assets actually withdrawn from those
shares, failure again returning `tecINTERNAL`
(`VaultWithdraw.cpp:144-162`; `TER.h:310,363`). If the
amount is in shares (fixed shares, variable assets), the
amount itself is the shares redeemed and
`sharesToAssetsWithdraw` computes the assets withdrawn
(`VaultWithdraw.cpp:163-172`). Any other asset returns
`tefINTERNAL` coverage-excluded (`VaultWithdraw.cpp:173-174`),
unreachable after the preclaim asset check (A3).
[FAKTA] A `std::overflow_error` from the conversion
arithmetic (reachable with a large enough scale) returns
`tecPATH_DRY` (128) (`VaultWithdraw.cpp:176-187`;
`TER.h:294`). [ANALISIS] The internal rounding of
`assetsToSharesWithdraw`/`sharesToAssetsWithdraw` is
outside VaultWithdraw.cpp and is modelled here only
through supplied conversion outputs; it is unproven by
this pack beyond the call contract above. Note the
fixed-assets path may withdraw fewer assets than
requested, because the withdrawn amount is recomputed
from the rounded share count (`VaultWithdraw.cpp:155-161`).

## A5. Apply: funds, accounting, share return, payout

[FAKTA] The submitter must hold at least the shares
redeemed, measured with frozen share balances as zero and
authorization ignored; shortfall returns
`tecINSUFFICIENT_FUNDS` (159) (`VaultWithdraw.cpp:189-199`;
`TER.h:325`). The vault must have enough assets on hand:
`sfAssetsAvailable` (not the pseudo-account balance,
because some assets may already be pledged) must cover
the assets withdrawn, else `tecINSUFFICIENT_FUNDS`
(`VaultWithdraw.cpp:201-215`). An assertion relates
`sfLossUnrealized` to total minus available
(`VaultWithdraw.cpp:203-206`).
[FAKTA] Accounting decrements both `sfAssetsTotal` and
`sfAssetsAvailable` by the assets withdrawn and writes
the vault (`VaultWithdraw.cpp:217-219`). [ESTIMASI]
Synthetic example: total 800, available 500, withdrawn
100 gives total 700 and available 400; withdrawn equal to
available (100 of 100) zeroes available while total
falls to 700.
[FAKTA] Shares then move from the submitter to the vault
pseudo-account with the transfer fee waived; `accountSend`
failure returns unchanged (`VaultWithdraw.cpp:221-231`).
Unless the submitter is the vault owner, an emptied share
MPToken is removed: success is logged, `tecHAS_OBLIGATIONS`
(151) is quietly ignored (balance not zero), and any
other failure returns unchanged
(`VaultWithdraw.cpp:233-259`; `TER.h:317`). The vault
owner's MPToken is kept (`VaultWithdraw.cpp:235-236`).
[FAKTA] Finally the asset is associated with the vault
and `doWithdraw` pays the assets withdrawn from the vault
pseudo-account to the destination (defaulting to the
submitter), its result returned unchanged
(`VaultWithdraw.cpp:261-273`). [ANALISIS] The destination
may differ from the share holder: shares are taken from
the submitter while assets are paid to the destination,
which is why preclaim applies strong auth and freeze
checks to the destination (A3).

## A6. Result codes and negative cases

[FAKTA] Malformed: `temMALFORMED` (zero VaultID or zero
destination), `temBAD_AMOUNT` (non-positive amount), and
invalid specific flags via the universal mask (A1, A2).
Claimable: `tecNO_ENTRY`, `tecWRONG_ASSET`,
`canTransfer`/`canWithdraw`/auth/freeze passthroughs (A3).
Apply: `tefINTERNAL` impossibilities and invalid policy,
`tecINTERNAL` conversion failures, `tecPRECISION_LOSS`,
`tecPATH_DRY` on overflow, `tecINSUFFICIENT_FUNDS` for
shares held or assets available, and share-send,
MPToken-removal, and `doWithdraw` passthroughs (A3-A5).
[ANALISIS] Negative space: VaultWithdraw itself never
checks `lsfVaultPrivate` (A4), never partially redeems
below the converted share amount, never pays out of
pledged (unavailable) assets even when total assets
suffice (A5), and never removes the vault owner's share
MPToken (A5).

## A7. Limitations

- The harness is a synthetic branch model of the cited
  lines; it does not execute postfiatd, observe a ledger,
  or prove `assetsToSharesWithdraw`,
  `sharesToAssetsWithdraw`, `canTransfer`, `canWithdraw`,
  freeze/auth helpers, `accountSend`, `removeEmptyHolding`,
  or `doWithdraw` internals. Their results are supplied
  inputs to the model.
- Accounting examples are synthetic inputs exercising the
  cited decrements, not observed values; conversion
  rounding is unproven here (A4).
- Coverage-excluded impossibility branches are modelled
  as written; their unreachability is not proven here.
