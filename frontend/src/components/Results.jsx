// Shows the AI note, the match cards (or a "no match" message), and the
// client summary with a copy button.
import { useState } from "react";
import ResourceCard from "./ResourceCard.jsx";

export default function Results({ result, headingRef }) {
  const [copyMessage, setCopyMessage] = useState("");

  async function copySummary() {
    try {
      await navigator.clipboard.writeText(result.client_summary);
      setCopyMessage("Copied to clipboard.");
    } catch {
      setCopyMessage("Could not copy. Select the text and copy it manually.");
    }
  }

  const hasMatches = result.status === "matches" && result.matches.length > 0;

  return (
    <section className="results" aria-labelledby="results-heading">
      {/* tabIndex -1 lets App move focus here without adding it to the Tab order. */}
      <h2 id="results-heading" ref={headingRef} tabIndex={-1}>
        {hasMatches ? `Suggested resources (${result.matches.length})` : "No good match found"}
      </h2>

      <p className="ai-note">
        <strong>AI-assisted, please verify.</strong> These are suggestions from the organization's vetted list.
        Check eligibility, hours, and documents with the client before referring them.
      </p>

      {hasMatches ? (
        <ol className="match-list">
          {result.matches.map((match, index) => (
            <li key={match.resource.id}>
              <ResourceCard resource={match.resource} why={match.why_it_matches} rank={index + 1} />
            </li>
          ))}
        </ol>
      ) : (
        <div className="card no-match">
          <p>{result.no_match_reason || "Nothing in the resource list fits this need."}</p>
          <p>Please check with a supervisor or an experienced volunteer for other options. The app will not guess.</p>
        </div>
      )}

      {result.client_summary && (
        <div className="card summary">
          <h3>Summary to share with the client</h3>
          <p className="summary-text">{result.client_summary}</p>
          <button type="button" onClick={copySummary}>Copy summary</button>
          <span className="copy-message" aria-live="polite">{copyMessage}</span>
        </div>
      )}
    </section>
  );
}
