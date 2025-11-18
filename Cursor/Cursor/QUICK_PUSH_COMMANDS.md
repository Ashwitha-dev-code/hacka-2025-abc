# Quick Push Commands to Azure DevOps

## 🚀 One-Command Push (PowerShell)

Run this from the `Cursor` directory:

```powershell
.\scripts\push-to-azure-devops.ps1
```

## 📝 Manual Commands (Step-by-Step)

If you prefer to run commands manually, here are the exact commands:

### 1. Navigate to Project Root
```powershell
cd C:\Users\rgunde\OneDrive\hack-2025\Cursor
```

### 2. Initialize Git (if not already done)
```powershell
git init
```

### 3. Add Remote Repository
```powershell
git remote add origin https://dev.azure.com/evoketechnologies/TechTribe/_git/TechTribe
```

**OR if remote already exists:**
```powershell
git remote set-url origin https://dev.azure.com/evoketechnologies/TechTribe/_git/TechTribe
```

### 4. Add All Files
```powershell
git add .
```

### 5. Create Initial Commit
```powershell
git commit -m "Initial commit: Vendor Onboarding System"
```

### 6. Create/Checkout Master Branch
```powershell
git branch -M master
```

### 7. Push to Azure DevOps
```powershell
git push -u origin master
```

**When prompted:**
- **Username**: Your Azure DevOps username or email
- **Password**: Your Personal Access Token (PAT) - NOT your regular password

## 🔑 Create Personal Access Token (PAT)

If you don't have a PAT:

1. Go to: https://dev.azure.com/evoketechnologies/_usersSettings/tokens
2. Click **"+ New Token"**
3. Configure:
   - **Name**: `Azure DevOps Push`
   - **Organization**: `evoketechnologies`
   - **Expiration**: Set appropriate date
   - **Scopes**: Check **Code (Read & Write)**
4. Click **Create**
5. **COPY THE TOKEN** (you won't see it again!)
6. Use this token as your password when pushing

## ✅ Verify Push Success

After pushing, verify at:
- Repository: https://dev.azure.com/evoketechnologies/TechTribe/_git/TechTribe
- You should see your files in the `master` branch

## 🔄 Next Steps After Push

1. **Create Pipeline:**
   - Go to: https://dev.azure.com/evoketechnologies/TechTribe/_build
   - Click **"New pipeline"**
   - Select **"Azure Repos Git"**
   - Choose **TechTribe** repository
   - Select **"Existing Azure Pipelines YAML file"**
   - Choose: `azure-pipelines-backend.yml`

2. **Configure Service Connection:**
   - Go to: Project Settings → Service connections
   - Create Azure Resource Manager connection
   - Name: `Azure-Service-Connection`

3. **Add Pipeline Variables:**
   - See: `docs/AZURE_DEVOPS_DEPLOYMENT.md` for complete list

## 🆘 Troubleshooting

### Error: "Authentication failed"
- **Solution**: Make sure you're using PAT, not your regular password
- Verify PAT has "Code (Read & Write)" scope
- Check PAT hasn't expired

### Error: "Remote already exists"
- **Solution**: Update remote URL:
  ```powershell
  git remote set-url origin https://dev.azure.com/evoketechnologies/TechTribe/_git/TechTribe
  ```

### Error: "Branch master already exists"
- **Solution**: Force rename branch:
  ```powershell
  git branch -M master
  ```

### Error: "Permission denied"
- **Solution**: 
  - Verify you have access to the repository
  - Check PAT permissions
  - Contact repository administrator

## 📚 Full Documentation

For complete deployment guide, see:
- **Quick Start**: `docs/AZURE_DEVOPS_QUICKSTART.md`
- **Full Guide**: `docs/AZURE_DEVOPS_DEPLOYMENT.md`
- **Scripts**: `scripts/README.md`

