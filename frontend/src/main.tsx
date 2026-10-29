import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import './hero-landing.css'
import './workspace-dark.css'
import './rag-assistant.css'
import './rbac-styles.css'
import App from './App.tsx'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
