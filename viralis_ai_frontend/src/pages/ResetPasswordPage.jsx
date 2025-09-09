import { useState, useEffect } from 'react';
import { useLocation, Link, useNavigate } from 'react-router-dom';
import apiClient from '../api/apiClient';
import { Lock, Loader2, CheckCircle, AlertTriangle } from 'lucide-react';

// This file creates the "Reset Password" page component.

// A custom hook to easily parse URL query parameters.
function useQuery() {
  return new URLSearchParams(useLocation().search);
}

const ResetPasswordPage = () => {
  const query = useQuery();
  const navigate = useNavigate();
  const [token, setToken] = useState(null);
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [successMessage, setSuccessMessage] = useState('');

  // On component load, extract the reset token from the URL.
  useEffect(() => {
    const resetToken = query.get('token');
    if (!resetToken) {
      setError('No reset token found. Please request a new link.');
    }
    setToken(resetToken);
  }, [query]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (newPassword !== confirmPassword) {
      setError('Passwords do not match.');
      return;
    }
    if (newPassword.length < 8) {
      setError('Password must be at least 8 characters long.');
      return;
    }

    setIsLoading(true);
    setError('');
    setSuccessMessage('');

    try {
      const response = await apiClient.post('/users/reset-password', {
        token,
        new_password: newPassword,
      });
      setSuccessMessage(response.data.msg);
      // Redirect to login after a short delay on success.
      setTimeout(() => {
        navigate('/login');
      }, 3000);
    } catch (err) {
      setError(err.response?.data?.detail || 'An unexpected error occurred.');
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-900 flex flex-col justify-center items-center px-4">
      <div className="w-full max-w-md bg-white/10 backdrop-blur-sm p-8 rounded-lg shadow-lg border border-gray-700 text-white">
        <h2 className="text-3xl font-bold text-center mb-6">Reset Your Password</h2>
        
        {successMessage ? (
          <div className="text-center">
            <CheckCircle className="mx-auto h-12 w-12 text-green-400 mb-4" />
            <p className="text-lg text-gray-200">{successMessage}</p>
            <p className="text-gray-400 mt-2">Redirecting to login...</p>
          </div>
        ) : !token ? (
            <div className="text-center">
              <AlertTriangle className="mx-auto h-12 w-12 text-red-400 mb-4" />
              <p className="text-lg text-gray-200">{error}</p>
              <Link to="/forgot-password" className="mt-6 inline-block text-indigo-400 hover:text-indigo-300">
                Request a new link
              </Link>
            </div>
        ) : (
          <form onSubmit={handleSubmit}>
            <p className="text-center text-gray-300 mb-6">
              Enter your new password below.
            </p>
            <div className="mb-4">
              <label htmlFor="newPassword" className="sr-only">New Password</label>
              <div className="relative">
                 <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <Lock className="h-5 w-5 text-gray-400" />
                </div>
                <input
                  id="newPassword"
                  name="newPassword"
                  type="password"
                  required
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  className="w-full pl-10 pr-3 py-2 bg-gray-800 border border-gray-600 rounded-md focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition duration-200"
                  placeholder="New Password"
                />
              </div>
            </div>
            <div className="mb-6">
              <label htmlFor="confirmPassword" className="sr-only">Confirm New Password</label>
              <div className="relative">
                 <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <Lock className="h-5 w-5 text-gray-400" />
                </div>
                <input
                  id="confirmPassword"
                  name="confirmPassword"
                  type="password"
                  required
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  className="w-full pl-10 pr-3 py-2 bg-gray-800 border border-gray-600 rounded-md focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition duration-200"
                  placeholder="Confirm New Password"
                />
              </div>
            </div>
            
            {error && <p className="mb-4 text-sm text-center text-red-400">{error}</p>}
            
            <div>
              <button
                type="submit"
                disabled={isLoading}
                className="w-full flex justify-center py-3 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 disabled:bg-indigo-400 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
              >
                {isLoading ? (
                  <Loader2 className="h-5 w-5 animate-spin" />
                ) : (
                  'Update Password'
                )}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
};

export default ResetPasswordPage;
