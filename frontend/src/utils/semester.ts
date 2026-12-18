export const SEMESTER_TERMS = ['Học kỳ 1', 'Học kỳ 2', 'Học kỳ hè'] as const;
export type SemesterTerm = (typeof SEMESTER_TERMS)[number];

export const DEFAULT_ACADEMIC_YEAR = 2026;
export const DEFAULT_SEMESTER_TERM: SemesterTerm = 'Học kỳ 1';

const BASE_ACADEMIC_YEARS = [2024, 2025, 2026, 2027, 2028, 2029, 2030];

export function getAcademicYears(selectedYear?: number): number[] {
  const years = new Set<number>(BASE_ACADEMIC_YEARS);
  if (typeof selectedYear === 'number' && Number.isFinite(selectedYear)) {
    years.add(selectedYear);
  }
  return Array.from(years).sort((a, b) => a - b);
}

export function parseSemesterString(value?: string): { term: SemesterTerm; year: number } {
  const raw = (value || '').trim();
  const yearMatch = raw.match(/\b(20\d{2})\b/);
  const year = yearMatch ? Number(yearMatch[1]) : DEFAULT_ACADEMIC_YEAR;

  let term: SemesterTerm = DEFAULT_SEMESTER_TERM;
  if (/hè|\bhe\b|summer|k[ìỳ]\s*3|hk\s*3/i.test(raw)) {
    term = 'Học kỳ hè';
  } else if (/k[ìỳ]\s*2|hk\s*2|\b2\b/i.test(raw)) {
    term = 'Học kỳ 2';
  }

  return { term, year };
}

export function formatSemesterString(term: SemesterTerm, year: number): string {
  return `${term} - ${year}`;
}
