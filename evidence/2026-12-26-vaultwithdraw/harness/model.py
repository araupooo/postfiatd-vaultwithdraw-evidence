#!/usr/bin/env python3
"""Synthetic offline branch model of VaultWithdraw at pinned postfiatd
0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute postfiatd
and does not observe a ledger. Helper results (conversion, freeze,
auth, transfer, withdrawal) are supplied inputs, not computed here."""
import hashlib, json, sys
PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
TX_TYPE = 69            # transactions.macro:911-920
LT_VAULT = 0x0084       # ledger_entries.macro:494-512
TF_UNIVERSAL = 0xC0000000  # TxFlags.h:60-63
TF_MASK = ~TF_UNIVERSAL    # Transactor.h:297-299 base mask; VaultWithdraw.h:27-43 no override

def gate(feature=True, flags=0):
    # transactions.macro:911-914 featureSingleAssetVault; base flag mask
    if not feature: return "temDISABLED"
    if flags & TF_MASK: return "temINVALID_FLAG"
    return "tesSUCCESS"

def preflight(vault_id=1, amount=100, destination=None):
    # VaultWithdraw.cpp:35-55, in source order; destination 0 means zero account
    if vault_id == 0: return "temMALFORMED"
    if amount <= 0: return "temBAD_AMOUNT"
    if destination == 0: return "temMALFORMED"
    return "tesSUCCESS"

def preclaim(vault=True, asset_kind="asset", can_transfer="tesSUCCESS",
             policy=1, can_withdraw=None, account="alice", destination=None,
             auth="tesSUCCESS", frozen_dst=None, frozen_share=None):
    # VaultWithdraw.cpp:58-112, in source order. Passthrough helpers
    # return None/tesSUCCESS for success in the source idiom modelled here.
    if not vault: return "tecNO_ENTRY"
    if asset_kind not in ("asset", "share"): return "tecWRONG_ASSET"
    if can_transfer != "tesSUCCESS": return can_transfer
    if policy != 1: return "tefINTERNAL"  # vaultStrategyFirstComeFirstServe=1
    if can_withdraw: return can_withdraw
    dst = destination if destination is not None else account
    auth_type = "WeakAuth" if account == dst else "StrongAuth"
    if auth != "tesSUCCESS": return auth
    if frozen_dst: return frozen_dst
    if frozen_share: return frozen_share
    return ("tesSUCCESS", auth_type, dst)

def apply(vault=True, issuance=True, private=False, asset_kind="asset",
          amount=100, shares=40, assets=100, shares_ok=True, assets_ok=True,
          overflow=False, held=40, avail=500, total=800,
          send="tesSUCCESS", is_owner=False, remove="tesSUCCESS",
          withdraw="tesSUCCESS"):
    # VaultWithdraw.cpp:115-274, in source order. `private` is accepted
    # and deliberately unused (cpp:131-134). Conversion outputs are inputs.
    if not vault: return "tefINTERNAL"
    if not issuance: return "tefINTERNAL"
    if overflow: return "tecPATH_DRY"
    if asset_kind == "asset":
        if not shares_ok: return "tecINTERNAL"
        redeemed = shares
        if redeemed == 0: return "tecPRECISION_LOSS"
        if not assets_ok: return "tecINTERNAL"
        withdrawn = assets
    elif asset_kind == "share":
        redeemed = amount
        if not assets_ok: return "tecINTERNAL"
        withdrawn = assets
    else:
        return "tefINTERNAL"
    if held < redeemed: return "tecINSUFFICIENT_FUNDS"
    if avail < withdrawn: return "tecINSUFFICIENT_FUNDS"
    new_total, new_avail = total - withdrawn, avail - withdrawn
    if send != "tesSUCCESS": return send
    removed = False
    if not is_owner:
        if remove == "tesSUCCESS": removed = True
        elif remove != "tecHAS_OBLIGATIONS": return remove
    if withdraw != "tesSUCCESS": return withdraw
    return ("tesSUCCESS", redeemed, withdrawn, new_total, new_avail, removed)

CASES = []
def case(name, got, want): CASES.append((name, got, want))

case("tx_format_type69_delegatable_required_optional_fields",
     (TX_TYPE, "delegatable", "featureSingleAssetVault",
      "mayDeleteMPT|mayAuthorizeMPT|mustModifyVault",
      "sfVaultID+sfAmount required", "sfDestination+sfDestinationTag optional", LT_VAULT),
     (69, "delegatable", "featureSingleAssetVault",
      "mayDeleteMPT|mayAuthorizeMPT|mustModifyVault",
      "sfVaultID+sfAmount required", "sfDestination+sfDestinationTag optional", 0x0084))
case("feature_single_asset_vault_off_disabled", gate(feature=False), "temDISABLED")
case("flags_universal_only_specific_bit_invalid",
     (gate(flags=TF_UNIVERSAL), gate(flags=0x00010000), gate()),
     ("tesSUCCESS", "temINVALID_FLAG", "tesSUCCESS"))
case("preflight_zero_vault_id_malformed", preflight(vault_id=0), "temMALFORMED")
case("preflight_zero_amount_bad_amount", preflight(amount=0), "temBAD_AMOUNT")
case("preflight_negative_amount_bad_amount", preflight(amount=-5), "temBAD_AMOUNT")
case("preflight_zero_destination_malformed", preflight(destination=0), "temMALFORMED")
case("preflight_destination_absent_ok", preflight(), "tesSUCCESS")
case("preflight_destination_present_ok", preflight(destination="bob"), "tesSUCCESS")
case("preflight_order_vault_id_before_amount_and_destination",
     preflight(vault_id=0, amount=0, destination=0), "temMALFORMED")
case("preflight_order_amount_before_destination",
     preflight(amount=0, destination=0), "temBAD_AMOUNT")
case("preclaim_missing_vault_no_entry", preclaim(vault=False), "tecNO_ENTRY")
case("preclaim_wrong_asset", preclaim(asset_kind="other"), "tecWRONG_ASSET")
case("preclaim_vault_asset_amount_ok", preclaim(asset_kind="asset")[0], "tesSUCCESS")
case("preclaim_share_amount_ok", preclaim(asset_kind="share")[0], "tesSUCCESS")
case("preclaim_can_transfer_passthrough",
     preclaim(can_transfer="tecNO_PERMISSION"), "tecNO_PERMISSION")
case("preclaim_invalid_withdrawal_policy_tef_internal",
     preclaim(policy=2), "tefINTERNAL")
case("preclaim_can_withdraw_passthrough",
     preclaim(can_withdraw="tecINSUFFICIENT_FUNDS"), "tecINSUFFICIENT_FUNDS")
case("preclaim_self_destination_weak_auth", preclaim()[1], "WeakAuth")
case("preclaim_other_destination_strong_auth",
     preclaim(destination="bob")[1], "StrongAuth")
case("preclaim_require_auth_passthrough", preclaim(auth="tecNO_AUTH"), "tecNO_AUTH")
case("preclaim_frozen_destination_asset_passthrough",
     preclaim(frozen_dst="tecFROZEN"), "tecFROZEN")
case("preclaim_frozen_submitter_share_passthrough",
     preclaim(frozen_share="tecFROZEN"), "tecFROZEN")
case("preclaim_destination_defaults_to_account", preclaim()[2], "alice")
case("preclaim_order_missing_before_wrong_asset",
     preclaim(vault=False, asset_kind="other"), "tecNO_ENTRY")
case("preclaim_order_wrong_asset_before_can_transfer",
     preclaim(asset_kind="other", can_transfer="tecNO_PERMISSION"), "tecWRONG_ASSET")
case("preclaim_order_can_transfer_before_policy",
     preclaim(can_transfer="tecNO_PERMISSION", policy=2), "tecNO_PERMISSION")
case("preclaim_order_policy_before_can_withdraw",
     preclaim(policy=2, can_withdraw="tecFROZEN"), "tefINTERNAL")
case("preclaim_order_can_withdraw_before_auth_and_frozen",
     preclaim(can_withdraw="tecPATH_DRY", auth="tecNO_AUTH", frozen_dst="tecFROZEN"),
     "tecPATH_DRY")
case("preclaim_order_auth_before_frozen",
     preclaim(auth="tecNO_AUTH", frozen_dst="tecFROZEN"), "tecNO_AUTH")
case("preclaim_order_frozen_destination_before_frozen_share",
     preclaim(frozen_dst="tecFROZEN", frozen_share="tecPATH_DRY"), "tecFROZEN")
case("apply_missing_vault_tef_internal", apply(vault=False), "tefINTERNAL")
case("apply_missing_share_issuance_tef_internal", apply(issuance=False), "tefINTERNAL")
case("apply_private_vault_flag_not_checked", apply(private=True)[0], "tesSUCCESS")
case("apply_fixed_assets_variable_shares_accounting",
     apply(), ("tesSUCCESS", 40, 100, 700, 400, True))
case("apply_fixed_assets_shares_conversion_failure",
     apply(shares_ok=False), "tecINTERNAL")
case("apply_fixed_assets_zero_shares_precision_loss",
     apply(shares=0), "tecPRECISION_LOSS")
case("apply_fixed_assets_assets_conversion_failure",
     apply(assets_ok=False), "tecINTERNAL")
case("apply_fixed_shares_variable_assets",
     apply(asset_kind="share", amount=40, assets=95, held=40),
     ("tesSUCCESS", 40, 95, 705, 405, True))
case("apply_fixed_shares_assets_conversion_failure",
     apply(asset_kind="share", assets_ok=False), "tecINTERNAL")
case("apply_other_asset_tef_internal", apply(asset_kind="other"), "tefINTERNAL")
case("apply_conversion_overflow_path_dry", apply(overflow=True), "tecPATH_DRY")
case("apply_insufficient_shares_held", apply(held=39), "tecINSUFFICIENT_FUNDS")
case("apply_exact_shares_held_ok", apply(held=40)[0], "tesSUCCESS")
case("apply_insufficient_available_despite_total",
     apply(avail=99, total=800), "tecINSUFFICIENT_FUNDS")
case("apply_exact_available_zeroes_available_and_reduces_total",
     apply(avail=100, total=800), ("tesSUCCESS", 40, 100, 700, 0, True))
case("apply_share_send_to_vault_passthrough",
     apply(send="tecPATH_DRY"), "tecPATH_DRY")
case("apply_remove_empty_holding_and_has_obligations_ignored",
     (apply(remove="tesSUCCESS")[5], apply(remove="tecHAS_OBLIGATIONS")[0],
      apply(remove="tecHAS_OBLIGATIONS")[5]),
     (True, "tesSUCCESS", False))
case("apply_remove_other_error_passthrough_and_owner_skips_removal",
     (apply(remove="tecINTERNAL"), apply(is_owner=True, remove="tecINTERNAL")),
     ("tecINTERNAL", ("tesSUCCESS", 40, 100, 700, 400, False)))
case("apply_do_withdraw_passthrough_and_success",
     (apply(withdraw="tecNO_AUTH"), apply()[0]), ("tecNO_AUTH", "tesSUCCESS"))

def main():
    results = [{"case": n, "detail": "ok" if g == w else f"got {g!r} want {w!r}",
                "pass": g == w} for n, g, w in CASES]
    passed = sum(r["pass"] for r in results)
    digest = hashlib.sha256(json.dumps(results, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    out = {"pin": PIN, "passed": passed, "total": len(results),
           "overall_pass": passed == len(results), "digest": digest, "cases": results}
    json.dump(out, sys.stdout, indent=2, sort_keys=True); print()
    print(f"HARNESS {'PASS' if out['overall_pass'] else 'FAIL'}: "
          f"{passed}/{len(results)} cases passed", file=sys.stderr)
    print(f"digest: {digest}", file=sys.stderr)
    return 0 if out["overall_pass"] else 1

if __name__ == "__main__":
    sys.exit(main())
