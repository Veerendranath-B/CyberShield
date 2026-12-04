# CyberShield – Security Threat Model

## 1. Overview

CyberShield is a role-based security incident management application developed using Python and Django. The application incorporates secure design principles to protect user accounts, incident records and security audit logs against unauthorised access, modification and disclosure.

The STRIDE methodology is used to identify potential security threats and evaluate the corresponding mitigation controls.

## 2. Protected Assets

| Asset | Security Objective |
|---|---|
| User credentials | Confidentiality and secure authentication |
| Session information | Confidentiality and authentication integrity |
| Security incident records | Confidentiality, integrity and availability |
| Security audit records | Integrity and accountability |
| Application configuration | Confidentiality and integrity |
| Database | Integrity and availability |

## 3. Trust Boundaries

- Browser-to-application boundary: User requests are subject to authentication, input validation and CSRF protection.
- Role-based authorisation boundary: Administrator and Analyst privileges are independently enforced.
- Application-to-database boundary: Database operations are performed through Django's ORM.
- Audit-log access boundary: Audit records are restricted to authorised superusers through a read-only administration interface.

## 4. STRIDE Threat Analysis

| STRIDE Category | Identified Threat | Mitigation | Residual Risk |
|---|---|---|---|
| Spoofing | User impersonation | Password hashing, Django authentication and login throttling | MFA not implemented |
| Tampering | Unauthorised alteration of incident records | Ownership checks, CSRF protection and atomic transactions | Direct database tampering outside application scope |
| Repudiation | Denial of responsibility for user actions | Timestamped security audit logging | External immutable logging not implemented |
| Information Disclosure | Exposure of protected records or credentials | RBAC, secure secret management and password hashing | Live HTTPS infrastructure requires verification |
| Denial of Service | Disruption of legitimate application access | Django-Axes authentication throttling | Infrastructure-level denial-of-service protection not implemented |
| Elevation of Privilege | Unauthorised access to administrative functionality | Server-side role validation and administrator-only operations | Continuous permission review required |

## 5. Secure Design Requirements

1. All protected application functionality requires authentication.
2. Analysts may access and modify only their own incident records.
3. Incident deletion requires administrator privileges.
4. Incident ownership must be assigned by the server.
5. State-changing requests must use POST and CSRF protection.
6. User passwords must be securely hashed and salted.
7. Authentication and incident management activities must be recorded in the audit trail.
8. Audit records must be read-only through the administrative interface.
9. Production secrets must not be hardcoded in source code.
10. Production configuration must enforce HTTPS and secure session cookies.

## 6. Security Verification

The implemented controls have been assessed through manual browser verification, source-code inspection, static application security testing, dependency analysis and 19 passing automated regression tests.

## 7. Conclusion

The threat model provides a structured assessment of CyberShield's security architecture, identifies relevant threats and documents the corresponding mitigation controls and residual risks. It supports alignment with OWASP A06:2025 – Insecure Design and provides a foundation for continued security improvement.

## References

- OWASP Top 10:2025 – A06 Insecure Design: https://top10.owasp.org/2025/A06_2025-Insecure_Design/
- OWASP STRIDE Reference: https://wiki.owasp.org/images/0/03/STRIDE_Reference_Sheets.pdf