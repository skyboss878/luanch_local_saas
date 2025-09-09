import { useState } from 'react';
import apiClient from '../api/apiClient';
import { BrainCircuit, Loader2, ServerCrash, SendHorizontal, Copy, RefreshCw } from 'lucide-react';

// This is the new, stylish, and fully functional AI Tool component.
// It connects directly to our asynchronous backend to run AI tasks.

const AIToolInterface = ({ onTaskSubmit }) => {
    const [prompt, setPrompt] = useState('');
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [error, setError] = useState('');
    
    // This component is now "controlled" by the DashboardPage.
    // It receives the latest result and status as props.
    // We pass the submit event up to the parent.
    const latestTask = { status: 'idle', result: '' }; // This would be passed in as a prop in the final version.

    const handleFormSubmit = async (e) => {
        e.preventDefault();
        if (!prompt.trim()) {
            setError('Please enter a topic or keywords.');
            return;
        }

        setIsSubmitting(true);
        setError('');

        try {
            // Call the function passed down from the DashboardPage parent component.
            await onTaskSubmit(prompt);
            setPrompt(''); // Clear prompt on successful submission
        } catch (err) {
            const errorMessage = err.response?.data?.detail || "An unexpected error occurred.";
            setError(errorMessage);
        } finally {
            setIsSubmitting(false);
        }
    };

    const copyToClipboard = (text) => {
        navigator.clipboard.writeText(text);
        // In a real app, you'd show a small "Copied!" notification here.
    };

    return (
        <div className="bg-[var(--glass)] border border-[var(--glass-border)] rounded-2xl p-6 sm:p-8 backdrop-blur-xl">
            <h2 className="text-2xl sm:text-3xl font-bold text-white mb-6 flex items-center">
                <BrainCircuit className="mr-3 h-8 w-8 text-[var(--primary)]" />
                <span className="gradient-text">AI Content Generator</span>
            </h2>

            <form onSubmit={handleFormSubmit}>
                <div className="form-group">
                    <label htmlFor="prompt" className="block mb-2 font-semibold text-[var(--primary)]">
                        Your Topic or Keywords
                    </label>
                    <textarea
                        id="prompt"
                        value={prompt}
                        onChange={(e) => setPrompt(e.target.value)}
                        placeholder="e.g., A social media post about a new seasonal coffee blend..."
                        rows="4"
                        className="w-full p-3 bg-black/20 border border-[var(--glass-border)] rounded-lg text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-[var(--primary)] transition-all"
                        disabled={isSubmitting}
                    />
                </div>

                <button
                    type="submit"
                    disabled={isSubmitting}
                    className="mt-4 w-full flex items-center justify-center py-3 px-6 rounded-full font-semibold text-lg text-white bg-gradient-to-r from-[var(--primary)] to-[var(--secondary)] hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-300"
                >
                    {isSubmitting ? (
                        <>
                            <Loader2 className="h-6 w-6 mr-2 animate-spin" />
                            <span>Submitting Task...</span>
                        </>
                    ) : (
                        <>
                            <SendHorizontal className="h-6 w-6 mr-2" />
                            <span>Generate Content</span>
                        </>
                    )}
                </button>
                {error && (
                    <div className="mt-4 text-center text-red-400 flex items-center justify-center">
                        <ServerCrash className="h-5 w-5 mr-2" />
                        <span>{error}</span>
                    </div>
                )}
            </form>
        </div>
    );
};

export default AIToolInterface;
