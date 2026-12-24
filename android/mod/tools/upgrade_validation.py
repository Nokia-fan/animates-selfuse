"""Install the current same-DEX validation candidate without clearing its synthetic data."""
from pathlib import Path
import argparse,hashlib,json,sqlite3,subprocess,time,sys
ROOT=Path(__file__).resolve().parents[1];ADB=Path('G:/LDPlayer14/adb.exe');PKG='inc.animation.animate.selfuse.validation'
def adb(*a):return subprocess.check_output([str(ADB),'-s','emulator-5554',*map(str,a)],timeout=180,stderr=subprocess.PIPE)
def snapshot():
    result={}
    for name in ['databases/selfuse_chat.db','shared_prefs/selfuse_config.xml','shared_prefs/selfuse_voice.xml','shared_prefs/selfuse_appearance.xml']:
        p=subprocess.run([str(ADB),'-s','emulator-5554','exec-out','run-as',PKG,'cat',name],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
        if p.returncode==0:result[name]=hashlib.sha256(p.stdout).hexdigest()
        if name.endswith('.db') and p.returncode==0:
            db=sqlite3.connect(':memory:');db.deserialize(p.stdout);result['message_count']=db.execute('SELECT count(*) FROM messages').fetchone()[0];db.close()
    return result
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--previous',type=Path,required=True);args=parser.parse_args();old=json.loads(args.previous.read_text(encoding='utf-8'));meta=json.loads((ROOT/'build/validation-latest.json').read_text(encoding='utf-8'));out=Path(meta['output'])
    installed=adb('shell','pm','path',PKG).decode().strip().split(':',1)[1];assert adb('shell','sha256sum',installed).decode().split()[0]==old['sha256']
    adb('shell','am','force-stop',PKG);time.sleep(2);before=snapshot();assert before.get('message_count',0)>0
    raw=adb('install','--no-incremental','-r',meta['apk']);(out/'validation-update.txt').write_bytes(raw);assert b'Success' in raw
    after=snapshot();assert before==after
    result={'passed':True,'previous_source_release_sha256':old['source_release']['sha256'],'source_release_sha256':meta['source_release']['sha256'],'test_uid_only':True,'data_cleared':False,'synthetic_data_and_encrypted_config_files_identical_before_launch':True,'private_hashes_only':before}
    (out/'validation-upgrade.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps({'passed':True,'message_count':before['message_count'],'data_cleared':False}))
if __name__=='__main__':main()
