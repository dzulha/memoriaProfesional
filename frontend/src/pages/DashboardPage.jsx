import { useEffect, useState } from 'react'
import EstadoCarga from '../components/EstadoCarga.jsx'
import { conectarMemoria, obtenerEstadoMemoria } from '../services/memoryService.js'

const FUENTES = [
  { nombre: 'github', label: 'GitHub', tag: '01' },
  { nombre: 'obsidian', label: 'Obsidian', tag: '02' },
]

function DashboardPage() {
  const [fuentes, setFuentes] = useState([])
  const [fuenteActiva, setFuenteActiva] = useState('github')
  const [contenidoMarkdown, setContenidoMarkdown] = useState('')
  const [estadoCarga, setEstadoCarga] = useState('Cargando estado de memoria...')
  const [error, setError] = useState('')

  useEffect(() => {
    async function cargarEstado() {
      try {
        const data = await obtenerEstadoMemoria(1)
        setFuentes(data.fuentes)
        setEstadoCarga('')
      } catch (requestError) {
        setEstadoCarga('')
        setError(requestError.message)
      }
    }

    cargarEstado()
  }, [])

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')

    if (!contenidoMarkdown.trim()) {
      setError('Pega el contenido de tu memoria laboral en Markdown antes de conectar.')
      return
    }

    try {
      setEstadoCarga(`Conectando ${fuenteActiva} e indexando memoria...`)
      const data = await conectarMemoria(contenidoMarkdown, fuenteActiva, 1)
      setFuentes(data.fuentes)
      setEstadoCarga('')
    } catch (requestError) {
      setEstadoCarga('')
      setError(requestError.message)
    }
  }

  function getEstadoFuente(nombre) {
    return fuentes.find((fuente) => fuente.nombre === nombre) || null
  }

  return (
    <main className="app-shell">
      <section className="memory-grid">
        <div className="memory-grid__meta">
          <p className="memory-grid__eyebrow">Memoria laboral</p>
          <p className="memory-grid__index">02</p>
        </div>

        <div className="memory-grid__content">
          <p className="memory-grid__kicker">Fuentes conectadas</p>
          <h1 className="memory-grid__title">Memoria</h1>
          <p className="memory-grid__copy">
            Aqui conectas la memoria laboral que alimenta el contexto real del CV.
          </p>

          <div className="memory-sources" aria-label="Estado de conexiones">
            {FUENTES.map((fuente) => {
              const estado = getEstadoFuente(fuente.nombre)
              const conectado = Boolean(estado?.conectado)

              return (
                <button
                  key={fuente.nombre}
                  type="button"
                  className={`memory-source-card${fuenteActiva === fuente.nombre ? ' is-selected' : ''}`}
                  onClick={() => setFuenteActiva(fuente.nombre)}
                >
                  <div className="memory-source-card__lead">
                    <span className="memory-source-card__tag">{fuente.tag}</span>
                    <div>
                      <p className="memory-source-card__name">{fuente.label}</p>
                      <p className="memory-source-card__status">
                        {conectado ? 'Conectado' : 'No conectado'}
                      </p>
                    </div>
                  </div>

                  <div className="memory-source-card__track">
                    <span
                      className={`memory-source-card__fill ${
                        conectado
                          ? 'memory-source-card__fill--connected'
                          : 'memory-source-card__fill--idle'
                      }`}
                    />
                  </div>

                  <span
                    className={`memory-source-card__indicator ${
                      conectado
                        ? 'memory-source-card__indicator--connected'
                        : 'memory-source-card__indicator--idle'
                    }`}
                    aria-label={`${fuente.label} ${conectado ? 'conectado' : 'no conectado'}`}
                  />
                </button>
              )
            })}
          </div>

          <form className="memory-form" onSubmit={handleSubmit}>
            <label className="memory-form__label" htmlFor="memoria-markdown">
              Memoria laboral en Markdown · {fuenteActiva}
            </label>
            <textarea
              id="memoria-markdown"
              className="memory-form__textarea"
              value={contenidoMarkdown}
              onChange={(event) => setContenidoMarkdown(event.target.value)}
              placeholder="# Experiencia Laboral&#10;&#10;## Frontend Engineer | Empresa&#10;- Logro verificable..."
            />
            <button type="submit" className="job-link-form__button job-link-form__button--primary">
              Conectar fuente
            </button>
            <EstadoCarga mensaje={estadoCarga} />
            {error ? <p className="job-link-form__error">{error}</p> : null}
          </form>
        </div>
      </section>
    </main>
  )
}

export default DashboardPage
