const API_PREFIX = '/api'

async function requestJson(path, options) {
  const response = await fetch(`${API_PREFIX}${path}`, {
    headers: {
      'Content-Type': 'application/json',
    },
    ...options,
  })

  const data = await response.json().catch(() => null)

  if (!response.ok) {
    const message = data?.detail || 'Ocurrio un error al comunicarse con la API.'
    throw new Error(message)
  }

  return data
}

export async function analizarVacante(url) {
  return requestJson('/vacante/analizar', {
    method: 'POST',
    body: JSON.stringify({ url }),
  })
}

export async function generarCv(urlVacante, usuarioId = 1) {
  return requestJson('/cv/generar', {
    method: 'POST',
    body: JSON.stringify({
      url_vacante: urlVacante,
      usuario_id: usuarioId,
    }),
  })
}
