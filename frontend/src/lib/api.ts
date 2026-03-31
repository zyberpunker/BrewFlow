import type {
  ChamberInput,
  PlanResponse,
  Recipe,
  RecipeImportResponse,
} from "../types";

const defaultApiBaseUrl = "http://127.0.0.1:8000";

export const apiBaseUrl =
  (import.meta.env.VITE_API_BASE_URL as string | undefined)?.trim() || defaultApiBaseUrl;

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${apiBaseUrl}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...init?.headers,
    },
  });

  if (!response.ok) {
    const errorBody = await response.json().catch(() => null);
    const detail =
      typeof errorBody?.detail === "string"
        ? errorBody.detail
        : `Request failed with status ${response.status}`;
    throw new Error(detail);
  }

  return (await response.json()) as T;
}

export async function importRecipes(payload: unknown): Promise<RecipeImportResponse> {
  return request<RecipeImportResponse>("/recipes/import", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function createPlan(
  recipes: Recipe[],
  chambers: ChamberInput[],
): Promise<PlanResponse> {
  return request<PlanResponse>("/plan", {
    method: "POST",
    body: JSON.stringify({ recipes, chambers }),
  });
}
