// PURPOSE: Delte TypeScript-typer som brukes på tvers av frontend-komponenter.
// Speiler Pydantic-modellene i backend (schemas/).

export type JobStatus = "queued" | "running" | "completed" | "failed";

export interface Job {
  job_id: string;
  status: JobStatus;
  progress: number;          // 0–1
  stage: string | null;
  warnings: string[];
  created_at: string;        // ISO 8601
  updated_at: string;
}

export interface MaterialChange {
  node_name: string;
  semantic_class: string;
  strategy: string;
  preset_name: string | null;
  observed_color: string | null;  // hex
  change_score: number;
  evidence: string[];
}

export interface Report {
  job_id: string;
  input: Record<string, unknown>;
  semantic_mapping: {
    coverage: number;
    unknown_nodes: string[];
    manual_overrides_used: boolean;
  };
  camera_alignment: {
    method: string;
    confidence: number;
    reprojection_error_px: number | null;
  };
  changes: MaterialChange[];
  warnings: string[];
  performance: Record<string, unknown>;
}

export interface CameraIntrinsics {
  image_width: number;
  image_height: number;
  camera_matrix: number[][];   // 3x3
  distortion_coefficients: number[];
  coordinate_system: "opencv";
}

export interface CameraPose {
  position: [number, number, number];
  view_matrix: number[][];     // 4x4
  projection_matrix: number[][]; // 4x4
  fov_y_deg: number;
  method: "manual" | "solvepnp" | "initial_estimate";
  confidence: number;
}

export interface SemanticNode {
  name: string;
  semantic_class: string;
  confidence: number;
  evidence: string[];
}
