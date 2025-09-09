import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { jwtDecode } from 'jwt-decode';

const Navbar = ({ onLoginClick }) => {
    const [isMenuOpen, setIsMenuOpen] = useState(false);
    const navigate = useNavigate();
    const token = localStorage.getItem('token');
    const user = token ? jwtDecode(token) : null;

    const handleLogout = () => {
        localStorage.removeItem('token');
        navigate('/');
        window.location.reload();
    };

    return (
        <nav className="fixed top-0 w-full bg-[rgba(15,15,35,0.95)] backdrop-blur-xl border-b border-[var(--glass-border)] z-[1000]">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex items-center justify-between h-20">
                    <div className="flex-shrink-0">
                        <Link to="/" className="text-2xl font-black gradient-text">
                            Luanch Local
                        </Link>
                    </div>
                    <div className="hidden md:block">
                        <div className="ml-10 flex items-center space-x-4">
                            <Link to="/" className="text-white hover:text-[var(--primary)] hover:bg-[var(--glass)] px-3 py-2 rounded-md text-sm font-medium transition-colors">Home</Link>
                            {user && <Link to="/dashboard" className="text-white hover:text-[var(--primary)] hover:bg-[var(--glass)] px-3 py-2 rounded-md text-sm font-medium transition-colors">Dashboard</Link>}
                            
                            {user ? (
                                <button onClick={handleLogout} className="bg-[rgba(255,255,255,0.1)] border border-[var(--glass-border)] text-white font-medium py-2 px-4 rounded-full hover:scale-105 transition-transform">
                                    Logout
                                </button>
                            ) : (
                                <button onClick={onLoginClick} className="bg-gradient-to-r from-[var(--primary)] to-[var(--secondary)] text-white font-semibold py-2 px-5 rounded-full hover:scale-105 hover:shadow-lg hover:shadow-[rgba(0,245,255,0.4)] transition-all duration-300">
                                    Login / Sign Up
                                </button>
                            )}
                        </div>
                    </div>
                    <div className="-mr-2 flex md:hidden">
                        <button onClick={() => setIsMenuOpen(!isMenuOpen)} className="inline-flex items-center justify-center p-2 rounded-md text-gray-400 hover:text-white hover:bg-gray-700 focus:outline-none">
                            <svg className="h-6 w-6" stroke="currentColor" fill="none" viewBox="0 0 24 24">
                                {isMenuOpen ? (
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" />
                                ) : (
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 6h16M4 12h16M4 18h16" />
                                )}
                            </svg>
                        </button>
                    </div>
                </div>
            </div>
            {isMenuOpen && (
                <div className="md:hidden">
                    <div className="px-2 pt-2 pb-3 space-y-1 sm:px-3">
                        <Link to="/" className="text-gray-300 hover:bg-gray-700 hover:text-white block px-3 py-2 rounded-md text-base font-medium">Home</Link>
                        {user && <Link to="/dashboard" className="text-gray-300 hover:bg-gray-700 hover:text-white block px-3 py-2 rounded-md text-base font-medium">Dashboard</Link>}
                         {user ? (
                                <button onClick={handleLogout} className="w-full text-left text-gray-300 hover:bg-gray-700 hover:text-white block px-3 py-2 rounded-md text-base font-medium">
                                    Logout
                                </button>
                            ) : (
                                <button onClick={() => { onLoginClick(); setIsMenuOpen(false); }} className="w-full text-left text-gray-300 hover:bg-gray-700 hover:text-white block px-3 py-2 rounded-md text-base font-medium">
                                    Login / Sign Up
                                </button>
                            )}
                    </div>
                </div>
            )}
        </nav>
    );
};

export default Navbar;
