0. Hva jeg forstår

Dere vil forbedre en eksisterende Cisco Workspace Advisor-løsning der møterom vises som generiske 3D-modeller. Målet er ikke nødvendigvis perfekt rekonstruksjon, men høyere visuell gjenkjennbarhet for administratorer som skal skille mange rom fra hverandre. Dere antar input som GLB/glTF, ett kamera­bilde fra rommet, metadata, Cisco LLM proxy og servere for modellkjøring. Dere vurderer tre retninger: material/tekstur fra segmentering, kamera-projeksjon/pixel-to-3D, og segmentering + 3D-objektgenerering.

Min hovedanbefaling: bygg en hybrid, men start med en konservativ “semantic material enhancement”-MVP. Bruk eksisterende GLB som geometrisk sannhet, og bruk bildet som bevis for materialer, farger, synlige objekter og noen få trygge visuelle ankre. Ikke gjør full single-image 3D reconstruction til kjernen i prosjektet.

1. Faglig oversikt over problemområdet

Dette prosjektet ligger i skjæringspunktet mellom seks fagfelt:

1. 3D asset enrichment
Dere har allerede en 3D-modell. Oppgaven er derfor ikke “skap et rom fra null”, men “berik en eksisterende modell med mer realistiske materialer, teksturer, objekter og semantikk”. Det er en mye mer realistisk problemstilling.

2. Scene understanding fra bilde
Dere må forstå hva bildet inneholder: vegg, gulv, bord, stoler, skjerm, vinduer, dører, gardiner, tavler og lignende. Her er moderne open-vocabulary detection og promptable segmentation nyttig. SAM 2 er relevant for promptbar segmentering av bilder/video, mens Grounding DINO er relevant fordi det kan detektere objekter basert på tekstlige kategorier/referring expressions.

3. Material- og teksturforståelse
Dere må oversette bildeobservasjoner til materialbeskrivelser: “grått teppe”, “lyst tre”, “sort stoff”, “hvit malt vegg”, “mørk skjerm/glass”. Dette kan gjøres med en kombinasjon av fargeanalyse, segmentering, CLIP-lignende embeddings og LLM/vision-LLM der det er tillatt. CLIP er relevant fordi modellen bruker naturlig språk som klassifiseringsgrensesnitt og kan brukes zero-shot på visuelle konsepter.

4. Kamera/3D-alignment
For projeksjon må dere vite hvordan kamera­bildet passer mot GLB-modellen. Det krever intrinsics, field of view, distorsjon, posisjon og orientering. OpenCVs solvePnP estimerer pose når man har 3D-punkter og tilsvarende 2D-bildepunkter, men kvaliteten avhenger sterkt av gode korrespondanser.

5. Webbasert 3D-grafikk og glTF
Output må være lett å vise i browser. glTF 2.0 er riktig format her, spesielt fordi det støtter PBR-materialer med metallic-roughness-modellen. Three.js har etablert støtte for glTF/GLB via GLTFLoader, og glTF-Transform er godt egnet til å lese, endre, skrive og optimalisere glTF/GLB programmatisk.

6. Produkt- og evalueringsdesign
Den virkelige suksessen er ikke “hvor teknisk imponerende pipeline er”, men om en administrator raskere kjenner igjen rommet. Derfor må dere evaluere med både automatiske metrics og menneskelig A/B-testing.

2. De viktigste tekniske utfordringene
2.1 Ett bilde er fundamentalt utilstrekkelig for full 3D

Fra ett kamera­bilde ser dere bare én side av rommet. Dere får ikke fasit for baksiden av stoler, skjulte vegger, undersiden av bord, områder bak kameraet eller objekter som er occluded. Monocular depth kan hjelpe, men gir ikke sikker metrisk 3D uten ekstra informasjon. Depth Anything V2 er en sterk kandidat for robust monocular depth, men den løser ikke alene skala, occlusion eller eksakt kameraregistrering.

Konsekvens: bruk bildet som appearance-evidence, ikke som eneste geometri-kilde.

2.2 Kameraalignment er sannsynligvis den største risikofaktoren

Approach B avhenger av at dere vet nøyaktig hvor kameraet er i GLB-rommet. Små feil i pose/FOV gir raskt projeksjonsfeil, stretching og feil tekstur på feil flater.

Mitigering: start med manuell eller semi-automatisk alignment i UI. La brukeren justere kamera, FOV og noen få hjørnepunkter. For demo og MVP er dette mye mer robust enn å late som full automatikk er løst.

2.3 Mapping mellom bildesegmenter og GLB-assets

Selv om bildet viser “stol”, må dere vite hvilke noder/material slots i GLB som er stoler. Dette kan være lett hvis GLB har gode navn som chair_01, table_top, floor, wall; vanskelig hvis alt heter Mesh_123.

Mitigering: bygg en egen scene semantic mapper som kombinerer:

node-/materialnavn
bounding box og plassering
geometri-egenskaper
manuell override
eventuelt LLM på scene hierarchy
overlap mellom render-masker og bildesegmenter når kameraalignment finnes
2.4 UV-er og material slots kan være dårlige

Mange generiske GLB-rom kan ha enkle materialer uten gode UV-koordinater for realistiske teksturer. Da kan PBR-teksturer se feilskalert eller strukket ut.

Mitigering: bruk enkle baseColor-endringer først, deretter biblioteksteksturer på flater med gode UV-er, og til slutt bake/projeksjon kun for utvalgte flater.

2.5 Generativ 3D er fristende, men farlig som MVP-kjerne

Image-to-3D-modeller har blitt langt bedre. TripoSR rapporterer rask single-image mesh-generering, InstantMesh beskriver mesh-generering fra ett bilde på rundt sekunder, og nyere systemer som TRELLIS og Hunyuan3D 2.0 går mot høyere kvalitet og teksturerte 3D-assets.

Men i deres case er objektene ofte delvis skjult, langt unna, lavoppløste og sett fra uheldige vinkler. Generert stolgeometri kan bli pen i isolasjon, men feil skalert, feil orientert, for tung og visuelt inkonsistent i rommet.

Mitigering: bruk image-to-3D som eksperimentell add-on, ikke som første leveranse.

3. Sammenligning av approach A, B og C
Approach	Hva den er best til	Styrke	Svakhet	MVP-egnethet	Min vurdering
A: Segmentering + tekstur/material	Gjenkjennbare farger/materialer	Robust, kontrollerbar, billigere, browser-vennlig	Krever god asset mapping; kan bli litt “generisk”	Høy	Beste startpunkt
B: Kamera-projeksjon / pixel-to-3D	Realisme fra kameravinkel	Bevarer ekte farger/detaljer	Krever alignment; dårlig fra andre vinkler; occlusion/stretching	Middels/lav	Bruk selektivt
C: Segmentering + 3D-objektgenerering	Manglende/signatur-objekter	Kan gi imponerende demo for enkeltobjekter	Skala, posisjon, occlusion, mesh-kvalitet, latency	Lav	Vent til etter MVP
Approach A: min vurdering

Dette er den mest produktrealistiske retningen. Dere kan gi stor verdi med relativt enkle grep: riktig gulvfarge, veggfarge, bordmateriale, stolmateriale, skjermposisjon, vinduer, dør, tavle og gardiner. For en administrator er dette ofte nok til å kjenne igjen rommet.

Nøkkelen er å ikke bare generere tilfeldige teksturer. Bygg heller en material inference pipeline som lager strukturert output:

{
  "floor": {"material": "gray carpet", "color": "#6b6b6b", "confidence": 0.86},
  "table": {"material": "light oak wood", "color": "#b98f5a", "confidence": 0.74},
  "chairs": {"material": "black fabric", "color": "#1d1d1d", "confidence": 0.81},
  "walls": {"material": "painted white wall", "color": "#eeeeea", "confidence": 0.91}
}

Deretter mapper dere dette til GLB-materialer.

Approach B: min vurdering

Projeksjon er kraftig, men bør være kirurgisk. Ikke projiser hele bildet blindt på hele rommet. Bruk det på:

store, nesten plane flater
vegger sett rett på
bordplate hvis kamera­vinkel er god
dør/vindu/tavle som decal
kameranær preview-render for demo

Unngå projeksjon på:

stoler
komplekse mesh
glossy skjermer med refleksjoner
mennesker/personer
områder med sterk occlusion
flater sett i veldig skrå vinkel
Approach C: min vurdering

Object reconstruction er spennende, men deres første mål er ikke å lage perfekte møbler. For romgjenkjennelse får dere mer effekt per time ved å oppdatere materialer og viktige visuelle ankre.

Bruk C først til retrieval/replacement, ikke generering: finn en stoltype i et godkjent asset-bibliotek, skaler den til eksisterende stol-bounding-box, og recolor/material-match. Generativ image-to-3D kan være en “wow demo” for ett objekt, men ikke pipeline-kjernen.

4. Anbefalt hybridstrategi
4.1 Prinsipp

GLB er geometri-kilden. Kamera­bildet er appearance-kilden. Metadata er alignment- og confidence-kilden.

Dette gir en robust hybrid:

Bruk bildeanalyse til å forstå rommets visuelle identitet.
Bruk eksisterende GLB til struktur, skala og objektplassering.
Oppdater materialer og farger først.
Bruk projeksjon bare der alignment og geometri er trygge.
Bruk object generation bare der det gir tydelig gjenkjenningsverdi og lav risiko.
Rapporter alltid hva som ble endret og med hvilken confidence.
4.2 Strategi per asset-type
Asset-type	Anbefalt strategi	Kommentar
Vegger	BaseColor + PBR “painted wall”; projeksjon kun for synlig vegg/decal	Viktig for romidentitet, lav risiko
Gulv	Bibliotekstekstur: teppe, tre, betong, vinyl	Stor visuell effekt
Bordplate	Bibliotekstekstur eller farget PBR-materiale	Ofte høyt synlig
Stoler	Recolor/material update, ikke 3D-generering først	Mange like objekter, occlusion-problemer
Skjerm	Mørkt glassmateriale + riktig størrelse/plassering	Ikke projiser sensitivt skjerminnhold
Tavle	Hvit flate/decal; eventuelt blur/neutraliser tekst	Kan være sensitivt
Dører/vinduer	Enkel decal/geometri/material	Gode gjenkjenningsankre
Gardiner	Material + farge; geometry replacement senere	Nyttig hvis synlig
Planter/kunst/spesielle objekter	Add-on etter MVP	Bra for wow-effekt, men krevende
Personer	Detekter og fjern/blur; ikke bruk i tekstur	Personvernkritisk
4.3 Confidence-gating

Dere bør ha en regelmotor som bestemmer hvor aggressivt systemet får endre modellen.

Eksempel:

change_score =
  0.30 * semantic_confidence +
  0.25 * asset_mapping_confidence +
  0.20 * camera_alignment_confidence +
  0.15 * visibility_score +
  0.10 * material_confidence
  - risk_penalty

Deretter:

score < 0.45       behold original
0.45–0.65          endre kun baseColor/material-parametere
0.65–0.80          bruk bibliotekstekstur
0.80–0.90          tillat lokal projeksjon/decal på plan flate
> 0.90             tillat mer aggressiv replacement, men logg tydelig

Dette gjør løsningen mer enterprise-vennlig: den kan si “jeg er usikker, derfor gjorde jeg lite”.

5. MVP dere bør bygge først
MVP-navn

Room Material Identity Enhancer

Målet er å vise at en generisk GLB kan bli mer gjenkjennbar ved å oppdatere materialer og noen få visuelle ankre basert på ett rombilde.

MVP-scope

Ikke start med full projeksjon, NeRF, Gaussian Splatting eller 3D-generering. Start med:

Upload GLB.
Upload rombilde.
Parse GLB scene graph.
Klassifiser GLB-noder/materialer til semantiske kategorier: wall, floor, table, chair, screen, door, window.
Analyser bildet:
segmenter relevante objekter/flater
finn dominerende farger
foreslå materialbeskrivelser
Match bildeobservasjoner til GLB-materialer.
Oppdater PBR-materialer.
Eksporter ny GLB.
Vis før/etter i browser.
Generer rapport.
MVP-output
enhanced.glb
report.json
før/etter-render
liste over endrede assets
confidence per endring
advarsler: “lav confidence på stolmateriale”, “ingen kameraalignment”, “person detektert, bilde ikke brukt til projeksjon”
Hvorfor dette er riktig MVP

Det demonstrerer verdien tydelig uten å være avhengig av den vanskeligste delen: presis kameraregistrering. Det gir også en arkitektur dere kan utvide med projeksjon og object replacement senere.

MVP-algoritme
Input:
  room.glb
  camera_image.jpg
  options.json

Step 1: Validate input
  - sjekk filtype, størrelse, glTF-validitet
  - lag thumbnail av bilde
  - lag baseline-render av GLB

Step 2: Inspect GLB
  - hent nodes, meshes, materials
  - beregn bounding boxes
  - finn eksisterende material slots
  - klassifiser assets via navn/geometri

Step 3: Analyze image
  - person/privacy detection
  - detect/segment: floor, wall, table, chairs, screen, window, whiteboard, door
  - beregn dominant color per segment
  - lag material-caption per segment

Step 4: Match
  - image segment class -> GLB semantic asset class
  - confidence fra segmentering + GLB mapping

Step 5: Material decision
  - velg PBR material template
  - hent/bruk cachet texture
  - tint texture mot observert farge
  - fallback til baseColorFactor ved lav confidence

Step 6: Modify GLB
  - oppdater materialer
  - legg til metadata extension eller extras
  - ikke endre geometri i MVP

Step 7: Optimize/export
  - resize teksturer
  - fjern ubrukte assets
  - eksporter GLB

Step 8: Report
  - endringer
  - confidence
  - svakheter
  - preview paths
Anbefalt fordeling på tre personer

Person 1: Frontend/demo
Upload, 3D-preview, før/etter, rapportvisning, manuelle toggles.

Person 2: Backend + GLB pipeline
Job API, storage, glTF parsing, material replacement, export/optimization.

Person 3: CV/material inference + eval
Segmentering, farge/materialklassifisering, confidence scoring, testprotokoll.

6. Ambisiøs versjon etter MVP

Når MVP fungerer, kan dere utvide i fem retninger.

6.1 Semi-automatisk kameraalignment

Legg til en UI der brukeren kan justere kamera­pose/FOV slik at en wireframe-render av GLB overlapper bildet. Deretter kan dere bruke dette til tryggere projeksjon.

Teknisk:

vis bilde som bakgrunn
render GLB wireframe over bildet
juster FOV, yaw, pitch, roll, x/y/z
la bruker markere 2D-punkter som korresponderer med 3D-romhjørner
bruk solvePnP som refinement når korrespondanser finnes
6.2 Selektiv projeksjon

Når alignment-confidence er høy:

projiser bilde på veggflater
legg whiteboard/window/door som decals
bake projeksjon til texture atlas
mask bort personer/skjermer/sensitive områder
begrens projeksjon til synlige, plane flater
6.3 Asset retrieval før asset generation

Bygg et lite godkjent møbelbibliotek:

standard Cisco meeting chair variants
table shapes
screens
whiteboards
plants
curtains

Match mot bildet og eksisterende GLB-bounding-box. Dette er mer robust enn å generere geometri.

6.4 Image-to-3D kun for utvalgte objekter

Bruk image-to-3D kun når:

objektet er stort og viktig
objektet er lite occluded
objektet ikke finnes i GLB
bruker kan godkjenne resultatet
mesh kan optimaliseres kraftig

TripoSR, InstantMesh, TRELLIS og Hunyuan3D er relevante å eksperimentere med, men dere må kontrollere lisens, inference-kostnad, mesh-størrelse og output-kvalitet før enterprise-bruk.

6.5 Multi-image/video

Hvis dere etter hvert får flere bilder eller korte video-sveip fra rommet, endrer problemet seg dramatisk. Da blir SfM/MVS, COLMAP, RGB-D-lignende pipelines og mer robust texture mapping mer realistisk. COLMAP er en etablert SfM/MVS-pipeline for rekonstruksjon fra bildekollasjoner, mens Open3D er relevant for point clouds, meshes, RGB-D og registrering.

7. Foreslått systemarkitektur
                        ┌──────────────────────────┐
                        │        Frontend           │
                        │ React / R3F / Three.js    │
                        │ Upload, preview, compare  │
                        └─────────────┬────────────┘
                                      │
                                      ▼
                        ┌──────────────────────────┐
                        │          API              │
                        │ FastAPI / OpenAPI         │
                        │ Auth-ready, job endpoints │
                        └─────────────┬────────────┘
                                      │
                    ┌─────────────────┼─────────────────┐
                    ▼                 ▼                 ▼
          ┌────────────────┐ ┌────────────────┐ ┌────────────────┐
          │ Object Storage │ │ Metadata DB     │ │ Queue / Redis   │
          │ GLB, images,   │ │ jobs, reports,  │ │ RQ/Celery jobs  │
          │ outputs        │ │ cache metadata  │ │                │
          └────────────────┘ └────────────────┘ └───────┬────────┘
                                                         │
                                                         ▼
                                      ┌──────────────────────────┐
                                      │ Processing Workers        │
                                      │ CPU + GPU workers         │
                                      └─────────────┬────────────┘
                                                    │
       ┌────────────────────────────────────────────┼────────────────────────────────────────────┐
       ▼                                            ▼                                            ▼
┌───────────────┐                         ┌──────────────────┐                         ┌─────────────────┐
│ GLB Inspector │                         │ Image Analysis    │                         │ Material Engine │
│ scene graph,  │                         │ segmentation,     │                         │ cache, PBR,     │
│ materials,    │                         │ detection, depth, │                         │ texture select  │
│ UVs, bounds   │                         │ material labels   │                         │                 │
└───────┬───────┘                         └────────┬─────────┘                         └────────┬────────┘
        │                                          │                                            │
        └──────────────────────────────┬───────────┴──────────────────────────────┬─────────────┘
                                       ▼                                          ▼
                           ┌──────────────────────┐                   ┌─────────────────────┐
                           │ Decision Engine       │                   │ GLB Writer/Optimizer│
                           │ confidence + strategy │                   │ glTF-Transform /    │
                           │ per asset             │                   │ Blender as needed   │
                           └───────────┬──────────┘                   └──────────┬──────────┘
                                       │                                         │
                                       ▼                                         ▼
                           ┌──────────────────────┐                   ┌─────────────────────┐
                           │ Evaluation/Report     │                   │ enhanced.glb        │
                           │ previews, metrics,    │                   │ report.json         │
                           │ warnings              │                   │ thumbnails          │
                           └──────────────────────┘                   └─────────────────────┘
Viktig arkitekturprinsipp

Ikke hardkod én pipeline. Bygg en strategy-based pipeline:

class EnhancementStrategy:
    name: str
    required_inputs: list[str]

    def estimate_confidence(self, context) -> float:
        ...

    def apply(self, context) -> EnhancementResult:
        ...

Strategier:

KeepOriginalStrategy
BaseColorMaterialStrategy
LibraryTextureStrategy
ProjectedTextureStrategy
DecalStrategy
ObjectRetrievalStrategy
GeneratedObjectStrategy

Da kan dere sammenligne approachene uten å omskrive systemet.

8. Foreslått teknologistack
Frontend

Anbefaling: React + TypeScript + React Three Fiber + Three.js.

Three.js er et etablert WebGL-bibliotek med GLTFLoader for glTF/GLB, og React Three Fiber gjør det enklere å bygge 3D-scener som React-komponenter.

Bruk:

Vite + React + TypeScript
React Three Fiber
Drei for kamera/orbit/helpers
Three.js GLTFLoader
side-by-side viewer med synkroniserte kameraer
opacity slider for bilde/render-overlay
asset tree med confidence og toggles

Alternativ: model-viewer hvis dere vil ha ekstremt enkel preview, men R3F gir bedre kontroll for demo, overlays, picking og sammenligning.

Backend/API

Anbefaling: FastAPI.

FastAPI passer godt fordi dere får type hints, Pydantic schemas, async endpoints og automatisk OpenAPI-dokumentasjon.

Bruk:

FastAPI
Pydantic schemas
Uvicorn
PostgreSQL for job metadata
Redis for queue/cache
RQ for enkel MVP eller Celery hvis dere trenger mer avansert distribusjon/scheduling. RQ er enkelt og Redis-basert; Celery er mer omfattende og laget for distribuerte task queues.
3D processing

Anbefaling: glTF-Transform først, Blender Python bare ved behov.

glTF-Transform er svært godt egnet for programmatisk GLB-redigering, materialendringer, dedup/prune og texture compression.

Bruk:

@gltf-transform/core
@gltf-transform/functions
@gltf-transform/extensions
Node.js worker eller CLI-kall fra Python-worker
Blender headless kun for baking, UV-generering eller komplekse mesh-operasjoner
Open3D/trimesh for bounding boxes, geometry analysis og point cloud-eksperimenter
ML/CV

MVP-stack:

Python
PyTorch
OpenCV
SAM 2 for segmentering
Grounding DINO for open-vocabulary detection
CLIP eller vision model for materialklassifisering
Depth Anything V2 som optional signal, ikke som fasit

SAM 2, Grounding DINO og Depth Anything V2 har offentlige repos/modeller og er relevante for henholdsvis segmentering, open-set object detection og monocular depth.

Texture/material assets

Start med godkjente CC0-biblioteker før generativ teksturproduksjon. ambientCG og Poly Haven tilbyr PBR/HDRI/3D-assets under CC0, som gjør dem enklere å bruke i prototype og potensielt produkt enn uklare asset-kilder.

Vær forsiktig med Sketchfab/Fab-assets: de kan være nyttige, men lisensene varierer, og standardlisenser har restriksjoner rundt redistribusjon/stand-alone access.

Storage

Bruk S3-kompatibel object storage eller Cisco-intern filstorage. MinIO kan være nyttig lokalt, men merk at MinIO server er AGPL-lisensiert, så sjekk Cisco-policy før dere legger det i en enterprise-arkitektur.

9. Forslag til UI
9.1 Hovedflyt
Step 1: Upload
  - GLB/glTF
  - camera image
  - optional metadata JSON

Step 2: Inspect
  - vis GLB
  - vis scene tree
  - auto-label assets: wall/floor/table/chair/screen
  - la bruker korrigere mapping

Step 3: Choose pipeline
  - Conservative: material/color only
  - Balanced: material + safe decals/projection
  - Experimental: object replacement/generation

Step 4: Process
  - job progress
  - pipeline stages
  - warnings

Step 5: Compare
  - original GLB
  - enhanced GLB
  - camera image
  - side-by-side
  - overlay render over image
  - synced orbit controls

Step 6: Review changes
  - table of changed materials/assets
  - confidence score
  - before/after swatch
  - enable/disable per change

Step 7: Export
  - download enhanced.glb
  - download report.json
  - download previews
9.2 Viktigste UI-komponenter

A. Side-by-side viewer
Venstre: original. Høyre: enhanced. Synkroniser kamera. Dette er den sterkeste demo-effekten.

B. Photo alignment panel
Vis kamera­bildet bak en transparent render. Slider for opacity. Juster FOV/yaw/pitch/roll. Dette gjør projeksjon og evaluering mye mer troverdig.

C. Asset decision panel

Eksempel:

Asset	Detektert i bilde	Endring	Confidence	Handling
Floor_001	gray carpet	apply gray carpet PBR	0.88	keep/disable
TableTop	light wood	apply oak material	0.76	keep/disable
Chair_Set	black fabric	recolor dark fabric	0.82	keep/disable
Wall_Back	white wall	base color update	0.91	keep/disable

D. Report/warnings

Vis tydelig:

“Projection skipped: camera alignment confidence too low.”
“Screen region ignored: possible sensitive content.”
“Person detected: image not used for texture projection.”
“Chair material changed, geometry unchanged.”

Dette gir enterprise-tillit.

10. Forslag til API
10.1 Opprett jobb
POST /v1/room-enhancement-jobs
Content-Type: multipart/form-data

Fields:

model_file: room.glb
image_file: camera.jpg
options: JSON string

Eksempel options:

{
  "pipeline": "hybrid",
  "mode": "balanced",
  "quality": "medium",
  "use_cache": true,
  "enabled_strategies": [
    "base_color",
    "library_texture",
    "safe_decal_projection"
  ],
  "privacy": {
    "reject_if_person_detected": false,
    "blur_people": true,
    "delete_input_image_after_hours": 24,
    "allow_external_model_calls": false
  },
  "camera": {
    "intrinsics_known": false,
    "fov_degrees": null,
    "pose": null
  },
  "manual_asset_mapping": {
    "Floor_001": "floor",
    "Wall_*": "wall",
    "Chair_*": "chair",
    "TableTop": "table"
  }
}

Response:

{
  "job_id": "job_01J...",
  "status": "queued",
  "links": {
    "status": "/v1/room-enhancement-jobs/job_01J...",
    "report": "/v1/room-enhancement-jobs/job_01J.../report",
    "output": "/v1/room-enhancement-jobs/job_01J.../outputs/enhanced.glb"
  }
}
10.2 Hent status
GET /v1/room-enhancement-jobs/{job_id}

Response:

{
  "job_id": "job_01J...",
  "status": "running",
  "progress": 0.62,
  "stage": "applying_materials",
  "warnings": [
    "camera_alignment_not_available",
    "projection_disabled"
  ],
  "created_at": "2026-06-29T08:04:00Z",
  "updated_at": "2026-06-29T08:05:10Z"
}
10.3 Hent rapport
GET /v1/room-enhancement-jobs/{job_id}/report

Response:

{
  "summary": {
    "changed_assets": 12,
    "unchanged_assets": 38,
    "mode": "balanced",
    "output_file_size_mb": 18.4
  },
  "changes": [
    {
      "node_name": "Floor_001",
      "semantic_class": "floor",
      "strategy": "library_texture",
      "old_material": "GenericGray",
      "new_material": "GrayCarpet_01",
      "confidence": 0.88,
      "evidence": {
        "image_segment": "floor",
        "observed_color": "#6c6c6a",
        "material_label": "gray carpet"
      }
    }
  ],
  "warnings": [
    {
      "code": "LOW_CAMERA_ALIGNMENT",
      "message": "Projection was skipped because camera pose was not reliable."
    }
  ],
  "metrics": {
    "render_similarity_clip": 0.71,
    "dominant_color_match": 0.84,
    "browser_fps_estimate": 60,
    "triangles": 84231,
    "texture_memory_mb": 42
  }
}
10.4 Hent outputs
GET /v1/room-enhancement-jobs/{job_id}/outputs/enhanced.glb
GET /v1/room-enhancement-jobs/{job_id}/outputs/original_preview.png
GET /v1/room-enhancement-jobs/{job_id}/outputs/enhanced_preview.png
10.5 Manuell feedback
POST /v1/room-enhancement-jobs/{job_id}/feedback

Eksempel:

{
  "accepted_changes": ["change_001", "change_002"],
  "rejected_changes": ["change_007"],
  "manual_corrections": [
    {
      "node_name": "Mesh_42",
      "semantic_class": "table",
      "material": "dark_wood"
    }
  ]
}

Dette blir gull verdt hvis dere senere vil forbedre mapping og confidence scoring.

11. Evalueringsmetoder

Dere trenger tre typer evaluering: teknisk, visuell og produktorientert.

11.1 Teknisk evaluering

Mål per jobb:

total latency
tid per pipeline-stage
GPU-minne
output GLB-størrelse
antall teksturer
texture memory estimate
triangle count
draw calls
browser FPS/load time
glTF-validitet
feilrate
cache hit-rate

Bruk dette som regression suite: hver gang dere endrer pipeline, kjør 3–5 faste rom og sammenlign metrics.

11.2 Automatisk visuell evaluering

Render original og enhanced fra samme kamera­vinkel som rombildet. Sammenlign mot kamera­bildet.

Bruk:

dominant color match per semantisk segment
material label agreement
CLIP image similarity
SSIM for grov strukturell sammenligning
LPIPS for perceptual similarity
segment-overlap hvis dere har kameraalignment

SSIM er en klassisk struktur-likhetsmetric for bilder, mens LPIPS er en lært perceptual similarity metric som ofte samsvarer bedre med menneskelig persepsjon enn rene pixel-metrics.

Viktig: ikke stol blindt på SSIM/LPIPS. Et enhanced-rom kan være mer gjenkjennbart selv om pixel-match ikke er perfekt, spesielt ved lysforskjeller og kameravinkel.

11.3 Produktorientert evaluering

Dette er den viktigste testen:

Room recognition task

Velg 10–20 rom.
For hvert rom: ha kamera­bilde, original render og enhanced render.
Vis deltakere et kamera­bilde og 3–5 mulige 3D-renders.
Be dem velge riktig rom.
Randomiser original/enhanced.
Mål:
Top-1 accuracy
tid til riktig valg
confidence fra bruker
subjektiv gjenkjennbarhet 1–5
“ville dette hjulpet deg i Workspace Advisor?” 1–5

Dette treffer produktmålet direkte.

11.4 Enkel evalueringsprotokoll for internship

Kjør dette:

Dataset:
  8–12 møterom
  1 bilde per rom
  1 GLB per rom
  manuelt annoterte material labels for floor/wall/table/chair/screen

Conditions:
  A: original GLB
  B: material-enhanced GLB
  C: hybrid with projection, hvis tilgjengelig

Participants:
  10–20 personer internt

Tasks:
  1. Match photo -> correct render among 4 candidates
  2. Rate recognizability
  3. Rate visual artifacts
  4. Choose preferred render

Metrics:
  - accuracy
  - median time
  - preference rate
  - artifact score
  - file size
  - processing time
  - browser FPS

Suksesskriterium for MVP kan være:

Enhanced render preferred in >70% of cases
Recognition time reduced by >25%
No broken GLB outputs
Output < 25–50 MB for demo rooms
Interactive browser FPS on normal laptop
No raw images retained after configured TTL

Tallene er forslag, men de gir dere konkrete mål.

12. Relevante artikler, modeller, biblioteker og konsepter
12.1 3D/web/glTF
glTF 2.0 specification: lær PBR metallic-roughness, materials, textures, nodes, meshes, cameras og extensions.
glTF-Transform: programmatisk lesing/endring/skriving/optimalisering av glTF/GLB.
Three.js GLTFLoader: browser-rendering av GLB.
React Three Fiber: React-basert Three.js-renderer for UI.
Blender Python API: for headless baking, UV-fiksing og avansert mesh-behandling.

Begreper å kunne: PBR, UV mapping, texture atlas, normal maps, roughness, occlusion maps, KTX2/Basis, Draco, Meshopt, draw calls, texture memory.

12.2 Segmentering, detection og materialforståelse
SAM 2: promptbar segmentering for bilder/video.
Grounding DINO: open-set object detection med tekstlige kategorier.
CLIP: zero-shot image/text matching og material-/kategori-kandidater.
Depth Anything V2: monocular depth som støtte for layout/occlusion, ikke som metrisk fasit.

Begreper å kunne: semantic segmentation, instance segmentation, open-vocabulary detection, mask confidence, dominant color extraction, CIE Lab color space, material classification, image embeddings.

12.3 Kamera, pose og rekonstruksjon
OpenCV camera calibration / solvePnP: relevant for 2D–3D alignment.
COLMAP: relevant hvis dere får flere bilder/video.
Open3D: point clouds, meshes, registration, RGB-D-lignende workflows.

Begreper å kunne: intrinsics, extrinsics, focal length, distortion, PnP, RANSAC, reprojection error, camera frustum, ray casting.

12.4 Image-to-3D / generativ 3D
TripoSR: rask single-image 3D reconstruction.
InstantMesh: single-image mesh generation med multiview/sparse-view ideer.
TRELLIS: nyere 3D asset generation med strukturerte 3D-latents og output til blant annet meshes.
Hunyuan3D 2.0: større 3D asset generation-system med separat shape- og texture-komponent.
NeRF / 3D Gaussian Splatting: relevante konsepter for novel view synthesis, men ikke naturlig førstevalg når output skal være en lett GLB til eksisterende web-viewer. NeRF bruker flere views med kjente poses for fotorealistiske views, og 3D Gaussian Splatting ble introdusert for real-time radiance field rendering.
12.5 Texture/material libraries
ambientCG: CC0 PBR-materialer/HDRI/modeller.
Poly Haven: CC0 textures, HDRIs og 3D-modeller.
Sketchfab/Fab: nyttig, men lisens og redistribusjon må sjekkes nøye.
12.6 API, backend og sikkerhet
FastAPI for typed Python API og OpenAPI-docs.
RQ eller Celery for job queue.
OWASP API Security Top 10: særlig object-level authorization når dere får job IDs og output URLs.
GDPR-prinsipper: data minimisation, storage limitation, integrity/confidentiality er direkte relevante for rombilder som kan inneholde personer eller sensitiv informasjon.
13. Anbefalt prosjektstruktur
workspace-room-enhancer/
  README.md
  docker-compose.yml
  .env.example

  apps/
    frontend/
      src/
        components/
          Viewer/
          Upload/
          Comparison/
          AssetReview/
          CameraAlignment/
        api/
        types/
      package.json

    api/
      app/
        main.py
        routes/
          jobs.py
          outputs.py
          materials.py
        schemas/
          job.py
          report.py
          options.py
        services/
          storage.py
          queue.py
          auth_stub.py
        config.py
      pyproject.toml

  workers/
    pipeline/
      runner.py
      context.py
      stages/
        validate_inputs.py
        inspect_gltf.py
        analyze_image.py
        match_assets.py
        decide_changes.py
        apply_materials.py
        optimize_export.py
        evaluate.py
      strategies/
        base_color.py
        library_texture.py
        projection.py
        decal.py
        object_retrieval.py
      models/
        segmentation.py
        detection.py
        depth.py
        material_classifier.py
      pyproject.toml

  packages/
    gltf_tools/
      src/
        inspect.ts
        apply_materials.ts
        optimize.ts
      package.json

    shared-schemas/
      schemas/
        enhancement_options.schema.json
        report.schema.json

  assets/
    material_library/
      manifest.json
      carpets/
      woods/
      walls/
      fabrics/

  examples/
    room_001/
      input.glb
      camera.jpg
      options.json
      expected_report.json

  tests/
    unit/
    integration/
    golden_rooms/

  docs/
    architecture.md
    api.md
    evaluation.md
    privacy.md
14. Sikkerhet, personvern og enterprise-hensyn

Dere bør bygge dette inn fra dag én.

14.1 Privacy-by-default
Ikke lagre raw camera image lenger enn nødvendig.
Ha TTL på input-bilder.
Lagre heller derived metadata: material labels, farger, confidence, ikke nødvendigvis bildet.
Ikke logg bildeinnhold, filnavn med persondata eller room-sensitive detaljer.
Detekter personer og sensitive områder før tekstur/projeksjon.
Ikke bruk ekte kamera­bilde som delt cache-texture på tvers av rom.
Marker projected textures som room-private.
14.2 Eksterne API-er

Ikke send rombilder til eksterne tjenester uten eksplisitt godkjenning. Bruk Cisco LLM proxy eller interne modeller. For teksturbiblioteker er CC0 enklere, men dere må fortsatt dokumentere kilde og lisens.

14.3 API security

Når dere får endpoints som /jobs/{job_id}/outputs/enhanced.glb, må dere senere sikre:

auth
authorization per job/tenant
signed URLs eller access tokens
object-level authorization
rate limiting
virus/malware scanning av upload
filstørrelse og MIME-validering

OWASP peker spesielt på object-level authorization som en sentral API-risiko.

15. Konkrete neste steg
Steg 1: Lag en “golden sample” manuelt

Velg ett rom. Lag manuelt en enhanced GLB ved å oppdatere:

gulv
vegger
bord
stoler
skjerm
dør/vindu/tavle hvis relevant

Dette definerer hva “bra” betyr.

Steg 2: Bygg GLB inspector

Output:

{
  "nodes": [...],
  "materials": [...],
  "textures": [...],
  "bounding_boxes": [...],
  "semantic_guesses": [...]
}

Dette er fundamentet.

Steg 3: Bygg material replacement uten ML

Ta en mapping-fil:

{
  "floor": "gray_carpet",
  "table": "light_oak",
  "chairs": "black_fabric",
  "walls": "white_paint"
}

Og generer ny GLB. Dette beviser at 3D-pipelinen fungerer.

Steg 4: Legg til bildeanalyse

Start med:

dominant colors
Grounding DINO/SAM 2 eller enklere manuelle masks
material caption JSON

Ikke vent på perfekt modellvalg.

Steg 5: Legg til confidence og rapport

Dette gjør demoen mye mer profesjonell.

Steg 6: Bygg frontend side-by-side

Dette er det som gjør at stakeholderne forstår verdien.

Steg 7: Legg til semi-manuell camera alignment

Når MVP-en fungerer, bygg overlay-verktøyet. Deretter kan dere demonstrere selektiv projeksjon.


1. Vi har tilgang på intrinsicsene. 2. Kameraet er nesten alltid på samme type vegg og montert relativt høyt, men ikke alltid på samme sted. 3. GLB-modellene er til nå manuelt laget, men det jobbes med å generere dem fra advisor data.  4.Det er en blanding — ikke rene generiske navn, men heller ikke konsekvent semantisk. Tall fra tangram_new.gltf:

Noder: 197 totalt — 136 navngitte (~69 %), 61 generiske (~31 %)
- Semantiske/meningsfulle: screen, backwall, leftwall, rightwall, videowall, floor, carpet1, plant, glass, door, led, table-leg-cylinder, schedulerlight
- Generiske: Mesh_0007, Mesh_0007_1/2, Object_2…Object_6, Cylinder001/002, 3MFMeshParent_3

Materialer: 118 totalt — 82 "navngitte", men mange er svakt semantiske
- Ekte semantiske: Dark Glass, plastic_wit, onderstel (nederlandsk: understell), skp_front_default
- Reelt generiske: Material, Material.001, Material_0.008, Material1 (de utgjør mesteparten av de "navngitte" + de 36 tomme)
 5. Rommene er tomme for mennesker og tar aldri bilder når det er møter. 6. Vi får kun et bilde. 7. Målet er gjennkjennbarhet. 8. Target er helt 3d-orbit. 9. Av det jeg har fått med meg, så er det ikke så mange begrensninger annet at vi ikke har fått noen generative bilde modeller tilgjengelig gjennom llm proxyen. 10. Det vet jeg ikke. Men enn så lenge så er det mvp, så det er et problem for morgendagen. 11. Ingen krav her annet enn at det skal skal kunne kjøres med grei preformance på en vanlig laptop. 12. Det kan vi få hvis vi ønsker det. 13. Vi har igjen 6 uker. 

Thanks, this narrows the path: intrinsics and stable empty-room captures make alignment worth adding earlier, but full 3D orbit means direct photo projection stays selective.

The node/material statistics make semantic scene-graph normalization a core task: use names as weak hints, but rely on geometry and rendered ID masks for mapping.

Thought for 5m 13s
1. Oppdatert forståelse

Nå vet vi fire viktige ting som bør styre prosjektet:

Dere har intrinsics, så kamera-projeksjon og pose-estimering er faktisk realistisk å utforske.
Kameraet er ofte på samme type vegg og høyt montert, men ikke fast nok til at dere kan hardkode én pose.
GLB-ene har delvis semantikk, ikke perfekte navn, men nok signal til å bygge en praktisk semantic mapper.
Målet er full 3D-orbit og gjenkjennbarhet, ikke bare et pent render fra kameraets vinkel.

Det opprinnelige målet deres er å forbedre generiske 3D-rom slik at administratorer lettere skiller rom fra hverandre, med GLB/glTF + ett kamerabilde som input og en webvennlig 3D-output som resultat. Den delen er fortsatt riktig, men med svarene deres ville jeg justert strategien.

2. Viktigste anbefaling

Bygg en “orbit-safe material enhancement pipeline” først, og legg camera-assisted color sampling/projection oppå den.

Mer konkret:

GLB + camera intrinsics + one image
        ↓
semantic asset mapping av GLB
        ↓
semi-automatisk eller manuell camera alignment
        ↓
render object-ID / semantic-ID masks fra GLB inn i kamerabildet
        ↓
sample farge/materialsignaler fra bildet per 3D-asset
        ↓
oppdater PBR-materialer globalt på assets
        ↓
bruk projection/decal kun på trygge, plane flater
        ↓
export enhanced.glb + report + before/after UI

Dette er sterkere enn ren bilde-segmentering fordi dere kan bruke 3D-modellen selv til å lage masker. Dere trenger altså ikke først å segmentere bildet perfekt i “gulv, vegg, bord, stol”. Dere kan rendere GLB-en fra estimert kameravinkel med én unik farge per node/material/semantic class, og deretter lese ut hvilke bildepiksler som tilhører “floor”, “table”, “chair”, “screen” osv.

Det er en veldig god mellomting mellom Approach A og B:

Approach A gir orbit-safe materialer.
Approach B gir ekte farge-/appearance-evidence fra bildet.
Direkte bildeprojeksjon brukes bare selektivt.
Approach C bør fortsatt være lav prioritet i de neste 6 ukene.
3. Hvorfor dette er riktig gitt svarene deres
3.1 Intrinsics gjør pose/alignment verdt å bruke

Siden dere har intrinsics, har dere kamera­matrisen K, eventuell distortion, FOV/focal length og oppløsning. Da kan dere estimere camera extrinsics: posisjon og rotasjon i GLB-rommet.

OpenCVs solvePnP er relevant fordi den estimerer objektets/cameraens pose gitt 3D-punkter, tilsvarende 2D-bildepunkter, kamera­matrise og distortion coefficients.

Men: dere bør ikke anta at dette blir fullautomatisk på 6 uker. Bruk heller en enkel alignment-UI:

1. Last inn bilde.
2. Render GLB wireframe oppå bildet.
3. Bruk initial pose fra “kamera høyt på vegg, ser mot romsenter”.
4. La bruker justere x/y/z, yaw/pitch/roll og FOV hvis nødvendig.
5. Eventuelt klikk 4–8 korresponderende punkter:
   - romhjørner
   - skjermhjørner
   - bordhjørner
   - gulv/vegg-overganger
6. Kjør solvePnP eller bruk manuell pose direkte.

Denne UI-en blir også en veldig god demo fordi dere visuelt kan vise at 3D-modellen og bildet aligner.

3.2 Full 3D-orbit betyr at rå bildeprojeksjon ikke kan være hovedstrategien

Siden target er full 3D-orbit, må modellen se rimelig ut fra vinkler kameraet aldri har sett. Ett bilde ser bare deler av rommet. Direkte projeksjon av kamerabildet kan se imponerende ut fra kameravinkelen, men ofte dårlig fra siden, bakfra eller nærme flater.

Derfor bør output være:

Default output:
  orbit-safe enhanced.glb
  - globalt oppdaterte materialer
  - ryddige PBR-teksturer
  - ingen ekstrem view-dependent projection

Optional output/toggle:
  camera-view enhanced
  - noen decals/projection på backwall, whiteboard, vindu, dør, skjermramme

Dette gir dere både produktverdi og demo-verdi.

3.3 GLB-navnene deres er gode nok til en praktisk semantic mapper

Tallene for tangram_new.gltf er faktisk ganske lovende: 136 av 197 noder har navn, og dere har navn som screen, backwall, leftwall, rightwall, videowall, floor, carpet1, plant, glass, door, table-leg-cylinder, schedulerlight.

Det er ikke perfekt, men det er nok til å bygge en hybrid mapper:

semantic_score(node, class) =
  name_score
  + material_name_score
  + geometry_score
  + hierarchy_score
  + repetition_score
  + position_score
  + manual_override_score

Eksempel:

{
  "node": "Mesh_0007_1",
  "semantic_guess": "chair",
  "confidence": 0.62,
  "evidence": [
    "repeated similar mesh around table",
    "height between 0.4m and 1.2m",
    "dark fabric-like material",
    "near table object"
  ]
}

Denne mapperen blir viktigere enn ML-modellene. Hvis dere får asset-mappingen riktig, kan selv en enkel material-pipeline gi stor visuell forbedring.

4. Revidert hybridstrategi

Jeg ville definert fire nivåer av enhancement.

Nivå 0: Semantisk opprydding av GLB

Før dere gjør noe med bildet, bygg dette:

GLB → semantic scene graph

Output:

{
  "nodes": [
    {
      "name": "backwall",
      "semantic_class": "wall",
      "confidence": 0.97,
      "bbox": {...},
      "material": "Material.001"
    },
    {
      "name": "Mesh_0007_1",
      "semantic_class": "unknown",
      "confidence": 0.24,
      "bbox": {...},
      "material": "Material_0.008"
    }
  ],
  "materials": [
    {
      "name": "Dark Glass",
      "semantic_guess": "glass/screen",
      "confidence": 0.85
    }
  ]
}

Dette er fundamentet. Uten dette blir resten skjørt.

Nivå 1: Orbit-safe material update

Dette er hoved-MVP-en.

For hver semantic class:

Semantic class	Handling
floor / carpet	sett teppe-/gulvmateriale, baseColor fra bilde
wall	sett veggfarge globalt, evt. litt roughness
table_top	sett tre/laminat/farge basert på bilde
chair	sett stoff/plast/farge basert på bilde
screen / videowall	mørkt glassmateriale, litt emissive/roughness
door	behold/oppdater farge, evt. decal senere
glass	transparent/dark glass PBR
plant	grønn/brun material preset
led / schedulerlight	emissive material
table_leg / understell / onderstel	metall/plast mørk grå

glTF 2.0 bruker en PBR metallic-roughness materialmodell, så dere kan få mye effekt bare med riktig baseColorFactor, baseColorTexture, roughnessFactor, metallicFactor, emissiveFactor og eventuelle normal/roughness maps.

Nivå 2: Camera-assisted color/material sampling

Når dere har pose/alignment:

Render GLB fra kameravinkelen.
Render en egen ID-buffer:
node ID
material ID
semantic class ID
depth
normal
For hver synlig semantic class, sample tilsvarende piksler i ekte bilde.
Fjern usikre piksler:
mask edges
veldig mørke skygger
highlights
skjerminnhold
områder med stor reprojection mismatch
Bruk median eller robust cluster i Lab/RGB.
Oppdater materialet.

Dette er mer robust enn fri bilde-segmentering.

Eksempel:

{
  "semantic_class": "floor",
  "visible_pixels": 184203,
  "sampled_color_median": "#686865",
  "material_decision": "gray_carpet",
  "strategy": "base_color_plus_library_texture",
  "confidence": 0.86
}
Nivå 3: Selective projection/decal

Dette bør være en stretch goal, ikke kjernen.

Bruk bare på:

backwall
whiteboard
dør
vindusflater
store plane veggflater
eventuelt bordplate hvis kamera­vinkel er god

Ikke bruk på:

stoler
små objekter
sylindere
bordbein
planter
komplekse mesh
alt som skal se bra ut fra alle orbit-vinkler

Resultatet bør være decal eller projected_detail_texture, ikke “hele bildet klint på rommet”.

5. Konkret pipeline jeg ville bygget
5.1 Processing pipeline
Input:
  room.gltf / room.glb
  camera.jpg
  camera_intrinsics.json
  optional semantic_overrides.json

Stage 1: GLB inspection
  - parse scene graph
  - list nodes/materials/meshes
  - compute bounding boxes
  - detect repeated meshes
  - classify nodes into semantic classes

Stage 2: Initial camera pose
  - infer room bbox
  - assume camera on one wall, high position
  - look toward room center
  - use intrinsics to create matching Three.js/OpenCV camera

Stage 3: Alignment
  - manual UI adjustment first
  - optional solvePnP from clicked correspondences
  - save camera_extrinsics.json

Stage 4: Synthetic mask rendering
  - render node-ID mask
  - render semantic-ID mask
  - render depth
  - render normals
  - export masks as PNG/NPY

Stage 5: Image sampling
  - for each semantic class:
      - collect corresponding real-image pixels
      - erode mask edges
      - remove extreme brightness/shadow pixels
      - compute dominant/median color
      - estimate material label

Stage 6: Decision engine
  - decide: keep, recolor, apply library texture, apply decal
  - clone shared materials when needed
  - assign confidence

Stage 7: GLB writing
  - update PBR materials
  - attach textures
  - write enhanced.glb
  - optimize textures

Stage 8: Report/eval
  - render before/after previews
  - compute simple color match metrics
  - output report.json
5.2 Det viktigste trikset: render semantic masks fra GLB

Dette bør dere prioritere høyt.

Dere kan gjøre dette i Three.js eller Blender headless. For MVP ville jeg sannsynligvis gjort det i Three.js/Node eller frontend først, fordi dere uansett trenger viewer. Three.js har GLTFLoader for glTF/GLB, og er et naturlig valg for webbasert preview.

Render-pass idé:

// Pseudokode
for (const object of scene.traverse()) {
  object.material = new THREE.MeshBasicMaterial({
    color: encodeIdAsColor(object.userData.nodeId)
  });
}

renderer.render(scene, camera);
// Read pixels -> node_id_mask.png

Så lager dere:

node_id_mask.png
semantic_id_mask.png
depth.png
normal.png

Da vet dere hvilke deler av ekte bildet som sannsynligvis tilsvarer hvilke 3D-assets.

6. Hvordan håndtere blandede node-/materialnavn

Dere bør lage en semantic_mapper som kombinerer regler, ikke én stor ML-modell.

6.1 Name-based rules

Lag en synonymordbok:

{
  "wall": ["wall", "backwall", "leftwall", "rightwall", "wand", "vegg"],
  "floor": ["floor", "carpet", "carpet1", "vloer", "gulv"],
  "screen": ["screen", "videowall", "display", "monitor"],
  "glass": ["glass", "dark glass"],
  "door": ["door", "deur"],
  "table": ["table", "desk", "tabletop"],
  "table_leg": ["table-leg", "leg", "cylinder", "onderstel", "understell"],
  "plant": ["plant"],
  "light": ["led", "schedulerlight", "light"]
}

At dere har onderstel er faktisk nyttig: legg inn nederlandsk/norsk/engelsk i synonymene.

6.2 Geometry-based rules

Eksempler:

floor:
  - stor horisontal flate
  - laveste z/y i rommet
  - aspect ratio stor
  - normal peker opp

wall:
  - stor vertikal flate
  - nær rom-bbox-grense
  - tynn geometri

table_top:
  - horisontal flate
  - høyde ca. 0.65–0.85 m
  - sentralt i rommet
  - stor, men mindre enn floor

chair:
  - flere like/repetitive objekter
  - rundt table
  - høyde ca. 0.4–1.2 m
  - mørkt stoff/plast-materiale ofte

screen:
  - vertikal rektangulær flate
  - på vegg
  - mørkt/glass-materiale
  - aspect ratio ca. 16:9, men ikke hardkod for mye

table_leg:
  - sylinder eller smal vertikal geometri
  - under table_top
  - metall/plast
6.3 Material-based rules

Materialnavn som Dark Glass, plastic_wit, onderstel, skp_front_default er nyttige. Men pass på: mange materialer heter Material, Material.001, Material_0.008, så materialnavn alene må ha lav vekt.

6.4 Repetition/proximity rules

Dette blir nyttig for generiske noder:

Hvis 8–20 like små objekter står rundt bordet:
  sannsynligvis chairs

Hvis flere cylindre står under samme tabletop:
  table legs

Hvis små elementer sitter på/ved vegg ved døren:
  scheduler/light/control panel
6.5 Manual override må være en first-class feature

For 6 uker: ikke prøv å løse alt automatisk.

Lag en enkel semantic_overrides.json:

{
  "nodes": {
    "Mesh_0007": "chair",
    "Mesh_0007_1": "chair",
    "Cylinder001": "table_leg",
    "Object_2": "table_top"
  },
  "materials": {
    "Material_0.008": "black_fabric",
    "Material.001": "white_wall"
  }
}

Dette gir dere tre fordeler:

Dere får en fungerende demo raskt.
Dere kan forbedre heuristikkene gradvis.
Dere bygger datasett for senere automatisering.
7. Material decision engine

Dette bør være eksplisitt og rapporterbart.

7.1 Beslutning per asset
{
  "asset": "Floor",
  "semantic_class": "floor",
  "observed_color": "#6d6d6a",
  "material_candidate": "gray_carpet",
  "strategy": "library_texture_tinted",
  "confidence": 0.88,
  "action": "replace_material"
}
7.2 Confidence formula

Forslag:

confidence =
  0.25 * semantic_mapping_confidence
+ 0.25 * alignment_confidence
+ 0.20 * visible_pixel_confidence
+ 0.15 * color_consistency
+ 0.10 * material_name_confidence
+ 0.05 * geometry_confidence
- risk_penalty
7.3 Strategy thresholds
< 0.40:
  keep original

0.40–0.60:
  only adjust baseColorFactor slightly

0.60–0.75:
  apply semantic material preset

0.75–0.88:
  apply tinted library texture

> 0.88:
  allow decal/projection, only if planar and visible
7.4 Clone materials when necessary

Dette er en klassisk glTF-felle.

Hvis samme Material.001 brukes av både vegg, bord og noe annet, må dere clone materialet før dere endrer det. Ellers kan dere plutselig farge halve rommet feil.

glTF-Transform passer godt her fordi det er laget for programmatisk lesing, endring og skriving av glTF/GLB, inkludert materialer og teksturer. Material properties i glTF-Transform kan settes som faktorer og teksturer; teksturer bør gjenbrukes der det gir mening.

8. Hva dere bør bygge de neste 6 ukene
Uke 1: GLB inspector + semantic mapper

Mål: kunne laste tangram_new.gltf og produsere en nyttig rapport.

Deliverables:

inspect_gltf.py / inspect_gltf.ts
semantic_mapper.py
semantic_overrides.json
scene_report.json

Rapporten bør vise:

{
  "summary": {
    "nodes_total": 197,
    "materials_total": 118,
    "semantic_coverage": 0.69
  },
  "classes": {
    "wall": ["backwall", "leftwall", "rightwall"],
    "floor": ["floor", "carpet1"],
    "screen": ["screen", "videowall"],
    "unknown": ["Mesh_0007", "Object_2"]
  }
}

Suksesskriterium: dere kan manuelt/automatisk klassifisere minst disse klassene:

floor, wall, table, chair, screen, door, glass, plant, light, table_leg
Uke 2: Material replacement uten bilde

Mål: bevise at dere kan skrive ny GLB stabilt.

Bygg:

materials_manifest.json
apply_materials.ts eller apply_materials.py
enhanced.glb export

Materialmanifest:

{
  "gray_carpet": {
    "baseColorFactor": [0.42, 0.42, 0.40, 1.0],
    "roughnessFactor": 0.95,
    "metallicFactor": 0.0
  },
  "white_wall": {
    "baseColorFactor": [0.88, 0.87, 0.84, 1.0],
    "roughnessFactor": 0.85,
    "metallicFactor": 0.0
  },
  "dark_screen_glass": {
    "baseColorFactor": [0.02, 0.025, 0.03, 1.0],
    "roughnessFactor": 0.25,
    "metallicFactor": 0.0,
    "emissiveFactor": [0.01, 0.015, 0.02]
  }
}

Suksesskriterium: side-by-side original/enhanced viser tydelig forbedring selv uten bildeanalyse.

Uke 3: Camera alignment + mask rendering

Mål: få GLB-render til å ligge oppå kamerabildet.

Bygg frontend eller enkel lokal viewer:

image background
GLB wireframe overlay
pose sliders
save camera_extrinsics.json
render node-id mask
render semantic-id mask

Suksesskriterium: for ett rom kan dere visuelt alignere vegger/gulv/skjerm/bord godt nok til å sample farger.

Uke 4: Image sampling + automatic material update

Mål: hente farger fra bildet og bruke dem på GLB-materialene.

Bygg:

sample_image_by_semantic_mask.py
material_decision_engine.py
report.json

Eksempelrapport:

{
  "changes": [
    {
      "semantic_class": "floor",
      "nodes": ["floor", "carpet1"],
      "observed_color": "#686866",
      "new_material": "gray_carpet",
      "confidence": 0.84
    },
    {
      "semantic_class": "table_top",
      "nodes": ["Object_2"],
      "observed_color": "#a77c4b",
      "new_material": "light_wood",
      "confidence": 0.72
    }
  ]
}

Suksesskriterium: enhanced GLB matcher rommets hovedfarger bedre enn original.

Uke 5: UI + evaluation

Mål: overbevisende demo.

Bygg:

upload eller velg sample room
original viewer
enhanced viewer
camera image panel
semantic mapping panel
changes/report panel
download enhanced.glb

Kjør mini-evaluering:

5–8 rom
5–10 testpersoner
photo → velg riktig render blant 3–4 alternativer
original vs enhanced
mål tid, accuracy, preference

Dere har mulighet til å få workspace-admins/testbrukere, og det bør dere bruke. Det opprinnelige prosjektet legger opp til evaluering på gjenkjennbarhet, visuell likhet, robusthet, latency, output-størrelse og browser performance.

Uke 6: Polish + selective projection stretch

Mål: gjøre demoen robust og dokumenterbar.

Prioriter:

- fikse edge cases
- bedre report
- bedre screenshots/previews
- README
- arkitekturdiagram
- video/demo script
- 2–3 gode rom-cases

Stretch:

- decal/projection på backwall eller whiteboard
- ikke på hele rommet
9. Fordeling på tre personer
Person A: GLB/3D pipeline

Eier:

GLB inspector
semantic mapper
material cloning
material replacement
glTF export/optimization
node/material report

Teknologi:

glTF-Transform
Three.js/Node for mask rendering
eventuelt Blender kun hvis nødvendig
Person B: Camera/image pipeline

Eier:

camera intrinsics
pose/alignment
object-ID mask rendering
image sampling
dominant color extraction
confidence scoring

Teknologi:

OpenCV
NumPy
Pillow/OpenCV image processing
eventuelt Python API for sampling
Person C: Frontend/demo/eval

Eier:

3D viewer
side-by-side comparison
alignment UI
semantic override UI
report UI
evaluation protocol
demo flow

Teknologi:

React + TypeScript
Three.js / React Three Fiber
simple backend integration
10. Hva jeg ville nedprioritert
10.1 Full image-to-3D object generation

Ikke bruk dette som hovedløp. Dere har 6 uker, ett bilde, full orbit som mål og allerede en GLB. Object generation vil spise tid og gi usikre resultater.

Bruk heller:

existing object → better material

før:

image crop → generated 3D chair → placement → scale → optimization
10.2 Generative texture models

Siden dere ikke har generative image models gjennom LLM-proxyen, bør dere ikke gjøre prosjektet avhengig av det. For MVP holder det lenge med:

- baseColor updates
- simple procedural textures
- liten lokal texture/material library
- tinted PBR presets
10.3 Full automatic alignment

Ikke lov at dere “nesten har automatisk pose”. Det blir fort en tidssluk. Semi-manuell alignment med lagret pose er mer realistisk og mer demo-vennlig.

10.4 Punktcloud fra ett bilde

Med ett bilde og eksisterende GLB gir punktcloud lite verdi for 6-ukers MVP. Monocular depth kan være interessant, men bør ikke være nødvendig.

11. Konkrete implementasjonsdetaljer
11.1 Camera model

Lag en standard JSON:

{
  "image_width": 1920,
  "image_height": 1080,
  "camera_matrix": [
    [fx, 0, cx],
    [0, fy, cy],
    [0, 0, 1]
  ],
  "distortion_coefficients": [k1, k2, p1, p2, k3],
  "coordinate_system": "opencv"
}

Og extrinsics:

{
  "rotation_vector": [0.0, 0.0, 0.0],
  "translation_vector": [0.0, 0.0, 0.0],
  "world_to_camera": [[...], [...], [...], [...]],
  "camera_to_world": [[...], [...], [...], [...]],
  "alignment_confidence": 0.82,
  "method": "manual_overlay_plus_solvepnp"
}

Vær ekstremt nøye med koordinatsystemer. OpenCV og Three.js har ulike konvensjoner. Dokumenter dette tidlig.

11.2 Semantic classes

Ikke lag for mange klasser. Start med:

wall
floor
ceiling
table_top
table_leg
chair
screen
door
window
glass
plant
light
control_panel
unknown
11.3 Material presets

Start med 15–25 presets:

white_wall
off_white_wall
gray_wall
gray_carpet
blue_carpet
dark_carpet
light_wood
medium_wood
dark_wood
black_fabric
gray_fabric
white_plastic
black_plastic
brushed_metal
dark_screen_glass
clear_glass
green_plant_leaf
plant_pot
warm_led

For MVP trenger dere ikke hundrevis av teksturer.

11.4 Report schema
{
  "job_id": "demo_001",
  "input": {
    "model": "tangram_new.gltf",
    "image": "camera.jpg",
    "intrinsics_available": true
  },
  "semantic_mapping": {
    "coverage": 0.78,
    "unknown_nodes": ["Mesh_0007", "Object_6"],
    "manual_overrides_used": true
  },
  "camera_alignment": {
    "method": "manual_overlay",
    "confidence": 0.81,
    "reprojection_error_px": null
  },
  "changes": [
    {
      "nodes": ["floor", "carpet1"],
      "semantic_class": "floor",
      "old_materials": ["Material.001"],
      "new_material": "gray_carpet",
      "observed_color": "#686866",
      "strategy": "tinted_pbr_preset",
      "confidence": 0.84
    }
  ],
  "warnings": [
    "Some generic nodes remained unknown",
    "Projection disabled except for backwall"
  ],
  "performance": {
    "output_size_mb": 14.2,
    "texture_count": 8,
    "estimated_draw_calls": 63
  }
}
12. UI dere bør bygge
12.1 Minimum demo UI
Left: original GLB
Right: enhanced GLB
Bottom/right: camera image
Panel: list of material changes
Button: toggle semantic classes
Button: download enhanced.glb/report.json
12.2 Alignment UI

Dette er verdt mye:

- camera image as background
- GLB wireframe overlay
- opacity slider
- sliders:
    x, y, z
    yaw, pitch, roll
    maybe FOV correction
- save pose
12.3 Semantic mapping UI
Node tree:
  backwall        wall      confidence 0.97
  leftwall        wall      confidence 0.96
  Mesh_0007       chair?    confidence 0.51  [dropdown]
  Object_2        unknown   confidence 0.22  [dropdown]

Dette gjør at dere kan redde demoen selv når automatikk feiler.

13. Evaluation dere faktisk bør gjøre

Siden målet er gjenkjennbarhet, bør evalueringen være enkel og produktorientert.

Testoppsett
Rom: 5–8
Render-varianter:
  A: original GLB
  B: enhanced material-only
  C: enhanced + selective projection hvis dere rekker
Deltakere:
  5–10 personer først
  workspace-admins hvis tilgjengelig
Oppgave

Vis et kamerabilde og 3–4 mulige renders. Be personen velge riktig rom.

Mål:

top-1 accuracy
tid til valg
confidence 1–5
hvilken rendervariant de foretrekker
artifact score 1–5
Suksesskriterier for internship-demo
- enhanced foretrekkes i minst 70 % av sammenligningene
- brukere finner riktig rom raskere med enhanced enn original
- output GLB kjører smooth på vanlig laptop
- pipeline fungerer på minst 3 gode demo-rom
- report viser tydelig hva som ble endret og hvorfor
14. Største risikoer
Risiko 1: Alignment blir for tidkrevende

Mitigering:

Start med manuell overlay.
Ikke vent på full solvePnP.
Pose kan lagres per rom.
Risiko 2: GLB-geometri matcher ikke bildet godt nok

Mitigering:

Bruk alignment confidence.
Bruk image sampling kun på store robuste regioner.
Hvis mismatch er høy, fall tilbake til semantic material presets.
Risiko 3: Shared materials farger feil objekter

Mitigering:

Clone material per semantic group før endring.
Rapporter material sharing.
Risiko 4: UV-er er dårlige

Mitigering:

Start med baseColorFactor.
Bruk teksturer bare på floor/walls/tabletop med ok UV.
Ikke bruk avansert texture baking som MVP-avhengighet.
Risiko 5: Full orbit avslører “fake projection”

Mitigering:

Projection kun som decal på plane flater.
Orbit-safe materialer som default.
Risiko 6: For mye tid på ML

Mitigering:

Bruk GLB-rendered masks først.
Bruk klassisk fargeanalyse først.
Legg til SAM/GroundingDINO/VLM bare hvis dere har tid og infrastruktur.
15. Min klare prioritering fra nå

Jeg ville endret prosjektets interne roadmap til dette:

Must-have:
  1. GLB semantic mapper
  2. material replacement/export
  3. side-by-side viewer
  4. camera alignment overlay
  5. GLB-rendered semantic masks
  6. image-based color sampling
  7. report.json

Should-have:
  8. confidence scoring
  9. manual override UI
  10. mini recognition evaluation

Could-have:
  11. selective projection/decal on backwall/whiteboard/window
  12. small texture library
  13. auto solvePnP from clicked correspondences

Do-not-prioritize:
  14. image-to-3D object generation
  15. full-room photo projection
  16. monocular pointcloud reconstruction
  17. generative texture dependency

Det viktigste nye poenget: dere bør ikke tenke “segmenter bildet → finn 3D-objekt”. Tenk heller “klassifiser 3D-modellen → render masker → sample bildet → oppdater materialer”.