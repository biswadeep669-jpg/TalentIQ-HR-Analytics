# TalentIQ — Recruitment Intelligence & Workforce Planning
Praxis Business School | PGDM 2025–27 | Term V | Generative AI for Managers | Group 10

## Start on Windows
1. Install 64-bit Python 3.12 with the Python launcher. Extract the entire ZIP into a writable folder.
2. Double-click run_app.bat. First launch creates a local environment and downloads packages. Keep the terminal open. If the browser does not open, use the local URL printed there.
3. Press Ctrl+C in the terminal to stop. Reopen with the same launcher. For a clean reinstall remove only the generated .venv folder and relaunch.

## Manual setup on Windows, macOS or Linux
Open a terminal in the extracted TalentIQ folder. Use python3 in place of python where necessary. A virtual environment is recommended.

    python -m pip install -r requirements.txt
    python verify.py
    python -m streamlit run app.py --server.address 127.0.0.1

If the port is busy append --server.port 8502. Keep both CSVs beside app.py. The data is synthetic as of 28 December 2026. Do not distribute your environment or credentials.

## Five-minute presentation
1. Show Overview. Across 1,500 applications, 161 joined against 307 approved positions. Ask which process changes could improve the next hiring wave.
2. Open Funnel & delays. Of 774 interviewees, 249 received offers. This difference includes selection decisions. Separately, 162 interview-stage withdrawals include 62 scheduling conflicts. Pilot flexible slots and track scheduling withdrawals per interview invitation. Capture invitations separately for that future KPI.
3. Compare hiring channels by cost per hire, then switch to department and job role. Employee Referral generated 39 joins at roughly ₹9,329 each. Test the pattern within similar jobs before reallocating spend. Check whether broad access is maintained.
4. In Workforce planner, start with 146 vacancies. With zero pipeline credit and 161 joins per 1,500 applications, round 146 × 1,500 / 161 up to 1,361 new applications. Set expected pipeline joins to 10 and inspect the change. These are assumptions, not guaranteed outcomes. Active cases are capped per requisition. Remaining budget means approved recruitment budget less recorded recruitment expenditure. Salary is excluded.
5. Select Business Analytics in the sidebar. Inspect Skills gaps, then choose a role for an inclusive job description. Missing profile mentions may reflect incomplete data. Reset filters to All for company totals.
6. Open AI consultant. Ask “What interview scheduling experiment should we run, and how would we measure it?” Review the aggregate evidence, generate the draft and verify its figures. Export the memo or download CSVs directly from the relevant pages.

## Live generation
Use your own OpenAI API key with API access and available quota. Enter it in the password field or set OPENAI_API_KEY in the server environment. OPENAI_MODEL can override gpt-4.1-mini with a compatible Responses API model. Internet and API charges may apply. A request sends aggregate evidence, instructions, topic and your question to OpenAI with store disabled. Never include personal details or keys in the question. Keep this app local. Review every generated suggestion before use. No automated candidate ranking is implemented.
If generation fails, check credentials, model access, connectivity and billing. The dashboard works independently after installation. There is no simulated advice in the app.

## Reproducibility
analytics_hr.py contains the calculations and API client. app.py renders the interface. Run python verify.py to reconcile the original CSV snapshots and python test_ui.py for Streamlit checks with a mocked API. These checks assume the supplied files. Tested using Python 3.12, Streamlit 1.69, pandas 2.2.3 and Plotly 7.3 on Linux. Windows launcher and live API access require local verification.
