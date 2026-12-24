"""Explicit per-endpoint/model Chat Completions contracts; no generic extra_body."""
def reasoning_profile(cfg):
    return cfg['reasoning_profiles'].get(cfg['llm_api_base'] + '\n' + cfg['llm_model'],
                                        {'protocol': 'default', 'mode': 'default', 'effort': 'default'})


def completion_payload(cfg, messages):
    payload = {'model': cfg['llm_model'], 'messages': messages, 'stream': cfg['stream']}
    if cfg.get('_advertise_memory_tool'):
        from memory_tool import TOOL
        payload.update(tools=[TOOL],tool_choice='auto',parallel_tool_calls=False)
    profile = reasoning_profile(cfg)
    protocol, mode, effort = (profile[name] for name in ('protocol', 'mode', 'effort'))
    if protocol == 'openai':
        payload['max_completion_tokens'] = cfg['max_tokens']
        if mode == 'off':
            payload['reasoning_effort'] = 'none'
        elif effort != 'default':
            payload['reasoning_effort'] = effort
        # Reasoning models often reject temperature; don't send it in this profile.
    else:
        payload['max_tokens'] = cfg['max_tokens']
        if protocol == 'deepseek':
            if mode != 'default':
                payload['thinking'] = {'type': 'enabled' if mode == 'on' else 'disabled'}
            if mode != 'off' and effort != 'default':
                payload['reasoning_effort'] = effort
        if protocol == 'default' or mode == 'off':
            payload['temperature'] = cfg['temperature']
    return payload
