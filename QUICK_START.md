# GTM API Tool - Quick Start

## Setup (One Time)

1. **Credentials are already in place** ✅
   - Located at: `.gtm-api/credentials.json`
   - These work for **ALL containers** you have access to

2. **Authenticate** (one time per machine):
   ```bash
   cd /Users/vj/Documents/work/ES/tickets/.gtm-api
   python3 gtm_api_tool.py --auth
   ```

## Usage Examples

### FDU Container (GTM-M4M6SDN)
```bash
# List tags
python3 gtm_api_tool.py --list-tags \
  --account-id 6000400879 \
  --container-id 30434954 \
  --workspace-id 53

# Update consent settings (dry run)
python3 gtm_api_tool.py --update-consent \
  --account-id 6000400879 \
  --container-id 30434954 \
  --workspace-id 53 \
  --dry-run

# Update consent settings (actual)
python3 gtm_api_tool.py --update-consent \
  --account-id 6000400879 \
  --container-id 30434954 \
  --workspace-id 53
```

### Any Other Container

1. **Get container info from GTM URL**:
   ```
   https://tagmanager.google.com/#/container/accounts/ACCOUNT_ID/containers/CONTAINER_ID/workspaces/WORKSPACE_ID
   ```

2. **List workspaces** (to find workspace ID):
   ```bash
   python3 gtm_api_tool.py --list-workspaces \
     --account-id YOUR_ACCOUNT_ID \
     --container-id YOUR_CONTAINER_ID
   ```

3. **Use the tool**:
   ```bash
   python3 gtm_api_tool.py --list-tags \
     --account-id YOUR_ACCOUNT_ID \
     --container-id YOUR_CONTAINER_ID \
     --workspace-id YOUR_WORKSPACE_ID
   ```

## From Any Ticket Folder

You can run the tool from anywhere:

```bash
# From any ticket folder
python3 ../.gtm-api/gtm_api_tool.py --list-tags \
  --account-id 6000400879 \
  --container-id 30434954 \
  --workspace-id 53
```

Or add to your PATH for global access.

## Important Notes

- ✅ **Credentials are reusable** - Same credentials for all containers
- ✅ **Token is saved** - Only need to authenticate once per machine
- ✅ **Changes are in workspace** - Must publish manually in GTM
- ✅ **Can rollback** - GTM creates new versions when publishing

