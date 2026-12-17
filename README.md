# FashionTech

## Run the fitting room demo

If both services are already running, [open the fitting room](http://127.0.0.1:3000).

**First-time setup · macOS or Linux**

Start with Python 3.12 with `venv` support or [uv](https://docs.astral.sh/uv/). Open the `fashiontech` folder in VS Code and run this from the repository root:

```sh
./setup.sh
```

The script creates two isolated environments. Python dependencies go in `src/backend/.venv`. Node.js 24 and npm go in `src/frontend/.nodeenv`, with application packages in `src/frontend/node_modules`. If uv is missing, setup installs it locally. No global Node.js or npm installation is needed.

Skip setup on later launches unless dependencies change. Stop both services before rerunning setup because `npm ci` replaces `node_modules`.

**Start the demo** in two terminals, each starting at the repository root.

**1. Start the backend in Terminal 1**

```sh
cd src/backend
source .venv/bin/activate
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Wait for [the API health check](http://127.0.0.1:8000/api/health) to show `ready`. The first launch builds Anny’s local model cache.

**2. Start the frontend in Terminal 2**

```sh
cd src/frontend
source .nodeenv/bin/activate
npm run dev
```

**3. Open [http://127.0.0.1:3000](http://127.0.0.1:3000)** in a WebGL 2 browser. Keep both terminals running. Press Control+C in each to stop.

Close the terminals to leave the environments, or run `deactivate` in the backend terminal and `deactivate_node` in the frontend terminal.

---

> A retailer-agnostic virtual fitting platform combining dimensional accuracy with visual realism.

FashionTech helps online shoppers make informed clothing purchasing decisions by combining personalized body measurements, photographs, and garment specifications to provide size recommendations and interactive 3D virtual try-on experiences.

## Project Status

**Current Phase:** Research & Technical Feasibility  
**Requirements versions** — [BRD v0.2](docs/BRD.md) and [FRD v0.1](docs/FRD.md)
**Development Stage:** Pre-MVP

## Project Objectives

- Improve clothing size selection accuracy.
- Increase consumer confidence in online purchasing decisions.
- Reduce fit-related product returns.
- Enable reusable digital body profiles across retailers.
- Provide measurement-aware virtual clothing visualization.

## MVP Scope

The initial MVP will focus on **regular-fit, short-sleeve crew-neck T-shirts** through a responsive web application.

### Core Features

- [ ] User body measurement collection
- [ ] Personalized 3D body model generation
- [ ] Photorealistic facial reconstruction and shopper approval for personalized try-on
- [ ] Reusable user body profiles
- [ ] Retailer product URL ingestion
- [ ] Garment specification extraction
- [ ] Manual garment measurement entry
- [ ] Personalized size recommendations
- [ ] Measurement-aware virtual try-on
- [ ] Interactive 360° visualization
- [ ] Side-by-side size comparisons
- [ ] Retailer product redirection

### Out of Scope for MVP

- Universal retailer compatibility
- Advanced fabric physics simulation
- Multiple garment categories
- Layered clothing visualization
- Integrated checkout
- Native mobile applications
- Social features

## Core Principles

### Dimensional Accuracy

Body and garment measurements should remain consistent with their physical dimensions throughout the fitting process.

### Visual Realism

Generated visualizations should represent garment appearance, proportions, coverage, and approximate drape while clearly identifying estimated characteristics.

### Measurement Transparency

Measurements must be distinguishable by their source and reliability.

- **Verified** — Measurements confirmed through a reliable source.
- **Derived** — Measurements calculated from existing data.
- **Estimated** — Measurements inferred through models or assumptions.

### Independent Fit Calculation

Fit recommendations must be calculated independently of visual generation to prevent visual inaccuracies from influencing sizing decisions.

### Retailer Independence

The architecture should support the incremental integration of additional retailers without requiring fundamental changes to the fitting system.

## Proposed Repository Structure

| Directory | Description |
|-----------|-------------|
| `docs/` | Business requirements, technical documentation, architecture, and project planning |
| `src/` | Application source code and production-ready components |
| `experiments/` | Research, proof-of-concepts, model evaluations, and technical feasibility testing |
| `assets/` | Reusable images, 3D models, textures, and design resources |
| `tests/` | Unit, integration, and end-to-end tests |
| `README.md` | Project overview and development guidance |
| `.gitignore` | Version control exclusion rules |

### Experiments

The `experiments/` directory provides an isolated environment for evaluating technical approaches before production integration.

| Directory | Research Focus |
|-----------|----------------|
| `experiments/body_measurement/` | Body measurement estimation and validation |
| `experiments/3d_reconstruction/` | Personalized 3D avatar generation |
| `experiments/garment_extraction/` | Retailer product data extraction |
| `experiments/virtual_tryon/` | Virtual clothing visualization |
| `experiments/fit_prediction/` | Sizing algorithms and dimensional comparisons |
| `experiments/fabric_simulation/` | Garment deformation and draping feasibility |

Each experiment should document the following:

- Objective
- Hypothesis
- Dependencies
- Input data
- Methodology
- Evaluation metrics
- Results
- Limitations
- Conclusions and recommendations

### Assets

The `assets/` directory contains reusable, non-sensitive resources used throughout development and experimentation.

| Directory | Contents |
|-----------|----------|
| `assets/images/` | Sample garment and synthetic body images |
| `assets/models/` | 3D meshes and avatar templates |
| `assets/textures/` | Fabric textures and material maps |
| `assets/branding/` | Logos, icons, and brand resources |
| `assets/references/` | Design references and measurement guides |

Large datasets, model weights, and sensitive user information should be stored separately from version control.

## High-Level System Workflow

1. **Body Profile Creation**
   - Collect measurements with consent. Numerical comparisons work without photos. For personalized try-on, obtain separate consent for facial modeling and collect the required photos.
   - Validate and normalize measurement units.

2. **Body Model Generation**
   - Generate a personalized 3D avatar.
   - Allow users to review and correct their measurements. Require approval of the facial likeness before personalized try-on.

3. **Garment Data Acquisition**
   - Import a supported retailer product URL.
   - Extract available garment specifications.
   - Allow manual entry of missing measurements.

4. **Fit Analysis**
   - Compare body and garment dimensions.
   - Account for user fit preferences.
   - Generate size recommendations and fit warnings.

5. **Virtual Try-On**
   - Apply the selected garment to the personalized avatar.
   - Visualize garment dimensions, coverage, and approximate drape.

6. **Size Comparison**
   - Maintain a consistent body model across garment sizes.
   - Support rotation, zoom, and side-by-side comparisons.

7. **Purchase Decision**
   - Redirect the user to the original retailer.

## Technology Stack

Technology selections are pending technical feasibility validation.

## Getting Started

Development environment setup instructions will be added once the initial technology stack and application architecture are finalized.

## Documentation

| Document | Purpose | Status |
|----------|---------|--------|
| [Business Requirements Document (BRD v0.2)](docs/BRD.md) | Business objectives, requirements, and MVP scope | Draft |
| [Functional Requirements Document (FRD v0.1)](docs/FRD.md) | Functional requirements and acceptance criteria | Review draft |
| Technical Requirements Document (TRD) | Technical specifications and constraints | Planned |
| System Architecture Document | Infrastructure and component design | Planned |
| API Documentation | Service interfaces and contracts | Planned |
| Research & Experimentation Log | Technical findings and evaluation results | Planned |
| Product Roadmap | Development milestones and priorities | Proposed |

---

**FashionTech** — Measurement-aware virtual fitting for online apparel shopping.
