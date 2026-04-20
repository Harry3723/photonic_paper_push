# Photonic Paper Push

This project fetches and ranks papers for your target direction:

- optical computing
- photonic integrated circuits for AI accelerators
- analog compute with photonic components integrated on chip
- AI tensor core / photonic tensor core

Default weekly selection policy:

- 2 papers from the most recent 30 days
- 2 papers from 30 days to 2 years ago
- the older bucket avoids previously pushed papers by checking local history

PushPlus integration follows the same pattern as the stock project you shared:

- `PUSHPLUS_TOKEN`
- optional `PUSHPLUS_TOPIC`
- markdown push
- automatic message chunking for long reports

SMTP email delivery is also supported and can run together with PushPlus:

- generic SMTP server
- multiple recipients with comma-separated `EMAIL_TO`
- both channels can deliver the same report in one run

## Journal Whitelist

- Science
- Science Advances
- Science Robotics
- Nature
- Nature Communications
- Nature Photonics
- Optica
- Optics Letters
- Optics Express
- Nanophotonics
- Journal of Lightwave Technology

## Ranking Logic

The project combines:

1. journal whitelist filtering
2. OpenAlex title + abstract retrieval
3. topic relevance scoring
4. paper-level impact signals
5. journal-level impact proxy signals
6. history-based deduplication

It rewards signals such as:

- photonic tensor core
- photonic / optical neural network
- optical matrix-vector multiplication
- analog / in-memory photonic computing
- integrated photonics / photonic integrated circuit
- silicon photonics / thin-film lithium niobate
- inference / training / AI acceleration

It downranks off-target directions such as:

- quantum computing
- optical communications / wireless links
- solar / photocatalysis
- microscopy / biomedical
- sensing

## Local Run

```bash
cd photonic_paper_push
pip install -r requirements.txt
copy .env.example .env
python main.py --dry-run --print-report
```

Send a report immediately:

```bash
python main.py --force
```

If both PushPlus and SMTP are configured, the same report will be sent to both channels.

## GitHub Actions

The workflow is in [`.github/workflows/weekly_photonic_papers.yml`](.github/workflows/weekly_photonic_papers.yml).

Current schedule:

- target timezone: `America/Chicago`
- target push time: every Monday at `10:00` Austin local time
- GitHub Actions runs at both `15:00 UTC` and `16:00 UTC` on Monday
- code only sends during the local `10:00-10:29` window, so daylight saving changes still keep the Austin 10:00 behavior

Required GitHub repository secrets:

- `PUSHPLUS_TOKEN`
- `PUSHPLUS_TOPIC` optional
- `SMTP_HOST`
- `SMTP_PORT`
- `SMTP_USERNAME`
- `SMTP_PASSWORD`
- `SMTP_USE_STARTTLS` optional
- `SMTP_USE_SSL` optional
- `EMAIL_FROM`
- `EMAIL_TO`
- `OPENALEX_MAILTO` recommended

Recommended repository variables are not required because the workflow already sets:

- `TIMEZONE=America/Chicago`
- `PUSH_FREQUENCY=weekly`
- `PUSH_WEEKDAY=0`
- `PUSH_HOUR=10`
- `PUSH_MINUTE=0`
- `PUSH_WINDOW_MINUTES=30`

## Files

- [main.py](main.py)
- [src/photonic_paper_push/service.py](src/photonic_paper_push/service.py)
- [src/photonic_paper_push/scoring.py](src/photonic_paper_push/scoring.py)
- [src/photonic_paper_push/pushplus.py](src/photonic_paper_push/pushplus.py)
- [src/photonic_paper_push/email_sender.py](src/photonic_paper_push/email_sender.py)
- [data/push_history.json](data/push_history.json) generated after successful runs
