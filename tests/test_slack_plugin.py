"""The slack plugin's MCP server, against a local server that stands in for Slack.

Run with: uv run --no-project --with pytest --with ./plugins/slack/server pytest tests/test_slack_plugin.py
"""

import asyncio
import functools
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

import pytest
import slack_tools
from mcp import Client, StdioServerParameters, stdio_client
from mcp.server.mcpserver.exceptions import ToolError

PEOPLE = {"U1": {"profile": {"display_name": "Ana"}}, "U2": {"profile": {"display_name": ""}, "real_name": "Ben Lee"}}


@pytest.fixture
def workspace(monkeypatch):
    """Answers by method name. A test adds pages of answers; `asked` holds what the server sent."""
    answers: dict[str, list[dict]] = {}
    asked: list[tuple[str, dict]] = []

    class Slack(BaseHTTPRequestHandler):
        def do_POST(self):
            method = self.path.rsplit("/", 1)[-1]
            given = {k: v[0] for k, v in parse_qs(self.rfile.read(int(self.headers["Content-Length"] or 0)).decode()).items()}
            asked.append((method, given))
            if method == "users.info":
                answer = {"user": PEOPLE[given["user"]]}
            else:
                answer = answers[method].pop(0)
            limited = answer.get("error") == "ratelimited"
            self.send_response(429 if limited else 200)
            self.send_header("Content-Type", "application/json")
            if limited:
                self.send_header("Retry-After", "0")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": "error" not in answer, **answer}).encode())

        def log_message(self, *_):
            pass

    http = HTTPServer(("127.0.0.1", 0), Slack)
    threading.Thread(target=http.serve_forever, daemon=True).start()
    for name in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("SLACK_BOT_TOKEN", "xoxb-1")
    address = f"http://127.0.0.1:{http.server_port}/api/"
    monkeypatch.setattr(slack_tools, "WebClient", functools.partial(slack_tools.WebClient, base_url=address))
    slack_tools._slack.cache_clear()
    slack_tools._name.cache_clear()
    yield answers, asked
    http.shutdown()
    http.server_close()


def test_lists_every_page_of_channels_and_direct_messages(workspace):
    answers, asked = workspace
    answers["users.conversations"] = [
        {"channels": [{"id": "C1", "name": "agent-ops"}], "response_metadata": {"next_cursor": "more"}},
        {"channels": [{"id": "C2", "name": "money", "is_private": True}, {"id": "D1", "is_im": True, "user": "U2"}]},
    ]
    assert slack_tools.list_conversations() == "C1: #agent-ops\nC2: #money (private)\nD1: direct messages with Ben Lee"
    assert [given.get("cursor") for method, given in asked if method == "users.conversations"] == [None, "more"]


def test_reads_a_channel_oldest_first_with_names(workspace):
    answers, _ = workspace
    answers["conversations.history"] = [
        {"messages": [{"ts": "120.0", "user": "U2", "text": "<@U1> yes"}, {"ts": "60.0", "user": "U1", "text": "Ship it?", "reply_count": 2}]}
    ]
    assert slack_tools.read_conversation("C1").splitlines() == [
        "[60.0] 1970-01-01 00:01 UTC, Ana: Ship it? (2 replies)",
        "[120.0] 1970-01-01 00:02 UTC, Ben Lee: @Ana yes",
    ]


def test_a_long_thread_gives_its_newest_replies(workspace):
    answers, asked = workspace
    replies = [{"ts": f"{n}.0", "bot_id": "B1", "text": f"reply {n}"} for n in range(4)]
    answers["conversations.replies"] = [{"messages": replies[:2], "response_metadata": {"next_cursor": "more"}}, {"messages": replies[2:]}]
    shown = slack_tools.read_conversation("C1", thread="0.0", limit=2)
    assert "reply 1" not in shown and shown.index("reply 2") < shown.index("reply 3")
    assert asked[0][1]["ts"] == "0.0"


def test_posts_as_markdown_in_a_thread(workspace):
    answers, asked = workspace
    answers["chat.postMessage"] = [{"ts": "9.9"}]
    assert "9.9" in slack_tools.send_message("C1", "**Done.** R&D = 1+1", thread="1.0")
    [(_, given)] = asked
    assert (given["channel"], given["markdown_text"], given["thread_ts"]) == ("C1", "**Done.** R&D = 1+1", "1.0")


def test_waits_when_slack_asks_it_to(workspace):
    answers, _ = workspace
    answers["chat.postMessage"] = [{"error": "ratelimited"}, {"ts": "9.9"}]
    assert "9.9" in slack_tools.send_message("C1", "Hi")


@pytest.mark.parametrize("to", ["U1", "#agent-ops", "agent-ops", "C1,U1", ""])
def test_takes_only_the_id_of_a_conversation(workspace, to):
    """With a person's id, Slack would message anyone in the workspace."""
    with pytest.raises(ToolError, match="list_conversations"):
        slack_tools.send_message(to, "Hi")
    with pytest.raises(ToolError, match="list_conversations"):
        slack_tools.read_conversation(to)
    assert workspace[1] == []


def test_says_what_to_do_when_slack_refuses(workspace):
    answers, _ = workspace
    answers["chat.postMessage"] = [{"error": "not_in_channel"}, {"error": "missing_scope", "needed": "chat:write"}]
    with pytest.raises(ToolError, match="/invite"):
        slack_tools.send_message("C1", "Hi")
    with pytest.raises(ToolError, match="missing: chat:write"):
        slack_tools.send_message("C1", "Hi")
    with pytest.raises(ToolError, match="Shorten"):
        slack_tools.send_message("C1", "x" * 12_001)


def test_refuses_a_persons_token_without_showing_it(workspace, monkeypatch):
    monkeypatch.setenv("SLACK_BOT_TOKEN", "xoxp-secret")
    with pytest.raises(ToolError) as problem:
        slack_tools.list_conversations()
    assert "xoxb-" in str(problem.value) and "secret" not in str(problem.value)


def test_an_agent_can_start_it_and_sees_errors_as_text():
    async def main():
        command = StdioServerParameters(command=sys.executable, args=["-c", "import slack_tools; slack_tools.main()"], env={})
        async with Client(stdio_client(command)) as client:
            tools = {tool.name for tool in (await client.list_tools()).tools}
            answer = await client.call_tool("list_conversations", {})
        return tools, answer

    tools, answer = asyncio.run(main())
    assert tools == {"list_conversations", "read_conversation", "send_message"}
    assert answer.is_error and "SLACK_BOT_TOKEN" in answer.content[0].text
