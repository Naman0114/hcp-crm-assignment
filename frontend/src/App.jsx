import axios from 'axios'
import { useMemo, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import './App.css'
import AssistantChat from './components/AssistantChat'
import InteractionForm from './components/InteractionForm'
import { addMessage, resetDraft, setLoading, updateDraft } from './store/uiSlice'

function App() {
  const dispatch = useDispatch()
  const { draft, isLoading } = useSelector((state) => state.ui)
  const [status, setStatus] = useState('')

  const quickActions = useMemo(() => [
    'Log an HCP interaction for Dr. Smith on today at 10:00 with the sales team and discuss product efficiency',
    'Edit the HCP name to Dr. John and change the topic discussed to reimbursement',
    'Create a summary for this interaction and recommend the next step',
  ], [])

  const handleSave = async (event) => {
    event.preventDefault()
    setStatus('Saving interaction...')
    dispatch(setLoading(true))
    try {
      await axios.post('http://localhost:8010/interactions', draft)
      setStatus('Interaction saved successfully.')
      dispatch(resetDraft())
      dispatch(addMessage({ role: 'assistant', content: 'Interaction saved and ready for review.' }))
    } catch (error) {
      setStatus('Could not save interaction. Ensure the backend is running.')
    } finally {
      dispatch(setLoading(false))
    }
  }

  const handleChat = async (message) => {
    try {
      const response = await axios.post('http://localhost:8010/chat', { message })
      if (response.data.updated_fields) {
        dispatch(updateDraft(response.data.updated_fields))
      }
      dispatch(addMessage({ role: 'assistant', content: response.data.response }))
      setStatus(`Tools used: ${response.data.tools_used.join(', ')}`)
    } catch (error) {
      dispatch(addMessage({ role: 'assistant', content: 'The assistant is unavailable. Please start the backend server.' }))
    }
  }

  return (
    <div className="app-shell">
      <header className="hero-card">
        <div>
          <p className="eyebrow">AI-first HCP CRM module</p>
          <h1>Use the assistant to populate the HCP interaction form.</h1>
          <p className="hero-copy">The left panel is driven by chat. Natural-language commands populate the HCP name, interaction type, date, time, attendees, and topic discussed.</p>
        </div>
      </header>

      <main className="content-grid">
        <section className="panel">
          <div className="panel-header">
            <h2>Log HCP Interaction</h2>
            <span className="pill">LangGraph tool-driven workflow</span>
          </div>
          <InteractionForm onSave={handleSave} isLoading={isLoading} />
        </section>

        <section className="panel">
          <div className="panel-header">
            <h2>Assistant chat</h2>
            <span className="pill">Five LangGraph tools</span>
          </div>
          <AssistantChat quickActions={quickActions} onSend={handleChat} isLoading={isLoading} />
        </section>
      </main>
    </div>
  )
}

export default App
