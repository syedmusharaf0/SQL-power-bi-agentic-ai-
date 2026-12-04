# Clone and open in Cursor

After the code is pushed to GitHub:

```powershell
git clone <your-repo-url>
cd enterprise-data-agent
cursor .
```

Then in Cursor's terminal:

```powershell
.\scripts\setup.ps1
```

Edit `.env` with your local SQL Server, MySQL, Power BI and Groq settings.
Do not commit `.env`.

Run the full app:

```powershell
.\scripts\dev.ps1
```

Open http://localhost:5173. Use the sidebar to open SQL Server Agent,
MySQL Agent or Power BI Agent separately.

Run the agent from CLI if preferred:

```powershell
.\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "src"
python -m enterprise_data_agent.agent.main "Search MySQL schema for project cost"
```

Review proposals as the human approver:

```powershell
python -m enterprise_data_agent.admin list
```
