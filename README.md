# git-agent

A read-only repository assistant built with LangChain's `create_agent`.
It answers questions about a local project by exploring its files with tools.

> Status: early stage. Currently the agent can only list files and directories.

## Features

- `list_files` tool: lists files and subdirectories (relative to the project root)
- Read-only by design: the agent cannot write, delete, or run commands
- Path safety: the tool refuses any path outside the project root
- The project path is kept in `.env`, so it is never committed or sent to the model provider

## Requirements

- [uv](https://docs.astral.sh/uv/)
- An API key for the model provider

## Setup

```bash
uv sync
cp .env.example .env
```

Then fill in `.env`:

```
GOOGLE_API_KEY=your_key
ROOT_PATH=absolute/path/to/the/project/to/inspect
```

## Usage

```bash
uv run main.py
```
