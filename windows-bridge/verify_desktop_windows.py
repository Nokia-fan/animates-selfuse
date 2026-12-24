"""Original-process window lifecycle checks; no mic, model, injected keys or game input."""
import asyncio
import datetime
import json
from pathlib import Path
import uuid

WORK=Path(__file__).resolve().parent
RUNTIME=WORK/'mod_runtime'

async def command(op):
    ident=uuid.uuid4().hex;path=RUNTIME/'voice-ui-probe.json';temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps({'id':ident,'operation':op}),encoding='utf-8');temp.replace(path)
    end=asyncio.get_running_loop().time()+10
    while asyncio.get_running_loop().time()<end:
        try:
            value=json.loads((RUNTIME/'voice-ui-result.json').read_text(encoding='utf-8-sig'))
            if value.get('id')==ident:
                if not value.get('ok'):raise RuntimeError(op+': '+value.get('error_type','failed'))
                return value
        except (FileNotFoundError,json.JSONDecodeError):pass
        await asyncio.sleep(.08)
    raise RuntimeError(op+': native acknowledgement timed out')

async def main():
    out={'scope':'actual current Unity process and Win32 geometry/state via whitelisted in-app tests; no mouse/controller, microphone, external model or synthetic keys', 'checks':{},'cycles':[]}
    try:
        await command('desktop-restore');await asyncio.sleep(1)
        initial=(await command('snapshot'))['desktop'];out['initial']=initial
        assert initial['visible'] and not initial['iconic']
        legacy=(await command('desktop-legacy-minimize'))['desktop'];out['legacy_minimize']=legacy
        out['checks']['legacy_tool_minimize_reproduces_tiny_icon']=legacy['tool_window'] and legacy['iconic'] and legacy['visible'] and legacy['height']<100
        await command('desktop-restore');await asyncio.sleep(1)
        restored=(await command('snapshot'))['desktop']
        out['checks']['legacy_restore_normal_geometry']=(restored['width'],restored['height'])==(initial['width'],initial['height']) and not restored['iconic']
        out['checks']['passive_character_noactivate']=restored['no_activate']
        out['checks']['passive_unity_navigation_not_enabled']=restored['unity_navigation_events'] is not True
        out['unity_navigation_events']=restored['unity_navigation_events']
        # Start a passive native input surface, never switch on the microphone.
        await command('input-open');await asyncio.sleep(.7);await command('input-compact');await asyncio.sleep(.5)
        before=await command('snapshot');out['before_hide']=before['windows']
        for _ in range(3):
            await command('desktop-hide');await asyncio.sleep(.5)
            hidden=await command('snapshot')
            await command('desktop-original-show');await asyncio.sleep(.7)
            shown=await command('snapshot')
            out['cycles'].append({'hidden':hidden['desktop'],'shown':shown['desktop'],'input_hidden':hidden['windows']['input'],'input_restored':shown['windows']['input']})
        out['checks']['all_hide_cycles_no_visible_main']=all(not x['hidden']['visible'] for x in out['cycles'])
        out['checks']['hide_avoids_iconic_titlebar']=all(not x['hidden']['iconic'] for x in out['cycles'])
        out['checks']['passive_input_hides_with_character']=all(not x['input_hidden']['visible'] for x in out['cycles'])
        out['checks']['tray_original_show_restores_main']=all(x['shown']['visible'] and not x['shown']['iconic'] for x in out['cycles'])
        out['checks']['restore_keeps_normal_geometry']=all((x['shown']['width'],x['shown']['height'])==(initial['width'],initial['height']) for x in out['cycles'])
        out['checks']['input_restored_without_recreate']=all(x['input_restored']['visible'] for x in out['cycles'])
        # Launch may already have made this app foreground. Each real hide below
        # establishes an external-foreground precondition for the paired restore.
        out['checks']['restore_does_not_take_foreground']=all(not x['hidden']['foreground_is_own'] and not x['shown']['foreground_is_own'] for x in out['cycles'])
        # Simulate an OS/native minimize rather than the local settings entry.
        await command('desktop-system-minimize');await asyncio.sleep(.6)
        guarded=(await command('snapshot'))['desktop'];out['system_minimize_guard']=guarded
        out['checks']['external_native_minimize_no_titlebar']=not guarded['visible'] and guarded['hidden_by_policy']
        await command('desktop-restore')
        out['passed']=all(out['checks'].values())
    except Exception as e:out['passed']=False;out['failure']=str(e)
    finally:
        for op in ('desktop-restore','input-hide'):
            try:await command(op)
            except Exception:pass
        stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
        folder=WORK/('desktop-window-check-'+stamp);folder.mkdir()
        (folder/'results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        (WORK/'native_runtime/desktop-window-check-path.txt').write_text(str(folder),encoding='utf-8')
        print(json.dumps({'folder':str(folder),'passed':out['passed'],'checks':out['checks'],'failure':out.get('failure')},ensure_ascii=False))

if __name__=='__main__':asyncio.run(main())
