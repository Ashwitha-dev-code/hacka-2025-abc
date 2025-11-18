# Quick Push to New Branch: updated-dev

## 🚀 One-Command Push (PowerShell)

Run this from the `Cursor` directory:

```powershell
.\scripts\push-to-new-branch.ps1
```

## 📝 Manual Commands (Step-by-Step)

If you prefer to run commands manually:

### 1. Navigate to Project Root
```powershell
cd C:\Users\rgunde\OneDrive\hack-2025\Cursor
```

### 2. Check Current Status
```powershell
git status
```

### 3. Add All Changes
```powershell
git add .
```

### 4. Create Commit
```powershell
git commit -m "Updated codebase with latest changes"
```

### 5. Create and Switch to New Branch
```powershell
git checkout -b updated-dev
```

### 6. Push New Branch to Azure DevOps
```powershell
git push -u origin updated-dev
```

**When prompted:**
- **Username**: Your Azure DevOps username or email
- **Password**: Your Personal Access Token (PAT)

## 🔄 Complete Command Sequence (Copy-Paste)

```powershell
cd C:\Users\rgunde\OneDrive\hack-2025\Cursor
git add .
git commit -m "Updated codebase with latest changes"
git checkout -b updated-dev
git push -u origin updated-dev
```

## 🔑 Personal Access Token (PAT)

If you need to create a PAT:

1. Go to: https://dev.azure.com/evoketechnologies/_usersSettings/tokens
2. Click **"+ New Token"**
3. Configure:
   - **Name**: `Azure DevOps Push`
   - **Organization**: `evoketechnologies`
   - **Scopes**: **Code (Read & Write)**
4. Click **Create** and copy the token

## ✅ Verify Push Success

After pushing, verify at:
- Branch URL: https://dev.azure.com/evoketechnologies/TechTribe/_git/TechTribe?version=GBupdated-dev
- Repository: https://dev.azure.com/evoketechnologies/TechTribe/_git/TechTribe
- Switch branch dropdown to see `updated-dev`

## 🔀 Create Pull Request (Optional)

To merge `updated-dev` into `master`:

1. Go to: https://dev.azure.com/evoketechnologies/TechTribe/_git/TechTribe
2. Click **"Create Pull Request"**
3. Source: `updated-dev`
4. Target: `master`
5. Fill in PR details and create

## 🆘 Troubleshooting

### Error: "Branch already exists remotely"
**Solution**: Force push (use with caution):
```powershell
git push -u origin updated-dev --force
```

### Error: "Authentication failed"
**Solution**: 
- Use PAT, not regular password
- Verify PAT has "Code (Read & Write)" scope
- Check PAT hasn't expired

### Error: "No changes to commit"
**Solution**: 
- Check if changes are already committed: `git status`
- If already committed, just push: `git push -u origin updated-dev`

### Want to see what changed?
```powershell
git diff master..updated-dev
```

## 📚 Related Documentation

- **Full Deployment Guide**: `docs/AZURE_DEVOPS_DEPLOYMENT.md`
- **Quick Start**: `docs/AZURE_DEVOPS_QUICKSTART.md`
- **Push to Master**: `QUICK_PUSH_COMMANDS.md`

