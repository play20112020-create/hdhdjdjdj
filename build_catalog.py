name: Build Catalog
on:
  workflow_dispatch:
permissions:
  contents: write
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.x'
      - run: python build_catalog.py
      - run: |
          git config user.name "github-actions"
          git config user.email "actions@github.com"
          git add ps2-archive.json ps3-archive.json
          git commit -m "Update catalogs" || echo "No changes"
          git push
