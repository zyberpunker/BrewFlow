import { FormEvent, useState } from "react";

import { apiBaseUrl, createPlan, importRecipes } from "./lib/api";
import type { ChamberInput, PlanResponse, Recipe } from "./types";

const sampleImportPayload = {
  recipes: [
    {
      name: "Starter Pale Ale",
      batchSize: 20,
      hops: [{ name: "Citra", amount: 50, unit: "g" }],
      yeasts: [{ name: "US-05", amount: 1, unit: "pack" }],
    },
    {
      name: "Ferment Lager",
      batchSize: 25,
      hops: [{ name: "Saaz", amount: 60, unit: "g" }],
      fermentation: {
        steps: [
          { day_start: 0, day_end: 6, temperature: 12, temperature_unit: "C" },
          { day_start: 7, day_end: 12, temperature: 15, temperature_unit: "C" },
        ],
      },
    },
  ],
};

function buildChambers(count: number, capacity: number): ChamberInput[] {
  return Array.from({ length: count }, (_, index) => ({
    id: index + 1,
    capacity,
  }));
}

function getFermentationSummary(recipe: Recipe): string {
  return recipe.fermentation.steps
    .map(
      (step) =>
        `day ${step.day_start}-${step.day_end}: ${step.temperature}${step.temperature_unit}`,
    )
    .join(", ");
}

export default function App() {
  const [importPayload, setImportPayload] = useState(
    JSON.stringify(sampleImportPayload, null, 2),
  );
  const [recipes, setRecipes] = useState<Recipe[]>([]);
  const [planResponse, setPlanResponse] = useState<PlanResponse | null>(null);
  const [importState, setImportState] = useState<"idle" | "loading" | "success" | "error">("idle");
  const [planState, setPlanState] = useState<"idle" | "loading" | "success" | "error">("idle");
  const [importError, setImportError] = useState("");
  const [planError, setPlanError] = useState("");
  const [chamberCount, setChamberCount] = useState(2);
  const [chamberCapacity, setChamberCapacity] = useState(1);

  async function handleImport(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setImportState("loading");
    setImportError("");

    try {
      const payload = JSON.parse(importPayload) as unknown;
      const response = await importRecipes(payload);
      setRecipes(response.recipes);
      setPlanResponse(null);
      setImportState("success");
    } catch (error) {
      setImportState("error");
      setImportError(error instanceof Error ? error.message : "Unable to import recipes.");
    }
  }

  async function handleGeneratePlan(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPlanState("loading");
    setPlanError("");

    try {
      const response = await createPlan(recipes, buildChambers(chamberCount, chamberCapacity));
      setPlanResponse(response);
      setPlanState("success");
    } catch (error) {
      setPlanState("error");
      setPlanError(error instanceof Error ? error.message : "Unable to generate plan.");
    }
  }

  return (
    <div className="app-shell">
      <header className="hero">
        <div>
          <p className="eyebrow">BrewFlow MVP Shell</p>
          <h1>Frontend scaffold for recipe import and fermentation planning.</h1>
          <p className="hero-copy">
            This shell is wired to the current FastAPI backend and keeps the first UI surface
            intentionally small: import recipes, generate a plan, and preview the returned schedule.
          </p>
        </div>
        <div className="hero-card">
          <span className="hero-card-label">Backend base URL</span>
          <strong>{apiBaseUrl}</strong>
          <p>Override with <code>VITE_API_BASE_URL</code> in a local env file.</p>
        </div>
      </header>

      <main className="grid">
        <section className="panel">
          <div className="panel-heading">
            <p className="panel-kicker">View Placeholder</p>
            <h2>Recipe import</h2>
          </div>

          <form onSubmit={handleImport} className="stack">
            <label className="field">
              <span>Brewfather-style JSON payload</span>
              <textarea
                value={importPayload}
                onChange={(event) => setImportPayload(event.target.value)}
                rows={18}
                spellCheck={false}
              />
            </label>
            <button type="submit" className="button" disabled={importState === "loading"}>
              {importState === "loading" ? "Importing..." : "Import recipes"}
            </button>
            {importError ? <p className="status error">{importError}</p> : null}
            {importState === "success" ? (
              <p className="status success">Imported {recipes.length} recipe(s).</p>
            ) : null}
          </form>
        </section>

        <section className="panel">
          <div className="panel-heading">
            <p className="panel-kicker">View Placeholder</p>
            <h2>Plan generation</h2>
          </div>

          <form onSubmit={handleGeneratePlan} className="stack">
            <div className="inline-fields">
              <label className="field">
                <span>Chambers</span>
                <input
                  type="number"
                  min={1}
                  value={chamberCount}
                  onChange={(event) => setChamberCount(Number(event.target.value))}
                />
              </label>
              <label className="field">
                <span>Capacity per chamber</span>
                <input
                  type="number"
                  min={1}
                  value={chamberCapacity}
                  onChange={(event) => setChamberCapacity(Number(event.target.value))}
                />
              </label>
            </div>
            <button
              type="submit"
              className="button secondary"
              disabled={recipes.length === 0 || planState === "loading"}
            >
              {planState === "loading" ? "Generating..." : "Generate plan"}
            </button>
            {recipes.length === 0 ? (
              <p className="status muted">Import at least one recipe before generating a plan.</p>
            ) : null}
            {planError ? <p className="status error">{planError}</p> : null}
            {planResponse ? (
              <p className="status success">
                Generated plan <code>{planResponse.plan_id}</code> with{" "}
                {planResponse.plan.schedule.length} scheduled batch(es).
              </p>
            ) : null}
          </form>
        </section>

        <section className="panel">
          <div className="panel-heading">
            <p className="panel-kicker">Imported data</p>
            <h2>Recipes</h2>
          </div>

          {recipes.length === 0 ? (
            <p className="empty-state">No recipes imported yet.</p>
          ) : (
            <ul className="card-list">
              {recipes.map((recipe, index) => (
                <li key={recipe.id ?? `${recipe.name}-${index}`} className="card">
                  <div className="card-title-row">
                    <h3>{recipe.name}</h3>
                    <span>{recipe.batch_size} {recipe.batch_size_unit}</span>
                  </div>
                  <p>{getFermentationSummary(recipe)}</p>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="panel">
          <div className="panel-heading">
            <p className="panel-kicker">Schedule preview</p>
            <h2>Planner output</h2>
          </div>

          {!planResponse || planResponse.plan.schedule.length === 0 ? (
            <p className="empty-state">No schedule yet.</p>
          ) : (
            <ul className="card-list">
              {planResponse.plan.schedule.map((entry) => (
                <li
                  key={`${entry.recipe_name}-${entry.chamber_id}-${entry.start_day}`}
                  className="card schedule-card"
                >
                  <div className="card-title-row">
                    <h3>{entry.recipe_name}</h3>
                    <span>Chamber {entry.chamber_id}</span>
                  </div>
                  <p>
                    Days {entry.start_day}-{entry.end_day}
                  </p>
                  <p>
                    {entry.temperature}
                    {entry.temperature_unit}
                  </p>
                </li>
              ))}
            </ul>
          )}
        </section>
      </main>
    </div>
  );
}
