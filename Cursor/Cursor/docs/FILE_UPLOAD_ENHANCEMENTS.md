# File Upload Enhancements - Multiple Format Support

## Overview
Enhanced the vendor onboarding form to accept multiple file formats (PDF, Word documents, and Images) instead of only PDF files. Added step-specific document descriptions to guide vendors on what to upload.

## Changes Made

### 1. Frontend - DragDropZone Component
**File**: `Cursor/frontend/src/components/vendor/DragDropZone.tsx`

**Changes**:
- ✅ Updated to accept multiple file formats:
  - PDF (`.pdf`)
  - Word Documents (`.doc`, `.docx`)
  - Images (`.jpg`, `.jpeg`, `.png`)
- ✅ Increased max file size from 5MB to 10MB (to accommodate images)
- ✅ Added `helpText` prop for step-specific guidance
- ✅ Updated error messages to reflect accepted formats
- ✅ Updated UI text to show all accepted formats

### 2. Frontend - Vendor Onboarding Form
**File**: `Cursor/frontend/src/app/vendor/onboard/[token]/page.tsx`

**Changes**:
- ✅ Added step-specific document upload configurations
- ✅ Each step now has:
  - **Step 1 - Business Details**: 
    - Label: "Upload Business Registration Document"
    - Help Text: Explains acceptable documents (Business Registration Certificate, Certificate of Incorporation, etc.)
  
  - **Step 2 - Contact Details**:
    - Label: "Upload Contact Information Document"
    - Help Text: Explains acceptable documents (Business letterhead, business card, etc.)
  
  - **Step 3 - Banking & Payment**:
    - Label: "Upload Banking Information Document"
    - Help Text: Explains acceptable documents (Bank statement, voided check, etc.)
  
  - **Step 4 - Compliance & Certifications**:
    - Label: "Upload Compliance & Certifications Document"
    - Help Text: Explains acceptable documents (Business license, insurance certificate, etc.)

### 3. Backend - File Validation
**File**: `Cursor/backend/app/routers/vendor.py`

**Changes**:
- ✅ Created `ACCEPTED_FILE_TYPES` constant with all supported MIME types
- ✅ Created `validate_file_type()` helper function
- ✅ Created `validate_file_size()` helper function
- ✅ Updated all 4 endpoints to use new validation:
  - `/onboard/business`
  - `/onboard/contact`
  - `/onboard/banking`
  - `/onboard/compliance`
- ✅ Increased max file size from 5MB to 10MB
- ✅ Updated error messages to reflect accepted formats

## Accepted File Formats

### PDF Documents
- `.pdf` - Application/PDF

### Word Documents
- `.doc` - Application/msword
- `.docx` - Application/vnd.openxmlformats-officedocument.wordprocessingml.document

### Images
- `.jpg`, `.jpeg` - Image/JPEG
- `.png` - Image/PNG

## File Size Limits
- **Maximum**: 10MB per file
- Increased from 5MB to accommodate image files

## Document Requirements by Step

### Step 1: Business Details
**What to Upload:**
- Business Registration Certificate
- Certificate of Incorporation
- Articles of Incorporation
- Partnership Agreement
- Any official document showing business name, registration number, and business type

### Step 2: Contact Details
**What to Upload:**
- Business letterhead
- Business card
- Contact information document
- Any document showing primary contact name, email, phone number, and business address

### Step 3: Banking & Payment
**What to Upload:**
- Bank statement (last 3 months)
- Bank account verification letter
- Voided check
- Any document showing bank name, account number, and routing/SWIFT code

### Step 4: Compliance & Certifications
**What to Upload:**
- Business license
- Tax identification certificate
- Insurance certificate
- Industry certifications (ISO, SOC 2, etc.)
- Any compliance-related documents

## Benefits

1. **User-Friendly**: Vendors can upload documents in formats they already have (Word docs, scanned images)
2. **Clear Guidance**: Step-specific descriptions help vendors understand exactly what to upload
3. **Flexible**: Supports multiple document formats without requiring conversion
4. **Real-World Ready**: Matches real-world vendor onboarding scenarios where documents come in various formats

## Testing Checklist

- [x] PDF files accepted (.pdf)
- [x] Word documents accepted (.doc, .docx)
- [x] Image files accepted (.jpg, .jpeg, .png)
- [x] File size validation (10MB limit)
- [x] Step-specific labels display correctly
- [x] Help text displays for each step
- [x] Error messages are clear and informative
- [x] Backend validation matches frontend validation

## Notes

- The document parsing/validation logic (Azure Document Intelligence) will need to be updated to handle Word documents and images, not just PDFs
- For images, OCR capabilities may be needed to extract text
- Word documents may need conversion to PDF or direct parsing libraries

