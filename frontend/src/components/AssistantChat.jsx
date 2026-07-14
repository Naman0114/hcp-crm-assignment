import { useDispatch, useSelector } from 'react-redux'
import { addMessage, setLoading } from '../store/uiSlice'

function AssistantChat({ quickActions, onSend, isLoading }) {
  const dispatch = useDispatch()
  const { messages } = useSelector((state) => state.ui)

  const handleChat = async (message) => {
    if (!message.trim()) return
    dispatch(addMessage({ role: 'user', content: message }))
    dispatch(setLoading(true))
    try {
      await onSend(message)
    } finally {
      dispatch(setLoading(false))
    }
  }

  return (
    <div className="chat-panel">
      <div className="chat-window">
        {messages.map((message, index) => (
          <div key={index} className={`bubble ${message.role}`}>
            {message.content}
          </div>
        ))}
      </div>
      <div className="quick-actions">
        {quickActions.map((action) => (
          <button key={action} onClick={() => handleChat(action)}>{action}</button>
        ))}
      </div>
      <div className="chat-input-row">
        <input
          placeholder="Tell the assistant to log or edit the interaction"
          onKeyDown={(event) => {
            if (event.key === 'Enter') {
              handleChat(event.target.value)
              event.target.value = ''
            }
          }}
        />
        <button onClick={(event) => {
          const input = event.currentTarget.previousElementSibling
          handleChat(input.value)
          input.value = ''
        }}>Send</button>
      </div>
      <p className="assistant-hint">Use prompts such as “Log interaction for Dr. Smith on 14 July...” or “Edit the specialty to Cardiology.”</p>
    </div>
  )
}

export default AssistantChat
