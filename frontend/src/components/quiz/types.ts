export type DifficultyOption = 'easy' | 'medium' | 'hard' | 'mixed';
export type OptionLetter = 'A' | 'B' | 'C' | 'D';

export const OPTION_LETTERS: OptionLetter[] = ['A', 'B', 'C', 'D'];

export interface IndexedDocOption {
  id: number;
  file_name: string;
  total_pages: number;
  total_chunks: number;
}

export interface ActiveQuestion {
  id: number;
  question_index: number;
  question_text: string;
  options: string[];
  topic: string;
  source_doc_name: string;
  source_document_id?: number;
  source_page_number: number;
  source_snippet?: string;
}

export interface ActiveQuiz {
  id: number;
  title: string;
  difficulty: string;
  total_questions: number;
  questions: ActiveQuestion[];
}

export interface WeakTopicAdvice {
  topic: string;
  priority: 'Cao' | 'Trung bình';
  wrong_count: number;
  total_count: number;
  error_ratio_text: string;
  documents_and_pages: string[];
  action_tip: string;
  suggested_prompt: string;
}

export interface StudyAdviceData {
  is_perfect_score: boolean;
  overall_summary: string;
  mastered_topics: string[];
  weak_topics: WeakTopicAdvice[];
  next_steps: string[];
}

export interface GradedQuestionResult {
  question_id: number;
  question_index: number;
  question_text: string;
  options: string[];
  user_answer: number;
  selected_option: OptionLetter | null;
  correct_answer: number;
  correct_option: OptionLetter;
  is_correct: boolean;
  is_unanswered: boolean;
  explanation: string;
  topic: string;
  source_doc_name: string;
  source_document_id?: number;
  source_page_number: number;
  source_snippet?: string;
}

export interface GradedAttemptResult {
  attempt_id: string;
  quiz_id: number;
  quiz_title?: string;
  score: number;
  correct_count: number;
  wrong_count: number;
  unanswered_count: number;
  total_questions: number;
  percentage: number;
  score_scale_10: number;
  grade_label: string;
  duration_seconds: number;
  study_advice: StudyAdviceData;
  results: GradedQuestionResult[];
}

export const formatDuration = (sec: number): string => {
  const mins = Math.floor(sec / 60);
  const rem = sec % 60;
  return `${String(mins).padStart(2, '0')}:${String(rem).padStart(2, '0')}`;
};
