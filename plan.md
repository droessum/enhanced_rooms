# Prosjektplan: Workspace Room Enhancer

Internship-prosjekt hos Cisco – 6 uker igjen.
Mål: Gjøre generiske GLB/glTF-møteromsmeller mer gjenkjennbare ved hjelp av ett kamerabilde.

---

## Kjernestrategi (viktigst å forstå)

**Ikke**: Segmenter bilde → finn 3D-objekt  
**Ja**: Klassifiser 3D-modell → render masker → sample bilde → oppdater materialer

Bildet brukes som *appearance-evidence*, ikke som geometrikilde.
GLB-modellen er geometrisannheten.

---

## Del 1 – Git-oppsett fra scratch

### 1.1 Initialiser repo

```bash
cd enhanced_rooms
git init
git branch -M main
```

### 1.2 Første commit med bare tomme filer/struktur

```bash
git add .gitignore .env.example README.md plan.md
git commit -m "chore: initial project scaffold"
```

### 1.3 Anbefalt branch-strategi (enkel for 3 personer)

```
main          – stabil, fungerende kode
dev           – integrasjon av features
feature/xxx   – én feature per branch
```

```bash
git checkout -b dev
# Hver person lager sin feature-branch fra dev:
git checkout -b feature/glb-inspector     # Person A
git checkout -b feature/camera-alignment  # Person B
git checkout -b feature/frontend-viewer   # Person C
```

---

## Del 2 – Hva du må installere

### 2.1 Python (backend + ML pipeline)

```bash
# Python 3.11+ anbefales
pip install uv  # raskere enn pip

cd apps/api
uv venv && source .venv/bin/activate
uv pip install fastapi uvicorn pydantic python-multipart rq redis

cd ../../workers/pipeline
uv pip install pygltflib trimesh numpy opencv-python pillow torch torchvision
```

**Viktige Python-pakker:**
- `fastapi` + `uvicorn` – API-server
- `pydantic` – datavalidering og schemas
- `rq` + `redis` – jobbkø
- `pygltflib` – lese/parse glTF/GLB (ikke skriving – bruk glTF-Transform for det)
- `trimesh` – geometrianalyse (bounding boxes, normalberegning)
- `opencv-python` – bildebehandling, fargeanalyse, maske-operasjoner
- `numpy` – matrise- og pikseloperasjoner
- `torch` + `torchvision` – basis for ML-modeller (SAM, GroundingDINO)

### 2.2 Node.js (glTF-tools + frontend)

```bash
# Node.js 20 LTS anbefales
node --version  # sjekk

cd packages/gltf-tools
npm install
npm install @gltf-transform/core @gltf-transform/functions @gltf-transform/extensions

cd ../../apps/frontend
npm install
npm install three @react-three/fiber @react-three/drei
npm install -D vite @vitejs/plugin-react typescript
```

**Viktige Node-pakker:**
- `@gltf-transform/core` – lese, endre, skrive GLB programmatisk (beste verktøy for dette)
- `@gltf-transform/functions` – optimalisering, texture-komprimering, prune
- `three` – 3D-renderer i browser
- `@react-three/fiber` – React-wrapper for Three.js
- `@react-three/drei` – hjelpere (OrbitControls, kamera, helpers)

### 2.3 Redis (jobbkø, lokal dev)

```bash
# Ubuntu/Debian
sudo apt install redis-server
sudo systemctl start redis

# Test:
redis-cli ping  # skal svare PONG
```

### 2.4 Nedlasting av ML-modeller

Disse laster du ned én gang og lagrer lokalt (ikke i git – legg til .gitignore):

```bash
# SAM 2 (segmentering)
# https://github.com/facebookresearch/sam2
pip install sam-2
# Last ned checkpoint: sam2.1_hiera_large.pt (~900 MB)

# Grounding DINO (open-vocab detection)
# https://github.com/IDEA-Research/GroundingDINO
pip install groundingdino-py
# Checkpoint: groundingdino_swint_ogc.pth

# Depth Anything V2 (valgfri, brukes ikke i MVP)
# https://github.com/DepthAnything/Depth-Anything-V2
```

**OBS:** Sjekk med Cisco om du kan bruke disse modellene (lisens: Apache 2.0 for SAM 2, 
Apache 2.0 for Grounding DINO). Legg modell-filer i `models/` (som er i .gitignore).

---

## Del 3 – Filrekkefølge for implementasjon

### Uke 1: GLB-inspektor + semantisk mapper

Start her. Alt annet avhenger av dette.

1. **`examples/room_001/intrinsics.json`** – skriv inn dine faktiske kameraparametere
2. **`examples/room_001/semantic_overrides.json`** – manuell mapping for testrommet
3. **`packages/gltf-tools/src/inspect.ts`** – parse GLB, list noder og materialer
4. **`workers/pipeline/stages/inspect_gltf.py`** – kall Node-scriptet, parse output
5. **`workers/pipeline/stages/semantic_mapper.py`** – klassifiser noder til semantic classes
6. **`assets/material_library/manifest.json`** – definer 15–20 material presets

**Suksesskriterium uke 1:**  
Du kan kjøre `python inspect_gltf.py tangram_new.gltf` og se en ryddig liste over 
noder med semantic class og confidence.

---

### Uke 2: Material replacement (uten bilde)

Bevis at 3D-pipeline fungerer end-to-end.

7. **`packages/gltf-tools/src/apply_materials.ts`** – oppdater GLB-materialer
8. **`workers/pipeline/stages/apply_materials.py`** – orkestrér fra Python
9. **`workers/pipeline/context.py`** – felles datastruktur gjennom pipeline
10. **`workers/pipeline/stages/validate_inputs.py`** – valider GLB og bilde

**Suksesskriterium uke 2:**  
Du kan kjøre pipeline med en manuell mapping-fil og få ut `enhanced.glb` der 
gulv, vegger og bord har riktige PBR-materialer.

---

### Uke 3: Kamera-alignment + maske-rendering

11. **`workers/pipeline/stages/camera_alignment.py`** – camera pose fra intrinsics
12. **`workers/pipeline/stages/render_masks.py`** – render semantic ID-masker
13. **`apps/frontend/src/components/Alignment/AlignmentUI.tsx`** – overlay UI

**Suksesskriterium uke 3:**  
I UI-en kan du vise kamerabilde med GLB wireframe overlay, justere pose og lagre.

---

### Uke 4: Bildesampling + automatisk materialvalg

14. **`workers/pipeline/stages/sample_image.py`** – sample farger fra bilde via masker
15. **`workers/pipeline/stages/material_decision.py`** – beslutt strategi per asset
16. **`workers/pipeline/stages/generate_report.py`** – lag report.json
17. **`apps/api/app/schemas/report.py`** – Pydantic-modell for rapport

**Suksesskriterium uke 4:**  
Enhanced GLB matcher rommets faktiske farger basert på bildet.

---

### Uke 5: API + frontend demo

18. **`apps/api/app/main.py`** – FastAPI app
19. **`apps/api/app/routes/jobs.py`** – POST/GET /jobs
20. **`apps/api/app/routes/outputs.py`** – GET filoutput
21. **`apps/api/app/services/storage.py`** – fillagring
22. **`apps/api/app/services/queue.py`** – jobbkø
23. **`workers/pipeline/runner.py`** – pipeline-runner for worker
24. **`apps/frontend/src/App.tsx`** – hoved-app med routing
25. **`apps/frontend/src/components/Viewer/SideBySideViewer.tsx`** – side-by-side
26. **`apps/frontend/src/components/Upload/UploadPanel.tsx`** – filopplasting
27. **`apps/frontend/src/components/Report/ReportPanel.tsx`** – vis rapport
28. **`apps/frontend/src/api/client.ts`** – API-klient

**Suksesskriterium uke 5:**  
Fungerende demo: last opp GLB + bilde, se enhanced GLB side-by-side.

---

### Uke 6: Polish, evaluering og stretch goals

29. **`apps/frontend/src/components/AssetTree/AssetTree.tsx`** – semantic override UI
30. **`packages/gltf-tools/src/optimize.ts`** – optimaliser output-GLB
31. Kjør evalueringsprotokoll (5–10 testpersoner, rom-gjenkjenning)
32. **Stretch:** Selektiv projeksjon på backwall/whiteboard

---

## Del 4 – Ukentlig plan

| Uke | Fokus | Person A (GLB) | Person B (CV/kamera) | Person C (Frontend) |
|-----|-------|----------------|----------------------|---------------------|
| 1 | Inspector + mapper | inspect.ts, semantic_mapper.py | intrinsics.json, kameraforståelse | Sett opp frontend-prosjekt, enkel viewer |
| 2 | Material replacement | apply_materials.ts, apply_materials.py | valider_inputs.py, fargeanalyse | Upload-komponent, modellvisning |
| 3 | Camera + masker | render_masks.py | camera_alignment.py, render | AlignmentUI.tsx, wireframe overlay |
| 4 | Sampling + beslutning | apply_materials med farger | sample_image.py, material_decision.py | Report-panel, confidence-visning |
| 5 | API + integrasjon | Koble pipeline til API | generate_report.py | SideBySideViewer, API-klient |
| 6 | Polish + eval | Optimize GLB | Evalueringsprotokoll | AssetTree, demo-flow |

---

## Del 5 – Viktige tekniske beslutninger

### 5.1 Koordinatsystemer (kritisk – gjør dette riktig fra dag 1)

- **OpenCV**: Y peker ned, Z peker ut av kamera
- **Three.js**: Y peker opp, Z peker mot deg (høyrehåndsregel)
- **glTF**: Y-opp

Dokumenter konverteringen i `workers/pipeline/stages/camera_alignment.py`.

### 5.2 Material cloning (vanlig fallgruve)

Hvis `Material.001` brukes på både vegg og bord: **klon materialet** før du endrer det.
Ellers vil alle assets som deler samme materiale få samme endring.
glTF-Transform har innebygd støtte for dette.

### 5.3 glTF-Transform vs Python

- **Lese/inspisere GLB**: Python (`pygltflib`, `trimesh`) – greit for MVP
- **Skrive/endre/optimalisere GLB**: Node.js med `@gltf-transform` – bruk dette
- Python kaller Node-scriptet via `subprocess.run(['node', 'script.js', '--input', 'room.glb'])`

### 5.4 Hva du IKKE skal gjøre i MVP (spar tid)

- ❌ Image-to-3D objektgenerering (for komplekst, for usikkert)
- ❌ Full automatisk kamera-pose (use manuell overlay + lagret pose per rom)
- ❌ Monocular depth som geometrikilde
- ❌ Generative teksturmodeller (ikke tilgjengelig via LLM-proxyen uansett)
- ❌ Full bildeprojeksjon på hele rommet (ser dårlig ut fra andre vinkler)

---

## Del 6 – Evalueringsprotokoll

```
Dataset: 5–8 rom, 1 bilde + 1 GLB per rom

Conditions:
  A: Original GLB
  B: Material-enhanced GLB
  C: Enhanced + selektiv projeksjon (hvis tid)

Oppgave per deltaker:
  1. Vis kamerabilde. Velg riktig rom blant 3–4 renders.
  2. Ranger gjenkjennbarhet 1–5.
  3. Ranger visuelle artefakter 1–5.
  4. Velg foretrukket versjon.

Suksesskriterier:
  - Enhanced foretrekkes i >70% av tilfellene
  - Gjenkjenningstid redusert med >25%
  - Output GLB < 50 MB og kjører smooth på vanlig laptop
  - Ingen ødelagte GLB-filer
```

---

## Del 7 – Filer du ikke skal committe

Legg dette i `.gitignore`:

```
models/           # ML-modeller (for store)
*.pth             # PyTorch checkpoints
*.safetensors     # Hugging Face weights
.env              # secrets og API-nøkler
examples/*/input.glb     # potensielt sensitive rom-data
examples/*/camera.jpg    # personvernhensyn
__pycache__/
node_modules/
.venv/
dist/
*.pyc
```

---

## Del 8 – Rask start for første dag

```bash
# 1. Klon / initialiser repo
cd enhanced_rooms
git init && git branch -M main

# 2. Installer Python-tools for inspector
cd workers/pipeline
uv venv && source .venv/bin/activate
uv pip install pygltflib trimesh numpy

# 3. Installer Node-tools for glTF
cd ../../packages/gltf-tools
npm install

# 4. Test at du kan lese GLB
python -c "import pygltflib; glb = pygltflib.GLTF2().load('../../examples/room_001/input.glb'); print(len(glb.nodes), 'nodes')"

# 5. Sjekk at glTF-Transform fungerer
npx gltf-transform inspect input.glb
```
