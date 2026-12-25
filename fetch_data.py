name: Auto Update Football Data

on:
schedule:
# 每 15 分鐘自動喺雲端跑一次（唔使開電腦）
- cron: '*/15 * * * *'
workflow_dispatch:

permissions:
contents: write

jobs:
update:
runs-on: ubuntu-latest
steps:
- name: Checkout repository
uses: actions/checkout@v4

  - name: Set up Python
    uses: actions/setup-python@v5
    with:
      python-version: '3.11'

  - name: Install requests
    run: pip install requests

  - name: Fetch fixtures, HKJC odds and RSS news
    env:
      API_FOOTBALL_KEY: ${{ secrets.API_FOOTBALL_KEY }}
    run: python fetch_data.py

  - name: Commit and push data.json
    run: |
      git config --local user.email "action@github.com"
      git config --local user.name "GitHub Action"
      git add data.json
      git diff --quiet && git diff --staged --quiet || git commit -m "Auto update data.json"
      git push
