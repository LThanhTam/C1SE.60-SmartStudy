import React, { useState } from 'react';
import { Search, Copy, Check, GraduationCap } from 'lucide-react';

export interface StudentItem {
  id: string;
  mssv: string;
  name: string;
  email: string;
  role: string;
  date: string;
  status: string;
}

interface StudentsViewProps {
  courseCode: string;
  enrollmentCode?: string;
  students: StudentItem[];
}

export const StudentsView: React.FC<StudentsViewProps> = ({ courseCode, enrollmentCode = 'SS450A', students }) => {
  const [search, setSearch] = useState('');
  const [copiedCode, setCopiedCode] = useState(false);

  const filtered = students.filter(
    (s) =>
      s.name.toLowerCase().includes(search.toLowerCase()) ||
      s.email.toLowerCase().includes(search.toLowerCase()) ||
      s.mssv.includes(search)
  );

  const handleCopyCode = () => {
    navigator.clipboard.writeText(enrollmentCode);
    setCopiedCode(true);
    setTimeout(() => setCopiedCode(false), 2000);
  };

  return (
    <div style={{ flex: 1, overflowY: 'auto', padding: '24px 16px' }}>
      <div className="chat-container-max" style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
        {/* Header */}
        <div style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '12px',
          padding: '20px 24px',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '14px'
        }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
              <div style={{
                width: '28px',
                height: '28px',
                borderRadius: '6px',
                backgroundColor: 'var(--primary-subtle)',
                color: 'var(--primary)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}>
                <GraduationCap size={16} />
              </div>
              <h2 style={{ fontSize: '18px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                Danh Sách Sinh Viên Ghi Danh ({courseCode})
              </h2>
            </div>
            <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
              Tổng số {students.length} sinh viên đã tham gia lớp học qua Mã ghi danh
            </p>
          </div>

          {/* Quick Copy Enrollment Code */}
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '10px',
            padding: '6px 12px',
            borderRadius: '8px',
            backgroundColor: 'var(--bg-main)',
            border: '1px solid var(--border-color)'
          }}>
            <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Mã ghi danh:</span>
            <span style={{ fontFamily: 'var(--font-mono)', fontSize: '14px', fontWeight: 700, color: 'var(--primary)' }}>
              {enrollmentCode}
            </span>
            <button
              type="button"
              onClick={handleCopyCode}
              className="btn-academic btn-outline"
              style={{ padding: '3px 8px', fontSize: '11px', height: '24px' }}
              title="Sao chép mã ghi danh"
            >
              {copiedCode ? <Check size={12} className="text-emerald-500" /> : <Copy size={12} />}
            </button>
          </div>
        </div>

        {/* Search Bar */}
        <div style={{ position: 'relative' }}>
          <Search size={15} style={{ position: 'absolute', left: '12px', top: '11px', color: 'var(--text-dim)' }} />
          <input
            type="text"
            className="form-input"
            style={{ paddingLeft: '36px' }}
            placeholder="Tìm sinh viên theo họ tên, email hoặc MSSV..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        {/* Students Table */}
        <div style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '12px',
          overflow: 'hidden'
        }}>
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
              <thead>
                <tr style={{
                  borderBottom: '1px solid var(--border-color)',
                  backgroundColor: 'var(--bg-main)',
                  textAlign: 'left'
                }}>
                  <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>MSSV</th>
                  <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>HỌ VÀ TÊN</th>
                  <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>EMAIL TRƯỜNG</th>
                  <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>LỚP / VAI TRÒ</th>
                  <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>NGÀY GHI DANH</th>
                  <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>TRẠNG THÁI</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((s) => (
                  <tr key={s.id} style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                    <td style={{ padding: '12px 18px', fontFamily: 'var(--font-mono)', fontWeight: 600, color: 'var(--primary)' }}>
                      {s.mssv}
                    </td>
                    <td style={{ padding: '12px 18px', fontWeight: 500, color: 'var(--text-main)' }}>
                      {s.name}
                    </td>
                    <td style={{ padding: '12px 18px', color: 'var(--text-muted)' }}>
                      {s.email}
                    </td>
                    <td style={{ padding: '12px 18px', color: 'var(--text-dim)' }}>
                      {s.role}
                    </td>
                    <td style={{ padding: '12px 18px', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)', fontSize: '12px' }}>
                      {s.date}
                    </td>
                    <td style={{ padding: '12px 18px' }}>
                      <span style={{ color: 'var(--success-text)', fontSize: '12px', fontWeight: 500 }}>
                        ● {s.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};
