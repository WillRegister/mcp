# MCP Protocol Notes

This directory is for learning and building a reusable MCP client foundation.

## Current State

- `/home/will/mcp_server` is the old experimental MCP server code
- `/home/will/mcp_client` is still mostly transport experiments
- the newer site/backend does **not** use this client yet
- the site/backend currently talks to MCP over HTTP using a custom Node client

## Core MCP Lifecycle

For a normal client session, the sequence is:

1. connect transport
2. send `initialize`
3. receive `InitializeResult`
4. send `notifications/initialized`
5. call `tools/list`, `tools/call`, resources, prompts, etc.

That applies to both stdio and streamable HTTP.

## Stdio Shape

At the wire level, stdio is line-delimited JSON-RPC messages.
The server reads one JSON-RPC message per line from stdin and writes one per line to stdout.

High-level steps:

1. spawn subprocess
2. write initialize request to stdin
3. read initialize response from stdout
4. send initialized notification
5. continue with tool discovery and tool calls

## Streamable HTTP Shape

For streamable HTTP:

1. POST `initialize` to the MCP endpoint
2. read the response, often as `text/event-stream`
3. store `mcp-session-id`
4. POST `notifications/initialized` with `mcp-session-id`
5. POST `tools/call` and other requests with that same session id

Clients must send:

- `Accept: application/json, text/event-stream`

## Why Stdio Is Still Unclear Here

The older experiments did not produce a reliable stdio handshake in this environment through the SDK server transport.

That means:

- the official Python client transport works
- a hand-written stdio server loop works
- FastMCP/SDK stdio server transport is the specific failing layer here on the current runtime

This means the clean workaround is:

- keep using the MCP SDK for types, schemas, and client sessions
- replace only the server-side stdio transport with an explicit JSON-RPC loop
- keep the transport behavior easy to read and debug

## Immediate Goal For This Client

Build a reusable client foundation that can:

- load server targets from config
- support `stdio` and `streamable-http`
- initialize sessions correctly
- list tools
- call tools
- print raw responses for debugging
- later expose a model/tool loop for local or API models
