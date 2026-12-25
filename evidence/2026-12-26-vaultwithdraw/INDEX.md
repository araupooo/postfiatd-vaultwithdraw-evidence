# Claim index — VaultWithdraw

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. VaultWithdraw.cpp/.h are transactor-detail
files unless pathed.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| ttVAULT_WITHDRAW=69 delegatable, fields, privileges (A1) | transactions.macro:911-920; ledger_entries.macro:494; tx_format_type69_delegatable_required_optional_fields | format | verified |
| SingleAssetVault feature off (A1) | transactions.macro:913; feature_single_asset_vault_off_disabled | temDISABLED | verified |
| Universal flags only, specific bit invalid (A1) | VaultWithdraw.h:27-43; Transactor.h:297-299; TxFlags.h:60-63; flags_universal_only_specific_bit_invalid | temINVALID_FLAG | verified |
| Zero VaultID (A2) | VaultWithdraw.cpp:37-41; TER.h:87; preflight_zero_vault_id_malformed | temMALFORMED | verified |
| Zero amount (A2) | VaultWithdraw.cpp:43-44; TER.h:89; preflight_zero_amount_bad_amount | temBAD_AMOUNT | verified |
| Negative amount (A2) | VaultWithdraw.cpp:43-44; preflight_negative_amount_bad_amount | temBAD_AMOUNT | verified |
| Zero destination (A2) | VaultWithdraw.cpp:46-52; preflight_zero_destination_malformed | temMALFORMED | verified |
| Destination absent (A2) | VaultWithdraw.cpp:46-54; preflight_destination_absent_ok | tesSUCCESS | verified |
| Destination present (A2) | VaultWithdraw.cpp:46-54; preflight_destination_present_ok | tesSUCCESS | verified |
| Order VaultID before amount/destination (A2) | VaultWithdraw.cpp:37-52; preflight_order_vault_id_before_amount_and_destination | temMALFORMED | verified |
| Order amount before destination (A2) | VaultWithdraw.cpp:43-52; preflight_order_amount_before_destination | temBAD_AMOUNT | verified |
| Missing vault (A3) | VaultWithdraw.cpp:60-62; TER.h:306; preclaim_missing_vault_no_entry | tecNO_ENTRY | verified |
| Wrong asset (A3) | VaultWithdraw.cpp:64-68; TER.h:360; preclaim_wrong_asset | tecWRONG_ASSET | verified |
| Vault-asset amount (A3) | VaultWithdraw.cpp:64-68; preclaim_vault_asset_amount_ok | tesSUCCESS | verified |
| Share amount (A3) | VaultWithdraw.cpp:64-68; preclaim_share_amount_ok | tesSUCCESS | verified |
| canTransfer passthrough (A3) | VaultWithdraw.cpp:73-79; preclaim_can_transfer_passthrough | passthrough | verified |
| Invalid withdrawal policy (A3) | VaultWithdraw.cpp:81-88; Protocol.h:264; preclaim_invalid_withdrawal_policy_tef_internal | tefINTERNAL | verified |
| canWithdraw passthrough (A3) | VaultWithdraw.cpp:90-91; preclaim_can_withdraw_passthrough | passthrough | verified |
| Self destination weak auth (A3) | VaultWithdraw.cpp:93-98; preclaim_self_destination_weak_auth | WeakAuth | verified |
| Other destination strong auth (A3) | VaultWithdraw.cpp:93-98; preclaim_other_destination_strong_auth | StrongAuth | verified |
| requireAuth passthrough (A3) | VaultWithdraw.cpp:98-100; preclaim_require_auth_passthrough | passthrough | verified |
| Frozen destination asset (A3) | VaultWithdraw.cpp:102-104; preclaim_frozen_destination_asset_passthrough | passthrough | verified |
| Frozen submitter share (A3) | VaultWithdraw.cpp:106-109; preclaim_frozen_submitter_share_passthrough | passthrough | verified |
| Destination defaults to account (A3) | VaultWithdraw.cpp:70-72; preclaim_destination_defaults_to_account | account | verified |
| Order missing before wrong asset (A3) | VaultWithdraw.cpp:60-68; preclaim_order_missing_before_wrong_asset | tecNO_ENTRY | verified |
| Order wrong asset before canTransfer (A3) | VaultWithdraw.cpp:64-79; preclaim_order_wrong_asset_before_can_transfer | tecWRONG_ASSET | verified |
| Order canTransfer before policy (A3) | VaultWithdraw.cpp:73-88; preclaim_order_can_transfer_before_policy | passthrough | verified |
| Order policy before canWithdraw (A3) | VaultWithdraw.cpp:81-91; preclaim_order_policy_before_can_withdraw | tefINTERNAL | verified |
| Order canWithdraw before auth/frozen (A3) | VaultWithdraw.cpp:90-104; preclaim_order_can_withdraw_before_auth_and_frozen | passthrough | verified |
| Order auth before frozen (A3) | VaultWithdraw.cpp:98-104; preclaim_order_auth_before_frozen | passthrough | verified |
| Order frozen destination before frozen share (A3) | VaultWithdraw.cpp:102-109; preclaim_order_frozen_destination_before_frozen_share | passthrough | verified |
| Apply missing vault (A4) | VaultWithdraw.cpp:117-119; apply_missing_vault_tef_internal | tefINTERNAL | verified |
| Apply missing share issuance (A4) | VaultWithdraw.cpp:121-129; apply_missing_share_issuance_tef_internal | tefINTERNAL | verified |
| Private flag not checked (A4) | VaultWithdraw.cpp:131-134; apply_private_vault_flag_not_checked | tesSUCCESS | verified |
| Fixed assets, variable shares, accounting (A4/A5) | VaultWithdraw.cpp:144-162,217-219; apply_fixed_assets_variable_shares_accounting | total/avail decremented | verified |
| Fixed-assets share conversion failure (A4) | VaultWithdraw.cpp:148-152; TER.h:310; apply_fixed_assets_shares_conversion_failure | tecINTERNAL | verified |
| Fixed-assets zero shares (A4) | VaultWithdraw.cpp:155-156; TER.h:363; apply_fixed_assets_zero_shares_precision_loss | tecPRECISION_LOSS | verified |
| Fixed-assets asset conversion failure (A4) | VaultWithdraw.cpp:157-161; apply_fixed_assets_assets_conversion_failure | tecINTERNAL | verified |
| Fixed shares, variable assets (A4) | VaultWithdraw.cpp:163-172; apply_fixed_shares_variable_assets | tesSUCCESS | verified |
| Fixed-shares asset conversion failure (A4) | VaultWithdraw.cpp:167-171; apply_fixed_shares_assets_conversion_failure | tecINTERNAL | verified |
| Other asset in apply (A4) | VaultWithdraw.cpp:173-174; apply_other_asset_tef_internal | tefINTERNAL | verified |
| Conversion overflow (A4) | VaultWithdraw.cpp:176-187; TER.h:294; apply_conversion_overflow_path_dry | tecPATH_DRY | verified |
| Insufficient shares held (A5) | VaultWithdraw.cpp:189-199; TER.h:325; apply_insufficient_shares_held | tecINSUFFICIENT_FUNDS | verified |
| Exact shares held (A5) | VaultWithdraw.cpp:189-199; apply_exact_shares_held_ok | tesSUCCESS | verified |
| Insufficient available despite total (A5) | VaultWithdraw.cpp:208-215; apply_insufficient_available_despite_total | tecINSUFFICIENT_FUNDS | verified |
| Exact available boundary (A5) | VaultWithdraw.cpp:211-219; apply_exact_available_zeroes_available_and_reduces_total | avail=0 | verified |
| Share send passthrough (A5) | VaultWithdraw.cpp:221-231; apply_share_send_to_vault_passthrough | passthrough | verified |
| Remove empty holding; has-obligations ignored (A5) | VaultWithdraw.cpp:236-259; TER.h:317; apply_remove_empty_holding_and_has_obligations_ignored | removed/ignored | verified |
| Remove other error; owner skips removal (A5) | VaultWithdraw.cpp:235-256; apply_remove_other_error_passthrough_and_owner_skips_removal | passthrough/kept | verified |
| doWithdraw passthrough and success (A5) | VaultWithdraw.cpp:261-273; apply_do_withdraw_passthrough_and_success | passthrough/tesSUCCESS | verified |
