import React, { useState } from 'react';
import { Eye, EyeOff } from 'lucide-react';

export interface PasswordInputProps extends Omit<React.InputHTMLAttributes<HTMLInputElement>, 'type'> {
  showLabel?: string;
  hideLabel?: string;
}

/**
 * Reusable password field with an accessible show/hide toggle button.
 */
export const PasswordInput: React.FC<PasswordInputProps> = ({
  showLabel = 'Hiện mật khẩu',
  hideLabel = 'Ẩn mật khẩu',
  className,
  style,
  ...inputProps
}) => {
  const [visible, setVisible] = useState(false);
  const toggleLabel = visible ? hideLabel : showLabel;

  return (
    <div style={{ position: 'relative' }}>
      <input
        {...inputProps}
        type={visible ? 'text' : 'password'}
        className={className ? `form-input ${className}` : 'form-input'}
        style={{ paddingRight: '40px', ...style }}
      />
      <button
        type="button"
        onClick={() => setVisible((v) => !v)}
        aria-label={toggleLabel}
        aria-pressed={visible}
        title={toggleLabel}
        style={{
          position: 'absolute',
          right: '10px',
          top: '50%',
          transform: 'translateY(-50%)',
          background: 'none',
          border: 'none',
          color: 'var(--text-dim)',
          cursor: 'pointer',
          padding: '4px',
          display: 'inline-flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        {visible ? <EyeOff size={15} /> : <Eye size={15} />}
      </button>
    </div>
  );
};
