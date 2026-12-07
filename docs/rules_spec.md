# Rules spec (v1: listed equity, one financial year)
Verified 2026-12-07 against incometaxindia.gov.in pages and secondary commentary.
FY 2026-27 is governed by the Income-tax Act, 2025 (in force 1 April 2026); the 1961 section is shown for reference.

| Rule | Value | 2025 Act ref | 1961 Act ref | Status |
|---|---|---|---|---|
| Long-term holding period | more than 12 months | s.2(101)(b) | s.2(42A) | Verified |
| LTCG on listed equity | 12.5% above Rs 1,25,000 per FY | s.198 | s.112A | Verified |
| STCG on listed equity | 20% | TODO: find 2025-Act number | s.111A | Rate verified, 2025 section TODO |
| FIFO per demat account | FIFO for date of transfer and period of holding | s.67(7) (confirm in final Act text) | s.45(2A) | Verified (1961); 2025 ref to confirm |
| Set-off | ST loss vs ST and LT gain; LT loss vs LT gain only | s.108-109, s.111 | s.70, 71, 74 | Verified |
| Carry-forward of capital loss | 8 tax years; pre-2026 losses carried under old Act | s.111(2), s.536(2)(n) | s.74 | Verified. Expiry after 8 years NOT modelled |
| Grandfathering (acquired before 1 Feb 2018) | cost = max(actual cost, min(FMV on 31 Jan 2018, sale value)); caller supplies result | s.90(7), (8)(b) | s.55(2)(ac) | Verified formula |
| Cess | 4% | - | - | Known |
| Surcharge on equity gains | capped at 15%; v1 ignores surcharge | - | - | Cap verified for AY 2026-27; v1 limitation |
| Brokerage, STT, DP charges | ignored in v1 | - | - | Decision |
| NSE trading calendar | calendars/nse_2026.json | - | - | TODO verify NSE circulars NSE/CMTR/71775 and NSE/CMTR/72260; add 2027 |
| Trade date vs settlement date | v1 uses trade date as date of transfer | - | - | TODO confirm with a CA |

Primary sources:
- https://www.incometaxindia.gov.in/en/income-tax-act-2025
- https://www.incometaxindia.gov.in/w/section-111-98 (carry-forward, 2025 Act)
- https://www.incometaxindia.gov.in/w/768-circular-no.-768-dated-24-6-1998-1 (FIFO for demat securities)
- https://www.incometaxindia.gov.in/w/set-off-and-carry-forward-of-losses

Every parameter lives in rules/fy*.json. Never hardcode.
