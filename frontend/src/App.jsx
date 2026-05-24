import { BrowserRouter as Router, Route, Routes } from 'react-router-dom'
import AppNavbar from './components/AppNavbar.jsx'
import DashboardPage from './pages/DashboardPage.jsx'
import Home from './pages/Home.jsx'
import ResultadoPlaceholder from './pages/ResultadoPlaceholder.jsx'

function App() {
  return (
    <Router>
      <div className="app-frame">
        <AppNavbar />
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/resultado" element={<ResultadoPlaceholder />} />
        </Routes>
      </div>
    </Router>
  )
}

export default App
