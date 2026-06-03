# OTP Verification System Implementation Plan

## Tasks
- [ ] Update MongoDB schema to include OTP fields (otp_code, otp_expiry, otp_attempts)
- [ ] Create OTP generation and validation functions in api/auth.py
- [ ] Add OTP email sending functionality
- [ ] Create OTP verification routes (/verify-otp, /resend-otp)
- [ ] Create OTP verification template (verify_otp.html)
- [ ] Integrate OTP into signup flow (send OTP after registration)
- [ ] Integrate OTP into login flow (optional 2FA)
- [ ] Update existing templates to include OTP steps
- [ ] Add OTP expiry handling (10 minutes)
- [ ] Add rate limiting for OTP attempts (max 3 attempts)
- [ ] Test complete OTP verification system

## Database Schema Changes
Add to users collection:
- otp_code: String (6-digit code)
- otp_expiry: String (ISO datetime)
- otp_attempts: Number (attempts made, max 3)
- is_verified: Boolean (email/phone verified)

## Implementation Steps
1. Database schema updates
2. OTP utility functions
3. Email OTP sending
4. Routes and templates
5. Flow integration
6. Testing
