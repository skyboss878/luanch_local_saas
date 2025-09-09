import { Link } from 'react-router-dom';

const Footer = () => {
  return (
    <footer className="bg-[rgba(0,0,0,0.5)] border-t border-[var(--glass-border)] mt-20 py-12 px-4">
      <div className="max-w-7xl mx-auto text-center text-gray-400">
        <div className="mb-6">
          <Link to="/" className="text-3xl font-black gradient-text inline-block">
            Luanch Local
          </Link>
        </div>
        <p className="mb-6 max-w-md mx-auto">
          The AI-Powered Marketing SaaS Platform designed to help local businesses thrive.
        </p>
        <div className="flex justify-center items-center space-x-6 mb-8">
          <Link to="/legal/privacy-policy.html" target="_blank" className="hover:text-[var(--primary)] transition-colors">Privacy Policy</Link>
          <Link to="/legal/terms-and-conditions.html" target="_blank" className="hover:text-[var(--primary)] transition-colors">Terms of Service</Link>
          <a href="mailto:info@luanchlocal.com" className="hover:text-[var(--primary)] transition-colors">Contact</a>
        </div>
        <p className="text-sm text-gray-500">
          © {new Date().getFullYear()} Luanch Local LLC. All rights reserved.
        </p>
      </div>
    </footer>
  );
};

export default Footer;
