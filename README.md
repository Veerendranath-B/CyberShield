# CyberShield

## Project Overview

CyberShield is a Secure Security Incident Management Portal being developed for the Secure Web Development module.

The application will allow employees to report potential security incidents such as suspicious emails, phishing attempts and unusual login activity and administrators will be able to review, categorise, update and resolve these reports.

The project will demonstrate Create, Read, Update, and Delete (CRUD) functionality alongside appropriate security controls.

## Planned Technologies

- **Backend:** Python and Django
- **Frontend:** HTML, CSS, and Bootstrap
- **Database:** SQLite
- **Authentication:** Django Authentication
- **Version Control:** Git and GitHub

## Planned Architecture

CyberShield will follow a layered architecture:

- Presentation Layer: HTML, CSS and Bootstrap for the user interface.
- Application Layer: Django for business logic, authentication,
  authorization, input validation and session management.
- Database Layer: SQLite for storing user and incident information.

Security checks will be enforced on the server side. Employees will only be permitted to access their own incident reports while administrators will have additional management privileges.

The application will follow principles of least privilege, separation of concerns and secure development.

## Development Methodology

CyberShield will follow an iterative development approach.

Development will be divided into small stages:
1. Project setup and database design.
2. User authentication and role management.
3. Implementation of CRUD functionality.
4. Security controls and access restrictions.
5. Functional and security testing.
6. Documentation and final demonstration.

Security will be considered throughout development, rather than being introduced only during testing.

## Features and Development Progress

- [x] Define the initial project scope
- [ ] Set up the Django project
- [ ] Implement user login and logout
- [ ] Allow employees to create incident reports
- [ ] Display incident lists and individual report details
- [ ] Implement incident updates with appropriate permissions
- [ ] Implement incident deletion with appropriate permissions
- [ ] Implement employee and administrator access controls
- [ ] Complete functional and security testing
- [ ] Complete installation and usage documentation

## Planned CRUD Functionality

| Operation | Planned Functionality |
|---|---|
| Create | Submit a new security incident report |
| Read | View incident reports according to the user's permissions |
| Update | Modify incident information or status according to the user's permissions |
| Delete | Remove an incident report according to the user's permissions |

## Planned Security Controls

- User authentication and session security
- Role-based access control for employees and administrators
- Ownership checks to restrict access to incident reports
- Server-side input validation
- Cross-Site Request Forgery (CSRF) protection
- Safe database access through the Django Object-Relational Mapper (ORM)
- Appropriate handling of application secrets

## Current Status

CyberShield is now a working local Django application with incident CRUD functionality, Administrator and Analyst roles, role-based access controls and initial security testing.

Twelve automated Django tests have passed. Django-Axes brute-force login protection has also been implemented and manually tested.

Final security assessments, documentation, and the video demonstration are being prepared for submission.

## Installation and Running Instructions

Installation requirements, configuration steps, and instructions for running the application locally will be documented during implementation.

## Testing Strategy

The application will undergo functional and security testing.

### Functional Testing
- Verify Create, Read, Update and Delete operations.
- Verify employee and administrator functionality.
- Verify database operations.

### Security Testing
- Authentication and session security testing.
- Role-based authorization and ownership testing.
- Input validation and injection protection testing.
- Static Application Security Testing (SAST) using Bandit.
- Basic security assessment using OWASP ZAP, if feasible.

Test results, screenshots, identified issues and security improvements will be documented.

## Development Log


### 23-11-2026 — Initial Project Planning

- Defined the CyberShield application scope and planned functionality.
- Selected the proposed technology stack.
- Identified the main security controls to be implemented.
- Established the project repository and initial README documentation.


## Implemented Functionality

CyberShield is a Django-based security incident management
application developed for the Secure Web Development module.

### Completed Features
- User authentication with secure login and logout
- Two user roles: Administrator and Analyst
- Incident creation, viewing, updating and deletion
- Incident severity and status tracking
- Role-based incident dashboard
- Ownership-based access restrictions

### Role-Based Access Control

| Function | Administrator | Analyst |
|---|---|---|
| Create incidents | Yes | Yes |
| View incidents | All | Own only |
| Update incidents | All | Own only |
| Delete incidents | Yes | No |
| Access Django Admin | Yes | No |

## Security Controls

- Django authentication and session management
- Server-side role and ownership verification
- CSRF protection for form submissions
- Django ModelForm input validation
- Restricted deletion using POST requests
- Django ORM for database operations
- Environment-based Django secret key configuration
- Protected local environment files using .gitignore
- Brute-force login protection using Django-Axes.
- Login lockout after five failed attempts with a configured 15-minute cool-off period.

## Security Testing

Automated security tests were implemented using Django's
built-in TestCase framework.

The test suite covers:
- Authentication and unauthenticated access
- Administrator and Analyst permissions
- Incident creation and ownership
- Authorised and unauthorised incident updates
- Administrator-only deletion
- Form validation
- CSRF protection
- Django Admin access restrictions

### Test Results

Tests executed: 12
Tests passed: 12
Tests failed: 0

Result: OK

Command:
python manage.py test incidents -v 2

Manual verification also confirmed that an Analyst receives 404 Not Found when attempting to edit another user's incident and 403 Forbidden when attempting to delete an incident.

## Development Status

The core incident management functionality and initial security testing are complete.

Further work includes deployment security checks, dependency reviews, usability improvements and final documentation.


### 28-11-2026 — Django and GitHub Setup

- Configured Git and connected the local project to GitHub.
- Initialised the Django project.
- Created the project configuration and requirements files.
- Committed and pushed the initial project structure.

### 29-11-2026 — Incident Management Development

- Created the incidents Django application.
- Implemented the incident database model.
- Configured Django Admin and user authentication.
- Developed the custom login page and incident dashboard.
- Implemented Create, Read, Update and Delete (CRUD) operations.
- Added Administrator and Analyst roles.

### 30-11-2026 — Security Testing

- Verified role-based access restrictions.
- Tested incident ownership and unauthorised access.
- Confirmed that Analysts cannot delete incidents.
- Verified that Analysts cannot access Django Admin.
- Implemented 12 automated Django security tests.
- All 12 tests passed successfully.


### Dependency Vulnerability Assessment

Date: 30 November 2026

Tool: pip-audit

Command:
python -m pip_audit -r requirements.txt

Result:
No known vulnerabilities found.

This confirms that no known dependency vulnerabilities
were reported for the audited requirements at the time
of testing.

### Django Deployment Security Assessment

Command:
python manage.py check --deploy

Initial results:
- 1 deployment configuration error
- 6 security warnings

The issues involved development-only email configuration, HTTPS enforcement, secure session and CSRF cookies, HSTS, DEBUG mode and allowed hosts.

A separate production settings file was prepared to address these requirements when a production environment and email provider are configured.

The application currently runs locally for development and assessment purposes. Production deployment checks have not yet been confirmed as passing.

### Production Configuration Verification

Date: 30 November 2026

Command:
python manage.py check --deploy --settings=config.settings_production

Results:
- Errors: 0
- Warnings: 2

Remaining warnings:
- security.W005: HSTS subdomain coverage not enabled.
- security.W021: HSTS preloading not enabled.

These settings were intentionally left disabled because no production HTTPS domain or subdomain infrastructure
has been configured.

The production configuration was checked using temporary placeholder values for the allowed host and SMTP server.

A live production deployment and email delivery have not yet been tested.


### 30-11-2026 — Django-Axes Brute-Force Login Protection

- Implemented Django-Axes to mitigate password-guessing and brute-force login attempts.
- Configured login failure tracking using the combination of username and IP address.
- Set the maximum failed login attempts to five, followed by a configured 15-minute lockout period.
- Enabled tracking and logging of unsuccessful authentication attempts.
- Conducted manual browser testing using repeated incorrect login credentials.
- Confirmed that the login lockout mechanism was triggered and further login attempts were blocked.
- Reset the recorded failed login attempts after testing.
- Committed and pushed the Django-Axes implementation to GitHub (commit `36e0b91`).

**Security outcome:** CyberShield now includes a login rate-limiting and lockout mechanism to reduce the risk of automated password-guessing attacks and further security testing and production configuration review will be documented before submission.
  

### 02-12-2026 — Security Audit Logging and Authentication Verification

**Implementation**

- Implemented a dedicated security audit trail for authentication events and incident management activities.
- Integrated Django authentication signals and Django-Axes with the audit-logging mechanism.
- Added logging for successful and failed logins, account lockouts, logout events, incident creation, modification, deletion and unauthorised access attempts.
- Restricted audit-log access to authorised Django superusers through a read-only administration interface.
- Recorded event timestamps, usernames, source IP addresses and relevant incident identifiers without storing passwords or session tokens in the custom audit records.

**Security Testing and Verification**

- Successfully executed all 17 automated security tests with zero failures and zero errors.
- Verified that repeated failed authentication attempts trigger an account lockout and return HTTP 429 (Too Many Requests).
- Confirmed that failed login attempts and account lockout events are captured in the audit database.
- Verified successful authentication following an administrative lockout reset.
- Confirmed that audit records are displayed through a read-only administration interface.
- Validated incident activity logging through automated and manual testing.

**OWASP Top 10:2025 Alignment**

- A01 – Broken Access Control
- A07 – Authentication Failures
- A09 – Security Logging and Alerting Failures

**Test Result:** 17/17 automated tests passed (100% pass rate).

**Current Limitations:** External tamper-resistant log storage, automated security alerting and comprehensive production security testing remain potential future enhancements.


### 03-12-2026 – OWASP Functional Security Testing

Completed ten functional security verification scenarios covering authentication, authorisation, input handling, session management, HTTP security headers and audit logging.

| Test ID | Security Control | Result |
|---|---|---|
| SEC-01 | SQL Injection Resistance | Passed for the tested input |
| SEC-02 | XSS Output Escaping | Passed |
| SEC-03 | CSRF Protection | Passed |
| SEC-04 | IDOR Protection | Passed |
| SEC-05 | Privilege Escalation Protection | Passed |
| SEC-06 | Brute-Force Login Protection | Passed |
| SEC-07 | Session Security and Logout | Passed |
| SEC-08 | Clickjacking Protection | Passed |
| SEC-09 | HTTP Method Enforcement | Passed |
| SEC-10 | Audit-Log Protection | Passed |

**Automated Testing Results**

- Total automated tests: 17
- Tests passed: 17
- Failures: 0
- Errors: 0
- Test pass rate: 100%
- Execution time: 1.214 seconds

Security controls were evaluated through manual browser verification, source-code inspection, HTTP response-header analysis, audit-log inspection and automated Django tests.

The results demonstrate successful implementation of the tested security controls in alignment with relevant OWASP Top 10:2025 risk categories.

**Next Phase:** Static code analysis, dependency vulnerability assessment, passive web application security assessment and production deployment hardening.


### 03-12-2026 – Static Application Security Testing (SAST)

Static application security testing was conducted using Bandit 1.9.4 to identify potentially insecure Python coding practices within the CyberShield application.

**Assessment Results**

- Total lines of code analysed: 1,039
- High-severity findings: 0
- Medium-severity findings: 0
- Low-severity findings: 7
- Files skipped: 0
- Security findings suppressed: 0

All seven low-severity findings were associated with hardcoded test credentials in the automated testing module (`incidents/tests.py`). These findings were reviewed and classified as test-only security alerts rather than confirmed production vulnerabilities.

An HTML security assessment report was generated for documentation and review.

**Residual Risk:** Static analysis does not guarantee the absence of vulnerabilities. Dependency vulnerability assessment and further application security configuration review are required.

**Status:** SAST completed and findings reviewed.


### 03-12-2026 – Software Composition Analysis (SCA)

A dependency vulnerability assessment was conducted using pip-audit 2.10.1 to identify known security vulnerabilities in CyberShield's Python dependencies.

**Assessment Results**

- Dependency manifest assessed: requirements.txt
- Known vulnerabilities detected: 0
- JSON assessment report: Successfully generated
- Immediate dependency remediation: Not required based on the assessment results

**OWASP Top 10:2025 Alignment:** A03 – Software Supply Chain Failures.

**Status:** Dependency vulnerability assessment completed successfully.

**Limitation:** The assessment is limited to publicly known vulnerabilities available at the time of scanning. Periodic dependency reviews and security updates are recommended.


### 04-12-2026 – Deployment Security Hardening and Regression Testing

A deployment security assessment was conducted using Django's built-in deployment checks. The initial assessment identified one configuration error and six security warnings associated with the development environment.

**Security Improvements**

- Maintained separate development and production settings.
- Implemented environment-based production secret-key management.
- Disabled debug mode in the production configuration.
- Configured environment-based allowed host restrictions.
- Enabled HTTPS redirection and secure session and CSRF cookie settings.
- Configured HTTP Strict Transport Security (HSTS).
- Configured a production-oriented SMTP backend with TLS support.

**Assessment Results**

| Metric | Initial Assessment | Final Assessment |
|---|---:|---:|
| Errors | 1 | 0 |
| Warnings | 6 | 2 |
| Suppressed checks | 0 | 0 |

The original seven findings were addressed at the configuration level. Two remaining warnings concerning HSTS subdomain enforcement and browser preloading were intentionally retained pending confirmation of production infrastructure requirements.

**Regression Testing**

- Automated tests: 17
- Tests passed: 17
- Failures and errors: 0
- Execution time: 1.229 seconds
- Test pass rate: 100%

**OWASP Top 10:2025 Alignment:** A02 – Security Misconfiguration and A04 – Cryptographic Failures.

**Limitations:** Production settings were assessed using temporary environment variables. Live HTTPS deployment and SMTP connectivity have not yet been independently verified. The OWASP ZAP passive assessment has been deferred.

**Status:** Production configuration hardening and regression testing completed.


### 04-12-2026 – Cryptographic Security Verification and Threat Modelling

- Implemented two additional automated cryptographic security tests.
- Verified secure password hashing, password verification and distinct hashes for identical passwords.
- Confirmed that the environment configuration and local database are not currently tracked by Git.
- Successfully executed all 19 automated tests with zero failures or errors.
- Developed a STRIDE-based security threat model documenting protected assets, trust boundaries, security requirements, mitigation controls and residual risks.

**OWASP Top 10:2025 Alignment:**

- A04 – Cryptographic Failures
- A06 – Insecure Design

**Documentation:** [CyberShield Threat Model](docs/THREAT_MODEL.md)

**Automated test result:** 19/19 passed.

