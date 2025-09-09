import stripe
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session

from viralis_ai_backend.app import crud
from viralis_ai_backend.app.api import deps
from viralis_ai_backend.app.core.config import settings
from viralis_ai_backend.app.db.models.user import User

# This file contains the API endpoints for handling Stripe payments and webhooks.

router = APIRouter()

# Initialize the Stripe API client with the secret key from settings.
# This ensures that all API calls to Stripe are authenticated.
stripe.api_key = settings.STRIPE_SECRET_KEY


@router.post("/create-checkout-session")
def create_checkout_session(
    *,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user)
) -> dict:
    """
    Creates a Stripe Checkout session for a user to subscribe.

    This endpoint is called when a user clicks a "Subscribe" button on the frontend.
    It checks if the user is already a Stripe customer. If not, it creates one.
    Then, it creates a Stripe Checkout session, which is a secure, hosted payment page.
    The URL of this page is returned to the frontend for redirection.
    """
    try:
        stripe_customer_id = current_user.stripe_customer_id
        # If the user is not yet a Stripe customer, create one.
        if not stripe_customer_id:
            customer = stripe.Customer.create(
                email=current_user.email,
                metadata={"user_id": current_user.id} # Link Stripe customer to our user ID
            )
            stripe_customer_id = customer.id
            # Update our user record with the new Stripe customer ID.
            crud.user.update_user(db, db_user=current_user, user_in={"stripe_customer_id": stripe_customer_id})

        # Create the Stripe Checkout Session.
        checkout_session = stripe.checkout.Session.create(
            customer=stripe_customer_id,
            payment_method_types=["card"],
            line_items=[
                {
                    "price": settings.STRIPE_PRICE_ID, # The ID of your subscription plan in Stripe
                    "quantity": 1,
                },
            ],
            mode="subscription",
            # URLs where Stripe will redirect the user after the transaction.
            success_url=f"{settings.FRONTEND_URL}/dashboard?payment_success=true",
            cancel_url=f"{settings.FRONTEND_URL}/dashboard?payment_canceled=true",
        )
        # Return the session ID, which the frontend will use to redirect the user.
        return {"sessionId": checkout_session.id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stripe-webhook")
async def stripe_webhook(request: Request, db: Session = Depends(deps.get_db)):
    """
    Handles incoming webhooks from Stripe.

    This endpoint is crucial for automation. Stripe sends events here (e.g., when a
    subscription is created, updated, or canceled). We listen for these events to keep
    our database in sync with Stripe's system, granting or revoking access to
    premium features automatically.
    """
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    event = None

    try:
        # Verify the event's signature to ensure it came from Stripe.
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError as e:
        # Invalid payload
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError as e:
        # Invalid signature
        raise HTTPException(status_code=400, detail="Invalid signature")

    # Handle the event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        stripe_customer_id = session.get("customer")
        subscription_id = session.get("subscription")
        
        # Find the user in our database via their Stripe customer ID.
        user = db.query(User).filter(User.stripe_customer_id == stripe_customer_id).first()
        if user:
            # Update the user's subscription details.
            update_data = {
                "subscription_id": subscription_id,
                "subscription_status": "active" # The subscription is now active!
            }
            crud.user.update_user(db, db_user=user, user_in=update_data)

    elif event['type'] == 'customer.subscription.deleted' or event['type'] == 'customer.subscription.updated':
        subscription = event['data']['object']
        stripe_customer_id = subscription.get("customer")
        
        user = db.query(User).filter(User.stripe_customer_id == stripe_customer_id).first()
        if user:
            # Update the user's subscription status.
            update_data = {"subscription_status": subscription.get("status")}
            crud.user.update_user(db, db_user=user, user_in=update_data)
            
    else:
        # Unexpected event type
        print('Unhandled event type {}'.format(event['type']))

    return Response(status_code=200)
