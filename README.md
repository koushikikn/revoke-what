# REVOKE WHAT?
A small auditor that checks whether access credentials remain accessible even after the user's account is revoked.

# Problem

When a user's account on a platform is compromised, the most common line of action is usually to disable the entire account.

This doesn't necessarily protect the user credentials tied to that account.

A service may continue accepting an old token even after the identity provider has deactivated the account. This creates a gap where sensitive user data can be accessed by third parties.

When an identity is disabled, revocation notifications must reach these services for access to terminate. A delayed or lost notification can leave previously authorized access active.

# Scenarios

REVOKE WHAT? simulates three revocation scenarios across four downstream services: Email, Calendar, Files, and Legacy API.

- **Normal notification:** All services receive revocation notifications, but process them at different speeds.
- **Delayed notification:** One service receives its notification late, allowing the original credential to remain usable temporarily.
- **Lost notification:** One service never receives the notification, so advancing time alone cannot terminate its access.

The Emergency Containment option helps immediately disable access from left over credentials.

# Why I Built This

Security incidents tend to receive all attention at discovery. An account gets compromised, an attacker gains access, and the issuer deletes the account.
The project focuses on a deceptively simple security assumption: that revoking an account automatically revokes everything that account could access. By simulating delayed and lost notifications, REVOKE WHAT? demonstrates why revocation needs to be verified across all services rather than simply assumed complete.

# Limitations

This is a controlled simulation and proof of concept, not a production identity-management or security auditing tool.
The project demonstrates a failure model and a method for testing residual access under controlled conditions.

# How to Run

**Requirements:** Python 3 and pip.

1. Clone the repository:

   ```bash
   git clone https://github.com/koushikikn/revoke-what.git
   cd revoke-what
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Start the application:

   ```bash
   python app.py
   ```

4. Open the local address displayed in the terminal, usually:

   ```text
   http://127.0.0.1:5000
   ```

5. Run the test suite:

   ```bash
   python -m pytest -q
   ```

