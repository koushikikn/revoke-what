# revoke-what
A small auditor that checks whether access credentials remain accessible even after the user's account is revoked.

## Problem Statement
When a user's account on a platform is compromised, the most common line of action is usually to disable the entire account.
This doesn't necessarily protect the user credentials tied to that account.

A service may continue accepting an old token even after the identity provider has deactivated the account. This creates a gap where sensitive user data can be accessed by third parties.

## What this project does
Revoke What? simulates this situation to audit whether previously issued credentials are still accepted after an account is revoked.

## Example 
Alice has access to two services: email and file.
Her account is revoked, but both services continue accepting her previously issued tokens. 

Revoke What audits this and identifies that both tokens are still accepted which reports the revocation as incomplete.

## Running the project
This requires Python 3.10 or later.

1. Clone the repo:
   
   git clone YOUR_REPO_URL

   cd revoke_what

2. Create a virtual environement & activate it:
   
   python -m venv .venv

3. On Windows powershell:
   
   .venv\Scripts\activate

4. Install dependencies:
   
   pip install -r requirements.txt

5. Run the tests:
    
   python -m
   pytest -q

7. Run the simulation:
   python main.py

## Limitations
This is an educational prototype using simulated accounts, tokens and services. It does not connect to real credentials. 

This project's purpose is to demonstrate and test the distinction between solely deactivating an account and the termination of previously issued access.

## Why I built this
Security incidents tend to receive all attention at discovery. An account gets compromised, an attacker gains access and the issuer deletes the account.

But what happens after? Disabling the account can create the impression that all's safe, yet credentials like tokens, API etc., may continue to work across services. 

This provides a leeway for further compromise of user access. 

This project works on a small testable system that checks what access remains, rather than assuming that revocation was complete.
