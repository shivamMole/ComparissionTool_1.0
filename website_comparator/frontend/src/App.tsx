import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { useEffect, useState } from 'react'
import CompareForm from './components/CompareForm'
import ProgressTracker from './components/ProgressTracker'
import ReportViewer from './components/ReportViewer'
import BatchDashboard from './components/BatchDashboard'

type Theme = 'light' | 'dark'

function getInitialTheme(): Theme {
  try {
    const saved = localStorage.getItem('theme') as Theme | null
    if (saved === 'dark' || saved === 'light') return saved
    const prefersDark = window.matchMedia?.('(prefers-color-scheme: dark)').matches
    return prefersDark ? 'dark' : 'light'
  } catch {
    return 'light'
  }
}

function ThemeToggle() {
  const [theme, setTheme] = useState<Theme>(getInitialTheme)

  useEffect(() => {
    const root = document.documentElement
    if (theme === 'dark') root.classList.add('dark')
    else root.classList.remove('dark')
    try {
      localStorage.setItem('theme', theme)
    } catch {}
  }, [theme])

  const toggle = () => setTheme(t => (t === 'dark' ? 'light' : 'dark'))
  const isDark = theme === 'dark'

  return (
    <button
      type="button"
      onClick={toggle}
      aria-label={`Switch to ${isDark ? 'light' : 'dark'} mode`}
      title={`Switch to ${isDark ? 'light' : 'dark'} mode`}
      className="inline-flex items-center gap-2 rounded-md border px-3 py-1.5 text-sm
                 border-blue-700/40 bg-blue-800/40 hover:bg-blue-800/60
                 dark:border-gray-700 dark:bg-gray-800 hover:dark:bg-gray-700
                 transition-colors"
    >
      {/* Icon swap */}
      {isDark ? (
        // Sun icon (light mode target)
        <svg className="h-4 w-4 text-yellow-300" viewBox="0 0 24 24" fill="currentColor" aria-hidden>
          <path d="M6.76 4.84l-1.8-1.79-1.41 1.41 1.79 1.8 1.42-1.42zM12 4V1h-1v3h1zm5.24.84l1.79-1.79 1.41 1.41-1.79 1.8-1.41-1.42zM23 11h-3v1h3v-1zM4 12H1v-1h3v1zm2.1 6.49l1.41 1.41 1.8-1.79-1.42-1.41-1.79 1.79zM17.66 18.66l1.79 1.79 1.41-1.41-1.79-1.79-1.41 1.41zM12 7a5 5 0 100 10 5 5 0 000-10z"/>
        </svg>
      ) : (
        // Moon icon (dark mode target)
        <svg className="h-4 w-4 text-white" viewBox="0 0 24 24" fill="currentColor" aria-hidden>
          <path d="M20.742 13.045A8 8 0 1110.955 3.258 7 7 0 1020.742 13.045z"/>
        </svg>
      )}
      <span className="hidden sm:inline">{isDark ? 'Light' : 'Dark'} mode</span>
    </button>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen flex flex-col">
        {/* Make header dark-aware. Keeps your existing look, adds dark variants */}
        <header className="px-6 py-4 shadow-md
                           bg-blue-900 text-white
                           dark:bg-gray-900 dark:text-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-xl font-bold tracking-tight">Website Comparator</h1>
              <p className="text-blue-200 dark:text-gray-400 text-sm mt-0.5">
                Infrastructure Migration Testing Tool
              </p>
            </div>
            <ThemeToggle />
          </div>
        </header>

        <main className="flex-1 container mx-auto px-4 py-8 max-w-6xl">
          <Routes>
            <Route path="/" element={<CompareForm />} />
            <Route path="/jobs/:jobId" element={<ProgressTracker />} />
            <Route path="/reports/:jobId" element={<ReportViewer />} />
            <Route path="/batch" element={<BatchDashboard />} />
          </Routes>
        </main>

        <footer className="text-center text-xs text-gray-400 py-4 border-t dark:border-gray-800">
          Website Comparator — Infra Migration Testing
        </footer>
      </div>
    </BrowserRouter>
  )
}
