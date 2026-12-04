import { createHash, timingSafeEqual } from 'node:crypto'

// Preserve the existing trusted scheduler while managed schedules are adopted.
export function hasServiceAuthorization(request: Request, serviceKey: string): boolean {
  if (!serviceKey) return false
  const match = /^Bearer ([^\s,]+)$/.exec(request.headers.get('authorization') ?? '')
  if (!match?.[1]) return false
  const digest = (value: string) => createHash('sha256').update(value, 'utf8').digest()
  return timingSafeEqual(digest(match[1]), digest(serviceKey))
}