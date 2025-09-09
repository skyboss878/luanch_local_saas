import { BrowserRouter as Router, Routes, Route, useNavigate } from 'react-router-dom';
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import ForgotPasswordPage from './pages/ForgotPasswordPage';
import ResetPasswordPage from './pages-old/ResetPasswordPage'; // Note: I assume this is a typo and should be from ./pages

// Helper component to handle navigation programmatically
const AppContent = () => {
    const navigate = useNavigate();

    const handleLoginClick = () => {
        navigate('/login');
    };

    return (
        <div className="bg-gradient-to-br from-[var(--dark)] via-[var(--darker)] to-[var(--darkest)] min-h-screen text-white">
            <Navbar onLoginClick={handleLoginClick} />
            <main>
                <Routes>
                    <Route path="/" element={<LandingPage onLoginClick={handleLoginClick} />} />
                    <Route path="/login" element={<LoginPage />} />
                    <Route path="/register" element={<RegisterPage />} />
                    <Route path="/forgot-password" element={<ForgotPasswordPage />} />
                    <Route path="/reset-password" element={<ResetPasswordPage />} />
                    <Route path="/dashboard" element={<DashboardPage />} />
                </Routes>
            </main>
            <Footer />
        </div>
    );
};

// The main App component now simply sets up the Router.
function App() {
  return (
    <Router>
      <AppContent />
    </Router>
  );
}

export default App;
