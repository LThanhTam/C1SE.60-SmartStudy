export type CanonicalDocStatus = 'uploading' | 'processing' | 'indexed' | 'failed';

export function normalizeDocStatus(docOrStatus: any): CanonicalDocStatus {
  const raw =
    typeof docOrStatus === 'string'
      ? docOrStatus
      : docOrStatus?.lifecycle_status || docOrStatus?.status || '';
  const norm = String(raw).trim().toLowerCase();
  if (norm === 'indexed') return 'indexed';
  if (norm === 'failed' || norm === 'error') return 'failed';
  if (norm === 'processing') return 'processing';
  if (norm === 'uploading' || norm === 'uploaded' || norm === 'pending') return 'uploading';
  return 'processing';
}
