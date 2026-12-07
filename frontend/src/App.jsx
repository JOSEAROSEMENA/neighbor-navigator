// The whole page. App owns the "state machine":
//   idle -> loading -> success | error
// and passes data down to the form and results components.
import { useEffect, useRef, useState } from "react";
import { findMatches } from "./api.js";
import IntakeForm from "./components/IntakeForm.jsx";
import Results from "./components/Results.jsx";

export default function App() {
  const [status, setStatus] = useState("idle"); // "idle" | "loading" | "success" | "error"
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const resultsHeading = useRef(null);

  async function handleSubmit(intake) {
    setStatus("loading");
    setError("");
    setResult(null);
    try {
      setResult(await findMatches(intake));
      setStatus("success");
    } catch (err) {
      setError(err.message);
      setStatus("error");
    }
  }

  // After results arrive, move keyboard/screen-reader focus to them.
  useEffect(() => {
    if (status === "success") resultsHeading.current?.focus();
  }, [status]);

  return (
    <>
      <header className="site-header">
        <h1>Neighbor Navigator</h1>
        <p>Find vetted local resources for a client: food, housing, benefits, and more.</p>
      </header>

      <main>
        <p className="demo-banner">
          Demo: every resource here is fictional. Do not enter real client names or personal details.
        </p>

        <IntakeForm onSubmit={handleSubmit} loading={status === "loading"} />

        {/* aria-live: screen readers announce changes here without the user moving focus. */}
        <div aria-live="polite">
          {status === "loading" && (
            <p className="loading">
              <span className="spinner" aria-hidden="true" /> Searching the resource list… this can take about 10 seconds.
            </p>
          )}
        </div>

        {status === "error" && (
          <div className="error" role="alert">
            <strong>Something went wrong.</strong> {error}
          </div>
        )}

        {status === "success" && <Results result={result} headingRef={resultsHeading} />}
      </main>

      <footer className="site-footer">
        Suggestions come only from the organization's vetted list. A volunteer reviews every result.
      </footer>
    </>
  );
}
