SAIGONBITE — TEAMG4 FINAL SUBMISSION RUNBOOK (Sem01_2627 · Class N06 · Tier 4)
================================================================================

1. TEAM & USE CASE OWNERSHIP
   - Ngo Lam Tien      (524H0195) - 34%: UC-D (Orders), UC-C (Vouchers), PricingEngine (BR1-BR12),
                                          PaymentStrategyResolver, ZaloPayStrategy CR, PaymentsController
                                          (VNPay HMAC-SHA512), 142 C# & 61 E2E Tests, Consolidated Report & Deck
   - Nguyen Cong Thanh (524H0191) - 33%: UC-A (Menu & Brands), UC-E (Accounts & Auth), EF Core Schema &
                                          Seeding, Soft Delete + OrderLine Snapshots, R1 Revenue & Integration
   - Nguyen Trong Phu  (524H0179) - 33%: UC-B (Hubs & Capacity), UC-F (Deliveries), OrderStateMachine,
                                          R2 Hub Utilisation, Week 5 Change Request Impact Note & State Tests
   - Advisor: ThS. Pham Thai Ky Trung

2. GITHUB REPOSITORY & TAGGED RELEASE
   - Repo URL: https://github.com/Towfienes/TDTU-Coursework/tree/main/SE/End%20term/SaigonBite
   - Tagged Release: v1.0.0
   - Archive Package: SaigonBite_SourceCode_v1.0.0.zip (clean build/test verified)

3. HOW TO RUN LOCALLY (TWO SUPPORTED MODES)
   Option A — Self-Contained Local SQLite (Zero Docker / Zero external DB required):
     Unzip SaigonBite_SourceCode_v1.0.0.zip and run inside SaigonBite/:
       $env:USE_SQLITE="1"
       dotnet run --project src/SaigonBite.Web
     Or double-click: run-demo.bat
     Browse: http://localhost:5080 (auto-seeded demo data + VI/EN toggle + Admin/Kitchen/Shipper/Customer accounts)

   Option B — Docker SQL Server (Full Production-like DB):
     docker compose up -d db
     dotnet run --project src/SaigonBite.Web

4. LIVE VNPAY SANDBOX CONFIG (OPTIONAL LIVE ENVIRONMENT VARIABLES)
   - Set VNPAY_TMN_CODE, VNPAY_HASH_SECRET, and VNPAY_URL before launching SaigonBite.Web to forward real
     sandbox payments and verify HMAC-SHA512 callbacks on /payments/vnpay-return.
   - When unset, SaigonBite defaults to deterministic local sandbox verification with full HMAC checks.

5. VERIFIED AUTOMATED TESTS (EXECUTED CLEANLY FROM EXTRACTED SOURCE ZIP)
   - dotnet test src/SaigonBite.sln   -> 142/142 PASSED (134 UnitTests + 8 SQLite IntegrationTests, 0 warnings)
   - node tests/SaigonBite.E2ETests/*.mjs -> 61/61 PASSED across 5 scripts (390/768/1440px, 4 roles, ZaloPay CR)

6. PACKAGE MANIFEST (Final_Submission_eLearning)
   1. TeamG4_SE_Final_Report_SaigonBite.pdf  (56 pages, 45 bookmarks, 53/53 RTM PASS, Feedback Log, Lessons Learnt)
   2. SaigonBite_SourceCode_v1.0.0.zip       (clean source + xUnit + Integration + Playwright E2E + docs)
   3. TeamG4_SE_Team_Workbook_SaigonBite.xlsx (all 14 sheets updated, Excel calculated, 0 formula errors)
   4. TeamG4_Final_Presentation_SaigonBite.pptx + .pdf (merged 31-slide deck covering Parts 1, 2 & 3)
   5. TeamG4_SE_Self_Assessment_Rubric.docx + .pdf (100% / 10.0 Tier 4 cap self-assessment + MarkingSheet xlsx)
   6. Appendix.pdf                           (Generative AI Usage Log Parts 1-3)
   7. Signed_Contribution_Statement.pdf      (1-page contribution sheet 34%/33%/33% ready for human signatures)
   8. SaigonBite_Demo.mp4                    (2m41s / 160.8s, 1440x900 H.264 + 48kHz AAC Vietnamese live-UI demo with real noise-suppressed voiceover by Team Lead Tien)
