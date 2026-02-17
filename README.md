# Cron Manager

Manage cron jobs from CLI.

## Features

- 📋 List cron jobs
- ➕ Add/remove jobs
- ⏰ Enable/disable jobs
- 🧪 Test job syntax
- 📊 Statistics

## Usage

```bash
cron list
cron add "*/5 * * * *" "echo hello"
cron disable 3
cron enable 3
cron remove 3
cron test "*/5 * * * * echo test"
```

## Install

```bash
pip install cron-manager
```

## License

MIT
