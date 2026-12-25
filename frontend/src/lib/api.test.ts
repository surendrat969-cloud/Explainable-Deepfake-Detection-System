import { describe, expect, it } from 'vitest';
import { API_BASE_URL } from './api';

describe('API configuration', () => {
  it('uses a versioned /api/v1 base URL', () => {
    expect(API_BASE_URL).toMatch(/\/api\/v1$/);
  });
});
