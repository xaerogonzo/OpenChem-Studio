from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from .tools import ToolDefinition


@dataclass(slots=True)
class ToolCall:
    id: str
    name: str
    input: dict


@dataclass(slots=True)
class AIMessage:
    role: str  # "user", "assistant", or "tool" (a tool's result, fed back)
    content: str
    # Only set on an "assistant" message that requested tool calls (the
    # model's own tool-use turn) -- carried so a later provider.complete()
    # call in the same tool loop can re-serialize it in that provider's
    # own wire format.
    tool_calls: list[ToolCall] = field(default_factory=list)
    # Only set on a "tool" role message: which tool_calls[i].id this is
    # the result for.
    tool_call_id: str | None = None


@dataclass(slots=True)
class AIRequest:
    system_context: str
    messages: list[AIMessage]
    model: str
    api_key: str


@dataclass(slots=True)
class AIResponse:
    text: str
    # Non-empty means the model wants these tools run before it can finish
    # replying -- the caller (AIAssistantPanel) executes each locally and
    # calls complete() again with the results appended, never handing tool
    # execution to the provider itself.
    tool_calls: list[ToolCall] = field(default_factory=list)
    stop_reason: str = "end_turn"


class AIProviderError(Exception):
    """Raised when a provider can't produce a response — missing SDK,
    missing/bad API key, or a network/API failure. Always caught by the
    panel and shown as an inline chat message, never allowed to propagate
    into a crash.
    """


class AIProvider(ABC):
    """Plugin-local provider abstraction.

    Deliberately not part of `openchem.plugins.interfaces` — core never
    needs to know this exists, since the AI assistant is a bundled plugin,
    not a core feature (see docs/PLUGIN_SDK.md / docs/ARCHITECTURE.md for why).
    """

    provider_id: str
    default_model: str
    # Most providers need an Anthropic/OpenAI-style API key; ClaudeCLIProvider
    # below authenticates via a locally-logged-in `claude` CLI session
    # instead, so _ProviderSettingsDialog (panel.py) uses this to decide
    # whether to even show an API key field.
    requires_api_key: bool = True
    # Anthropic and OpenAI-compatible SDKs support tool-calling natively;
    # ClaudeCLIProvider's single-shot `--tools ""` text-completion mode
    # does not (and must not gain arbitrary tool access here -- that flag
    # disables Claude Code's OWN tools, unrelated to this app-level
    # tool-calling loop). AIAssistantPanel checks this before ever passing
    # `tools=` into complete().
    supports_tools: bool = False

    @abstractmethod
    def complete(self, request: AIRequest, tools: list[ToolDefinition] | None = None) -> AIResponse:
        """Send `request` and return the full reply. Synchronous — callers
        (panel.py) are responsible for running this off the GUI thread.
        `tools`, when the provider's `supports_tools` is True, are offered
        to the model — a returned `AIResponse.tool_calls` means the model
        wants them run before it can finish; providers that don't support
        tools ignore this parameter."""

    def stream(
        self,
        request: AIRequest,
        on_chunk: Callable[[str], None],
        tools: list[ToolDefinition] | None = None,
    ) -> AIResponse:
        """Like `complete()`, but calls `on_chunk(text_fragment)` as text
        arrives instead of only returning it all at the end. Default
        implementation here is exactly today's non-streaming behavior — a
        single `on_chunk` call with the whole reply — so a provider that
        doesn't override this (`ClaudeCLIProvider`, whose CLI invocation
        has no incremental-output mode this app uses) behaves identically
        to before streaming existed, via inheritance rather than a special
        case in the caller."""
        response = self.complete(request, tools)
        on_chunk(response.text)
        return response


def _anthropic_messages(messages: list[AIMessage]) -> list[dict]:
    """Serializes the generic `AIMessage` list into Anthropic's own wire
    shape. A plain user/assistant text message stays a simple
    `{"role": ..., "content": <str>}` (unchanged from before tool-calling
    existed) -- only a message that's part of a tool-call/result exchange
    gets Anthropic's structured content-block form.
    """
    serialized = []
    for message in messages:
        if message.role == "tool":
            serialized.append(
                {
                    "role": "user",
                    "content": [
                        {"type": "tool_result", "tool_use_id": message.tool_call_id, "content": message.content}
                    ],
                }
            )
        elif message.tool_calls:
            content = []
            if message.content:
                content.append({"type": "text", "text": message.content})
            content.extend(
                {"type": "tool_use", "id": tc.id, "name": tc.name, "input": tc.input} for tc in message.tool_calls
            )
            serialized.append({"role": "assistant", "content": content})
        else:
            serialized.append({"role": message.role, "content": message.content})
    return serialized


def _anthropic_response(message) -> AIResponse:
    """Shared parsing for both `AnthropicProvider.complete()` (a plain
    `Message`) and `.stream()` (a `Message` from `stream.get_final_message()`
    -- same shape, so one parser covers both)."""
    text = "".join(block.text for block in message.content if hasattr(block, "text"))
    tool_calls = [
        ToolCall(id=block.id, name=block.name, input=block.input)
        for block in message.content
        if getattr(block, "type", None) == "tool_use"
    ]
    stop_reason = message.stop_reason if isinstance(message.stop_reason, str) else "end_turn"
    return AIResponse(text=text, tool_calls=tool_calls, stop_reason=stop_reason)


def _anthropic_create_kwargs(request: AIRequest, default_model: str, tools: list[ToolDefinition] | None) -> dict:
    kwargs = dict(
        model=request.model or default_model,
        max_tokens=1024,
        system=request.system_context,
        messages=_anthropic_messages(request.messages),
    )
    if tools:
        kwargs["tools"] = [
            {"name": t.name, "description": t.description, "input_schema": t.input_schema} for t in tools
        ]
    return kwargs


class AnthropicProvider(AIProvider):
    provider_id = "anthropic"
    default_model = "claude-sonnet-4-5"
    supports_tools = True

    def complete(self, request: AIRequest, tools: list[ToolDefinition] | None = None) -> AIResponse:
        try:
            import anthropic
        except ImportError as exc:
            raise AIProviderError(
                "The 'anthropic' package is not installed. Run: uv sync --extra ai"
            ) from exc
        if not request.api_key:
            raise AIProviderError("No Anthropic API key configured.")

        try:
            client = anthropic.Anthropic(api_key=request.api_key)
            message = client.messages.create(**_anthropic_create_kwargs(request, self.default_model, tools))
        except Exception as exc:  # noqa: BLE001 - surface any SDK/network error uniformly
            raise AIProviderError(f"Anthropic request failed: {exc}") from exc

        return _anthropic_response(message)

    def stream(
        self,
        request: AIRequest,
        on_chunk: Callable[[str], None],
        tools: list[ToolDefinition] | None = None,
    ) -> AIResponse:
        try:
            import anthropic
        except ImportError as exc:
            raise AIProviderError(
                "The 'anthropic' package is not installed. Run: uv sync --extra ai"
            ) from exc
        if not request.api_key:
            raise AIProviderError("No Anthropic API key configured.")

        try:
            client = anthropic.Anthropic(api_key=request.api_key)
            # `.text_stream` only ever yields text deltas -- tool_use
            # blocks (and their incrementally-streamed input JSON) arrive
            # through separate stream events this app doesn't need to
            # observe live, since `get_final_message()` returns the
            # complete assembled Message (text AND any tool_use blocks)
            # once the stream ends.
            with client.messages.stream(
                **_anthropic_create_kwargs(request, self.default_model, tools)
            ) as message_stream:
                for text in message_stream.text_stream:
                    on_chunk(text)
                message = message_stream.get_final_message()
        except Exception as exc:  # noqa: BLE001 - surface any SDK/network error uniformly
            raise AIProviderError(f"Anthropic request failed: {exc}") from exc

        return _anthropic_response(message)


def _openai_messages(messages: list[AIMessage]) -> list[dict]:
    """Serializes the generic `AIMessage` list into the OpenAI Chat
    Completions wire shape. A plain user/assistant text message stays
    `{"role": ..., "content": <str>}` (unchanged from before tool-calling
    existed) -- only a message that's part of a tool-call/result exchange
    gets the structured `tool_calls`/`tool` form.
    """
    serialized = []
    for message in messages:
        if message.role == "tool":
            serialized.append(
                {"role": "tool", "tool_call_id": message.tool_call_id, "content": message.content}
            )
        elif message.tool_calls:
            serialized.append(
                {
                    "role": "assistant",
                    "content": message.content or None,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {"name": tc.name, "arguments": json.dumps(tc.input)},
                        }
                        for tc in message.tool_calls
                    ],
                }
            )
        else:
            serialized.append({"role": message.role, "content": message.content})
    return serialized


def _openai_create_kwargs(
    request: AIRequest,
    default_model: str,
    tools: list[ToolDefinition] | None,
    temperature: float | None = None,
    max_tokens: int | None = None,
    frequency_penalty: float | None = None,
) -> dict:
    messages = [{"role": "system", "content": request.system_context}]
    messages.extend(_openai_messages(request.messages))
    kwargs = dict(model=request.model or default_model, messages=messages)
    if temperature is not None:
        kwargs["temperature"] = temperature
    if max_tokens is not None:
        kwargs["max_tokens"] = max_tokens
    if frequency_penalty is not None:
        kwargs["frequency_penalty"] = frequency_penalty
    if tools:
        kwargs["tools"] = [
            {
                "type": "function",
                "function": {"name": t.name, "description": t.description, "parameters": t.input_schema},
            }
            for t in tools
        ]
    return kwargs


def _openai_response(response) -> AIResponse:
    """Shared parsing for `OpenAICompatibleProvider.complete()`'s single
    non-streamed response object."""
    message = response.choices[0].message
    raw_tool_calls = getattr(message, "tool_calls", None)
    tool_calls = []
    if isinstance(raw_tool_calls, list):
        for tc in raw_tool_calls:
            try:
                tool_input = json.loads(tc.function.arguments)
            except (json.JSONDecodeError, AttributeError):
                tool_input = {}
            tool_calls.append(ToolCall(id=tc.id, name=tc.function.name, input=tool_input))
    finish_reason = response.choices[0].finish_reason
    stop_reason = finish_reason if isinstance(finish_reason, str) else "stop"
    return AIResponse(text=message.content or "", tool_calls=tool_calls, stop_reason=stop_reason)


class OpenAICompatibleProvider(AIProvider):
    """Covers two of the three requested backends with one implementation:
    real OpenAI (default base_url) and local Ollama (its `/v1` endpoint
    speaks the same chat-completions shape) — configured, not subclassed.
    """

    supports_tools = True

    def __init__(
        self,
        provider_id: str,
        default_model: str,
        base_url: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        frequency_penalty: float | None = None,
        retry_empty: int = 0,
    ) -> None:
        self.provider_id = provider_id
        self.default_model = default_model
        self._base_url = base_url
        # None leaves the server's own default. A local model's default (Ollama's is 0.8) is loose for tool calling: a live qwen2.5:14b run
        # invented about seventy settings for one calculator and drifted into Thai mid-reply.
        self._temperature = temperature
        # A bound on one reply, and a penalty on repeating itself. **MEASURED 2026-11-02 on a local qwen2.5:14b, 5 to 6 trials each, the same captured request:** with only the temperature, 4 of 6 first
        # turns RAN AWAY (10 to 20 minutes before a single chunk, because Ollama emits a tool call only when it is finished, and the model was writing an endless list of invented settings); with a
        # cap of 1024 tokens and a frequency penalty of 0.5, 3 of 5 were a clean tool call in about 12 s and the one runaway was bounded at about 170 s. A repeat penalty instead of the frequency
        # penalty did worse (1 of 5). One model: another local model may want other numbers, and None leaves the server's own.
        self._max_tokens = max_tokens
        self._frequency_penalty = frequency_penalty
        # How many times to ask again when a reply comes back with NO text and NO tool call. Measured 2026-11-02 on a local qwen2.5:14b: 5 of about 25 completed turns, each back in 11 to 16 s (the
        # server dropped a tool call it could not parse), so one retry is cheap and a hosted provider, which does not do this, is left at 0.
        self._retry_empty = retry_empty

    def _resolve_api_key(self, request: AIRequest) -> str:
        # Ollama's OpenAI-compatible endpoint doesn't check the key, but the
        # SDK still requires a non-empty string to construct a client.
        api_key = request.api_key or ("ollama" if self._base_url else "")
        if not api_key:
            raise AIProviderError(f"No API key configured for {self.provider_id}.")
        return api_key

    def complete(self, request: AIRequest, tools: list[ToolDefinition] | None = None) -> AIResponse:
        try:
            import openai
        except ImportError as exc:
            raise AIProviderError(
                "The 'openai' package is not installed. Run: uv sync --extra ai"
            ) from exc

        api_key = self._resolve_api_key(request)
        try:
            client = openai.OpenAI(api_key=api_key, base_url=self._base_url)
            response = client.chat.completions.create(
                **_openai_create_kwargs(request, self.default_model, tools, self._temperature, self._max_tokens, self._frequency_penalty)
            )
        except Exception as exc:  # noqa: BLE001
            raise AIProviderError(f"{self.provider_id} request failed: {exc}") from exc

        return _openai_response(response)

    def stream(
        self,
        request: AIRequest,
        on_chunk: Callable[[str], None],
        tools: list[ToolDefinition] | None = None,
    ) -> AIResponse:
        response = self._stream_once(request, on_chunk, tools)
        for _ in range(self._retry_empty):
            if response.text or response.tool_calls:
                break
            response = self._stream_once(request, on_chunk, tools)
        return response

    def _stream_once(
        self,
        request: AIRequest,
        on_chunk: Callable[[str], None],
        tools: list[ToolDefinition] | None,
    ) -> AIResponse:
        try:
            import openai
        except ImportError as exc:
            raise AIProviderError(
                "The 'openai' package is not installed. Run: uv sync --extra ai"
            ) from exc

        api_key = self._resolve_api_key(request)
        create_kwargs = _openai_create_kwargs(request, self.default_model, tools, self._temperature, self._max_tokens, self._frequency_penalty)
        create_kwargs["stream"] = True

        text_parts: list[str] = []
        # Streamed tool calls arrive as partial fragments across multiple
        # chunks, matched by `index` (OpenAI's own streaming-tool-calls
        # convention) -- `function.name`/`.arguments` each accumulate as a
        # running string until the stream ends, not one full value per
        # chunk.
        tool_call_fragments: dict[int, dict[str, str]] = {}
        finish_reason: str | None = None
        try:
            client = openai.OpenAI(api_key=api_key, base_url=self._base_url)
            for chunk in client.chat.completions.create(**create_kwargs):
                choice = chunk.choices[0]
                delta = choice.delta
                if delta.content:
                    text_parts.append(delta.content)
                    on_chunk(delta.content)
                for tc_delta in delta.tool_calls or []:
                    fragment = tool_call_fragments.setdefault(
                        tc_delta.index, {"id": "", "name": "", "arguments": ""}
                    )
                    if tc_delta.id:
                        fragment["id"] = tc_delta.id
                    if tc_delta.function and tc_delta.function.name:
                        fragment["name"] += tc_delta.function.name
                    if tc_delta.function and tc_delta.function.arguments:
                        fragment["arguments"] += tc_delta.function.arguments
                if choice.finish_reason:
                    finish_reason = choice.finish_reason
        except Exception as exc:  # noqa: BLE001
            raise AIProviderError(f"{self.provider_id} request failed: {exc}") from exc

        tool_calls = []
        for fragment in tool_call_fragments.values():
            try:
                tool_input = json.loads(fragment["arguments"]) if fragment["arguments"] else {}
            except json.JSONDecodeError:
                tool_input = {}
            tool_calls.append(ToolCall(id=fragment["id"], name=fragment["name"], input=tool_input))

        stop_reason = finish_reason if isinstance(finish_reason, str) else "stop"
        return AIResponse(text="".join(text_parts), tool_calls=tool_calls, stop_reason=stop_reason)


def _render_transcript_prompt(request: AIRequest) -> str:
    """The Claude Code CLI's `--print` mode is single-shot (one prompt in,
    one reply out) with no separate "conversation history" argument like
    the Anthropic/OpenAI SDKs -- render the whole exchange as a plain-text
    transcript fed over stdin instead.

    A turn of a tool loop is rendered too, in the same form the model is asked to write it in
    (the assistant's request for a tool as its fenced block, the tool's answer as a 'Tool result'
    line), so a provider that is offered tools sees what it already asked and what it was told:
    without them it would ask for the same thing again."""
    names = {call.id: call.name for message in request.messages for call in message.tool_calls}
    lines = []
    for message in request.messages:
        if message.role == "user":
            lines.append(f"User: {message.content}")
        elif message.role == "tool":
            lines.append(f"Tool result ({names.get(message.tool_call_id or '', message.tool_call_id or 'tool')}): {message.content}")
        else:
            text = f"Assistant: {message.content}" if message.content else "Assistant:"
            if message.tool_calls:
                block = json.dumps([{"name": call.name, "input": call.input} for call in message.tool_calls])
                text += f"\n{_CLI_FENCE}\n{block}\n```"
            lines.append(text)
    lines.append("Assistant:")
    return "\n\n".join(lines)


#: The flags every `claude` call here carries, so the call is a chat completion and not a Claude Code session. Measured on a one-word prompt: without the last four
#: the call created 60,075 prompt tokens (the person's own CLAUDE.md files, skills and MCP lists, none of it ours and all of it counted against their plan);
#: with them 1,090. `--bare` would shrink it more but never reads the subscription login, which is the point of this provider, so it is not used.
_CLI_ISOLATION_FLAGS = ("--no-session-persistence", "--setting-sources", "", "--disable-slash-commands", "--strict-mcp-config", "--no-chrome")

#: How a tool call is written in a reply: one fenced block, first line the tag below, then a JSON list of `{"name", "input"}`. A reply with a block is a request for tools; one without is an answer.
_CLI_FENCE = "```tool_calls"
_CLI_BLOCK = re.compile(r"```tool_calls[ \t]*\r?\n(.*?)```", re.DOTALL | re.IGNORECASE)
#: The same list in the other shape a model writes when it has not kept to the protocol. Claude Haiku (2026-12-04, measured: 5 of 5 action prompts) wrote `<function_calls>[...]</function_calls>`
#: and then a "Tool result" of its own; with no `tool_calls` block the application ran nothing and the reply claimed an approval that did not exist. Read the same way (the first block wins,
#: what follows it is discarded), so the invented result is dropped and the real tool runs.
_CLI_BLOCK_ALT = re.compile(r"<function_calls>\s*(.*?)\s*</function_calls>", re.DOTALL | re.IGNORECASE)


def _cli_system_prompt(request: AIRequest, tools: list[ToolDefinition]) -> str:
    """The protocol, then the panel's own system prompt, then the tools written out: the CLI has no tool-calling API of its own to offer them through.

    **WHY A FENCED BLOCK IN PLAIN TEXT, AFTER TWO WAYS THAT FAILED.** `--json-schema` made the model try the panel's tools as native functions first (the prompt says "use find_calculators ..."),
    get "No such tool available" from a CLI whose own tools are off, and answer in prose: 1 in 3 calls produced a tool call even with an example. Reading the CLI's event stream for the model's
    own tool-use turn found none (the tool is not defined there), only text pseudo-calls, once followed by a result the model invented. A plain-text reply with one fenced block gave a block in 5 of 5
    calls, in one turn (about 5 s), and `_parse_cli_reply` takes only the first block, so anything written after it is discarded.
    """
    catalog = "\n".join(f"- {tool.name}: {tool.description}\n  input schema: {json.dumps(tool.input_schema)}" for tool in tools)
    return (
        "HOW TO USE THE TOOLS IN THIS CHAT. You have no function-calling interface here. To use a tool, write ONE block in exactly this form and then STOP, ending your message right after the closing fence:\n"
        f"{_CLI_FENCE}\n"
        '[{"name": "<tool name>", "input": {<arguments matching the tool\'s input schema>}}]\n'
        "```\n"
        "You may put one or more calls in the list; use only the settings the schema names. Text before the block is shown to the user. The application runs the tools and its next message gives you "
        "their results, each beginning 'Tool result'. Never write a tool result yourself, never claim a tool ran unless a 'Tool result' line says so, and never write anything after the block. "
        "When you need no tool, just answer in plain text.\n\n"
        f"{request.system_context}\n\n"
        f"The tools you may call (through the tool_calls block only):\n{catalog}"
    )


def _parse_cli_reply(output: str, tools: list[ToolDefinition]) -> AIResponse:
    """The text a `claude -p` call printed, as an `AIResponse`: its first `tool_calls` block as the tool calls and the text before it as the reply.

    **Only the first block counts and nothing after it does**: a model that goes on to write a result for the tool it just asked for has that invention discarded. **A block that does not hold
    to the protocol is not a tool call and is never silently dropped**: invalid JSON, or no call naming an offered tool, returns the whole output as the reply, so the user sees what the model
    wrote and not a turn that vanished. A call to a tool that is not offered is not run; the others in the block are.
    """
    text = output.strip()
    matches = [m for m in (_CLI_BLOCK.search(text), _CLI_BLOCK_ALT.search(text)) if m is not None]
    match = min(matches, key=lambda m: m.start()) if matches else None
    if match is None:
        return AIResponse(text=text)
    try:
        items = json.loads(match.group(1))
    except json.JSONDecodeError:
        return AIResponse(text=text)
    if not isinstance(items, list):
        return AIResponse(text=text)
    offered = {tool.name for tool in tools}
    calls = []
    for item in items:
        if not isinstance(item, dict) or item.get("name") not in offered:
            continue
        arguments = item.get("input")
        calls.append(ToolCall(id=f"cli-{uuid.uuid4().hex[:12]}", name=str(item["name"]), input=arguments if isinstance(arguments, dict) else {}))
    if not calls:
        return AIResponse(text=text)
    return AIResponse(text=text[: match.start()].strip(), tool_calls=calls, stop_reason="tool_use")


class ClaudeCLIProvider(AIProvider):
    """Runs prompts through a locally-installed Claude Code CLI (`claude`)
    instead of the Anthropic API -- for users with a claude.ai subscription
    (Pro/Max) who don't have (or don't want to use) a separate, separately
    billed Anthropic API key. Confirmed live against the real CLI: `claude
    -p --tools "" --no-session-persistence --system-prompt "..."` fed a
    prompt over stdin returns a clean plain-text reply on stdout with
    nothing else attached, authenticated via whatever `claude` is already
    logged into (`claude auth status` shows authMethod "claude.ai" for a
    subscription login, vs. an API key) -- no separate configuration needed
    beyond having logged in once.

    `--tools ""` disables all of Claude Code's normal file/bash/etc. tool
    access for this call -- this provider is a plain text-completion
    backend, not a second agent loop, and must not be able to read or
    write the user's files just because a chat reply was requested.

    **IT TAKES THIS APPLICATION'S TOOLS THROUGH A WRITTEN PROTOCOL, NOT THE CLI'S.** When the panel offers tools, the system prompt lists them and says how to ask for one (a fenced `tool_calls`
    block, `_cli_system_prompt`); `_parse_cli_reply` reads it into the same `ToolCall`s every provider returns, which the panel's loop runs as it runs any provider's (so the turn freeze, the
    approval cards and the regulatory gate are all where they were), and the next call shows the model what each returned. The CLI's own tools stay off in both modes. It uses the person's plan,
    not API credits, so each call counts against the plan's limits and spawns a process (about 5 seconds per step).
    """

    provider_id = "claude_cli"
    default_model = ""  # blank = whatever `claude` itself is configured to default to
    requires_api_key = False
    supports_tools = True

    def __init__(self, cli_path_resolver: Callable[[], str] | None = None) -> None:
        self._cli_path_resolver = cli_path_resolver

    def _resolve_executable(self) -> str | None:
        configured = self._cli_path_resolver() if self._cli_path_resolver else ""
        if configured and Path(configured).is_file():
            return configured
        return shutil.which("claude") or shutil.which("claude.cmd") or shutil.which("claude.exe")

    def complete(self, request: AIRequest, tools: list[ToolDefinition] | None = None) -> AIResponse:
        executable = self._resolve_executable()
        if executable is None:
            raise AIProviderError(
                "Claude Code CLI ('claude') was not found on PATH. Install it from "
                "https://claude.com/claude-code, run 'claude' once to log in with your "
                "Claude subscription, then set its path in Configure... if it's still "
                "not found automatically."
            )

        # The system prompt goes in a FILE in the tool mode: the panel's prompt and the tool list together are tens of thousands of characters, and a Windows command line holds 32,768.
        with tempfile.TemporaryDirectory(prefix="openchem-claude-cli-") as scratch:
            args = [executable, "-p", "--output-format", "text", "--tools", "", *_CLI_ISOLATION_FLAGS]
            if tools:
                prompt_file = Path(scratch) / "system.txt"
                prompt_file.write_text(_cli_system_prompt(request, tools), encoding="utf-8")
                args += ["--system-prompt-file", str(prompt_file)]
            elif request.system_context:
                args += ["--system-prompt", request.system_context]
            if request.model:
                args += ["--model", request.model]

            try:
                result = subprocess.run(
                    args,
                    input=_render_transcript_prompt(request),
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    # Run from a throwaway directory, not the user's project --
                    # tools are disabled above anyway, but this is a second,
                    # independent guard against this "chat completion" call
                    # touching real files if that ever changed.
                    cwd=scratch,
                    timeout=180,
                )
            except (OSError, subprocess.SubprocessError) as exc:
                raise AIProviderError(f"Failed to run Claude Code CLI: {exc}") from exc

        if result.returncode != 0:
            raise AIProviderError(
                "Claude Code CLI exited with an error: "
                f"{result.stderr.strip() or result.stdout.strip() or f'exit code {result.returncode}'}"
            )

        if tools:
            return _parse_cli_reply(result.stdout, tools)
        return AIResponse(text=result.stdout.strip())


#: What Cursor's agent is denied, in the permissions file written into each call's scratch directory (`.cursor/cli.json`). Its print mode cannot turn its own tools off (the Claude CLI's
#: `--tools ""` has no counterpart). **WHAT WAS MEASURED, 2026-11-02, Cursor CLI 2026.10.22 (`tools/check_cursor_cli_isolation.py`, with a control run that has no file):** the Read rule is what stops a
#: read, since in read-only `--mode ask` the agent read a file OUTSIDE its working directory and quoted it without the file, and was refused with it. A shell command and a write were
#: refused WITH OR WITHOUT the file (ask mode refuses them, and on the machine it was measured on a user hook also sits on Shell), so the Write, Shell, WebFetch and Mcp rules are defence in
#: depth that was not shown to do anything here. It guards a chat backend that is handed molecule names and tool results, text a person did not write. The permission syntax is Cursor's to change:
#: run the check when Cursor updates.
_CURSOR_DENY = ["Read(**)", "Write(**)", "Shell(*)", "WebFetch(*)", "Mcp(*:*)"]

#: The arguments of every call, before `--model`: print mode, plain text, read-only, trusting the scratch folder it runs in. Shared with `tools/check_cursor_cli_isolation.py` so the check runs exactly what a call runs.
_CURSOR_ARGS = ("-p", "--output-format", "text", "--mode", "ask", "--trust")


class CursorCLIProvider(AIProvider):
    """Runs prompts through a locally-installed Cursor CLI (`cursor-agent`) on the person's Cursor login, with no API key: a second subscription-backed route beside `ClaudeCLIProvider`,
    and the one that reaches Cursor's other models. It takes this application's tools through the same written protocol (`_cli_system_prompt`, `_parse_cli_reply`).

    **IT IS A CODING AGENT USED AS A CHAT BACKEND, AND ITS TOOLS CANNOT BE SWITCHED OFF.** What this provider does about that: print mode, read-only `--mode ask`, a throwaway working directory that
    holds a permissions file denying read, write, shell, web and MCP (`_CURSOR_DENY`, measured to be needed), and a line in the prompt saying its own tools are disabled. The Windows sandbox flag is
    not available. It has no system-prompt option, so the system prompt and the conversation travel together on stdin. It uses the person's Cursor plan (a model's cost differs; the default is
    a pinned cheaper tier, and a blank model setting falls back to whatever Cursor is configured to use).
    """

    provider_id = "cursor_cli"
    default_model = "cursor-grok-4.6-low"  # pinned: a blank model follows Cursor's own setting, which can be a far costlier tier; measured 17/17 on the six-question live run (docs/AI_CALCULATION_BRIDGE.md, section 28)
    requires_api_key = False
    supports_tools = True

    def __init__(self, cli_path_resolver: Callable[[], str] | None = None) -> None:
        self._cli_path_resolver = cli_path_resolver

    def _resolve_executable(self) -> str | None:
        configured = self._cli_path_resolver() if self._cli_path_resolver else ""
        if configured and Path(configured).is_file():
            return configured
        return shutil.which("cursor-agent") or shutil.which("cursor-agent.cmd") or shutil.which("cursor-agent.exe")

    def complete(self, request: AIRequest, tools: list[ToolDefinition] | None = None) -> AIResponse:
        executable = self._resolve_executable()
        if executable is None:
            raise AIProviderError(
                "Cursor CLI ('cursor-agent') was not found on PATH. Install it from "
                "https://cursor.com/cli, run 'cursor-agent login' once to sign in, then set its path "
                "in Configure... if it's still not found automatically."
            )

        system = _cli_system_prompt(request, tools) if tools else request.system_context
        prompt = (
            "You are being used as a chat backend. Your own tools (file, shell, search, web) are disabled in this session: do not try to use them, and answer only from the conversation below.\n\n"
            f"{system}\n\n=== CONVERSATION ===\n\n{_render_transcript_prompt(request)}"
        )
        with tempfile.TemporaryDirectory(prefix="openchem-cursor-cli-") as scratch:
            settings_dir = Path(scratch) / ".cursor"
            settings_dir.mkdir()
            (settings_dir / "cli.json").write_text(json.dumps({"permissions": {"allow": [], "deny": _CURSOR_DENY}}), encoding="utf-8")
            args = [executable, *_CURSOR_ARGS]
            if request.model:
                args += ["--model", request.model]
            try:
                result = subprocess.run(
                    args,
                    input=prompt,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    cwd=scratch,
                    timeout=180,
                )
            except (OSError, subprocess.SubprocessError) as exc:
                raise AIProviderError(f"Failed to run Cursor CLI: {exc}") from exc

        if result.returncode != 0:
            raise AIProviderError(
                "Cursor CLI exited with an error: "
                f"{result.stderr.strip() or result.stdout.strip() or f'exit code {result.returncode}'}"
            )
        if tools:
            return _parse_cli_reply(result.stdout, tools)
        return AIResponse(text=result.stdout.strip())


def build_default_providers(cli_path_resolver: Callable[[], str] | None = None, cursor_path_resolver: Callable[[], str] | None = None) -> dict[str, AIProvider]:
    """The five backends. `cli_path_resolver` lets the
    caller (plugin.py) supply a live Settings-backed lookup for a
    manually-configured `claude` executable path, same pattern as
    VinaDockingProvider's `executable_path_resolver` in core -- optional
    since ClaudeCLIProvider falls back to PATH lookup on its own.
    """
    return {
        "anthropic": AnthropicProvider(),
        "openai": OpenAICompatibleProvider("openai", default_model="gpt-4o-mini"),
        "ollama": OpenAICompatibleProvider(
            "ollama", default_model="llama3.1", base_url="http://localhost:11434/v1", temperature=0.2, max_tokens=1024, frequency_penalty=0.5, retry_empty=1
        ),
        "claude_cli": ClaudeCLIProvider(cli_path_resolver=cli_path_resolver),
        "cursor_cli": CursorCLIProvider(cli_path_resolver=cursor_path_resolver),
    }
