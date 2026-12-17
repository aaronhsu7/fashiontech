# Business requirements

**VERSION 0.2     /     PROPOSED MVP**

# **1\. Problem statement**

Online shoppers struggle to predict how clothing will look and fit. Inconsistent sizing, generic charts and static photos can lead to poor size choices, abandoned purchases and returns.

# **2\. Proposed solution**

FashionTech combines a shopper’s measurements and photos with garment specifications to create an interactive 3D fitting experience across retailers. Shoppers can compare sizes on the same body model before buying.

# **3\. Business objectives**

Improve size selection and purchase confidence, reduce fit-related returns and let shoppers reuse a single body profile across retailers.

# **4\. Target audience**

Primary users are online apparel shoppers who are uncertain about fit. Secondary customers are retailers seeking to improve shopper confidence and reduce returns.

# **5\. MVP scope**

The proposed first release is a responsive web app for regular-fit, short-sleeve crew-neck T-shirts. A prototype will test 3D feasibility before full development.

| Included in the first release | Deferred |
| :---- | :---- |
| **Reusable body profiles and a 3D avatar with photorealistic facial reconstruction for personalized try-on** | — |
| **Supported retailer URLs and manual entry** | Universal retailer support |
| **Size recommendations and comparisons** | Other garments and layered outfits |
| **360° viewing and approximate drape** | Advanced fabric simulation |
| **Links to retailer product pages** | Checkout, social features and native apps |

# **6\. User journey**

**6.1    Create a body profile**

Enter measurements in metric or imperial units with visual guidance. The profile supports height, optional weight, shoulder width, chest, waist, hips, arm length, torso length and inseam. Numerical comparisons work without photos. For personalized try-on, give separate consent for facial modeling and provide a front-facing full-body photo and any additional images needed for facial reconstruction. Save, edit or delete the profile.

**6.2    Review the body model**

Inspect the reusable 3D model and correct measurements before trying on a garment.

**6.3    Import a product**

Paste a supported retailer URL. Review the product name, brand, photos, sizes, colors, fabric composition and fit description when available.

**6.4    Validate garment measurements**

Confirm shoulder width, chest width or circumference, sleeve length, garment length and hem width. Enter missing values manually. If data remains incomplete, see which comparisons are unavailable.

**6.5    Choose a preferred fit**

Select slim, regular, relaxed or oversized. Review the recommended size, the measurements behind it and any potential fit concerns.

**6.6    Try on the selected size**

Choose a size and color. Inspect garment coverage, space around the body, color, texture, design and approximate drape. The viewer identifies estimated features.

**6.7    Compare sizes**

Rotate the model through 360°, zoom and inspect alternate sizes side by side. The body stays fixed while the garment and measurement comparisons update.

**6.8    Decide whether to buy**

Return to the original retailer to purchase, try another size or import a different product.

# **7\. Business and functional requirements**

Must items define the proposed release. Should items are desirable if feasible. Future items are outside the release.

| ID | Requirement | Priority |
| :---- | :---- | :---- |
| **BR-01** | Create, edit, save and delete body profiles. | Must |
| **BR-02** | Support imperial and metric measurements. | Must |
| **BR-03** | Generate a dimensionally consistent 3D body model. | Must |
| **BR-04** | Extract product information from supported retailer URLs. | Must |
| **BR-05** | Allow manual garment entry and corrections. | Must |
| **BR-06** | Distinguish garment dimensions from recommended body sizes. | Must |
| **BR-07** | Explain size recommendations using measurements and fit preference. | Must |
| **BR-08** | Render garments using their supplied dimensions. | Must |
| **BR-09** | Support 360° rotation and zoom. | Must |
| **BR-10** | Compare available sizes on the same body model. | Must |
| **BR-11** | Protect photos and personal measurements. | Must |
| **BR-12** | Link to the original retailer product page. | Must |
| **BR-13** | Require a shopper-approved photorealistic facial likeness for personalized try-on. | Must |
| **BR-14** | Simulate advanced fabric behavior. | Future |
| **BR-15** | Expand garment categories and retailer coverage. | Future |

# **8\. Business rules and accuracy**

**BL-01**     Prioritize dimensional accuracy over appearance.

**BL-02**     Never fabricate missing garment measurements.

**BL-03**     Normalize units before comparison.

**BL-04**     Compare only measurements with compatible reference points.

**BL-05**     Never resize a garment to improve its appearance.

**BL-06**     Keep the body model fixed across size comparisons.

**BL-07**     Distinguish verified, derived and estimated measurements.

**BL-08**     Calculate fit independently of visual generation.

# **8.1 Acceptance examples**

| Scenario | Expected result |
| :---- | :---- |
| **100 cm body chest, 120 cm garment chest** | Report 20 cm of chest ease and show the extra room. |
| **86 cm arm, 60 cm sleeve with matching landmarks** | Report a 26 cm difference. Account for shoulder placement when showing coverage. |
| **Shorter garment, same body** | Show reduced coverage at the hem. |
| **Retailer supplies a body chart only** | Request garment dimensions before calculating ease. |
| **Shopper switches from M to L** | Update garment geometry and retain the body model. |

# **9\. Non-functional requirements**

Show generation progress and provide clear recovery steps when imports fail. Support desktop and mobile browsers and allow additional retailers and categories.

Obtain consent before processing photos and measurements. Restrict access, preserve measurement sources and units, and test deletion across storage and external providers. Require separate consent for training reuse.

# **10\. Success metrics**

Track agreement between recommended and preferred sizes, dimensional error, visual agreement with real fittings, successful imports, generation time, changes in shopper confidence and fit-related return rates. Set targets after prototype testing.

# **11\. Assumptions and dependencies**

The MVP depends on accurate shopper inputs, authorized product data and images, sufficient garment specifications and affordable 3D rendering. The prototype must establish achievable accuracy tolerances.

# **12\. Development phases**

| Phase | Deliverable |
| :---- | :---- |
| **0   Feasibility** | Test one body and three T-shirt sizes against known measurements. |
| **1   Core fit** | Build profiles, manual garment entry and fit calculations. |
| **2   Ingestion** | Import and validate data from supported retailers. |
| **3   Virtual fitting** | Deliver personalized 3D fitting and interactive comparison. |
| **4   Expansion** | Improve realism and expand retailer and garment coverage. |

