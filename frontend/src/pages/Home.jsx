import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import EstadoCarga from '../components/EstadoCarga.jsx'
import UrlInput from '../components/UrlInput.jsx'
import { analizarVacante, generarCv } from '../services/cvService.js'

function esUrlValida(valor) {
  if (!valor.trim()) {
    return false
  }

  try {
    const url = new URL(valor)
    return url.protocol === 'http:' || url.protocol === 'https:'
  } catch {
    return false
  }
}

function Home() {
  const navigate = useNavigate()
  const [urlVacante, setUrlVacante] = useState('')
  const [estadoCarga, setEstadoCarga] = useState('')
  const [error, setError] = useState('')

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')

    if (!esUrlValida(urlVacante)) {
      setEstadoCarga('')
      setError('Pega una URL valida de la vacante para continuar.')
      return
    }

    try {
      setEstadoCarga('Analizando vacante...')
      await analizarVacante(urlVacante)

      setEstadoCarga('Generando CV...')
      const resultadoCv = await generarCv(urlVacante, 1)

      setEstadoCarga('')
      navigate('/resultado', {
        state: {
          cv_markdown: resultadoCv.cv_markdown,
          postulacion_id: resultadoCv.postulacion_id,
        },
      })
    } catch (requestError) {
      setEstadoCarga('')
      setError(
        requestError.message ||
          'No pudimos procesar la vacante. Intenta de nuevo en un momento.',
      )
    }
  }

  return (
    <main className="app-shell">
      <section className="hero-grid">
        <div className="hero-grid__meta">
          <p className="hero-grid__eyebrow">CV inteligente adaptativo</p>
          <p className="hero-grid__index">01</p>
        </div>

        <div className="hero-grid__content">
          <p className="hero-grid__kicker">Generacion editorial de CV</p>
          <h1 className="hero-grid__title">CV Atelier</h1>
          <p className="hero-grid__copy">
            Analiza la vacante, cruza el contexto de tu memoria laboral y prepara un CV
            ajustado al rol.
          </p>

          <form className="job-link-form" onSubmit={handleSubmit}>
            <UrlInput
              id="job-link"
              label="URL de la vacante"
              name="job-link"
              onChange={(event) => setUrlVacante(event.target.value)}
              placeholder="https://empresa.com/vacante/frontend-engineer"
              value={urlVacante}
            />

            <button
              type="submit"
              className="job-link-form__button job-link-form__button--primary"
              disabled={Boolean(estadoCarga)}
            >
              Generar CV
            </button>

            <EstadoCarga mensaje={estadoCarga} />

            {error ? <p className="job-link-form__error">{error}</p> : null}
          </form>
        </div>
      </section>
    </main>
  )
}

export default Home
