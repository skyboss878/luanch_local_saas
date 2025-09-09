import { useState } from 'react';
import { loadStripe } from '@stripe/stripe-js';
import apiClient from '../api/apiClient';
import { CreditCard, Zap } from 'lucide-react';

// This file creates the React component that manages a user's subscription.

// Load the Stripe.js library asynchronously.
// It's best practice to load Stripe outside of a component's render to avoid
// recreating the Stripe object on every render. Your publishable key is public
// and safe to include here.
const stripePromise = loadStripe(import.meta.env.VITE_STRIPE_PUBLISHABLE_KEY);

const SubscriptionManager = ({ user }) => {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  // This function is called when the user clicks the "Subscribe" button.
  const handleSubscribeClick = async () => {
    setIsLoading(true);
    setError(null);
    try {
      // 1. Request a checkout session ID from our backend API.
      // The backend will communicate with Stripe to create this secure session.
      const response = await apiClient.post('/payments/create-checkout-session');
      const { sessionId } = response.data;

      // 2. Get the Stripe.js instance.
      const stripe = await stripePromise;

      // 3. Redirect the user to Stripe's secure, hosted checkout page.
      // Stripe handles all the payment details from this point.
      const { error } = await stripe.redirectToCheckout({
        sessionId,
      });

      // 4. If there's an error during the redirect (e.g., network issue),
      // it will be caught here and displayed to the user.
      if (error) {
        setError(error.message);
      }
    } catch (err) {
      console.error('Subscription error:', err);
      setError('Could not initiate subscription. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  // Conditionally render the UI based on the user's subscription status.
  const isSubscribed = user?.subscription_status === 'active';

  return (
    <div className="bg-white/10 backdrop-blur-sm p-6 rounded-lg shadow-lg border border-gray-700 w-full max-w-md text-center">
      <h2 className="text-2xl font-bold text-white mb-2">Subscription Status</h2>
      <p className={`text-lg font-semibold mb-6 ${isSubscribed ? 'text-green-400' : 'text-yellow-400'}`}>
        {isSubscribed ? 'Pro Plan Active' : 'Free Plan'}
      </p>

      {isSubscribed ? (
        <div className="text-center">
          <p className="text-gray-300">
            Thank you for subscribing! You have full access to all features.
          </p>
          {/* In a real app, you would add a button here to manage the subscription,
              which would redirect to the Stripe Customer Portal. */}
        </div>
      ) : (
        <div className="text-center">
          <p className="text-gray-300 mb-6">
            Upgrade to the Pro Plan for unlimited AI tasks and priority support.
          </p>
          <button
            onClick={handleSubscribeClick}
            disabled={isLoading}
            className="w-full inline-flex items-center justify-center px-6 py-3 border border-transparent text-base font-medium rounded-md text-white bg-indigo-600 hover:bg-indigo-700 disabled:bg-indigo-400 disabled:cursor-not-allowed focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 transition-all duration-300 ease-in-out transform hover:scale-105"
          >
            {isLoading ? (
              <>
                <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Processing...
              </>
            ) : (
              <>
                <Zap className="mr-2 -ml-1 h-5 w-5" />
                Upgrade to Pro
              </>
            )}
          </button>
        </div>
      )}
      {error && <p className="mt-4 text-sm text-red-400">{error}</p>}
    </div>
  );
};

export default SubscriptionManager;
