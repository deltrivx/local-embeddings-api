# GHCR Secrets to add in GitHub repo settings

Go to:
Settings -> Secrets and variables -> Actions -> New repository secret

Create these two secrets:

## GHCR_USERNAME
Your GitHub username, for example:

```text
deltrivx
```

## GHCR_TOKEN
A GitHub Personal Access Token with at least:

- write:packages
- read:packages
- repo

If you want to delete/overwrite packages more freely later, you may also include:

- delete:packages
