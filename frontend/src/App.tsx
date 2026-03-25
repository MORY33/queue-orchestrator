import { Routes, Route } from "react-router-dom";
import DashboardPage from "./pages/DashboardPage";
import QueueDetailPage from "./pages/QueueDetailPage";

export default function App() {
  return (
    <div className="min-h-screen bg-background">
      <header className="bg-gradient-to-r from-teal-600 to-teal-500 text-white shadow-lg">
        <div className="container mx-auto px-6 py-5 flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-white/20 backdrop-blur-sm">
            <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <rect x="2" y="2" width="8" height="8" rx="1" />
              <rect x="14" y="2" width="8" height="8" rx="1" />
              <rect x="2" y="14" width="8" height="8" rx="1" />
              <rect x="14" y="14" width="8" height="8" rx="1" />
            </svg>
          </div>
          <div>
            <a href="/" className="text-xl font-bold tracking-tight hover:opacity-90 transition-opacity">
              Queue Manager
            </a>
            <p className="text-teal-100 text-xs">Async task processing dashboard</p>
          </div>
        </div>
      </header>
      <main className="container mx-auto px-6 py-8">
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/queues/:id" element={<QueueDetailPage />} />
        </Routes>
      </main>
    </div>
  );
}
