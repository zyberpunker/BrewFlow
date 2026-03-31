import type { CSSProperties, FormEvent } from "react";
import { useState } from "react";

import { apiBaseUrl, createPlan, importRecipes } from "./lib/api";
import type { ChamberInput, PlanResponse, Recipe, ScheduleEntry } from "./types";

const SCHEDULE_LANE_HEIGHT = 72;
const SCHEDULE_LANE_GAP = 10;
const SCHEDULE_TRACK_PADDING = 10;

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

function getScheduleSpan(schedule: ScheduleEntry[]): number {
  if (schedule.length === 0) {
    return 0;
  }

  return Math.max(...schedule.map((entry) => entry.end_day)) + 1;
}

function getChamberIds(schedule: ScheduleEntry[]): number[] {
  return Array.from(new Set(schedule.map((entry) => entry.chamber_id))).sort((left, right) => left - right);
}

function getEntriesForChamber(schedule: ScheduleEntry[], chamberId: number): ScheduleEntry[] {
  return schedule
    .filter((entry) => entry.chamber_id === chamberId)
    .sort((left, right) => left.start_day - right.start_day || left.recipe_name.localeCompare(right.recipe_name));
}

type ScheduledLaneEntry = {
  entry: ScheduleEntry;
  lane: number;
};

function getLaneAssignments(entries: ScheduleEntry[]): ScheduledLaneEntry[] {
  const laneEndDays: number[] = [];

  return entries.map((entry) => {
    let lane = laneEndDays.findIndex((endDay) => entry.start_day > endDay);

    if (lane === -1) {
      lane = laneEndDays.length;
      laneEndDays.push(entry.end_day);
    } else {
      laneEndDays[lane] = entry.end_day;
    }

    return { entry, lane };
  });
}

function getTrackHeight(laneCount: number): number {
  return laneCount * SCHEDULE_LANE_HEIGHT + (laneCount - 1) * SCHEDULE_LANE_GAP + SCHEDULE_TRACK_PADDING * 2;
}

function getScheduleEntryStyle(
  entry: ScheduleEntry,
  totalDays: number,
  lane: number,
): CSSProperties {
  const startOffset = (entry.start_day / totalDays) * 100;
  const width = ((entry.end_day - entry.start_day + 1) / totalDays) * 100;
  const top = SCHEDULE_TRACK_PADDING + lane * (SCHEDULE_LANE_HEIGHT + SCHEDULE_LANE_GAP);

  return {
    left: `${startOffset}%`,
    width: `${width}%`,
    top: `${top}px`,
    height: `${SCHEDULE_LANE_HEIGHT}px`,
  };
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
  const schedule = planResponse?.plan.schedule ?? [];
  const chamberIds = getChamberIds(schedule);
  const totalDays = getScheduleSpan(schedule);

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

          {!planResponse || schedule.length === 0 ? (
            <p className="empty-state">No schedule yet.</p>
          ) : (
            <div className="schedule-layout">
              <div className="schedule-meta">
                <p>
                  <strong>{schedule.length}</strong> batch(es) across <strong>{chamberIds.length}</strong>{" "}
                  chamber(s)
                </p>
                <p>
                  Timeline spans day 0 to day {totalDays - 1}.
                </p>
              </div>

              <div className="schedule-timeline" aria-label="Fermentation schedule timeline">
                <div className="timeline-header">
                  <div className="timeline-corner">Chamber</div>
                  <div
                    className="timeline-days"
                    style={{ gridTemplateColumns: `repeat(${totalDays}, minmax(3rem, 1fr))` }}
                  >
                    {Array.from({ length: totalDays }, (_, day) => (
                      <span key={day}>Day {day}</span>
                    ))}
                  </div>
                </div>

                <div className="timeline-body">
                  {chamberIds.map((chamberId) => (
                    <div key={chamberId} className="timeline-row">
                      <div className="timeline-label">Chamber {chamberId}</div>
                      {(() => {
                        const chamberEntries = getEntriesForChamber(schedule, chamberId);
                        const laneEntries = getLaneAssignments(chamberEntries);
                        const laneCount = Math.max(...laneEntries.map(({ lane }) => lane), 0) + 1;
                        const trackHeight = getTrackHeight(laneCount);

                        return (
                          <div className="timeline-track-wrap">
                            <div
                              className="timeline-grid"
                              style={{
                                gridTemplateColumns: `repeat(${totalDays}, minmax(3rem, 1fr))`,
                                minHeight: `${trackHeight}px`,
                              }}
                              aria-hidden="true"
                            >
                              {Array.from({ length: totalDays }, (_, day) => (
                                <span key={day} className="timeline-grid-cell" />
                              ))}
                            </div>

                            <div
                              className="timeline-track"
                              style={{ minHeight: `${trackHeight}px` }}
                            >
                              {laneEntries.map(({ entry, lane }) => (
                                <article
                                  key={`${entry.recipe_name}-${entry.chamber_id}-${entry.start_day}`}
                                  className="schedule-block"
                                  style={getScheduleEntryStyle(entry, totalDays, lane)}
                                >
                                  <strong>{entry.recipe_name}</strong>
                                  <span>
                                    Day {entry.start_day}-{entry.end_day}
                                  </span>
                                  <span>
                                    {entry.temperature}
                                    {entry.temperature_unit}
                                  </span>
                                </article>
                              ))}
                            </div>
                          </div>
                        );
                      })()}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}
