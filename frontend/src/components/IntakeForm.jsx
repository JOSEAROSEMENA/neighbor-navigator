// The intake form. It keeps its own field values in state and hands a clean
// object to App when the volunteer submits.
import { useState } from "react";

const EMPTY = { need: "", zip_code: "", household_size: "", client_language: "", timing: "", summary_language: "en" };

export default function IntakeForm({ onSubmit, loading }) {
  const [fields, setFields] = useState(EMPTY);

  // One change handler for every input: uses the input's `name` to update that field.
  function update(event) {
    const { name, value } = event.target;
    setFields((prev) => ({ ...prev, [name]: value }));
  }

  function handleSubmit(event) {
    event.preventDefault(); // stop the browser from reloading the page
    // Send only filled-in fields; the backend treats missing ones as "unknown".
    const intake = { need: fields.need.trim(), summary_language: fields.summary_language };
    if (fields.zip_code) intake.zip_code = fields.zip_code.trim();
    if (fields.household_size) intake.household_size = Number(fields.household_size);
    if (fields.client_language) intake.client_language = fields.client_language;
    if (fields.timing.trim()) intake.timing = fields.timing.trim();
    onSubmit(intake);
  }

  return (
    <form className="card intake-form" onSubmit={handleSubmit}>
      <h2>Client's need</h2>

      <div className="field">
        <label htmlFor="need">What does the client need help with? <span className="required">(required)</span></label>
        <textarea
          id="need" name="need" rows={4} required minLength={3} maxLength={1000}
          value={fields.need} onChange={update}
          placeholder="e.g. Family of 4 needs groceries tonight and is behind on rent"
          aria-describedby="need-hint"
        />
        <p id="need-hint" className="hint">Describe the need, not the person. No names or ID numbers.</p>
      </div>

      <div className="field-row">
        <div className="field">
          <label htmlFor="zip_code">ZIP code</label>
          <input
            id="zip_code" name="zip_code" inputMode="numeric" pattern="\d{5}" maxLength={5}
            value={fields.zip_code} onChange={update} placeholder="00102" aria-describedby="zip-hint"
          />
          <p id="zip-hint" className="hint">5 digits. Demo ZIPs are 00101 to 00106.</p>
        </div>

        <div className="field">
          <label htmlFor="household_size">Household size</label>
          <input
            id="household_size" name="household_size" type="number" min={1} max={20}
            value={fields.household_size} onChange={update}
          />
        </div>
      </div>

      <div className="field-row">
        <div className="field">
          <label htmlFor="client_language">Client's language</label>
          <select id="client_language" name="client_language" value={fields.client_language} onChange={update}>
            <option value="">Not specified</option>
            <option value="en">English</option>
            <option value="es">Spanish</option>
            <option value="vi">Vietnamese</option>
            <option value="ar">Arabic</option>
          </select>
        </div>

        <div className="field">
          <label htmlFor="timing">When do they need help?</label>
          <input
            id="timing" name="timing" maxLength={200}
            value={fields.timing} onChange={update} placeholder="e.g. tonight, this week"
          />
        </div>
      </div>

      {/* fieldset + legend: the accessible way to label a group of radio buttons. */}
      <fieldset className="field">
        <legend>Summary for the client in</legend>
        <div className="radio-group">
          <label>
            <input type="radio" name="summary_language" value="en"
              checked={fields.summary_language === "en"} onChange={update} />
            English
          </label>
          <label>
            <input type="radio" name="summary_language" value="es"
              checked={fields.summary_language === "es"} onChange={update} />
            Español
          </label>
        </div>
      </fieldset>

      <button type="submit" className="primary" disabled={loading}>
        {loading ? "Searching…" : "Find resources"}
      </button>
    </form>
  );
}
