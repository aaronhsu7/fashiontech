**FASHIONTECH     /     FRD 0.1     •     REVIEW DRAFT**

# **Functional requirements**

[**Based on the FashionTech BRD v0.2**](https://docs.google.com/document/d/1dxqt0rOcLicEgLxpPA5teyMK0eD50CoDZPZwnR_7b3Q/edit)  
A shopper should be able to answer two questions before leaving for the retailer. Which size comes closest to my preferred fit? What changes when I try the next size on the same body?

# **Scope and priorities**

The proposed web MVP covers one regular-fit, short-sleeve crew-neck T-shirt at a time. The shopper creates a profile, confirms garment data, reviews fit, compares sizes in 3D and returns to the retailer.  
F-02 through F-13 describe required MVP behavior unless marked otherwise. F-01 proposes an account flow. Decisions D1–D6 remain open. This FRD elevates BR-13 from Should to Must for personalized try-on. The shopper must recognize their own photorealistic face on the 3D body. Advanced fabric physics and broader catalog support are deferred (BR-14 and BR-15).

# **When results are available**

**MEASUREMENT COMPARISON**  
Show each compatible pair independently. If only chest measurements are present, show chest ease and identify missing comparisons. Keep numerical results available if rendering fails.  
**SIZE RECOMMENDATION**  
Rank only sizes with sufficient comparable data under an approved fit rule. Identify excluded sizes and explain why. If the rule is unvalidated or no size qualifies, show comparisons without naming a best size.  
**3D TRY-ON**  
For personalized try-on, require an approved facial likeness, a reviewed body model and sufficient confirmed dimensions for the selected variant. Identify missing inputs or uncertain geometry before generation. Label simulated drape and unseen surfaces as estimates.

# **How to use this draft**

Each feature references its business requirements. AC identifiers define observable checks. Codex should research unresolved technical choices and flag any proposed scope change for review.

# **Profile and body model**

## **F-01   Account access**

**PROPOSED   /   BR-01, BR-11   /   D1**  
If accounts are adopted, let shoppers register, sign in, sign out and recover access. After sign-in, restore only the owner’s saved profile. Explain expired sessions and allow sign-in again before displaying private content.  
**AC-01a**   Sign out, then navigate back. No measurements or photos appear.  
**AC-01b**   Sign in as another shopper. The previous profile is unavailable, including through a saved link.

## **F-02   Body measurements**

**BR-01, BR-02   /   BL-03, BL-04   /   D2**  
Obtain consent before processing measurements. Offer illustrated instructions showing landmarks and posture. Support height, shoulders, chest, waist, hips, arm length, torso length, inseam and optional weight. Show required fields for the selected task.  
Accept metric and imperial units. Preserve original entries and normalize lengths to centimeters. Reject nonnumeric or nonpositive lengths at the field. Let shoppers edit, save, reopen and delete their profile.  
**AC-02a**   Enter 40 in for chest. Switching units shows 101.6 cm. Switching back shows 40 in without cumulative rounding.  
**AC-02b**   Correct a zero shoulder width. Other entries remain intact. Saving the correction marks dependent results out of date.

## **F-03   Photo upload**

**BR-03, BR-11, BR-13   /   D1, D5**  
Explain purpose and retention before upload. Request separate consent for facial modeling. Guide the shopper through a front-facing body image and, when needed, a clear face close-up or additional angles. Explain lighting, framing and obstruction problems before requesting a retake. Preview, replace or remove it. Explain rejected files and offer retry.  
**AC-03a**   Decline photo use. No photo is uploaded. Numerical comparisons remain available with compatible measurements.  
**AC-03b**   Choose an unreadable file. Show a specific error and preserve the last accepted photo and measurements.

## **F-04   Body model and facial likeness**

**BR-03, BR-13   /   BL-01   /   D4**  
Generate a preview from the current inputs. Show processing, failure and retry states. Let the shopper inspect proportions, correct inputs and approve the model. The personalized 3D head must reproduce the shopper’s facial proportions, eyes, nose, lips, jawline, skin tone, skin texture, hairline and distinctive features without beautification. Keep the head naturally aligned with the neck and body under consistent lighting. Identify estimated regions and preserve supplied body measurements.  
**AC-04a**   Edit chest circumference during generation. The older result cannot replace the corrected preview or become the active model.  
**AC-04b   If generation fails, keep the profile available for correction and retry.**  
**AC-04c   Show front, three-quarter and profile views beside the shopper’s reference photos. Let the shopper confirm “Looks like me” or request a retry. If rejected, allow retakes without re-entering measurements. Never present a generic face as their likeness.**

# **Product and fit**

## **F-05   Product import**

**BR-04, BR-05, BR-12   /   D6**  
Accept a retailer product URL or manual entry. Show the source link, product name, brand, images, available size and color combinations, fabric and cut where available. Require review before using extracted values.  
**AC-05a**   A blocked or unsupported URL offers manual entry without losing the body profile. An unsupported garment category is identified as outside the MVP.  
**AC-05b**   Switch colors. If the selected size is unavailable, prompt for a new size and clear the previous variant’s result.

## **F-06   Garment measurements**

**BR-05, BR-06   /   BL-02, BL-03, BL-04, BL-07**  
Review shoulder width, chest, sleeve length, garment length and hem width by variant. Show original unit, source, measurement method and confirmation status. Distinguish a retailer body chart from garment specifications. Keep missing values blank.  
Allow correction while preserving the source value. Label manual entries and derived values. If two sources disagree, require resolution before using the disputed value.  
**AC-06a**   A confirmed 60 cm flat half-chest produces a derived 120 cm circumference. An unlabeled 60 cm width prompts clarification.  
**AC-06b**   A body chart alone yields no garment ease. Offer manual entry for the missing dimensions.

## **F-07   Preferred fit**

**BR-07   /   D3**  
Offer slim, regular, relaxed and oversized with plain-language examples. Let shoppers change preference independently of the retailer’s description of the garment cut.  
**AC-07a**   Switching from regular to relaxed updates the ranking or its explanation. Body and garment dimensions stay fixed.

## **F-08   Size recommendation**

**BR-07   /   BL-04, BL-08   /   D3**  
For each comparable dimension, show garment minus body with sign and units. Explain how the preferred fit affects ranking, identify trade-offs and show tied candidates together. Do not treat positive ease as proof of comfort.  
**AC-08a**   With a 100 cm chest and sizes measuring 96, 110 and 120 cm, show −4, \+10 and \+20 cm respectively, even if the viewer is offline.  
**AC-08b**   If only one size has data, show its comparison and disclose the limited coverage. Do not claim it outranks unmeasured sizes.

# **Fitting and purchase**

## **F-09   Virtual try-on**

**BR-08   /   BL-01, BL-05, BL-07, BL-08   /   D4**  
Use the reviewed body and selected garment size and color. Preserve supplied garment dimensions. Show sleeve coverage, shoulder position, hem, silhouette and available design details. Label approximate drape and unsupported visual details.  
Show progress while generating. For missing data, name the required fields. For failure, offer retry. If the garment cannot be simulated credibly, explain the limitation and retain numerical comparisons.  
**AC-09a**   Reduce only the garment length by 10 cm. The input geometry shortens by 10 cm and the viewer shows less coverage under the same pose. Measure the rendered hem separately.  
**AC-09b**   If a garment intersects the body beyond the agreed tolerance, flag the result and withhold it as a valid fit. Never enlarge the garment to conceal the issue.

## **F-10   Interactive viewer**

**BR-09**  
Support full horizontal rotation, zoom and reset on desktop and mobile. Offer front, side and back views. Make controls reachable by keyboard and label each action.  
**AC-10a**   Rotate through 360°. Facial features stay anchored to the head through the turn. Both profiles show natural depth without a flat photo overlay, flicker or abrupt changes in identity. The same garment, markings and body return to the starting view. Reset restores the original camera without regenerating the fitting.

## **F-11   Compare sizes**

**BR-10   /   BL-06**  
Display two sizes side by side with a shared body, pose, scale and viewing angle. Label each size and its measurement differences. If one render fails, retain available measurements and identify the missing view.  
**AC-11a**   Compare M at 110 cm and L at 120 cm on a 100 cm chest. Show \+10 and \+20 cm ease and a 10 cm difference between sizes. The body, facial geometry, skin texture and expression remain identical across sizes and colors.

## **F-12   Return to retailer**

**BR-12**  
Open the original product page. Indicate when size or color must be reselected there. For a manual product without a URL, omit the retailer action. Allow a new import while retaining the body profile.  
**AC-12a**   Import a second shirt. Its results contain no sizes, measurements or links from the first. Checkout stays with the retailer.

# **Privacy and validation**

## **F-13   Consent and deletion**

**BR-01, BR-11   /   D5**  
Explain which data is collected, why, who processes it and how long it is kept. Keep training reuse off unless separately authorized. Let the shopper withdraw optional consent and remove photos or delete the profile. Explain which derived assets will be affected before confirmation.  
**AC-13a**   Cancel deletion. The profile remains intact. Confirm deletion. Restrict access immediately and track removal of affected inputs, models, facial geometry, face textures, renders and vendor copies under the approved retention policy.  
**AC-13b**   A vendor deletion fails. Show pending status, retry and report completion only after required removals are verified.

# **Phase 0   Feasibility test**

Use one fixed mannequin, three measured T-shirt sizes and the same pose and camera. Record the input measurements, garment geometry before draping, rendered landmarks and reference photos where available. Change one variable per trial.  
**TEST 1   /   CHEST EASE**  
Hold the body chest at 100 cm. Compare garments at 110 and 120 cm. Verify the arithmetic, inspect where extra room appears and confirm that the body mesh stays fixed.  
**TEST 2   /   SLEEVE COVERAGE**  
For an 86 cm arm and 60 cm sleeve, show a 26 cm difference only for equivalent reference points. Check the visible endpoint separately because shoulder placement can change it.  
**TEST 3   /   GEOMETRY AND FAILURE**  
Run AC-09a, AC-09b, AC-10a and AC-11a. Record deviations, intersections, runtime and cost per result. A plausible image alone cannot establish dimensional accuracy.  
**REVIEW GATE**  
Report pass, fail or unverified for each check. Propose tolerances from measured results and document limitations before broader development. A single mannequin cannot establish accuracy across body shapes.  
Run a separate facial likeness trial with consenting participants after D5. Compare generated views with held-out photos at matching angles. Record self-recognition, realism ratings, retake rates and visible artifacts across varied skin tones and facial features. Track these separately from garment accuracy.

# **Decisions before implementation**

Resolve each decision before building the affected feature. The feasibility prototype can start with synthetic measurements and no shopper accounts or photos.

## **D1   Access and photo requirements**

Decide whether guests can save profiles and whether to offer a generic mannequin preview. Personalized try-on requires consented facial images and an approved likeness. Measurement comparisons remain available without photos.

## **D2   Minimum measurement sets**

Define mandatory fields, landmarks, units and validation ranges for each output. Start with compatible chest measurements for chest ease. Test which additional dimensions are needed for a credible T-shirt model.

## **D3   Recommendation policy**

Calibrate preferred ease by cut and fit preference. Define minimum size coverage, tie handling and when to withhold a recommendation. Provide reference cases with expected rankings before release.

## **D4   Accuracy thresholds**

Use Phase 0 evidence to set tolerances for mesh dimensions, visible landmarks and garment intersections. Set minimum likeness and realism ratings from user trials. Shopper approval is required for each personalized face. Agree on acceptable processing time and cost per fitting.

## **D5   Personal data lifecycle**

Choose retention periods for originals, derived assets, backups and vendor copies. Define deletion deadlines and how unresolved removals will be communicated before collecting real photos.

## **D6   Retailer pilot**

Choose the first supported retailer and confirm permission to use product data and images. Supply sample URLs covering a garment chart, a body-only chart and missing measurements.

# **Codex research handoff**

Map proposed solutions and tests to feature and AC identifiers. Cite primary sources for technical claims, compare licensing and costs, and separate documented capabilities from measured results. Return unresolved decisions, a prototype plan and a proposed architecture for review before implementing the full MVP.

