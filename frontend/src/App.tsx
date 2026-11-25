import { AuthProvider } from './context/AuthContext';
import { ThemeProvider } from './context/ThemeContext';
import { UnifiedRAGApp } from './components/UnifiedRAGApp';

export function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <UnifiedRAGApp />
      </AuthProvider>
    </ThemeProvider>
  );
}

export default App;
