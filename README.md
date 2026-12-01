# AI Complaint Registration

Complete project files are in `equalai/`. The `full-backup/` parts contain a ZIP of every local file, including the virtual environment, SQLite database, and secret key.

To reassemble on Windows PowerShell:

```powershell
$parts = Get-ChildItem full-backup/equalai-complete.zip.part* | Sort-Object Name
$out = [IO.File]::Create('equalai-complete.zip')
try { foreach ($part in $parts) { $bytes = [IO.File]::ReadAllBytes($part.FullName); $out.Write($bytes, 0, $bytes.Length) } } finally { $out.Dispose() }
```
