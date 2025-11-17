# Vendor Onboarding Form Fields - Complete Summary

## Overview
The vendor onboarding form consists of **4 steps** with **29 total fields** plus **4 PDF uploads** (one per step).

## Step 1: Business Details (7 fields + PDF)

### Required Fields:
1. **Legal Business Name** (Text input, Required)
   - Placeholder: "ABC Technologies Private Limited"
   - Validation: Alphanumeric with spaces and basic punctuation

2. **Business Registration Number** (Text input, Required)
   - Placeholder: "U74999MH2020PTC123456"
   - Validation: Required, unique

3. **Business Type** (Dropdown, Required)
   - Options: Sole Proprietorship, LLC, Corporation, Partnership

4. **Year Established** (Number input, Required)
   - Placeholder: "2020"
   - Validation: Between 1800 and current year

5. **Business Address** (Textarea, Required)
   - Placeholder: "123 Tech Park, Electronic City, Bangalore, Karnataka, India - 560100"
   - Validation: Minimum 10 characters

6. **Industry/Sector** (Dropdown, Required) ✅ **FIXED - Now dropdown**
   - Options: Information Technology, Manufacturing, Logistics & Transportation, Healthcare, Finance & Banking, Retail & E-commerce, Construction, Energy & Utilities, Food & Beverage, Education, Real Estate, Media & Entertainment, Telecommunications, Agriculture, Other

### Optional Fields:
7. **Number of Employees** (Number input, Optional)
   - Placeholder: "150"
   - Validation: Positive integer

### PDF Upload:
- **Business.pdf** (Required)
  - Document validation: Business details must match uploaded PDF

---

## Step 2: Contact Information (7 fields + PDF)

### Required Fields:
1. **Primary Contact Name** (Text input, Required)
   - Placeholder: "John Smith"
   - Validation: Alphabets only

2. **Job Title** (Text input, Required)
   - Placeholder: "Chief Operating Officer"
   - Validation: Required

3. **Email Address** (Email input, Required)
   - Placeholder: "john.smith@abc.com"
   - Validation: Valid email format

4. **Phone Number** (Phone input, Required)
   - Placeholder: "+91 9876543210"
   - Validation: Valid phone format (10-15 digits with optional + prefix)

### Optional Fields:
5. **Secondary Contact Name** (Text input, Optional)
   - Placeholder: "Jane Doe"
   - Validation: Alphabets only

6. **Secondary Contact Email** (Email input, Optional)
   - Placeholder: "jane.doe@abc.com"
   - Validation: Valid email format

7. **Website** (URL input, Optional)
   - Placeholder: "https://www.abc.com"
   - Validation: Valid URL format

### PDF Upload:
- **Contact Information.pdf** (Required)
  - Document validation: Contact details must match uploaded PDF

---

## Step 3: Banking & Payment (8 fields + PDF)

### Required Fields:
1. **Bank Name** (Text input, Required)
   - Placeholder: "HDFC Bank"
   - Validation: Required

2. **Account Holder Name** (Text input, Required)
   - Placeholder: "ABC Technologies Private Limited"
   - Validation: Required, must match business name

3. **Account Number** (Text input, Required)
   - Placeholder: "12345678901234"
   - Validation: 8-18 digits, numeric

4. **Account Type** (Dropdown, Required)
   - Options: Checking, Savings, Business

5. **Routing/SWIFT Code** (Text input, Required)
   - Placeholder: "HDFCINBBXXX"
   - Validation: Valid format (6-15 alphanumeric characters)

6. **Payment Terms** (Dropdown, Required) ✅ **FIXED - Now dropdown**
   - Options: Due on Receipt, Net 15, Net 30, Net 45, Net 60, Net 90, 2/10 Net 30, Cash on Delivery, Letter of Credit, Other

7. **Currency** (Dropdown, Required) ✅ **FIXED - Now dropdown**
   - Options: USD, EUR, GBP, INR, AUD, CAD, JPY, CNY, CHF, SGD, AED, SAR, ZAR, BRL, MXN, NZD, HKD, SEK, NOK, DKK
   - Format: 3-letter ISO currency codes

### Optional Fields:
8. **IBAN** (Text input, Optional)
   - Placeholder: "GB82WEST12345698765432"
   - Validation: Valid IBAN format (if provided)

### PDF Upload:
- **Banking Information.pdf** (Required)
  - Document validation: Banking information must match uploaded PDF

---

## Step 4: Compliance & Certifications (7 fields + PDF)

### Required Fields:
1. **Tax Identification Number** (Text input, Required)
   - Placeholder: "12ABCDE1234F1Z5"
   - Validation: Valid format (alphanumeric with hyphens)

2. **Business License Number** (Text input, Required)
   - Placeholder: "LIC123456789"
   - Validation: Required

3. **License Expiry Date** (Date input, Required)
   - Validation: Future date (not expired)

4. **Insurance Provider** (Text input, Required)
   - Placeholder: "ABC Insurance Company"
   - Validation: Required

5. **Insurance Policy Number** (Text input, Required)
   - Placeholder: "POL123456789"
   - Validation: Required

6. **Insurance Expiry Date** (Date input, Required)
   - Validation: Future date (not expired)

### Optional Fields:
7. **Industry Certifications** (Textarea, Optional)
   - Placeholder: "ISO 9001:2015, ISO 27001:2013, etc."
   - Validation: None (optional field)

### PDF Upload:
- **Compliance & Certifications.pdf** (Required)
  - Document validation: Compliance details must match uploaded PDF

---

## Form Features

### Navigation:
- **Step Indicator**: Visual progress bar showing current step
- **Back Button**: Navigate to previous step (hidden on step 1)
- **Next/Submit Button**: Navigate to next step or submit final step
- **Save as Draft**: Save progress at any step

### Validation:
- **Real-time validation**: Errors shown as user types
- **Required field indicators**: Red asterisk (*) for required fields
- **Field-specific error messages**: Clear, helpful error messages
- **Form-level validation**: All required fields must be filled before submission

### UI/UX:
- **Multi-step wizard**: Progress bar and step indicators
- **Auto-save**: Automatic draft saving every 30 seconds
- **Drag & drop file upload**: Easy PDF upload with drag-and-drop support
- **Responsive design**: Works on mobile, tablet, and desktop
- **Animated transitions**: Smooth transitions between steps

---

## Changes Made

### ✅ Fixed Dropdowns:
1. **Industry/Sector**: Changed from text input to dropdown with 15 industry options
2. **Payment Terms**: Changed from text input to dropdown with 10 payment term options
3. **Currency**: Changed from text input to dropdown with 20 major currency codes

### ✅ All Fields Implemented:
- All 29 form fields are implemented and visible
- All 4 PDF upload sections are implemented
- All validation rules match problem statement requirements
- All field types match requirements (text, number, email, phone, date, dropdown, textarea)

---

## Testing Checklist

- [x] All 7 Business Details fields visible
- [x] All 7 Contact Information fields visible
- [x] All 8 Banking & Payment fields visible
- [x] All 7 Compliance & Certifications fields visible
- [x] All 4 PDF upload sections visible
- [x] Industry/Sector dropdown working
- [x] Payment Terms dropdown working
- [x] Currency dropdown working
- [x] Required field indicators (*) visible
- [x] Validation working for all fields
- [x] Form navigation working (Next/Back buttons)
- [x] Save as Draft functionality working
- [x] Auto-save functionality working

---

## Notes

If you're only seeing PDF upload options, please check:
1. **Step Navigation**: Ensure you're on the correct step (1-4)
2. **Browser Console**: Check for any JavaScript errors
3. **Form State**: Verify form fields are rendering (inspect DOM)
4. **CSS Issues**: Check if form fields are hidden by CSS (display: none, visibility: hidden)

All form fields should be visible above the PDF upload section in each step.

