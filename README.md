# Dynamic Form Builder & Response Management System

A full-stack web application for creating dynamic forms, managing form fields, collecting responses, viewing submissions, analyzing response data, and exporting reports.

The system is designed to provide a flexible form-building experience where administrators can create forms with different field types, publish them, collect responses, and monitor the submitted data through dashboards and analytics.

---

## Project Overview

The Dynamic Form Builder & Response Management System consists of two major parts:

- **Backend:** REST API built with FastAPI and SQLAlchemy
- **Frontend:** React-based web application for interacting with the backend

The application supports the complete lifecycle of a dynamic form:

```text
User Authentication
       ↓
Form Creation
       ↓
Add Dynamic Fields
       ↓
Publish Form
       ↓
Collect Responses
       ↓
Validate Responses
       ↓
View Submitted Responses
       ↓
Analytics
       ↓
Export Reports


Key Features
Authentication & Authorization
User registration
User login
Password hashing
JWT-based authentication
Authenticated API requests
Admin role support
Role-based authorization
Protected form management operations
Protected response management operations
Dynamic Form Builder

Users can create forms dynamically without hardcoding the form structure.

Each form can contain multiple fields with different configurations.

Supported Field Types
Text
Email
Number
Textarea
Dropdown
Radio
Checkbox
Rating
Date
File upload

The form builder supports:

Field labels
Placeholders
Help text / descriptions
Required fields
Field ordering
Default values
Validation rules
Conditional logic
Dropdown/radio/checkbox options
Field visibility
Form Management

Forms support:

Create form
Get form
List forms
Update form
Delete form
Publish form
Activate/deactivate form
Public submission
Response editing
Form versioning

Each form is associated with a version.

This allows the form structure to evolve while maintaining a clear relationship between forms, versions, fields, and responses.

Form Versioning

The system uses versioned forms.

The main relationship is:

User
  ↓
Form
  ↓
Form Version
  ↓
Form Fields
  ↓
Field Options

A form starts with a version and fields are associated with that version.

The latest version is used when processing and displaying the current form.

Response Management

Users can submit responses to published forms.

The response system supports:

Public form submissions
Authenticated submissions
Response validation
Required field validation
Unknown field detection
Response editing
Response deletion
Individual response viewing
Response history
Form-specific response listing
Search responses
Date-based filtering

A response contains the submitted form information and individual field answers.

Response Validation

Before storing a response, the backend validates the submitted answers against the fields defined in the form.

Validation includes:

Required field validation
Field existence validation
Field type validation
Email validation
Number validation
Selection validation
Conditional field validation
Validation rules defined by the form

For example:

{
  "answers": [
    {
      "field_id": "field-id",
      "value": "Nivetha Sri"
    },
    {
      "field_id": "email-field-id",
      "value": "nivetha_new@gmail.com"
    }
  ]
}

If a required field is missing, the API returns a validation error instead of storing the response.

Dashboard & Analytics

The application provides dashboard functionality for monitoring form activity.

Analytics include:

Total forms
Total responses
Form-specific response count
Field-level response statistics
Dropdown response breakdown
Radio response breakdown
Checkbox response breakdown
Number averages
Rating averages

For example, a dropdown field can produce a result such as:

IT       15
HR       8
Finance  6

Numeric and rating fields can also calculate averages.

Response Search & Filtering

Form owners and administrators can view responses and filter them.

Supported filters include:

Search by response content
Filter by date from
Filter by date to
Sort by submission date

This makes it easier to work with a large number of submitted responses.

Reports & Export

The system supports exporting collected responses.

Excel Export

Responses can be exported into an Excel spreadsheet.

The Excel report contains:

Response ID
Submission date/time
Submitted user
Dynamic form fields
Submitted values

The generated spreadsheet also includes:

Formatted headers
Column sizing
Frozen header row
Readable layout
PDF Export

Responses can also be exported as a PDF report.

The PDF contains:

Form title
Response report title
Total response count
Response table
Submitted values
Activity Logging

Important actions are recorded through the activity logging system.

Examples include:

CREATE_FORM
SUBMIT_RESPONSE
DELETE_RESPONSE
EXPORT_EXCEL
EXPORT_PDF

Activity logs can be used to track important actions performed within the application.

Backend
Technology Stack

The backend is built using:

Python
FastAPI
SQLAlchemy
PyMySQL
Pydantic
JWT Authentication
Uvicorn
MySQL
Backend Architecture

The backend follows a modular structure separating API endpoints, models, schemas, services, and database configuration.

Typical structure:

backend/
│
├── app/
│   ├── api/
│   │   ├── deps.py
│   │   └── v1/
│   │       └── endpoints/
│   │           ├── auth.py
│   │           ├── forms.py
│   │           ├── responses.py
│   │           ├── dashboard.py
│   │           └── reports.py
│   │
│   ├── db/
│   │   ├── base.py
│   │   └── session.py
│   │
│   ├── models/
│   │   ├── user.py
│   │   ├── role.py
│   │   ├── form.py
│   │   ├── form_version.py
│   │   ├── form_field.py
│   │   ├── field_option.py
│   │   ├── form_response.py
│   │   ├── response_detail.py
│   │   └── activity_log.py
│   │
│   ├── schemas/
│   │   ├── auth.py
│   │   ├── form.py
│   │   ├── response.py
│   │   └── dashboard.py
│   │
│   ├── services/
│   │   ├── validation_service.py
│   │   ├── analytics_service.py
│   │   ├── export_service.py
│   │   └── activity_service.py
│   │
│   └── main.py
│
├── requirements.txt
└── .env
Backend API

The API is organized under:

/api/v1

Swagger documentation is available at:

http://127.0.0.1:8000/api/v1/docs
Authentication APIs
Register
POST /api/v1/auth/register

Example:

{
  "username": "nivetha_new",
  "first_name": "Nivetha",
  "last_name": "Sri",
  "email": "nivetha_new@gmail.com",
  "password": "Test@12345"
}
Login
POST /api/v1/auth/login

Example:

{
  "email": "nivetha_new@gmail.com",
  "password": "Test@12345"
}

The login response provides an access token which is used for authenticated requests.

Form APIs
Create Form
POST /api/v1/forms

A form can be created together with its fields.

Example:

{
  "title": "Employee Registration",
  "description": "Employee personal and professional information",
  "is_published": true,
  "is_active": true,
  "allow_public_submission": true,
  "allow_response_editing": true,
  "fields": [
    {
      "label": "Full Name",
      "field_type": "text",
      "placeholder": "Enter your full name",
      "is_required": true,
      "order_index": 0
    },
    {
      "label": "Email",
      "field_type": "email",
      "placeholder": "Enter your email",
      "is_required": true,
      "order_index": 1
    }
  ]
}
List Forms
GET /api/v1/forms
Get Form
GET /api/v1/forms/{form_id}
Response APIs
Submit Response
POST /api/v1/responses/forms/{form_id}/submit

Example:

{
  "answers": [
    {
      "field_id": "31015f0a-09f3-4c9c-a8e6-4b319598af8b",
      "value": "Nivetha Sri"
    },
    {
      "field_id": "36ddbe7a-e6f7-40ee-aeb0-736630cca620",
      "value": "nivetha_new@gmail.com"
    },
    {
      "field_id": "5e3129e4-aefc-4d01-9009-58a7ca32c337",
      "value": "IT"
    }
  ]
}
List Form Responses
GET /api/v1/responses/forms/{form_id}/responses

Supports search and date filtering.

Get My Response History
GET /api/v1/responses/me/history
Get Individual Response
GET /api/v1/responses/{response_id}
Edit Response
PUT /api/v1/responses/{response_id}
Delete Response
DELETE /api/v1/responses/{response_id}
Dashboard APIs
Dashboard Summary
GET /api/v1/dashboard

The dashboard provides overall form and response statistics.

Form Analytics
GET /api/v1/dashboard/forms/{form_id}/analytics

This endpoint provides field-level analytics for a particular form.

Report APIs
Export Excel
GET /api/v1/reports/forms/{form_id}/export/excel

Returns an Excel file containing the form responses.

Export PDF
GET /api/v1/reports/forms/{form_id}/export/pdf

Returns a PDF response report.

Database Design

The application uses a relational database structure.

The main entities are:

users
   │
   ├── forms
   │      │
   │      └── form_versions
   │             │
   │             └── form_fields
   │                    │
   │                    └── field_options
   │
   └── form_responses
            │
            └── response_details
Main Tables
Users

Stores application users.

Important information includes:

User ID
Username
First name
Last name
Email
Password hash
Role
Active status
Email verification status
Login information
Forms

Stores form-level information.

Examples:

Title
Description
Creator
Status
Public/private state
Enabled/disabled state
Response editing configuration
Creation timestamp
Update timestamp
Form Versions

Stores versions of forms.

A form can have multiple versions, allowing the structure of a form to evolve over time.

Form Fields

Stores the dynamic fields belonging to a form version.

Each field contains information such as:

Label
Field type
Description
Placeholder
Required state
Visibility
Display order
Validation rules
Conditional logic
Default value
Field key
Field Options

Stores options for fields such as:

Dropdown
Radio
Checkbox

Example:

IT
HR
Finance
Operations
Marketing
Form Responses

Stores each submitted form response.

A response contains information such as:

Response ID
Form ID
Form version ID
User ID
Submitted by
Status
Submission timestamp
IP address
User agent
Response Details

Stores individual answers belonging to a response.

The relationship is:

Form Response
      ↓
Response Details
      ↓
Form Field

This allows every response to contain a flexible number of answers based on the dynamic form structure.

Frontend
Technology Stack

The frontend is built using:

React
JavaScript
Vite
HTML
CSS
Fetch API
React Router
Frontend Features

The frontend provides a complete user interface for interacting with the backend.

Authentication
Login page
Registration page
Logout
Authentication token handling
Protected pages
Dashboard

The dashboard provides an overview of the application.

It can display:

Total forms
Published forms
Total responses
Recent activity
Form statistics
Analytics
Form Management

Users can:

View forms
Create forms
Configure fields
Publish forms
Open form details
View response counts
Form Builder

The frontend provides a visual form-building interface.

A user can create a form and add fields dynamically.

For example:

Form Title
Form Description

Field 1
[ Employee Name                  ]

Field Type
[ Text                         ]

Field 2
[ Email Address                 ]

Field Type
[ Email                        ]

Field 3
[ Department                    ]

Field Type
[ Dropdown                     ]

Options
[ IT ]
[ HR ]
[ Finance ]
Frontend Routing

The application uses client-side routing for different screens.

The frontend communicates with the FastAPI backend using REST APIs.

The backend base URL is:

http://127.0.0.1:8000/api/v1

The frontend sends authenticated requests using the access token received during login.


The frontend API base URL can be configured using an environment variable.


The backend uses its own environment configuration for database and authentication settings.


Backend will run at:

http://127.0.0.1:8000

Swagger documentation:

http://127.0.0.1:8000/api/v1/docs
Running the Frontend

Frontend will normally run at:

http://localhost:5173
Complete Application Workflow
Step 1 — Register

Create a user account through the registration page.

Register
   ↓
Username
First Name
Last Name
Email
Password
Step 2 — Login

Login using the registered credentials.

The backend authenticates the user and returns an access token.

Step 3 — Dashboard

After successful login, the user is redirected to the dashboard.

The dashboard displays the current form and response information.

Step 4 — Create Form

Navigate to:

Forms → Create Form

Enter:

Form title
Description
Fields
Field types
Required settings
Options
Step 5 — Publish Form

The form can be published immediately or managed through the form status.

Published forms can receive responses.

Step 6 — Submit Response

A response contains answers associated with the field IDs of the selected form.

Step 7 — View Responses

Form owners and administrators can view submitted responses.

The response page provides:

Form name
Submitter
Submission date
Submitted field values
Step 8 — Analytics

The dashboard analytics endpoint calculates statistics based on submitted responses.

The user can export the collected responses as:

Excel
PDF

This makes the application useful for reporting and offline analysis.

Authorization

The application uses role-based access control.

Admin

Administrators have access to administrative operations and can manage/view application data according to the API authorization rules.

Form Owner

A form creator can manage their own forms and access responses belonging to those forms.

Regular User

A regular authenticated user can access operations allowed by their permissions and submit responses to available forms.

Public User

Public users can submit responses to forms where public submission is enabled.

Security

The backend implements several security measures:

Password hashing
JWT authentication
Protected API endpoints
Role-based authorization
Form ownership checks
Input validation
Required field validation
Unknown field validation
Controlled response editing
Database relationships and foreign keys

Passwords are never stored as plain text.

Error Handling

The API returns appropriate HTTP status codes.


Possible department options:

IT
HR
Finance
Operations
Marketing
Example Survey

The system can also be used to build a survey such as:

Employee Feedback Survey

Employee Name
Email Address
Department
Overall Satisfaction
Work Environment Rating
What do you like most about working here?
What improvements would you suggest?
Would you recommend this company to others?

This demonstrates that the application is not limited to employee registration and can be used for many different form-based workflows.

Use Cases

The application can be used for:

Employee registration
Employee feedback
Customer feedback
Event registration
Job applications
Surveys
Contact forms
Internal company forms
Training registrations
Service requests
Data collection
Evaluation forms
Project Highlights

The main technical aspects demonstrated by this project are:

Full-stack application development
REST API development
FastAPI
React
SQLAlchemy ORM
Relational database design
JWT authentication
Role-based authorization
Dynamic form generation
Form versioning
Dynamic field management
Runtime response validation
Conditional logic
Analytics
Excel report generation
PDF report generation
Activity logging
Search and filtering
Frontend/backend integration
What I Built

I designed and implemented this application as a complete full-stack system rather than creating a static form application.

The backend is responsible for:

Authentication
Authorization
Form management
Form versioning
Dynamic field management
Response processing
Validation
Analytics
Reporting
Database operations

The frontend is responsible for:

Authentication screens
Dashboard
Form management UI
Dynamic form builder
Response views
API integration
User navigation
Form and response presentation

The application is structured so that the frontend communicates with the backend entirely through REST APIs, making the backend independently usable through Swagger or other API clients.

Future Enhancements

Possible future improvements include:

Drag-and-drop field ordering
Public shareable form URLs
File upload handling
Advanced conditional logic UI
Email notifications
Response pagination
Advanced dashboard charts
CSV export
Form duplication
Form templates
Scheduled form publishing
Response approval workflows
Audit log UI
Improved mobile responsiveness
Cloud deployment
Docker-based deployment
Automated testing
CI/CD pipeline
