// The only file that talks to the backend. The browser never calls Claude.

// Empty in development (Vite's proxy forwards /api). Set VITE_API_URL when deployed.
const API_BASE = import.meta.env.VITE_API_URL ?? "";

/**
 * Ask the backend for matches. Returns the JSON result, or throws an Error
 * whose message is safe to show the volunteer.
 */
export async function findMatches(intake) {
  let response;
  try {
    response = await fetch(`${API_BASE}/api/match`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(intake),
    });
  } catch {
    throw new Error("Could not reach the server. Check your internet connection and try again.");
  }

  if (response.ok) return response.json();

  // FastAPI sends {"detail": "..."} for our errors, and a list of problems for invalid input (422).
  const body = await response.json().catch(() => ({}));
  if (typeof body.detail === "string") throw new Error(body.detail);
  if (response.status === 422) throw new Error("Please check the form: something is missing or in the wrong format.");
  throw new Error("Something went wrong. Please try again.");
}
