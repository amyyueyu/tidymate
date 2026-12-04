import { describe, it, expect } from 'vitest'
import { hasServiceAuthorization } from '../../supabase/functions/process-email-queue/auth'

describe('email scheduler authorization', () => {
  const request = (header?: string) => new Request('https://example.test', {
    headers: header ? { Authorization: header } : {},
  })
  it('rejects callers with no authorization', () => {
    expect(hasServiceAuthorization(request(), 'test-only-key')).toBe(false)
  })
  it('rejects ordinary user and forged credentials', () => {
    expect(hasServiceAuthorization(request('Bearer user-token'), 'test-only-key')).toBe(false)
  })
  it('allows the existing trusted scheduler', () => {
    expect(hasServiceAuthorization(request('Bearer test-only-key'), 'test-only-key')).toBe(true)
  })
  it('fails closed when configuration is missing', () => {
    expect(hasServiceAuthorization(request('Bearer user-token'), '')).toBe(false)
  })
})