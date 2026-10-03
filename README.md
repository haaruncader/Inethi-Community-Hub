# ComHub - iNethi Community Hub

Comhub was built for the residents of Oceanview, connecting local community members to local job opportunnities. It also serves as a platform for verified researchers to conduct surveys, workshops and studies with community participation.

This project was built with Django and MySQL as part of the CSC3003S Capstone project by me, Haarun Cader and my teammates, Ahmad Kagee and Liam Samuels. 

🔗 This is the link to the live demo: https://commhub-6.cs.uct.ac.za


## Project Structure

Below is a brief summary of what each application does⬇️

accounts: User authentication, registration, and role management 
(Community Member, Researcher, Admin). Handles the researcher 
application and admin-approval workflow.

adverts: Job listing creation, browsing, search, and applications. 
Core marketplace feature connecting job posters to applicants.

auditlog: Tracks administrative and moderation actions for 
accountability and traceability.

comhub: Core Django project settings, URL routing, and WSGI 
configuration.

contact: Contact page and general platform inquiries.

moderation: Content reporting and review tools, allowing admins to 
moderate listings and comments.

notifications: In-app notification system for user-facing alerts and 
updates.

research: Research topic publishing and discussion, including 
comments, for verified researchers.

stats: Aggregated platform statistics (e.g. job counts, user counts) 
surfaced to users.

surveys: Survey creation and participation, allowing researchers to 
gather community data.

tags: Shared tagging system used across adverts, research topics, and 
workshops.

workshops: Workshop and interview slot scheduling for researcher-led 
community events.


## Deployment Guide

If you do plan on running it there are two options. Please see below⬇️

### Option A: Docker Deployment (Recommended)

> **Prerequisite:** Ensure **Docker Desktop** is open and running on your machine.

1. **Verify Environment Files**: Ensure `.env` and `.env.docker` exist in the root directory (pre-configured with demo database credentials). I have already added it in the zip so it is plug and play.

2. **Build & Start Containers**:
In terminal, run:
   docker-compose up -d --build
   docker-compose exec web python manage.py migrate

3. **Access Application**
    Open your browser and navigate to http://localhost:8000.


### Option B: Local Python Environment
Prerequisites: Python 3.10+ and MySQL running locally on port 3306.

1. Create and Activate Virtual Environment:

    Windows:

    python -m venv venv
    .\venv\Scripts\activate
    Mac / Linux:

    python3 -m venv venv
    source venv/bin/activate

2. Install Dependencies:
    pip install -r requirements.txt

3. Apply Migrations:
    python manage.py migrate

4. Run Server:
    python manage.py runserver


Enjoy 💖