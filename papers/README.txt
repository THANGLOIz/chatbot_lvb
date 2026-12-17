MEKONG DEMO BANK – RAG TEST DATA
================================

All content in this folder is synthetic and fictional. It is not official information
from LaoVietBank or any real financial institution. Do not treat demo values as real
bank fees, rates, products, branch locations, or operating hours.

Files:
1. 01_demo_bank_product_faq.pdf
   - Product descriptions and FAQ.
   - Test semantic retrieval from PDF text.

2. 02_demo_bank_website.html
   - Fictional website content: about, services, locations, contact.
   - Test HTML parsing and section-aware chunking.

3. 03_demo_service_statistics.csv
   - Synthetic aggregate service statistics.
   - No customer names, account numbers, phone numbers, or other personal data.
   - Test structured/tabular retrieval and numeric questions.

Suggested RAG questions:
- What is the minimum opening balance for the demo savings account?
- Which services are listed on the demo website?
- What are the demo opening hours for BR-002?
- How many Retail Mobile Banking requests were recorded in 2026-11?
- What is the average processing time for Business Fund Transfer in 2026-10?
- If the source does not contain a fact, does the chatbot clearly say it cannot find it?

Important:
- Start with these synthetic files only.
- Keep source metadata (filename, file type, section/page, ingestion time).
- For CSV, consider loading rows as structured records rather than treating the whole file
  as one long text document.
- Test citations/source links, unknown-answer behavior, and access control before using
  any company-approved internal data.
