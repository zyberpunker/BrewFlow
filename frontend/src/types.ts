export type TemperatureUnit = "C";
export type VolumeUnit = "l";

export interface FermentationStep {
  day_start: number;
  day_end: number;
  temperature: number;
  temperature_unit: TemperatureUnit;
}

export interface FermentationProfile {
  steps: FermentationStep[];
}

export interface IngredientItem {
  name: string;
  amount: number;
  unit: string;
}

export interface IngredientSet {
  malts: IngredientItem[];
  hops: IngredientItem[];
  yeasts: IngredientItem[];
}

export interface Recipe {
  id: string | null;
  name: string;
  batch_size: number;
  batch_size_unit: VolumeUnit;
  fermentation: FermentationProfile;
  ingredients: IngredientSet;
}

export interface ChamberInput {
  id: number;
  capacity: number;
}

export interface ScheduleEntry {
  recipe_name: string;
  chamber_id: number;
  start_day: number;
  end_day: number;
  temperature: number;
  temperature_unit: TemperatureUnit;
}

export interface PlanResult {
  schedule: ScheduleEntry[];
  events: Record<string, unknown>[];
}

export interface RecipeImportResponse {
  imported_count: number;
  recipes: Recipe[];
}

export interface PlanResponse {
  plan_id: string;
  plan: PlanResult;
}
