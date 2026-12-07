// One resource. Every fact here (name, hours, phone...) comes from the CSV row
// the backend attached. Only "why it matches" is written by the AI.
const LANGUAGE_NAMES = { en: "English", es: "Spanish", vi: "Vietnamese", ar: "Arabic" };

export default function ResourceCard({ resource, why, rank }) {
  const hours = resource.hours === "24h" ? "Open 24 hours" : resource.hours.replace("-", "–");
  const phoneDigits = resource.phone.replace(/\D/g, "");

  return (
    <article className="card resource-card">
      <div className="card-top">
        <h3>
          <span className="rank">{rank}.</span> {resource.name}
        </h3>
        <span className="badge">{resource.category}</span>
      </div>

      <p className="why"><strong>Why it may fit:</strong> {why}</p>

      <dl className="facts">
        <dt>When</dt>
        <dd>{resource.days_open.join(", ")} · {hours}</dd>
        <dt>Walk-in</dt>
        <dd>{resource.walk_in === "yes" ? "Yes" : "No, call or get a referral first"}</dd>
        <dt>Bring</dt>
        <dd>{resource.documents_needed}</dd>
        <dt>Eligibility</dt>
        <dd>{resource.eligibility}</dd>
        <dt>Languages</dt>
        <dd>{resource.languages.map((code) => LANGUAGE_NAMES[code] ?? code).join(", ")}</dd>
        <dt>Address</dt>
        <dd>{resource.address}</dd>
        <dt>Phone</dt>
        <dd><a href={`tel:${phoneDigits}`}>{resource.phone}</a></dd>
      </dl>

      <p className="source">
        Source: resource list row <strong>{resource.id}</strong> · last verified {resource.last_verified}
      </p>
    </article>
  );
}
