import { useSelector } from 'react-redux'

function InteractionForm({ onSave, isLoading }) {
  const { draft } = useSelector((state) => state.ui)

  return (
    <form className="form-stack" onSubmit={onSave}>
      <h3>Log HCP Interaction</h3>
      <p className="assistant-note">Populate this panel through the assistant on the right. Manual entry is disabled.</p>

      <label>
        HCP Name
        <input name="hcp_name" value={draft.hcp_name} readOnly placeholder="Filled by assistant" />
      </label>

      <label>
        Interaction Type
        <select name="interaction_type" value={draft.interaction_type} disabled>
          <option>Call</option>
          <option>Meeting</option>
          <option>Email</option>
        </select>
      </label>

      <label>
        Date
        <input name="interaction_date" type="date" value={draft.interaction_date} readOnly />
      </label>

      <label>
        Time
        <input name="interaction_time" type="time" value={draft.interaction_time} readOnly />
      </label>

      <label>
        Attendees
        <input name="attendees" value={draft.attendees} readOnly placeholder="Filled by assistant" />
      </label>

      <label>
        Topic Discussed
        <textarea name="topic_discussed" value={draft.topic_discussed} readOnly placeholder="Filled by assistant" rows="5" />
      </label>

      <button type="submit" disabled={isLoading}>{isLoading ? 'Saving...' : 'Save assistant-filled interaction'}</button>
    </form>
  )
}

export default InteractionForm
