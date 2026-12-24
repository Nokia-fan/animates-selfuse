"""Run independent UI acceptance phases sequentially; never overlap emulator UI clients."""
from pathlib import Path
import argparse,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
def main():
    parser=argparse.ArgumentParser();parser.add_argument('phases',nargs='+',choices=['pip','notifications','screenpermission','core','edges','drafts','draftpersist','archive','wardrobe','restore','recovery','voice','restart','lifecycle','real']);args=parser.parse_args()
    for phase in args.phases:
        cmd=([sys.executable,str(ROOT/'tools/verify_usability.py'),phase] if phase in ['pip','notifications','screenpermission','edges','drafts','draftpersist','archive','wardrobe','restore','recovery'] else [sys.executable,str(ROOT/'tools/acceptance.py'),phase] if phase in ['core','lifecycle','real'] else [sys.executable,str(ROOT/('tools/verify_voice.py' if phase=='voice' else 'tools/verify_private_restart.py'))])
        print('START '+phase,flush=True);subprocess.run(cmd,check=True);print('END '+phase,flush=True)
if __name__=='__main__':main()
