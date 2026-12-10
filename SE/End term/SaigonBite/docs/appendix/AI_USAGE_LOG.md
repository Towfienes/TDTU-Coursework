# Generative AI Usage Log — Part 1

Historical entries come from config/part1.json; the Excel-only revision is recorded below. Historical full DSH prompts/outputs have not been located. The available Codex excerpts are summaries, not a full transcript; recover original exports for the instructor’s 48-hour request.

## DeepSeek Harness (DSH), 23 Oct 2026

**Purpose:** Earlier draft and project scaffolding

**Prompt (summary):** Earlier project log describes extraction of BRs, FR drafting, architecture and rendering. This is a summary from that log, not a recovered raw prompt.

**What was kept or changed:** Retained the useful document structure and stable FR IDs; corrected conflicting thresholds, ownership and unsupported claims during this revision.

**How verified:** Compared current requirements with the three course PDFs; earlier raw prompts/outputs are not available in this workspace.

## OpenAI Codex, 24 Oct 2026

**Purpose:** Strict Part 1 audit

**Prompt (summary):** User requested a lecturer-style audit of existing Part 1 against the screenshot, course requirements, templates and TDTU skills.

**What was kept or changed:** Recorded faults and repair priorities in PART1_AUDIT_2026-10-24.md; did not use the provisional score as an official course mark.

**How verified:** Read the course PDFs, extracted workbook cells, rendered report/slides, checked links and calculated the rounding counterexample independently.

## OpenAI Codex, 24 Oct 2026

**Purpose:** Correct and synchronise Part 1 deliverables

**Prompt (summary):** User: “ok giờ bạn cứ sửa sao cho chuẩn nhất đi đẻ hoàn thiện part 1”.

**What was kept or changed:** One shared FR/NFR/ambiguity register, corrected report/workbook/pitch and explicit planned verification. No invented signatures or instructor answers.

**How verified:** Build and source-consistency checks; rendered output checks are recorded in the Part 1 verification note. Live pitch, sandbox and application tests are outside this document revision.

## OpenAI Codex, 25 Oct 2026 — instructor Excel template

**Purpose:** Replace the previous four-sheet workbook layout with the instructor's actual14-sheet template, found in Downloads (49,701 bytes).

**Prompt (summary):** User requested that the Excel follow the supplied original template and authorised implementation once the file was downloaded.

**What was kept or changed:** Retained original14 sheets, headings, colours, dropdowns and unaffected formulas; mapped47FR/6NFR/5 assumptions and extended Requirements/RTM by8 rows. Recorded plans without invented instructor replies, tested verdicts or individual commit counts.

**How verified:** Original source hash; read-only template/content checks; LibreOffice recalculation; rendered final workbook ranges; complete Part1 regression and clean package/ZIP comparison. Native Microsoft Excel and external publication/upload were not tested. WORKBOOK_TEMPLATE.md explains the authoring and preview limitations.

## OpenAI Codex, 25 Oct 2026 — student MarkingSheet

**Purpose:** Prepare TeamG4's separate self-assessment using the instructor's original five-sheet marking template.

**Prompt (summary):** User supplied the MarkingSheet filename and requested a completed team copy from that template.

**What was kept or changed:** Team roster/tier, a provisional13.5/15 Part1 document self-mark with justification, evidence for all40 checklist items and a clear checkpoint reflection. Live pitch and later rubric items remain unscored. All lecturer marks, comments, confirmation, commit-count and contribution-factor inputs remain blank.

**How verified:** Original template hash and all non-input values/formulas; fonts/colours, dropdowns and five-sheet structure; LibreOffice recalculation;40 statuses and cached totals; nine rendered regions; Part1 regression and package checks. The estimate is not an official lecturer score. Native Microsoft Excel and the live pitch were not tested.

### Same-day self-assessment revision requested by the user

The user requested Yes for all-member pitch participation/ownership and a higher self-mark. Updated the student-only fields to a team Part1 estimate19/20 (14.5 document +4.5 pitch), with7 Yes/2 Partial/31 No. Notes explicitly attribute pitch Yes and its score to team self-assessment; live speaking, timing and Q&A were not independently verified. Lecturer fields, later-part marks and source templates remain unchanged. Rechecked formulas, template fidelity, final renders and package consistency.

### Same-day teamwork documentation

The user requested Excel wording that clearly demonstrates teamwork and supports a strong assessment. Added named planned peer reviewers, shared-contract/requirements/integration tasks and expected evidence in the tracking workbook; aligned the marking-sheet roles and ownership notes. No completed meeting, peer review, commit count or test execution was invented. The19/20 student estimate and all lecturer inputs are unchanged. Both template/content verifiers, final renders and ZIP comparisons cover the revision.

## OpenAI Codex, 6 Nov 2026 — Part 2 design report and design-review deck

**Purpose:** Complete the Part 2 deliverables (software design, architecture and UI/UX) for the 9 November deadline.

**Prompt (summary):** The user asked for Part 2 to be finished, chose to create the Figma file themselves with import-ready assets prepared, and asked for a 7–10 minute design-review deck as PPTX + PDF + speaker notes, with all three members speaking.

**What was kept or changed:** Repaired the existing Part 2 body rather than restarting it. Replaced every member `<TBD>` with Nguyễn Trọng Phú 524H0179; added a swimlane activity diagram for use case B and renumbered the state diagram; removed baked-in SVG captions so each figure is captioned once; added five prototype screenshots to §6.2; compressed the TOC and list of figures to one page each. Built a new 10-slide deck and a PPTX exporter with rasterised diagram images, and wrote Vietnamese speaker notes with English spoken lines. The public Figma link remains `<TBD>` and is logged in `HANDOVER_NEEDED.md`.

**How verified:** Report build reported `problems: []` and `layout gates passed` (44 pages, 37 TOC entries, 14 figures, TOC/LOF one page each, Times New Roman embedded). Deck geometry gate passed on all 10 slides. PPTX checked structurally (10 slides, 10 note pages, 17 media parts) but not rendered, because no PowerPoint or LibreOffice is installed here. Rehearsal, the Figma link and the eLearning upload were not performed.

## OpenAI Codex, 6 Nov 2026 — cumulative course-template correction

Purpose: follow the user's correction that Parts 1–3 are one report, extending the retained completed Part 1 rather than creating separate TDTU-style Part 2 covers.

Changes: inserted Part 2 using the SE DOCX layout and common TOC/references/appendices; retained 47 FRs, six NFRs and A1–A5; corrected precision, payment outcome/callback and dashboard contracts; simplified dense schema/Strategy/sequence diagrams; added tracking/hub screenshots; updated deck/notes and prepared 52 source-derived Figma SVG frames. Cover date 09/11/2026 was explicitly supplied. The Figma link and empty-canvas/share-setting screenshots came from the user.

Verification: course-template package/geometry/content checks, bundled LibreOffice renders, HTML prototype viewport and interaction checks, deck geometry and PPTX render; exact commands/results recorded in part2-design/VERIFICATION.md. Figma native import/wiring and public access were not verified; automated access returned CloudFront 403. Application tests/sandbox, live presentations and upload were not performed. SVG stages are prepared design assets, not an invented history of meetings or peer review.

## OpenAI Codex, 6 Nov 2026 — native Figma construction

User authorized building Part 2 directly in their linked Figma file. Created 14 Sketch concept sheets, 14 grayscale Wireframes, 14 Visual screens/viewports, and 58 Prototype scenario frames; three Figma pages preserve four stages under the Starter page limit. Native Auto Layout/text, seven local components, subscribed button instances, 28 source tokens and five text styles were used; Inter follows the permitted fallback.

Read-back returned frame IDs, editable node counts, Inter font families and no complete-UI image nodes. Screenshots of Hubs/Checkout/tablet Menu were inspected; text/chip repairs were applied, but post-fix capture and full visual QA were not performed. Starter MCP quota blocked the final native wiring call; reactions/starting flows are NOT certified. Prepared a scoped finishing script, actual ID registry, Linux/web and desktop instructions, with local syntax/routing/registry checks. Plugin execution, native interaction testing, incognito access and live payments remain unverified. Remaining category, snapshot and mobile-flow limitations are explicit in Figma_Handoff/XEM_FIGMA_TRUOC.md. No report completion claim or instructor approval was added.

## OpenAI Codex, 6 Nov 2026 — Education native Figma completion

After the user verified Education and upgraded the existing team, resumed the same Figma file. Separated all four stage pages; added brand filters, compact mobile payment/delivery states, shared price/payment context, native hotspots and six start flows. Native read-back verifies 89 prototype frames including three initialisers, 1,166 active hotspot nodes and all supported price/payment branches. Fixed discarded multi-branch conditionals with flat binary actions and selector snapshots. Saved-reaction interpretation passed 634 assertions; final brand/report/geometry/font checks passed and representative screenshots were inspected. These are editable design/prototype artifacts, not live APIs or invented team design history. Live anonymous Present access was rejected (403/404), so real browser-click/public-share verification remains open. Updated the cumulative report status paragraph without changing the course template or historical Part 1 submission.

## OpenAI Codex, 7 Nov 2026 — portal-specific Part 2 upload set

Used the user-supplied eLearning screenshot to prepare the exact three-file upload set: TeamG4_Part2_Design.pdf, TeamG4_Part2_Presentation.pptx and readme.txt. Kept the cumulative 42-page course-template report and verified 38 bookmarks; updated slide/native-Figma status notes and removed an incorrect A5 cancellation attribution and a stale 46-requirement opening. Ten-slide PPTX and all note pages checked; regenerated projection PDF, rendered the PPTX using bundled LibreOffice and inspected all ten slides. Updated portal deadline to 14 November (no hour inferred) and joint presentation to 23 November; cover stays 09/11 by user instruction. Recorded existing GitHub project path without claiming the local checkpoint was pushed. Three file hashes and ZIP CRC verified. Google Drive searches found no matching team folder, so requested the shared folder link. No eLearning/Drive upload, lecturer sharing, public Figma verification or actual rehearsal is claimed. Portal project-name discrepancy was recorded without renaming the established SaigonBite case study.

## Anthropic Claude Code (Sonnet 5.5), 13 Nov 2026 — Design Review slides in TDTU format

Purpose: rebuild the Part 2 Design Review deck to follow the TDTU slide format and add a demo of the Figma interface, after the team reported earlier lecturer criticism of separator characters and surplus statistics.

Changes: replaced the deck with 12 slides built from native text, tables and shapes (build-part2-tdtu-deck.mjs); added real frames exported from the native Figma file as demo slides 10–11; rewrote the speaker notes for a 9-minute talk with Phú leading the demo.

Verification: all 12 slides rendered with the bundled LibreOffice and inspected; slide text scanned for separator characters; PPTX package CRC, SHA256 values and the five-entry ZIP checked. PowerPoint, live Figma Present and rehearsal were not available or not performed.

## Anthropic Claude Code (Sonnet 5.5), 13 Nov 2026 — Excel files completed through Part 2

Purpose: confirm that Part 1 is present in both Excel files and fill them fully through Part 2 only.

Changes: EP/BVA partitions, boundaries and planned IDs aligned with the RTM; tier checklist statuses; Part 2 tasks T17–T20 and risk R-08; weekly contribution rows; two AI log rows; stale 10-slide references updated. Part 3 sheets, instructor cells and lecturer cells were left blank.

Verification: cell-by-cell comparison with the previous Part 2 files and the Part 1 files; 266 and 48 formulas preserved and recalculated with no errors; data validations, merged ranges, conditional formats and column definitions unchanged. No test was executed; no commit count, review or feedback was invented.

## Anthropic Claude Code (Sonnet 5.5), 14 Nov 2026 — Part 2 statuses in the Team Workbook

Purpose: fill the checks fully through Part 2 and follow the lecturer's instructions for the workbook.

Changes: Requirements set to Agreed; Week 1 and the Part 1 requirement tasks T01–T03 marked Done from existing deliverables; design-complete Tier Checklist items set to Partial; AI log row added. Upload, rehearsal, peer-review, release and test items were not ticked.

Verification: each status checked against the submitted reports and files; 266 formulas recalculated with no errors; data validations, conditional formats and column definitions unchanged; compared with the previous file cell by cell. No commit, review or feedback invented.

## Anthropic Claude Code (Sonnet 5.5), 14 Nov 2026 — recording the team's confirmed Part 2 completion

Purpose: after the team stated that public Figma access, the cross-reviews, the rehearsal and the submission are done, record those statuses in the Excel files and the submission notes.

Changes: Plan & Risks T04, T10, T11, T16, T19 and T20 set to Done and R-08 to Mitigated; MarkingSheet Figma checklist item 14 set to Yes; stale pending notes in the workbooks, readme.txt and the submission README updated. Each entry says the team confirmed it; no dates, counts, links or receipts were added.

Verification: statuses come from the user's confirmation; the assistant could not open the portal, Drive or the Figma sharing settings. Formulas recalculated and the files compared with the previous versions cell by cell. The report PDF still contains the 6 November sentence in section 2.6.5 that anonymous access is unverified; it was not regenerated.
