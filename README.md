Luanch Local LLC - SaaS Platform
​Welcome to the official repository for the Luanch Local LLC SaaS platform. This project is a complete, production-ready, and scalable boilerplate for a modern web application, built with a focus on performance, reliability, and developer experience.
​Company: Luanch Local LLC
​Domain: Luanchlocal.com
​Customer Service: info@luanchlocal.com
​Features
​This platform comes with all the critical features required for a modern SaaS application:
​Full User Authentication: Secure user registration, login, and JWT-based session management.
​Secure Password Recovery: A complete "Forgot Password" flow using secure tokens and email verification.
​Stripe Payment Integration: End-to-end subscription management, including a checkout session, and automated webhook handling for subscription status changes.
​Asynchronous AI Task Processing: A core AI feature that is offloaded to background workers using Celery and Redis, ensuring the user interface remains fast and responsive.
​Automated Testing: A suite of unit and integration tests for the backend API to ensure code quality and reliability.
​Complete DevOps:
​Local Development: A multi-container local environment managed with Docker Compose.
​CI/CD Pipeline: An automated deployment pipeline using GitHub Actions to deploy to Microsoft Azure.
​Infrastructure as Code: A shell script to provision all necessary Azure resources (PostgreSQL, Redis, App Services).
​Legal & Compliance: Ready-to-use templates for Terms & Conditions and a Privacy Policy.
​Local Development Setup
​To run the entire platform on your local machine, you need Docker and Docker Compose installed.
Configure Backend Environment:
​Navigate to the viralis_ai_backend/ directory.
​Copy the template file: cp .env.template .env
​Open the new .env file and fill in all the required values (generate a SECRET_KEY, add your Stripe and Replicate keys, and configure your mail server).
Configure Frontend Environment:
​Navigate to the viralis_ai_frontend/ directory.
​Copy the template file: cp .env.template .env.local
​Open the new .env.local file and add your Stripe Publishable Key.
Build and Run the Services:
​Navigate to the devops/ directory.
​Run the following command. This will build the Docker images and start all the services (backend, frontend, database, redis, and the new worker).
​<!-- end list --

