# Can a 2D PDF Write Its Own Bill of Quantities?

**An auditable AI pipeline for quantity takeoff in small construction projects**

*Featured image: `01_thumbnail.png`*

---

**Large firms get their quantities straight out of a BIM model. Small and mid-size projects still tender from flat 2D PDFs, measured by hand. We propose an AI workflow that turns those PDFs into a *base* bill of quantities that a person can check, instead of a blank sheet.**

A **quantity takeoff (QTO)** is the process of measuring and counting building elements from drawings so a team can prepare a **bill of quantities (BOQ)**. For many small construction businesses, this still means checking PDF drawings by hand: tracing walls, counting doors, confirming dimensions and typing quantities into spreadsheets.

That work affects tender prices:

- **Miss a quantity** and the contractor may underestimate costs and lose margin.
- **Pad quantities** to cover uncertainty and the bid may stop being competitive.

Our project asks how an AI-supported workflow could make this process **faster to review and easier to audit**.

---

## Why focus on 2D PDFs?

*Image: `06_tender_stack.png`*
*Caption: Tender packages for small projects still arrive as stacks of flat PDF sheets.*

A full building information model (BIM) is not always available or practical for small renovations, extensions and residential projects. Tender teams often receive **2D PDFs** instead, where the information they need is spread across plans, sections, elevations, symbols and notes.

A drawing is also more than a picture. It holds **geometry, text and relationships**:

- a door belongs to a wall;
- a room is enclosed by walls;
- a section can show a wall height that the floor plan leaves out.

A useful QTO system has to work with those relationships, and show where the drawing leaves room for doubt.

---

## A pipeline that combines different methods

We propose a **five-step architecture**. It is a system design, not a finished or benchmarked prototype.

*Image: `07_pipeline_overview.png` (full width)*
*Caption: QTO pipeline overview. A conceptual illustration of the proposed workflow, not output from a working system.*

### 01 · Read and clean the drawing

For modern vector PDFs, the workflow would first extract linework, polylines, arcs and text. Deterministic filters would remove drafting clutter such as title blocks, hatch patterns and furniture symbols, while keeping useful annotations. A computer-vision branch would handle scanned drawings that contain no usable vector data.

### 02 · Identify elements and scale

*Image: `03_vision_segmentation.png`*
*Caption: From a raw tender plan to labelled walls, rooms, doors and scale (illustrative).*

Computer vision could recognise **continuous elements** such as walls and slabs, and **countable objects** such as doors and windows. Scale would be checked against dimensions and drawing annotations, and sheets with conflicting scales would be flagged for review. Research on panoptic recognition in floor plans gives a foundation for identifying architectural elements, although it does not validate this complete QTO workflow.<sup>[2]</sup>

### 03 · Build a spatial graph

*Image: `04_graph_topology.png`*
*Caption: Rooms, walls and doors become connected nodes that the BOQ can reason over.*

A graph can represent rooms, walls and doors as connected elements. For example, it can record that a wall **bounds** a room and **hosts** a door, so the door opening can be deducted from the wall area. Research has explored graph neural networks for classifying rooms from floor-plan relationships.<sup>[3]</sup>

### 04 · Link plans to sections

*Image: `08_multi_sheet_graph.png`*
*Caption: Multi-sheet graph. The proposed link between a room, its wall and door, and a section that provides the wall height.*

A floor plan may show a wall's length but not its height. The proposed graph would connect a plan's **section marker** to the matching section or elevation sheet, then use level annotations to recover the wall height. If the drawing does not provide a reliable link, the quantity is **marked as uncertain** rather than silently treated as known.

### 05 · Estimate uncertainty and request review

*Image: `05_uncertainty_space.png`*
*Caption: Familiar elements cluster with high confidence; unfamiliar symbols fall between clusters and are flagged (illustrative embedding).*

Bayesian uncertainty methods separate **noise in the drawing** (aleatoric uncertainty) from **gaps in the model's knowledge** (epistemic uncertainty).<sup>[4]</sup> In this proposal, low-confidence items, such as an unfamiliar symbol or a wall whose height could not be confirmed, would be sent to a quantity surveyor for review.

> **The aim is to support professional judgement, not to remove it.**

---

## Why combine algorithms?

Each method handles a different part of the task, and each has a blind spot that another covers:

| Method | What it does well | What it can't do alone |
|---|---|---|
| **Vector parsing** | Uses precise linework when it exists | Can't interpret every symbol or a scanned page |
| **Computer vision** | Recognises visual patterns and symbols | Doesn't know which room a wall bounds or whether to deduct an opening |
| **Graph reasoning** | Represents spatial relationships | Depends on correct element detection |
| **Uncertainty + human review** | Shows where the evidence is incomplete | Needs the other steps to produce a quantity first |

Published results show promise for specific tasks, not for the full proposal. One study reports **94.1% accuracy** and about **99% less manual time** for its irregular-area takeoff task.<sup>[1]</sup> Those figures should not be read as performance results for an end-to-end system that measures and prepares tender BOQs.

---

## From automatic tracing to risk review

*Image: `02_pdf_to_model.png`*
*Caption: Every quantity is traceable to drawing evidence, with uncertain lines flagged for a person (illustrative).*

The project's central idea is to make **every quantity traceable to drawing evidence** and to show where a person's judgement is needed.

A future prototype would still need to be tested on diverse, real tender sets, including:

- different drafting conventions;
- scanned drawings;
- missing sections;
- mixed scales on one sheet.

It would also need to show that its uncertainty flags are actually useful to quantity surveyors.

The proposal reframes automation as a way to **organise evidence and focus expert attention**. The quantity surveyor spends less time tracing every line and more time checking the quantities that carry the most uncertainty, moving **from manual tracer to commercial risk auditor**.

---

## References

[1] Li, H. & Zhang, J. (2025). "Automatic Quantity Takeoff for Irregular Areas of Architectural, Engineering, and Construction Objects from 2D Drawings." *CIB Conferences*, 1(1). https://doi.org/10.7771/3067-4883.2098

[2] Fan, Z. et al. (2021). "FloorPlanCAD: A Large-Scale CAD Drawing Dataset for Panoptic Symbol Spotting." *ICCV*. https://arxiv.org/abs/2105.07147

[3] Paudel, A., Dhakal, R. & Bhattarai, S. (2021). "Room Classification on Floor Plan Graphs using Graph Neural Networks." https://arxiv.org/abs/2108.05947

[4] Kendall, A. & Gal, Y. (2017). "What Uncertainties Do We Need in Bayesian Deep Learning for Computer Vision?" *NeurIPS 30*. https://papers.neurips.cc/paper_files/paper/2017/hash/2650d6089a6d640c5e85b2b88265dc2b-Abstract.html

---

*All images are conceptual illustrations created for this project, not outputs from a working system.*

**Developed by Group 6 (Breno, Chloe, Sindhu and Akshat) for the MaAI, Term 1, AI Theory course at IAAC.**
