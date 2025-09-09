import { useState, useEffect, useCallback } from 'react';
import { jwtDecode } from 'jwt-decode';
import apiClient from '../api/apiClient';
import { Loader2, ServerCrash, CheckCircle } from 'lucide-react';

// Import the new, stylish components we have built
import SubscriptionManager from '../components/SubscriptionManager';
import AIToolInterface from '../components/AIToolInterface';

// This is the final, redesigned Dashboard Page.

const DashboardPage = () => {
    const [user, setUser] = useState(null);
    const [taskHistory, setTaskHistory] = useState([]);
    const [isHistoryLoading, setIsHistoryLoading] = useState(true);
    const [error, setError] = useState('');

    const fetchTaskHistory = useCallback(async () => {
        if (!user) return;
        try {
            const response = await apiClient.get('/ai_tasks/');
            // Sort tasks by creation date, newest first
            const sortedTasks = response.data.sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
            setTaskHistory(sortedTasks);
        } catch (err) {
            console.error("Failed to fetch task history:", err);
            setError("Could not load task history.");
        } finally {
            setIsHistoryLoading(false);
        }
    }, [user]);

    // Effect for fetching initial user data
    useEffect(() => {
        const token = localStorage.getItem('token');
        if (token) {
            try {
                const decodedToken = jwtDecode(token);
                const fetchUserData = async () => {
                    try {
                        const response = await apiClient.get(`/users/${decodedToken.sub}`);
                        setUser(response.data);
                    } catch (err) {
                        console.error("Failed to fetch user data:", err);
                        setError("Could not load your profile.");
                    }
                };
                fetchUserData();
            } catch (e) {
                console.error("Invalid token:", e);
                // Handle invalid token, e.g., by logging out
            }
        } else {
            // Handle case where there is no token
            setIsHistoryLoading(false);
        }
    }, []);

    // Effect for fetching initial history once user is loaded
    useEffect(() => {
        if (user) {
            fetchTaskHistory();
        }
    }, [user, fetchTaskHistory]);

    // Effect for polling for updates on pending tasks
    useEffect(() => {
        const hasPendingTasks = taskHistory.some(task => task.status === 'pending');
        if (!hasPendingTasks) return;

        const intervalId = setInterval(fetchTaskHistory, 5000); // Poll every 5 seconds

        return () => clearInterval(intervalId); // Cleanup on unmount
    }, [taskHistory, fetchTaskHistory]);


    // This function is passed down to the AIToolInterface component
    const handleTaskSubmit = async (prompt) => {
        try {
            await apiClient.post('/ai_tasks/run', { prompt });
            fetchTaskHistory(); // Refresh history immediately to show the new pending task
        } catch (err) {
            // Re-throw the error so the child component can display it
            throw err;
        }
    };

    if (!user) {
        return (
            <div className="flex justify-center items-center min-h-screen bg-gray-900 text-white">
                <Loader2 className="h-12 w-12 animate-spin text-[var(--primary)]" />
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-gradient-to-br from-[var(--dark)] via-[var(--darker)] to-[var(--darkest)] text-white pt-28 pb-12 px-4 sm:px-6 lg:px-8">
            <div className="max-w-7xl mx-auto">
                <h1 className="text-3xl sm:text-4xl font-bold mb-8">Welcome back, <span className="gradient-text">{user.email}</span>!</h1>

                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 items-start">
                    {/* Main Content Area: AI Tool and Subscription */}
                    <div className="lg:col-span-2 space-y-8">
                        <AIToolInterface onTaskSubmit={handleTaskSubmit} />
                        <SubscriptionManager user={user} />
                    </div>

                    {/* Sidebar: Task History */}
                    <div className="bg-[var(--glass)] border border-[var(--glass-border)] rounded-2xl p-6 backdrop-blur-xl">
                        <h2 className="text-2xl font-bold text-white mb-4">Task History</h2>
                        {isHistoryLoading && taskHistory.length === 0 ? (
                            <div className="flex justify-center items-center py-10"><Loader2 className="h-6 w-6 animate-spin text-[var(--primary)]" /></div>
                        ) : taskHistory.length > 0 ? (
                            <ul className="space-y-4 max-h-[800px] overflow-y-auto pr-2 -mr-2">
                                {taskHistory.map((task) => (
                                    <li key={task.id} className="p-4 bg-black/20 rounded-lg border border-[var(--glass-border)] transition-all duration-300">
                                        <p className="font-semibold text-[var(--primary)] break-words">Prompt:</p>
                                        <p className="text-gray-300 mb-3 break-words">{task.prompt}</p>
                                        <div className="flex items-center text-sm">
                                            {task.status === 'completed' && <CheckCircle className="h-5 w-5 mr-2 text-green-400" />}
                                            {task.status === 'pending' && <Loader2 className="h-5 w-5 mr-2 text-yellow-400 animate-spin" />}
                                            {task.status === 'failed' && <ServerCrash className="h-5 w-5 mr-2 text-red-400" />}
                                            <span className="font-semibold capitalize">{task.status}</span>
                                        </div>
                                        {task.status === 'completed' && (
                                            <div className="mt-2 pt-2 border-t border-[var(--glass-border)]">
                                                <p className="font-semibold text-green-400 break-words">Result:</p>
                                                <p className="text-gray-300 break-words whitespace-pre-wrap">{task.result}</p>
                                            </div>
                                        )}
                                        {task.status === 'failed' && (
                                            <div className="mt-2 pt-2 border-t border-[var(--glass-border)]">
                                                <p className="font-semibold text-red-400 break-words">Error:</p>
                                                <p className="text-red-300 text-xs break-words">{task.result}</p>
                                            </div>
                                        )}
                                    </li>
                                ))}
                            </ul>
                        ) : (
                            <p className="text-gray-400 text-center py-10">You haven't generated any content yet.</p>
                        )}
                    </div>
                </div>
                {error && <p className="mt-8 text-center text-red-400">{error}</p>}
            </div>
        </div>
    );
};

export default DashboardPage;
