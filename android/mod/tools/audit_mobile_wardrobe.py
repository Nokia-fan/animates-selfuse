"""Read-only wardrobe inventory of the exact bundled Android resource set."""
from pathlib import Path
import datetime,hashlib,json,os,sys
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1]
os.environ.update(TEMP=str(PROJECT/'work/download_tmp/android_toolchain'),TMP=str(PROJECT/'work/download_tmp/android_toolchain'))
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
def main():
    out=ROOT/'evidence'/('wardrobe-business-audit-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir()
    pointer=json.loads((ROOT/'build/character-resources.json').read_text());resource=json.loads(Path(pointer['manifest']).read_text())
    files=[Path(x['file']) for x in resource['original_local_bundles']+resource['downloads']]
    gen=TypeTreeGenerator('6000.3.18');gen.load_local_dll_folder(str(PROJECT/'apk-reverse/01-il2cpp-bin/out_dll'))
    env=UnityPy.Environment();env.typetree_generator=gen
    for p in files:env.load_file(p.read_bytes(),name=p.name)
    collections=[];outfits=[];failures=[]
    for obj in env.objects:
        if obj.type.name!='MonoBehaviour':continue
        try:
            data=obj.read();script=data.m_Script.read();cls=script.m_ClassName
        except Exception as e:failures.append({'stage':'class','asset':obj.assets_file.name,'path_id':obj.path_id,'error':type(e).__name__});continue
        if cls not in ['OutfitCollection','Outfit']:continue
        try:
            tree=obj.read_typetree();row={'asset':obj.assets_file.name,'path_id':obj.path_id,'class':cls,'data':tree}
            (collections if cls=='OutfitCollection' else outfits).append(row)
        except Exception as e:failures.append({'stage':cls,'asset':obj.assets_file.name,'path_id':obj.path_id,'error':type(e).__name__})
    actual={r['data'].get('id'):r for r in outfits}
    rows=[]
    for r in collections:
        data=r['data'];row={'collection':data.get('m_Name'),'cloth':[],'hair':[]}
        for key,ids,refs in [('cloth','outfitsIds','outfits'),('hair','hairsIds','hairs')]:
            for i,id in enumerate(data.get(ids,[])):
                row[key].append({'id':id,'guid':data.get(refs,[])[i].get('m_AssetGUID'),'outfit_object_found':id in actual,'object_name':actual.get(id,{}).get('data',{}).get('m_Name')})
        rows.append(row)
    record={'date':datetime.datetime.now().isoformat(),'scope':'Static serialized OutfitCollection and Outfit objects only; no runtime wearing or visual equivalence claim','release':json.loads((ROOT/'build/latest.json').read_text())['sha256'],'resource_files':[{'file':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files],'collections':rows,'collection_raw':collections,'outfit_objects':outfits,'parse_failures':failures}
    (out/'wardrobe.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'build/wardrobe-audit-latest.json').write_text(json.dumps({'output':str(out)},indent=2),encoding='utf-8')
    print(json.dumps({'evidence':str(out),'collections':rows,'outfit_count':len(outfits),'parse_failures':len(failures)},ensure_ascii=False),flush=True)
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
