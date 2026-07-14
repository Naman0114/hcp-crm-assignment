import { createSlice } from '@reduxjs/toolkit'

const initialState = {
  mode: 'form',
  draft: {
    hcp_name: '',
    interaction_type: 'Call',
    interaction_date: '',
    interaction_time: '',
    attendees: '',
    topic_discussed: '',
    specialty: 'Oncology',
    product: 'Oncology Suite',
    notes: '',
    next_step: '',
  },
  messages: [],
  isLoading: false,
}

const uiSlice = createSlice({
  name: 'ui',
  initialState,
  reducers: {
    setMode: (state, action) => {
      state.mode = action.payload
    },
    updateDraft: (state, action) => {
      state.draft = { ...state.draft, ...action.payload }
    },
    addMessage: (state, action) => {
      state.messages.push(action.payload)
    },
    setLoading: (state, action) => {
      state.isLoading = action.payload
    },
    resetDraft: (state) => {
      state.draft = { ...initialState.draft }
    },
  },
})

export const { setMode, updateDraft, addMessage, setLoading, resetDraft } = uiSlice.actions
export default uiSlice.reducer
