# Syndata-Fit
### An End-to-End Synthetic Data Generation Pipeline for Human Motion Tracking

**Category:** Computer Vision | Synthetic Data Generation | 3D Animation

**Technologies:** Blender 4.3, Python, OpenCV, pandas, Mixamo, Meshy AI

## Overview

Syndata-Fit is an end-to-end synthetic human-motion data generation pipeline. It combines 3D character animation and rendering in Blender with Python-based annotation generation, skeleton visualization, dataset validation and statistical analysis.

## Dataset

| Action | Frames | Keypoints |
|---|---:|---:|
| Walking | 100 | 17 |
| Jogging | 100 | 17 |
| Jumping Jacks | 100 | 17 |
| **Total** | **300** | **17 per frame** |

Each frame has a rendered image, structured pose annotation and skeleton visualization. Frames are sampled from animation sequences, not independent performances.

## Pipeline

1. AI-assisted 3D character creation.
2. Skeletal rigging and animation using Mixamo assets.
3. Blender scene, camera and lighting setup.
4. Synthetic image rendering.
5. Automated 2D and 3D, 17-keypoint annotation generation.
6. OpenCV skeleton visualization.
7. Dataset validation and manifest generation.
8. Statistical analysis of coordinates, visibility and frame motion.

## Blender Validation

The `blender_tools/` directory contains:

- `inspect_animation_assets.py` — animation and scene inspection.
- `animation_asset_audit.py` — armature, animation, mesh binding and vertex-weight audits.
- `deformation_validation.py` — sampled mesh deformation checks.

The deformation checks establish deformation presence, not complete anatomical correctness.

## Python Tools

**Annotation generation:** `annotation_generation/`

**Visualization generation:** `visualization_generation/`

**Dataset validation:**
- `validate_walking_dataset.py`
- `validate_jogging_dataset.py`
- `validate_jumping_jacks_dataset.py`
- `validate_jogging_annotations.py`
- `verify_master_manifest.py`

**Dataset management and analysis:**
- `create_dataset_manifest.py`
- `create_dataset_manifest_walking.py`
- `create_dataset_manifest_jumping_jacks.py`
- `create_master_manifest.py`
- `analyze_dataset_statistics.py`
- `compare_jogging_annotations.py`

## Repository Structure

```text
Syndata-Fit/
├── annotation_generation/
├── blender_tools/
├── visualization_generation/
├── dataset_analysis/
├── dataset_analysis_v3/
├── sample_dataset/
│   ├── images/
│   ├── annotations/
│   └── visualizations/
├── analyze_dataset_statistics.py
├── create_master_manifest.py
├── verify_master_manifest.py
├── validate_walking_dataset.py
├── validate_jogging_dataset.py
├── validate_jumping_jacks_dataset.py
├── visualize_walking.py
├── visualize_jogging.py
├── visualize_jumping_jacks.py
├── manifest.py
├── master_manifest.csv
├── master_manifest_v2.csv
├── sample_manifest.csv
├── requirements.txt
└── README.md
```

## Installation

```bash
git clone https://github.com/saraswathisindhu/Syndata-Fit.git
cd Syndata-Fit
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Blender-specific scripts require Blender's bundled Python API (`bpy`).

## Dataset Availability

The GitHub repository includes source code, analysis reports, CSV manifests and a small sample dataset.

The complete generated 300-frame dataset is maintained locally and is not uploaded to GitHub. Master manifests use relative paths and require the corresponding dataset directory structure.

## Project Outcomes

- Synthetic human-motion image generation.
- Automated 2D and 3D pose annotations.
- 17-keypoint skeleton visualization.
- Blender rig and mesh validation.
- Dataset organization and manifest generation.
- Automated validation and statistical analysis.

## Future Scope

- Additional human activities and animation diversity.
- Further camera and environment variations.
- Independent pose-estimation evaluation.
- Human pose-estimation model training and evaluation.

## Author

**Saraswathi Sindhu**

- [GitHub](https://github.com/saraswathisindhu)
- [LinkedIn](https://www.linkedin.com/in/sangem-saraswathi-sindhu-719710276/)