export type RoleName = 'ADMIN' | 'LECTURER' | 'STUDENT';

export interface Role {
  id: number;
  name: RoleName;
  description?: string;
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  role_id: number;
  is_active: boolean;
  created_at: string;
  role?: Role;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: User;
}

export interface LoginPayload {
  email: string;
  password: string;
}

export interface RegisterPayload {
  email: string;
  full_name: string;
  password: string;
  role_name?: RoleName;
}

export interface StudentRegisterPayload {
  email: string;
  full_name: string;
  mssv: string;
  phone?: string;
  student_class?: string;
  password: string;
  enrollment_code?: string;
}

export interface Course {
  id: number;
  course_code: string;
  title: string;
  description?: string;
  semester: string;
  enrollment_code: string;
  creator_id: string;
  created_at: string;
  total_students?: number;
  total_documents?: number;
}

export interface DocumentItem {
  id: number;
  course_id: number;
  uploader_id: string;
  title: string;
  file_name: string;
  file_size: number;
  mime_type: string;
  total_pages: number;
  total_chunks: number;
  status: 'UPLOADED' | 'PROCESSING' | 'INDEXED' | 'FAILED';
  error_message?: string;
  created_at: string;
}

export interface Citation {
  document_name: string;
  page_number: number;
  snippet: string;
  similarity_score?: number;
}

export interface ChatMessage {
  id: string;
  session_id: string;
  role: 'user' | 'assistant';
  content: string;
  citations: Citation[];
  has_insufficient_info: boolean;
  created_at: string;
}

export interface ChatSession {
  id: string;
  course_id: number;
  user_id: string;
  title: string;
  created_at: string;
}

export interface QuizQuestion {
  id: number;
  quiz_id: number;
  question_text: string;
  options: string[];
  explanation?: string;
  source_document?: string;
  source_page?: number;
}

export interface Quiz {
  id: number;
  course_id: number;
  creator_id: string;
  title: string;
  description?: string;
  total_questions: number;
  created_at: string;
  questions?: QuizQuestion[];
}

export interface QuestionResult {
  question_id: number;
  question_text: string;
  options: string[];
  user_answer: number;
  correct_answer: number;
  is_correct: boolean;
  explanation: string;
  source_document?: string;
  source_page?: number;
}

export interface QuizResult {
  attempt_id: string;
  quiz_id: number;
  score: number;
  total_questions: number;
  percentage: number;
  duration_seconds?: number;
  results: QuestionResult[];
}

export interface QuizAttempt {
  id: string;
  quiz_id: number;
  quiz_title: string;
  score: number;
  total_questions: number;
  percentage: number;
  duration_seconds?: number;
  completed_at: string;
}
