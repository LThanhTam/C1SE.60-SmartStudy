import axios from 'axios';
import type { TokenResponse, LoginPayload, RegisterPayload, User } from '../types/auth';

export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to attach JWT token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('smartstudy_access_token');
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor to handle 401 and refresh token
apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (error.response?.status === 401 && originalRequest && !originalRequest._retry) {
      originalRequest._retry = true;
      const refreshToken = localStorage.getItem('smartstudy_refresh_token');
      if (refreshToken) {
        try {
          const res = await axios.post<TokenResponse>(`${API_BASE_URL}/auth/refresh`, {
            refresh_token: refreshToken,
          });
          const { access_token, refresh_token: newRefresh } = res.data;
          localStorage.setItem('smartstudy_access_token', access_token);
          localStorage.setItem('smartstudy_refresh_token', newRefresh);
          if (originalRequest.headers) {
            originalRequest.headers.Authorization = `Bearer ${access_token}`;
          }
          return apiClient(originalRequest);
        } catch {
          localStorage.removeItem('smartstudy_access_token');
          localStorage.removeItem('smartstudy_refresh_token');
          localStorage.removeItem('smartstudy_user');
          window.dispatchEvent(new Event('auth-logout'));
        }
      }
    }
    return Promise.reject(error);
  }
);

export const authApi = {
  login: async (payload: LoginPayload): Promise<TokenResponse> => {
    const res = await apiClient.post<TokenResponse>('/auth/login', payload);
    return res.data;
  },
  register: async (payload: RegisterPayload): Promise<User> => {
    const res = await apiClient.post<User>('/auth/register', payload);
    return res.data;
  },
  registerStudent: async (payload: any): Promise<User> => {
    const res = await apiClient.post<User>('/auth/register-student', payload);
    return res.data;
  },
  getMe: async (): Promise<User> => {
    const res = await apiClient.get<User>('/auth/me');
    return res.data;
  },
};

export const adminApi = {
  getUsers: async (role?: string, search?: string): Promise<User[]> => {
    const params = new URLSearchParams();
    if (role) params.append('role', role);
    if (search) params.append('search', search);
    const res = await apiClient.get<User[]>(`/admin/users?${params.toString()}`);
    return res.data;
  },
  updateUserRole: async (userId: string, roleName: string): Promise<User> => {
    const res = await apiClient.put<User>(`/admin/users/${userId}/role`, {
      role_name: roleName,
    });
    return res.data;
  },
  updateUserStatus: async (userId: string, isActive: boolean): Promise<User> => {
    const res = await apiClient.put<User>(`/admin/users/${userId}/status`, {
      is_active: isActive,
    });
    return res.data;
  },
};

export const courseApi = {
  getCourses: async (): Promise<any[]> => {
    const res = await apiClient.get('/courses/');
    return res.data;
  },
  createCourse: async (data: { course_code: string; title: string; description?: string; semester?: string }): Promise<any> => {
    const res = await apiClient.post('/courses/', data);
    return res.data;
  },
  enroll: async (enrollment_code: string): Promise<any> => {
    const res = await apiClient.post('/courses/enroll', { enrollment_code });
    return res.data;
  },
  getStudents: async (courseId: number): Promise<any[]> => {
    const res = await apiClient.get(`/courses/${courseId}/students`);
    return res.data;
  },
  getAnalytics: async (courseId: number): Promise<any> => {
    const res = await apiClient.get(`/courses/${courseId}/analytics`);
    return res.data;
  },
  deleteCourse: async (courseId: number): Promise<void> => {
    await apiClient.delete(`/courses/${courseId}`);
  },
};

export const documentApi = {
  getDocuments: async (courseId: number): Promise<any[]> => {
    const res = await apiClient.get(`/courses/${courseId}/documents`);
    return res.data;
  },
  getDocument: async (documentId: number): Promise<any> => {
    const res = await apiClient.get(`/documents/${documentId}`);
    return res.data;
  },
  uploadDocument: async (
    courseId: number,
    file: File,
    title?: string,
    onProgress?: (percent: number) => void
  ): Promise<any> => {
    const formData = new FormData();
    formData.append('file', file);
    if (title) formData.append('title', title);
    const res = await apiClient.post(`/courses/${courseId}/documents`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: (evt) => {
        if (onProgress && evt.total) {
          const pct = Math.min(95, Math.round((evt.loaded * 100) / evt.total));
          onProgress(pct);
        }
      },
    });
    return res.data;
  },
  reindexDocument: async (documentId: number): Promise<any> => {
    const res = await apiClient.post(`/documents/${documentId}/reindex`);
    return res.data;
  },
  downloadDocument: async (documentId: number, filename: string): Promise<void> => {
    const res = await apiClient.get(`/documents/${documentId}/download`, {
      responseType: 'blob',
    });
    const blobUrl = window.URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }));
    const link = document.createElement('a');
    link.href = blobUrl;
    link.setAttribute('download', filename || `document_${documentId}.pdf`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(blobUrl);
  },
  fetchDocumentBlobUrl: async (documentId: number): Promise<string> => {
    const res = await apiClient.get(`/documents/${documentId}/download?inline=true`, {
      responseType: 'blob',
    });
    return window.URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }));
  },
  deleteDocument: async (documentId: number): Promise<void> => {
    await apiClient.delete(`/documents/${documentId}`);
  },
};

export const chatApi = {
  getSessions: async (courseId: number): Promise<any[]> => {
    const res = await apiClient.get(`/courses/${courseId}/chat-sessions`);
    return res.data;
  },
  createSession: async (courseId: number, title?: string): Promise<any> => {
    const res = await apiClient.post(`/courses/${courseId}/chat-sessions`, { title });
    return res.data;
  },
  getMessages: async (sessionId: string): Promise<any[]> => {
    const res = await apiClient.get(`/chat-sessions/${sessionId}/messages`);
    return res.data;
  },
  sendQuery: async (sessionId: string, query: string, selected_document_ids?: number[]): Promise<any> => {
    const res = await apiClient.post(`/chat-sessions/${sessionId}/query`, {
      query,
      top_k: 4,
      selected_document_ids,
    });
    return res.data;
  },
  updateSession: async (sessionId: string, title: string): Promise<any> => {
    const res = await apiClient.patch(`/chat-sessions/${sessionId}`, { title });
    return res.data;
  },
  deleteSession: async (sessionId: string): Promise<any> => {
    await apiClient.delete(`/chat-sessions/${sessionId}`);
  },
};

export interface SubmitAnswerPayload {
  question_id: number;
  selected_option: 'A' | 'B' | 'C' | 'D' | null;
}

export const quizApi = {
  getQuizzes: async (courseId: number): Promise<any[]> => {
    const res = await apiClient.get(`/courses/${courseId}/quizzes`);
    return res.data;
  },
  generatePracticeQuiz: async (payload: {
    course_id: number;
    selected_document_ids: number[];
    num_questions: number;
    difficulty: 'easy' | 'medium' | 'hard' | 'mixed';
    title?: string;
    description?: string;
  }): Promise<any> => {
    const res = await apiClient.post('/quizzes/generate', payload);
    return res.data;
  },
  generateQuiz: async (
    courseId: number,
    title: string,
    num_questions: number = 20,
    document_ids?: number[],
    difficulty: 'easy' | 'medium' | 'hard' | 'mixed' = 'mixed'
  ): Promise<any> => {
    const res = await apiClient.post(`/courses/${courseId}/quizzes/generate`, {
      title,
      num_questions,
      document_ids,
      selected_document_ids: document_ids,
      difficulty,
    });
    return res.data;
  },
  getQuiz: async (quizId: number): Promise<any> => {
    const res = await apiClient.get(`/quizzes/${quizId}`);
    return res.data;
  },
  submitQuiz: async (
    quizId: number,
    answers: SubmitAnswerPayload[] | number[],
    duration_seconds: number = 0
  ): Promise<any> => {
    const res = await apiClient.post(`/quizzes/${quizId}/submit`, {
      answers,
      duration_seconds,
    });
    return res.data;
  },
  getQuizAttempts: async (quizId: number): Promise<any[]> => {
    const res = await apiClient.get(`/quizzes/${quizId}/attempts`);
    return res.data;
  },
  getCourseAttempts: async (courseId: number): Promise<any[]> => {
    const res = await apiClient.get(`/courses/${courseId}/quiz-attempts`);
    return res.data;
  },
  getAttemptDetail: async (attemptId: string): Promise<any> => {
    const res = await apiClient.get(`/quiz-attempts/${attemptId}`);
    return res.data;
  },
  deleteQuiz: async (quizId: number): Promise<void> => {
    await apiClient.delete(`/quizzes/${quizId}`);
  },
};
