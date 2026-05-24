function EstadoCarga({ mensaje }) {
  if (!mensaje) {
    return null
  }

  return (
    <div className="loading-state" role="status" aria-live="polite">
      <span className="loading-state__dot" />
      <p className="loading-state__message">{mensaje}</p>
    </div>
  )
}

export default EstadoCarga
