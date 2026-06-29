# Project: Realistic Workspace Advisor Room Models

We are building a Cisco internship prototype that improves generic glTF/GLB meeting-room models using one camera image from the physical room. The goal is not perfect reconstruction, but higher recognizability for workspace administrators managing many rooms.

## Core objective

Input:
- glTF/GLB room model
- One camera image from the room
- Optional metadata

Output:
- Updated glTF/GLB with more realistic and recognizable materials, textures, objects, or geometry
- Preview assets and processing report
- API-accessible job output

## Current approaches

1. Segmentation + material/texture generation or texture library.
2. Camera projection / pixel-to-3D / point cloud.
3. Segmentation + image-to-3D object generation.

Prefer a hybrid strategy. Do not lock the project to one approach unless evidence supports it.

## Important priorities

- Recognizability over perfect reconstruction
- Robustness across many rooms
- Practical latency and cost
- Browser-friendly glTF output
- Good demo value
- Clear API design
- Privacy and enterprise-readiness
- Modular architecture
- Replaceable ML models

## Expected behavior from Claude

Act as a senior technical advisor and architect. Challenge weak assumptions. Ask clarifying questions when context is missing. Prefer concrete recommendations over generic advice. When suggesting code, maintain high quality: type hints, tests, clear modules, logging, error handling, config, documentation, and clean separation of concerns.

## Preferred architecture direction

Frontend:
- Upload glTF/GLB and image
- Choose pipeline parameters
- 3D preview before/after
- Compare rendered view with source image
- Download output

Backend:
- Job-based API
- POST /jobs
- GET /jobs/{id}
- GET /jobs/{id}/result
- File/object storage for input/output/cache
- Processing workers for ML and 3D operations

Pipeline:
- Validate inputs
- Parse glTF scene/materials
- Analyze image with segmentation, object detection, material classification, depth/camera estimation if useful
- Match image regions to 3D assets
- Choose per-asset strategy: keep, generated texture, library texture, image projection, or object replacement
- Export optimized glTF/GLB
- Generate report and preview renders

## Ask before implementing

Before large changes, propose a plan. Explain tradeoffs. Identify risks. Suggest a minimal MVP before building complex systems.