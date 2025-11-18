
 
Contents
Background	1
Build Requirements	1
Core Functional Flow	1
Technical Requirements	2
Bonus Challenges	2
Demo Expectation	3
1. Application Demo	3
2. Presentation - PPT	3
Final Submission Requirements	3
Evaluation Criteria – Judgement panel	3
Level 1 (L1) Elimination Criteria, Evaluation Date: 17th November 2025	3
Level 2 (L2) Elimination Criteria, Evaluation Date: 18th November 2025 & 19th November 2025 (in person only)	4
Appendix	5
Vendor Details Request Form	5
Vendor Onboarding Form Fields	5
UI Forms Best Practices	7
Vendor Dashboard Key Functionalities	7
Vendor Follow-up Management Functionalities	8

Background
Vendor onboarding is a critical process in any organization’s supply chain management. It involves collecting, verifying, and approving information from new suppliers or service providers before they are authorized to deliver goods or services. A smooth and efficient onboarding process ensures that the right vendors are engaged quickly, compliance requirements are met, and procurement operations run without delays.
Build Requirements
Design and develop an intelligent vendor onboarding system that helps the procurement team manage registrations, validations, and automated follow-ups seamlessly, leveraging AI-powered code generation tools like GitHub Copilot or Cursor AI to accelerate development. 
Core Functional Flow	
1.	Vendor Onboarding Request 
a.	A new vendor onboarding request is raised by the procurement team. Use the defined Vendor Details Request Form to capture vendor details, save the request, and trigger an email invitation with a secure link to the vendor for onboarding. 
2.	Vendor Onboarding Invitation
a.	Once the procurement team submits a vendor onboarding request, the system should automatically send an email invitation to the vendor. The email must contain a secure link that directs the vendor to the onboarding form.
b.	Vendors should authenticate themselves using email-based OTP login before accessing the form. After successful verification, the vendor can fill in the details as defined in the Vendor Onboarding Form Fields section and submit the information for procurement review.
3.	Procurement Team Dashboard
a.	The procurement team should have access to a centralized dashboard that provides visibility into all vendor onboarding requests, including active, completed, and discarded vendors. This dashboard should display vendor details, onboarding status, and allow the procurement team to manage validations, follow-ups, and communications efficiently. Implement the listed key functionalities as defined in the Vendor Dashboard Key Functionalities.
4.	Detailed vendor view 
a.	From the procurement dashboard, users should be able to click on any vendor to access a detailed vendor view. This page provides complete visibility into the vendor’s submitted information and all related communications or follow-ups.
5.	Vendor Follow-up Management
a.	The system should support vendor communication and follow-up workflows to ensure timely and accurate completion of the onboarding process. Follow-ups can be triggered automatically or manually based on validation results and vendor response status.
b.	The follow-up actions should be determined based on the validity criteria defined in the respective form fields. When a vendor submits incomplete, incorrect, or invalid information, the system should automatically identify the issue type and trigger the corresponding follow-up action (e.g., missing data, incorrect data, incorrect file, delayed response) from the available functionalities. All required follow-up functionalities should be implemented to ensure smooth and timely communication.
c.	Additionally, the procurement team should have the flexibility to manually initiate follow-ups when required, for example, to resend reminders, request clarifications, or handle specific communication scenarios.
d.	The system should also track and display all follow-up communications within the vendor’s detailed view, maintaining a complete timeline of actions and responses for transparency.
Technical Requirements
•	System Architecture 
o	Design and present a clear architecture diagram outlining the system’s components, data flow, integrations, and key design principles (e.g., modularity, scalability, and maintainability).
•	Testing & Quality Assurance
o	Unit Testing: Validate core functional modules.
o	Integration Testing: Ensure smooth interaction between frontend, backend, and communication modules (email, notifications, etc.).
o	Security Testing: Validate input handling, authentication, and data protection mechanisms. 
o	AI Testing: Verify the correctness, relevance, and tone of LLM-generated follow-up messages.
•	Security & Authentication
o	Implement robust application security measures, including validation, sanitization, and secure storage of sensitive data.
o	Support email-based OTP authentication for vendors during login or form submission.
•	DevOps & Deployment
o	Use CI/CD pipelines for build, test, and deployment automation.
o	Maintain environment configurations and logging for monitoring application performance and stability.
o	Include deployment documentation for reproducibility.
Bonus Challenges
•	AI-Assisted Code Review
o	Leverage tools like GitHub Copilot or Cursor AI to perform a detailed code review.
o	Generate a code review report highlighting coverage metrics, code quality insights, and potential code smells.
•	LLM Guardrails Implementation
o	Define and enforce guardrails for any LLM-based features, including content boundaries, accuracy checks, and fallback mechanisms for unreliable outputs.
•	Vendor Health Visualization
o	Design a vendor health dashboard that visualizes vendor performance and reliability based on historical onboarding and engagement data.
Demo Expectation
Each team will have 30 minutes total: 20 minutes for the demo and 10 minutes for Q&A. Every team member is expected to participate and present.
The demo consists of two main parts:
1. Application Demo
Demonstrate the end-to-end functionality of your solution, covering:
•	User Interface (UI) flow
•	Backend and API integrations
•	Automation workflows (e.g., follow-ups, notifications)
•	Any integrations with external services or AI tools
2. Presentation - PPT
Explain your approach, architecture, and the role of AI-assisted coding tools throughout your development process. Your presentation should include:
•	Architecture Diagram – Show overall system design, components, and data flow.
•	Biggest Challenge Solved Using Vibe Coding Tools – Highlight a complex problem you addressed using tools like Copilot or Cursor.
•	Integration with SDLC – Describe how AI-assisted tools added value across different stages of your software development lifecycle (design, coding, testing, deployment).
•	Quality & Accuracy – Explain how you ensured the AI-generated code met your validation, security, and compliance requirements. Mention any fallback or human review mechanisms implemented.
•	Metrics & Impact – Present measurable outcomes such as time saved, efficiency improvements, or AI contribution to code quality.
•	Future Scope – Conclude with potential enhancements and ideas to make your solution more scalable and production-ready.
Final Submission Requirements
Teams must ensure the following items are completed and submitted as part of the final deliverable:
1.	Source Code Submission:
All code must be pushed to the designated GitHub repository, with appropriate access granted to the judging panel.
2.	Working Solution:
The application should be fully deployed and operational at the time of evaluation.
3.	Vibe Coding Logs:
Logs showcasing the usage of AI-assisted coding tools (e.g., Copilot, Cursor) must be included in the same GitHub repository.
4.	Presentation Deck:
The final PPT should be shared with the judging panel on the day of the presentation.
Note: Items 1, 2, and 3 must be submitted on the day of the event. Item 4 (the presentation deck) should be submitted on the day of your presentation, scheduled for 18th November 2025 and 19th November 2025.
Evaluation Criteria – Judgement panel
The judging process will consist of two levels.
Level 1 (L1) Elimination Criteria, Evaluation Date: 17th November 2025
Teams will be eliminated in L1 if any of the following conditions are met:
•	No demonstrable prototype is available for review or demo.
•	Lack of evidence of vibe coding/AI-assisted development, indicating that tools like Copilot or Cursor were not utilized.
•	Failure to meet the submission deadline as defined in the Hackathon schedule.
•	Inappropriate or non-compliant behaviour during the Hackathon event.
•	Significant deviation from the provided problem statement, resulting in an incomplete or irrelevant solution.

Level 2 (L2) Elimination Criteria, Evaluation Date: 18th November 2025 & 19th November 2025 (in person only)
	Criteria	Description	Max Points
Live Demo	Functional Completeness	Working prototype with real functionality	20%
		Core workflows implemented	
		Reliability of features shown	
	User Experience & Flow	Smooth, intuitive UX	5%
		Clear navigation and ease of use	
		Demo readiness (no confusion or breaks)	
PPT	Vibe Coding Excellence (AI-Assisted Development)	Creative and effective use of AI tools (Copilot, Cursor)	50%
		How much coding was accelerated by vibe coding	
		Examples of complex tasks solved using AI assistance	
		Evidence of “pair programming with AI” mindset	
	Technical Creativity & Problem-Solving	Novel engineering solutions	10%
		Tackling difficult challenges smartly	
		Thoughtful trade-offs and technical depth	
	Solution Design & Build Quality	Strength of architecture	10%
		Scalability, robustness, and security considerations	
		Code quality, testing, and safeguards	
	Communication, Impact & Future Scope	Clear explanation of the problem & solution	5%
		Ability to answer Q&A	
		Metrics or impact demonstrated	
		Real-world value & future enhancements	
	100%














Appendix
Vendor Details Request Form
Field Name	Description	Required	Example
Vendor Name	Registered company or supplier name	✅	“ABC Technologies Pvt. Ltd.”
Vendor Email	Email ID to send the onboarding link	✅	vendor@abc.com

Contact Person	Primary contact at the vendor	Optional	“John Doe”
Contact Number	Phone number of the contact person	Optional	+91 9876543210
Vendor Category	Category/type of vendor (e.g., IT, logistics, office supplies)	Optional	“IT Supplier”
Remarks	Additional notes from procurement	Optional	“Urgent onboarding required”

Vendor Onboarding Form Fields
Each section represents an individual form, and together they complete the vendor onboarding process.
1. Business Details:
Field Name	Description	Data Type	Validation
Legal Business Name	Official registered company name as it appears on legal documents and tax filings	Text	Required, alphanumeric
Business Registration Number	Unique company registration or tax identification number issued by government authority	Text/Number	Required, unique
Business Type	Legal structure of the business entity (determines liability and tax treatment)	Dropdown	Required
Year Established	Year when the company was officially registered or started operations	Number	Required, 1800-current year
Business Address	Complete physical address of primary business location or registered office	Text (multi-line)	Required, complete address
Number of Employees	Total workforce size to assess company capacity and resources	Number	Optional, positive integer
Industry/Sector	Primary business sector or industry category for classification purposes	Dropdown	Required
File Upload	The form should accept a Business.pdf file upload. Parse and validate the document to confirm that the business details entered match the uploaded file.

2. Contact Details
Field Name	Description	Data Type	Validation
Primary Contact Name	Full name of main person responsible for vendor relationship and communications	Text	Required, alphabets only
Job Title	Role/position of primary contact within the organization	Text	Required
Email Address	Primary business email for official correspondence, invoices, and notifications	Email	Required, valid email format
Phone Number	Direct business phone number for urgent communications and queries	Phone	Required, valid phone format
Secondary Contact Name	Backup contact person when primary contact is unavailable	Text	Optional
Secondary Contact Email	Email address of alternate contact for continuity	Email	Optional, valid email format
Website	Company website URL for additional information and credibility verification	URL	Optional, valid URL
File Upload	The form should accept a Contact Information.pdf file upload. Parse and validate the document to confirm that the contact details entered match the uploaded file. 

3. Banking & Payment
Field Name	Description	Data Type	Validation
Bank Name	Name of financial institution where vendor account is held	Text	Required
Account Holder Name	Legal name on the bank account (must match business name)	Text	Required, match business name
Account Number	Unique bank account number for payment transfers	Number	Required, numeric, 8-18 digits
Account Type	Type of bank account (Checking, Savings, Business)	Dropdown	Required
Routing/SWIFT Code	Bank routing number (domestic) or SWIFT code (international) for wire transfers	Text	Required, valid format
IBAN (if applicable)	International Bank Account Number for international payments	Text	Optional, valid IBAN format
Payment Terms	Preferred payment schedule defining when payment is due after invoice	Dropdown	Required
Currency	Preferred currency for all transactions and invoicing	Dropdown	Required
File Upload	The form should accept a Banking Information.pdf file upload. Parse and validate the document to confirm that the banking information entered match the uploaded file.
 
4. Compliance & Certifications
Field Name	Description	Data Type	Validation
Tax Identification Number	Official tax ID, VAT number, or EIN for tax reporting and compliance	Text/Number	Required, valid format
Business License Number	Valid license number proving legal authorization to operate in jurisdiction	Text	Required
License Expiry Date	Expiration date of business operating license	Date	Required, future date
Insurance Provider	Name of company providing liability or business insurance coverage	Text	Required
Insurance Policy Number	Unique identifier for insurance policy	Text	Required
Insurance Expiry Date	Date when current insurance coverage expires (must be valid)	Date	Required, future date
Industry Certifications	Relevant quality or industry-specific certifications (ISO 9001, SOC 2, etc.)	Text	Optional
File Upload	The form should accept a Compliance & Certifications.pdf file upload. Parse and validate the document to confirm that the compliance & certificates details entered match the uploaded file.
Note: Sample documents are included in the Hackathon kit. Participants may use them as references to create additional files for testing the onboarding process with multiple vendors.
UI Forms Best Practices
•	Add step-by-step wizard with progress bar
•	Enable auto-save and "Save as Draft" functionality
•	Provide clear format examples for each field
•	Add real-time validation with helpful error messages
•	Allow multiple file formats and bulk upload
•	Ensure mobile optimization and browser compatibility
•	Send email confirmation with tracking link
•	Add pre-fill options from existing data or APIs
Vendor Dashboard Key Functionalities
•	Comprehensive Vendor List
Display a list of all vendors, including active, validated, denied, and deleted (soft/hard) records.
Each vendor should have an associated onboarding status such as:
o	Requested – Email sent, vendor hasn’t opened the link
o	Waiting for vendor response – Vendor opened the link but hasn’t submitted data
o	Waiting for missing data – Vendor shared partial or incorrect information
o	Waiting for validation – Vendor submitted details, awaiting procurement review
o	Validated – Vendor approved by procurement
o	Denied – Vendor rejected by procurement
o	Deleted – Vendor removed (If soft delete)
•	Dashboard Insights
Include summary metrics and visual indicators such as:
o	Count of vendors by status (including denied/deleted)
o	Display metrics like number of pending follow-ups, average vendor response time, and most common issues.
(Teams can use simple charts or graphs for visualization.)
•	Vendor Activity Log
Display a timeline view of all actions and communications per vendor, including emails sent, responses received, follow-ups, and status updates.
•	Filters and Search
Allow the procurement team to search and filter vendors by name, category, or onboarding status (e.g., validated, denied, deleted).
•	Notifications
Implement in-app notifications to alert the procurement team about vendor updates, responses, or status changes.
•	Export Option
Provide an option to export vendor data or reports as a downloadable PDF file.
•	Ability to soft delete (temporary disable) or hard delete (permanent removal) of vendor records
Vendor Follow-up Management Functionalities
•	Missing data in the submitted form
•	Incorrect or invalid data or uploaded files
•	Pending response to previous communications
•	Delayed response beyond a defined time period (auto-trigger follow-up)
•	Notify procurement if a vendor remains unresponsive after multiple follow-ups.
•	Automated Follow-up Templates: Generate dynamic email templates based on the type of issue (missing data, incorrect file, etc.).
•	Leverage LLM-based AI tools to automatically draft context-aware and polite follow-up messages.
