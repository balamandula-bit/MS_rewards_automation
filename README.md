# MS Rewards Automation

Automates daily Microsoft Rewards tasks using Python and Playwright.

## What it does
- Opens Microsoft Edge with your existing login session
- Claims daily reward points on the Earn page
- Does Bing searches automatically until the daily limit is reached (60 points)
- Stops automatically when the limit is hit

## Requirements
- Windows 11
- Python 3.x
- Microsoft Edge (already installed)
- Playwright

## Setup

Install Playwright:
```bash
pip install playwright
```

## Usage

Double-click `RunMSRewards.bat` or run in terminal:
```bash
python ms_rewards.py
```

## Files
| File | Description |
|------|-------------|
| `ms_rewards.py` | Main automation script |
| `RunMSRewards.bat` | One-click launcher |

## Notes
- Make sure Edge is closed before running
- Your Microsoft account must already be logged in on Edge
- Script auto-kills any running Edge instances before starting