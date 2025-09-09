import { Link } from 'react-router-dom';

const Hero = ({ onLoginClick }) => {
    return (
        <section className="relative min-h-screen flex items-center justify-center text-center p-4 overflow-hidden">
            <div className="absolute inset-0 bg-[url('data:image/svg+xml,<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 100 100\"><defs><pattern id=\"grid\" width=\"10\" height=\"10\" patternUnits=\"userSpaceOnUse\"><path d=\"M 10 0 L 0 0 0 10\" fill=\"none\" stroke=\"rgba(0,245,255,0.1)\" stroke-width=\"0.5\"/></pattern></defs><rect width=\"100%\" height=\"100%\" fill=\"url(%23grid)\"/></svg>')] animate-[float_20s_ease-in-out_infinite]"></div>
            <div className="relative z-10 max-w-4xl">
                <h1 className="text-4xl sm:text-6xl lg:text-7xl font-black tracking-tight mb-4 gradient-text">
                    The Future of AI Marketing is Here
                </h1>
                <p className="text-lg sm:text-xl lg:text-2xl text-gray-300 mb-8 max-w-2xl mx-auto">
                    Automate your marketing with cutting-edge AI tools. Generate content, manage campaigns, and scale your business with the power of artificial intelligence.
                </p>
                <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
                    <button onClick={onLoginClick} className="w-full sm:w-auto bg-gradient-to-r from-[var(--primary)] to-[var(--secondary)] text-white font-semibold py-3 px-8 rounded-full text-lg shadow-[0_0_20px_rgba(0,245,255,0.3)] hover:shadow-[0_0_40px_rgba(0,245,255,0.6)] hover:scale-105 transition-all duration-300">
                        Get Started Free
                    </button>
                </div>
            </div>
        </section>
    );
};

export default Hero;
