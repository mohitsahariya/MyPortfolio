# Resume source

Place the current PDF at `resume/Mohit_Resume.pdf` and push it to the `main` branch.

The `Resume to Portfolio Sync` GitHub Actions workflow will extract the resume sections, validate that a professional summary is present, and deploy the updated portfolio. If extraction fails, the workflow stops before publishing a new deployment.
