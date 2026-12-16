def extract_openhands_hook_commands(hooks_data: dict) -> list[str]:
    commands = []
    for matcher in hooks_data.get("pre_tool_use", []):
        for hook in matcher.get("hooks", []):
            command = hook.get("command")
            if command:
                commands.append(command)
    return commands
