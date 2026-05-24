import { Link, NavLink } from 'react-router-dom'

function AppNavbar() {
  return (
    <header className="app-navbar">
      <div className="container-fluid">
        <div className="app-navbar__inner">
          <Link className="app-navbar__brand" to="/">
            CV Atelier
          </Link>

          <nav className="app-navbar__nav" aria-label="Principal">
            <NavLink
              to="/"
              className={({ isActive }) =>
                `app-navbar__link${isActive ? ' is-active' : ''}`
              }
            >
              Inicio
            </NavLink>
            <NavLink
              to="/dashboard"
              className={({ isActive }) =>
                `app-navbar__link${isActive ? ' is-active' : ''}`
              }
            >
              Memoria
            </NavLink>
          </nav>
        </div>
      </div>
    </header>
  )
}

export default AppNavbar
