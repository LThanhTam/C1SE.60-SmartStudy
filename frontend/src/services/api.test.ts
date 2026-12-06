import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import axios from 'axios';
import type { AxiosAdapter, InternalAxiosRequestConfig } from 'axios';
import {
  API_BASE_URL,
  apiClient,
  authApi,
  userApi,
  adminApi,
  documentApi,
  type DocumentPageContent,
} from './api';

describe('API service helpers & interceptors', () => {
  const originalAdapter = apiClient.defaults.adapter;

  beforeEach(() => {
    localStorage.clear();
  });

  afterEach(() => {
    apiClient.defaults.adapter = originalAdapter;
    vi.restoreAllMocks();
  });

  it('attaches Bearer Authorization header when smartstudy_access_token exists', async () => {
    localStorage.setItem('smartstudy_access_token', 'access-jwt-123');

    let capturedAuthHeader: unknown;
    let capturedUrl: string | undefined;
    const mockAdapter: AxiosAdapter = async (config: InternalAxiosRequestConfig) => {
      capturedAuthHeader = config.headers?.Authorization;
      capturedUrl = config.url;
      return {
        data: { id: 'u1', email: 'student@duytan.edu.vn', full_name: 'Student', role_id: 3, is_active: true, created_at: '2026-01-01' },
        status: 200,
        statusText: 'OK',
        headers: {},
        config,
      };
    };
    apiClient.defaults.adapter = mockAdapter;

    const me = await authApi.getMe();

    expect(capturedUrl).toBe('/auth/me');
    expect(capturedAuthHeader).toBe('Bearer access-jwt-123');
    expect(me.email).toBe('student@duytan.edu.vn');
  });

  it('omits Authorization header when no access token is stored', async () => {
    let capturedAuthHeader: unknown = 'unexpected';
    const mockAdapter: AxiosAdapter = async (config: InternalAxiosRequestConfig) => {
      capturedAuthHeader = config.headers?.Authorization;
      return {
        data: [],
        status: 200,
        statusText: 'OK',
        headers: {},
        config,
      };
    };
    apiClient.defaults.adapter = mockAdapter;

    await adminApi.getUsers();

    expect(capturedAuthHeader).toBeUndefined();
  });

  it('refreshes tokens on 401 response and retries original request with new Bearer token', async () => {
    localStorage.setItem('smartstudy_access_token', 'expired-token');
    localStorage.setItem('smartstudy_refresh_token', 'valid-refresh-token');

    const observedAuthHeaders: Array<unknown> = [];
    let attempt = 0;

    const mockAdapter: AxiosAdapter = async (config: InternalAxiosRequestConfig) => {
      attempt += 1;
      observedAuthHeaders.push(config.headers?.Authorization);
      if (attempt === 1) {
        const err = new axios.AxiosError('Unauthorized', '401', config, undefined, {
          data: { detail: 'Token expired' },
          status: 401,
          statusText: 'Unauthorized',
          headers: {},
          config,
        });
        return Promise.reject(err);
      }
      return {
        data: { id: 'u1', email: 'lecturer@duytan.edu.vn', full_name: 'Lecturer', role_id: 2, is_active: true, created_at: '2026-01-01' },
        status: 200,
        statusText: 'OK',
        headers: {},
        config,
      };
    };
    apiClient.defaults.adapter = mockAdapter;

    const postSpy = vi.spyOn(axios, 'post').mockResolvedValueOnce({
      data: {
        access_token: 'fresh-access-token',
        refresh_token: 'fresh-refresh-token',
        token_type: 'bearer',
        user: { id: 'u1', email: 'lecturer@duytan.edu.vn', full_name: 'Lecturer', role_id: 2, is_active: true, created_at: '2026-01-01' },
      },
    });

    const user = await authApi.getMe();

    expect(postSpy).toHaveBeenCalledWith(`${API_BASE_URL}/auth/refresh`, {
      refresh_token: 'valid-refresh-token',
    });
    expect(observedAuthHeaders).toEqual(['Bearer expired-token', 'Bearer fresh-access-token']);
    expect(localStorage.getItem('smartstudy_access_token')).toBe('fresh-access-token');
    expect(localStorage.getItem('smartstudy_refresh_token')).toBe('fresh-refresh-token');
    expect(user.email).toBe('lecturer@duytan.edu.vn');
  });

  it('clears auth storage and dispatches auth-logout event when refresh fails on 401', async () => {
    localStorage.setItem('smartstudy_access_token', 'expired-token');
    localStorage.setItem('smartstudy_refresh_token', 'bad-refresh-token');
    localStorage.setItem('smartstudy_user', JSON.stringify({ id: 'u1' }));

    const logoutListener = vi.fn();
    window.addEventListener('auth-logout', logoutListener);

    apiClient.defaults.adapter = async (config: InternalAxiosRequestConfig) => {
      const err = new axios.AxiosError('Unauthorized', '401', config, undefined, {
        data: { detail: 'Expired' },
        status: 401,
        statusText: 'Unauthorized',
        headers: {},
        config,
      });
      return Promise.reject(err);
    };

    vi.spyOn(axios, 'post').mockRejectedValueOnce(new Error('Invalid refresh token'));

    await expect(authApi.getMe()).rejects.toThrow();

    expect(localStorage.getItem('smartstudy_access_token')).toBeNull();
    expect(localStorage.getItem('smartstudy_refresh_token')).toBeNull();
    expect(localStorage.getItem('smartstudy_user')).toBeNull();
    expect(logoutListener).toHaveBeenCalledTimes(1);

    window.removeEventListener('auth-logout', logoutListener);
  });

  it('builds adminApi.getUsers query parameters cleanly', async () => {
    let capturedUrl = '';
    apiClient.defaults.adapter = async (config: InternalAxiosRequestConfig) => {
      capturedUrl = config.url || '';
      return {
        data: [],
        status: 200,
        statusText: 'OK',
        headers: {},
        config,
      };
    };

    await adminApi.getUsers('LECTURER', 'hong');
    expect(capturedUrl).toBe('/admin/users?role=LECTURER&search=hong');

    await adminApi.getUsers();
    expect(capturedUrl).toBe('/admin/users?');
  });

  it('getDocumentPageContent requests /documents/{id}/pages/{page} and returns full untruncated page content', async () => {
    localStorage.setItem('smartstudy_access_token', 'doc-token');
    const longFullText = 'Page 4 start. ' + 'Detailed software architecture content. '.repeat(40) + 'Page 4 end.';
    const payload: DocumentPageContent = {
      document_id: 42,
      document_name: 'Architecture_Slides.pdf',
      page_number: 4,
      total_pages: 18,
      full_text: longFullText,
      char_count: longFullText.length,
      source: 'pdf_file',
    };

    let capturedConfig: InternalAxiosRequestConfig | undefined;
    apiClient.defaults.adapter = async (config: InternalAxiosRequestConfig) => {
      capturedConfig = config;
      return {
        data: payload,
        status: 200,
        statusText: 'OK',
        headers: {},
        config,
      };
    };

    const result = await documentApi.getDocumentPageContent(42, 4);

    expect(capturedConfig?.method).toBe('get');
    expect(capturedConfig?.url).toBe('/documents/42/pages/4');
    expect(capturedConfig?.headers?.Authorization).toBe('Bearer doc-token');
    expect(result).toEqual(payload);
    expect(result.full_text).toBe(longFullText);
    expect(result.char_count).toBe(longFullText.length);
  });

  it('getDocumentPageContent propagates API error responses without swallowing them', async () => {
    apiClient.defaults.adapter = async (config: InternalAxiosRequestConfig) => {
      const err = new axios.AxiosError('Not Found', '404', config, undefined, {
        data: { detail: 'Trang 99 vượt quá tổng số trang (12)' },
        status: 404,
        statusText: 'Not Found',
        headers: {},
        config,
      });
      return Promise.reject(err);
    };

    await expect(documentApi.getDocumentPageContent(7, 99)).rejects.toMatchObject({
      response: {
        status: 404,
        data: { detail: 'Trang 99 vượt quá tổng số trang (12)' },
      },
    });
  });

  it('fetchDocumentBlobUrl requests inline PDF download and returns created object URL', async () => {
    const createObjectUrlSpy = vi
      .spyOn(window.URL, 'createObjectURL')
      .mockReturnValue('blob:http://localhost/pdf-42');

    let capturedConfig: InternalAxiosRequestConfig | undefined;
    apiClient.defaults.adapter = async (config: InternalAxiosRequestConfig) => {
      capturedConfig = config;
      return {
        data: new Uint8Array([37, 80, 68, 70]),
        status: 200,
        statusText: 'OK',
        headers: {},
        config,
      };
    };

    const blobUrl = await documentApi.fetchDocumentBlobUrl(42);

    expect(capturedConfig?.url).toBe('/documents/42/download?inline=true');
    expect(capturedConfig?.responseType).toBe('blob');
    expect(createObjectUrlSpy).toHaveBeenCalledTimes(1);
    expect(blobUrl).toBe('blob:http://localhost/pdf-42');
  });

  it('userApi.getMe and userApi.updateMe call /users/me endpoints cleanly', async () => {
    localStorage.setItem('smartstudy_access_token', 'profile-jwt');
    const calls: Array<{ method?: string; url?: string; data?: string }> = [];

    apiClient.defaults.adapter = async (config: InternalAxiosRequestConfig) => {
      calls.push({ method: config.method, url: config.url, data: config.data });
      return {
        data: {
          id: 'u-prof',
          email: 'student@duytan.edu.vn',
          full_name: 'Tên Mới',
          role_id: 3,
          is_active: true,
          created_at: '2026-09-01T00:00:00Z',
          role: { id: 3, name: 'STUDENT' },
        },
        status: 200,
        statusText: 'OK',
        headers: {},
        config,
      };
    };

    const me = await userApi.getMe();
    expect(me.email).toBe('student@duytan.edu.vn');
    const upd = await userApi.updateMe({ full_name: 'Tên Mới', phone: '0905123456' });
    expect(upd.full_name).toBe('Tên Mới');
    expect(calls[0]).toMatchObject({ method: 'get', url: '/users/me' });
    expect(calls[1]).toMatchObject({ method: 'patch', url: '/users/me' });
  });

  it('does not trigger /auth/refresh when /auth/login returns 401 with a stale refresh token', async () => {
    localStorage.setItem('smartstudy_refresh_token', 'stale-refresh-token');
    const postSpy = vi.spyOn(axios, 'post');

    apiClient.defaults.adapter = async (config: InternalAxiosRequestConfig) => {
      const err = new axios.AxiosError('Unauthorized', '401', config, undefined, {
        data: { detail: 'Incorrect email or password' },
        status: 401,
        statusText: 'Unauthorized',
        headers: {},
        config,
      });
      return Promise.reject(err);
    };

    await expect(authApi.login({ email: 'bad@duytan.edu.vn', password: 'wrong' })).rejects.toThrow();
    expect(postSpy).not.toHaveBeenCalled();
  });

  it('deduplicates concurrent 401 refreshes into a single /auth/refresh request', async () => {
    localStorage.setItem('smartstudy_access_token', 'expired-token');
    localStorage.setItem('smartstudy_refresh_token', 'valid-refresh-token');

    apiClient.defaults.adapter = async (config: InternalAxiosRequestConfig) => {
      if (config.headers?.Authorization === 'Bearer expired-token') {
        const err = new axios.AxiosError('Unauthorized', '401', config, undefined, {
          data: { detail: 'Token expired' },
          status: 401,
          statusText: 'Unauthorized',
          headers: {},
          config,
        });
        return Promise.reject(err);
      }
      return {
        data: { id: 'u1', email: 'student@duytan.edu.vn', full_name: 'Student', role_id: 3, is_active: true, created_at: '2026-01-01' },
        status: 200,
        statusText: 'OK',
        headers: {},
        config,
      };
    };

    const postSpy = vi.spyOn(axios, 'post').mockResolvedValueOnce({
      data: {
        access_token: 'new-shared-token',
        refresh_token: 'new-shared-refresh',
        token_type: 'bearer',
        user: { id: 'u1', email: 'student@duytan.edu.vn', full_name: 'Student', role_id: 3, is_active: true, created_at: '2026-01-01' },
      },
    });

    const [r1, r2] = await Promise.all([authApi.getMe(), userApi.getMe()]);
    expect(postSpy).toHaveBeenCalledTimes(1);
    expect(r1.email).toBe('student@duytan.edu.vn');
    expect(r2.email).toBe('student@duytan.edu.vn');
  });
});
