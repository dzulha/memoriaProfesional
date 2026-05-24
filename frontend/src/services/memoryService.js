const API_PREFIX = '/api'

async function requestJson(path, options = {}) {
  const response = await fetch(`${API_PREFIX}${path}`, {
    headers: {
      'Content-Type': 'application/json',
    },
    ...options,
  })

  const data = await response.json().catch(() => null)

  if (!response.ok) {
    throw new Error(data?.detail || 'No fue posible actualizar la memoria laboral.')
  }

  return data
}

export async function obtenerEstadoMemoria(usuarioId = 1) {
  return requestJson(`/usuario/${usuarioId}/memoria`)
}

export async function conectarMemoria(contenidoMarkdown, fuente, usuarioId = 1) {
  return requestJson('/usuario/memoria', {
    method: 'POST',
    body: JSON.stringify({
      usuario_id: usuarioId,
      fuente,
      contenido_markdown: contenidoMarkdown,
    }),
  })
}
