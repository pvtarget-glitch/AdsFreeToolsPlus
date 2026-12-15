export function normalizeDelimiter(value) {
  return value === '\\t' || value === '\t' ? '\t' : value
}

export function firstBlob(blob) {
  const resultBlob = Array.isArray(blob) ? blob[0] : blob
  if (!(resultBlob instanceof Blob))
    throw new TypeError('No HEIC frame was returned')
  return resultBlob
}
