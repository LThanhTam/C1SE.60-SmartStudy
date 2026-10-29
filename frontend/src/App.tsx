import { AuthProvider } from './context/AuthContext';
import { UnifiedRAGApp } from './components/UnifiedRAGApp';

export function App() {
  return (
    <AuthProvider>
      <UnifiedRAGApp />
    </AuthProvider>
  );
}

export default App;
